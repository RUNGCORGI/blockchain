import pandas as pd
import numpy as np
import torch
import re
import os
import time
from transformers import AutoTokenizer, AutoModelForSequenceClassification

print("="*65)
print("  HỆ THỐNG XỬ LÝ CHỈ SỐ CẢM XÚC THỊ TRƯỜNG VĨ MÔ (2007 - 2025)")
print("="*65)

# 1. Nạp mô hình ViFinBERT / PhoBERT
print(">> Đang khởi tạo mô hình ViFinBERT / PhoBERT...")
model_name = 'wonrax/phobert-base-vietnamese-sentiment'
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForSequenceClassification.from_pretrained(model_name)
model.eval()

# 2. Từ điển cảm xúc tài chính (Lexicon)
pos_words = [
    'tăng trưởng', 'tăng mạnh', 'khởi sắc', 'bứt phá', 'lợi nhuận', 'kỷ lục', 'thặng dư',
    'lạc quan', 'phục hồi', 'hồi phục', 'kích cầu', 'hút vốn', 'dòng tiền', 'khả quan',
    'vượt kế hoạch', 'tăng trần', 'triển vọng', 'tiềm năng', 'ổn định', 'bùng nổ',
    'thuận lợi', 'tích cực', 'nâng hạng', 'đột biến', 'thành công', 'mở rộng', 'gia nhập',
    'đầu tư', 'phát triển', 'cao nhất', 'tăng giá', 'tăng điểm', 'hưng phấn'
]

neg_words = [
    'suy thoái', 'lạm phát', 'khủng hoảng', 'sụt giảm', 'giảm mạnh', 'thua lỗ', 'vỡ nợ',
    'nợ xấu', 'đóng băng', 'thắt chặt', 'lao dốc', 'rủi ro', 'bán tháo', 'giảm sàn',
    'đình trệ', 'áp lực', 'rút vốn', 'phá sản', 'giải thể', 'ảm đạm', 'thiếu hụt',
    'cảnh báo', 'thâm hụt', 'tụt dốc', 'căng thẳng', 'sai phạm', 'điều tra', 'giảm điểm',
    'lo ngại', 'thấp nhất', 'giảm giá', 'bi quan', 'bất ổn'
]

def calc_lexicon_score(text):
    if not isinstance(text, str) or not text.strip():
        return 0.0
    text_lower = text.lower()
    p_cnt = sum(text_lower.count(w) for w in pos_words)
    n_cnt = sum(text_lower.count(w) for w in neg_words)
    total = p_cnt + n_cnt
    if total == 0:
        return 0.0
    return (p_cnt - n_cnt) / total

def get_bert_scores_batch(texts, batch_size=32):
    all_scores = []
    for i in range(0, len(texts), batch_size):
        batch = texts[i:i+batch_size]
        inputs = tokenizer(batch, padding=True, truncation=True, max_length=128, return_tensors='pt')
        with torch.no_grad():
            out = model(**inputs)
            probs = torch.softmax(out.logits, dim=-1)
            # Score = P(POS) - P(NEG) in [-1, 1]
            scores = (probs[:, 1] - probs[:, 0]).cpu().numpy()
            all_scores.extend(scores.tolist())
    return all_scores

# Danh sách 6 chuyên mục chuẩn tài chính - vĩ mô
macro_cats = ['Ngân hàng', 'Tài chính', 'Chứng khoán', 'Bất động sản', 'Đầu tư', 'Tiêu điểm']

output_master_file = 'vietnam_market_sentiment_2007_2025.csv'
all_results = []

# Kiểm tra nếu file đã tồn tại để tránh tính lại
existing_years = set()
if os.path.exists(output_master_file):
    try:
        prev_df = pd.read_csv(output_master_file)
        if 'Year' in prev_df.columns:
            existing_years = set(prev_df['Year'].unique())
            all_results = [prev_df]
            print(f">> Đã tìm thấy dữ liệu có sẵn cho các năm: {sorted(list(existing_years))}")
    except Exception:
        pass

years = range(2007, 2026)
start_all_time = time.time()

