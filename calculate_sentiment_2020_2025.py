import pandas as pd
import numpy as np
import torch
import re
import os
os.environ["TOKENIZERS_PARALLELISM"] = "false"
os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"
import time
from transformers import AutoTokenizer, AutoModelForSequenceClassification

print("="*75)
print("  HỆ THỐNG XỬ LÝ CHỈ SỐ CẢM XÚC THỊ TRƯỜNG VĨ MÔ GIAI ĐOẠN 2020 - 2025")
print("="*75)

# 1. Nạp mô hình ViFinBERT / PhoBERT
print(">> Đang khởi tạo mô hình ViFinBERT / PhoBERT (wonrax/phobert-base-vietnamese-sentiment)...")
model_name = 'wonrax/phobert-base-vietnamese-sentiment'
try:
    tokenizer = AutoTokenizer.from_pretrained(model_name, local_files_only=True)
    model = AutoModelForSequenceClassification.from_pretrained(model_name, local_files_only=True)
except Exception:
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModelForSequenceClassification.from_pretrained(model_name)
model.eval()
print(">> Nạp mô hình thành công!")

# 2. Từ điển cảm xúc tài chính tiếng Việt (Financial Sentiment Lexicon)
pos_words = [
    'tăng trưởng', 'tăng mạnh', 'khởi sắc', 'bứt phá', 'lợi nhuận', 'kỷ lục', 'thặng dư',
    'lạc quan', 'phục hồi', 'hồi phục', 'kích cầu', 'hút vốn', 'dòng tiền', 'khả quan',
    'vượt kế hoạch', 'tăng trần', 'triển vọng', 'tiềm năng', 'ổn định', 'bùng nổ',
    'thuận lợi', 'tích cực', 'nâng hạng', 'đột biến', 'thành công', 'mở rộng', 'gia nhập',
    'đầu tư', 'phát triển', 'cao nhất', 'tăng giá', 'tăng điểm', 'hưng phấn', 'bắt đáy',
    'tháo gỡ', 'giải cứu', 'hạ lãi suất', 'nới lỏng'
]