for yr in years:
    if yr in existing_years:
        print(f">> [Bỏ qua] Năm {yr} đã có trong file kết quả.")
        continue

    parquet_file = f'articles_{yr}.parquet'
    if not os.path.exists(parquet_file):
        print(f"⚠️ Không tìm thấy file: {parquet_file}")
        continue

    print(f"\n>> Đang xử lý NĂM {yr} ({parquet_file})...")
    t0 = time.time()
    
    df = pd.read_parquet(parquet_file)
    df_filtered = df[df['category'].isin(macro_cats)].copy()
    
    # Nếu chuyên mục quá ít (trường hợp tên chuyên mục thay đổi nhẹ), lấy thêm Thị trường
    if len(df_filtered) < 500:
        df_filtered = df[df['category'].isin(macro_cats + ['Thị trường'])].copy()

    df_filtered['published_at'] = pd.to_datetime(df_filtered['published_at'], errors='coerce')
    df_filtered['Month'] = df_filtered['published_at'].dt.month

    # Lấy mẫu cân bằng tối đa 100 bài/tháng
    sample_dfs = []
    for m in range(1, 13):
        m_df = df_filtered[df_filtered['Month'] == m]
        if len(m_df) > 0:
            sample_size = min(len(m_df), 100)
            sample_dfs.append(m_df.sample(n=sample_size, random_state=42))

    if not sample_dfs:
        print(f"⚠️ Năm {yr} không có bài báo hợp lệ.")
        continue

    df_sample = pd.concat(sample_dfs).reset_index(drop=True)
    print(f"   + Số lượng bài lọc được: {len(df_sample)} bài ({df_sample['Month'].nunique()} tháng).")

    # 1. Tính S_ViFin_dau (Title + Summary)
    head_texts = (df_sample['title'].fillna('') + ". " + df_sample['summary'].fillna('')).tolist()
    df_sample['S_ViFin_dau'] = get_bert_scores_batch(head_texts, batch_size=32)

    # 2. Tính S_Lexicon_toan_bai (content_text)
    df_sample['S_Lexicon_toan_bai'] = df_sample['content_text'].apply(calc_lexicon_score)

    # 3. Tính Delta & Phân nhánh quyết định
    df_sample['Delta'] = (df_sample['S_ViFin_dau'] - df_sample['S_Lexicon_toan_bai']).abs()
    
    final_scores = []
    disagree_cnt = 0
    for _, row in df_sample.iterrows():
        delta = row['Delta']
        s_vifin = row['S_ViFin_dau']
        s_lex = row['S_Lexicon_toan_bai']
        
        if delta <= 0.45:
            score = 0.7 * s_vifin + 0.3 * s_lex
        else:
            disagree_cnt += 1
            content = str(row['content_text'])
            sentences = [s.strip() for s in re.split(r'[\.\n\!\?]+', content) if len(s.strip()) > 15]
            if sentences:
                sample_sentences = sentences[:10]
                sent_scores = get_bert_scores_batch(sample_sentences, batch_size=16)
                score = float(np.mean(sent_scores))
            else:
                score = s_vifin
        final_scores.append(score)

    df_sample['S_final'] = final_scores

    # 4. Gom nhóm theo tháng
    monthly_summary = df_sample.groupby('Month')['S_final'].agg(['mean', 'std', 'count']).reset_index()
    monthly_summary.columns = ['Month', 'Monthly_Sentiment_Score', 'Sentiment_Std', 'Articles_Sampled']
    monthly_summary['Year'] = yr
    monthly_summary['Monthly_Sentiment_Score'] = monthly_summary['Monthly_Sentiment_Score'].round(4)
    monthly_summary['Sentiment_Std'] = monthly_summary['Sentiment_Std'].round(4)

    # Đưa vào danh sách kết quả tổng
    all_results.append(monthly_summary[['Year', 'Month', 'Monthly_Sentiment_Score', 'Sentiment_Std', 'Articles_Sampled']])
    
    # Lưu tiến độ ra đĩa ngay sau mỗi năm hoàn thành
    current_df = pd.concat(all_results, ignore_index=True).drop_duplicates(subset=['Year', 'Month']).sort_values(['Year', 'Month'])
    current_df.to_csv(output_master_file, index=False)
    
    t1 = time.time()
    avg_score = monthly_summary['Monthly_Sentiment_Score'].mean()
    print(f"   ✓ Đã hoàn tất năm {yr} trong {t1-t0:.1f}s | Điểm TB năm: {avg_score:+.4f} | Tỷ lệ băm câu: {disagree_cnt/len(df_sample)*100:.1f}%")

total_time = (time.time() - start_all_time) / 60
print("\n" + "="*65)
print(f"🎉 HOÀN THÀNH XỬ LÝ TOÀN BỘ 2007 - 2025 TRONG {total_time:.1f} PHÚT!")
print(f">> File kết quả tổng hợp: {output_master_file}")
print("="*65)