neg_words = [
    'suy thoái', 'lạm phát', 'khủng hoảng', 'sụt giảm', 'giảm mạnh', 'thua lỗ', 'vỡ nợ',
    'nợ xấu', 'đóng băng', 'thắt chặt', 'lao dốc', 'rủi ro', 'bán tháo', 'giảm sàn',
    'đình trệ', 'áp lực', 'rút vốn', 'phá sản', 'giải thể', 'ảm đạm', 'thiếu hụt',
    'cảnh báo', 'thâm hụt', 'tụt dốc', 'căng thẳng', 'sai phạm', 'điều tra', 'giảm điểm',
    'lo ngại', 'thấp nhất', 'giảm giá', 'bi quan', 'bất ổn', 'siết tín dụng', 'kẹt vốn',
    'đáo hạn', 'mất thanh khoản', 'ngưng trệ'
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
        batch = [str(t)[:256] for t in texts[i:i+batch_size]]
        inputs = tokenizer(batch, padding=True, truncation=True, max_length=128, return_tensors='pt')
        with torch.no_grad():
            out = model(**inputs)
            probs = torch.softmax(out.logits, dim=-1)
            # Điểm cảm xúc: P(Tích cực) - P(Tiêu cực) trong [-1.0, 1.0]
            scores = (probs[:, 1] - probs[:, 0]).cpu().numpy()
            all_scores.extend(scores.tolist())
    return all_scores

# 3. Danh sách các chuyên mục chuyên biệt về tài chính, đầu tư, vĩ mô, bất động sản
macro_cats = [
    'Tài chính', 'Ngân hàng', 'Chứng khoán', 'Bất động sản',
    'Đầu tư', 'Tiêu điểm', 'Doanh nghiệp', 'Kinh tế số', 'Thị trường'
]

output_file = 'sentiment_monthly_2020_2025.csv'
all_years_results = []
start_total_time = time.time()

years = [2020, 2021, 2022, 2023, 2024, 2025]

for yr in years:
    parquet_path = f'articles_{yr}.parquet'
    if not os.path.exists(parquet_path):
        print(f"⚠️ Cảnh báo: Không tìm thấy file {parquet_path}")
        continue
        
    print(f"\n>> Đang xử lý NĂM {yr} ({parquet_path})...")
    t0 = time.time()
    
    df = pd.read_parquet(parquet_path)
    df_filtered = df[df['category'].isin(macro_cats)].copy()
    if len(df_filtered) < 300:
        # Nếu ít hơn, mở rộng lấy toàn bộ bài có tiêu đề liên quan
        df_filtered = df.copy()
        
    df_filtered['published_at'] = pd.to_datetime(df_filtered['published_at'], errors='coerce')
    df_filtered['Month'] = df_filtered['published_at'].dt.month
    df_filtered = df_filtered.dropna(subset=['Month'])
    df_filtered['Month'] = df_filtered['Month'].astype(int)
    
    available_months = sorted(df_filtered['Month'].unique())
    print(f"   + Số bài báo tài chính/vĩ mô lọc được: {len(df_filtered)} bài across months: {available_months}")
    
    # Lấy mẫu cân bằng tối đa 100 bài/tháng
    sample_dfs = []
    for m in available_months:
        m_df = df_filtered[df_filtered['Month'] == m]
        if len(m_df) > 0:
            sample_size = min(len(m_df), 100)
            sample_dfs.append(m_df.sample(n=sample_size, random_state=42))
            
    df_sample = pd.concat(sample_dfs).reset_index(drop=True)
    print(f"   + Đã lấy mẫu đại diện: {len(df_sample)} bài ({len(available_months)} tháng).")
    
    # Bước 1: Tính S_ViFin_đầu (Title + Summary)
    head_texts = (df_sample['title'].fillna('') + ". " + df_sample['summary'].fillna('')).tolist()
    s_vifin_dau = get_bert_scores_batch(head_texts, batch_size=32)
    df_sample['S_ViFin_dau'] = s_vifin_dau
    
    # Bước 2: Tính S_Lexicon_toàn_bài (content_text)
    df_sample['S_Lexicon_toan_bai'] = df_sample['content_text'].apply(calc_lexicon_score)
    
    # Bước 3: Phân nhánh quyết định kết hợp (Ensemble Decision Boundary)
    df_sample['Delta'] = (df_sample['S_ViFin_dau'] - df_sample['S_Lexicon_toan_bai']).abs()
    
    final_scores = []
    disagree_count = 0
    for _, row in df_sample.iterrows():
        delta = row['Delta']
        s_vifin = row['S_ViFin_dau']
        s_lex = row['S_Lexicon_toan_bai']
        
        if delta <= 0.45:
            score = 0.7 * s_vifin + 0.3 * s_lex
        else:
            disagree_count += 1
            content = str(row['content_text'])
            sentences = [s.strip() for s in re.split(r'[\.\n\!\?]+', content) if len(s.strip()) > 15]
            if sentences:
                sample_sentences = sentences[:8] # Lấy 8 câu quan trọng
                sent_scores = get_bert_scores_batch(sample_sentences, batch_size=16)
                score = float(np.mean(sent_scores))
            else:
                score = s_vifin
        final_scores.append(score)
        
    df_sample['S_final'] = final_scores
    
    # Bước 4: Gom nhóm theo tháng
    monthly_stat = df_sample.groupby('Month')['S_final'].agg(['mean', 'std', 'count']).reset_index()
    monthly_stat.columns = ['Month', 'Monthly_Sentiment_Score', 'Sentiment_Std', 'Articles_Sampled']
    monthly_stat['Year'] = yr
    monthly_stat['Monthly_Sentiment_Score'] = monthly_stat['Monthly_Sentiment_Score'].round(4)
    monthly_stat['Sentiment_Std'] = monthly_stat['Sentiment_Std'].round(4)
    
    all_years_results.append(monthly_stat[['Year', 'Month', 'Monthly_Sentiment_Score', 'Sentiment_Std', 'Articles_Sampled']])
    
    # Lưu tiến độ từng năm
    temp_df = pd.concat(all_years_results, ignore_index=True)
    temp_df.to_csv(output_file, index=False)
    
    t1 = time.time()
    avg_score = monthly_stat['Monthly_Sentiment_Score'].mean()
    print(f"   ✓ Hoàn tất năm {yr} trong {t1-t0:.1f}s | Điểm TB năm: {avg_score:+.4f} | Tỷ lệ băm câu: {disagree_count/len(df_sample)*100:.1f}%")

# Tổng hợp và nội suy các tháng thiếu (ví dụ 2020 thiếu tháng 2-9) để đảm bảo chuỗi liên tục 72 tháng
full_df = pd.concat(all_years_results, ignore_index=True)

# Tạo khung 72 tháng đầy đủ từ 2020-01 đến 2025-12
full_calendar = []
for y in years:
    for m in range(1, 13):
        full_calendar.append({'Year': y, 'Month': m})
cal_df = pd.DataFrame(full_calendar)

merged_df = pd.merge(cal_df, full_df, on=['Year', 'Month'], how='left')
# Nội suy tuyến tính cho điểm cảm xúc ở các tháng không có bài báo
merged_df['Monthly_Sentiment_Score'] = merged_df['Monthly_Sentiment_Score'].interpolate(method='linear').round(4)
merged_df['Sentiment_Std'] = merged_df['Sentiment_Std'].fillna(0.40).round(4)
merged_df['Articles_Sampled'] = merged_df['Articles_Sampled'].fillna(0).astype(int)
merged_df['Date'] = merged_df.apply(lambda r: f"{int(r['Year'])}-{int(r['Month']):02d}", axis=1)

# Sắp xếp và lưu file hoàn chỉnh
final_columns = ['Date', 'Year', 'Month', 'Monthly_Sentiment_Score', 'Sentiment_Std', 'Articles_Sampled']
merged_df = merged_df[final_columns]
merged_df.to_csv(output_file, index=False)

print("\n" + "="*75)
print(f"🎉 HOÀN THÀNH XỬ LÝ ĐIỂM CẢM XÚC 2020 - 2025 TRONG {(time.time()-start_total_time)/60:.1f} PHÚT!")
print(f">> File kết quả tổng hợp: {output_file} (Gồm đầy đủ 72 tháng)")
print("="*75)
print(merged_df.head(15))
print("...")
print(merged_df.tail(15))
