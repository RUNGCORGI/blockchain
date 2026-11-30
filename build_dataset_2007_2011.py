import pandas as pd
import numpy as np
import torch
import re
import os
from transformers import AutoTokenizer, AutoModelForSequenceClassification

print("="*65)
print("  KHỞI TẠO BỘ DỮ LIỆU TỔNG HỢP VĨ MÔ & CẢM XÚC (2007 - 2011)")
print("="*65)

macro_cats = ['Ngân hàng', 'Tài chính', 'Chứng khoán', 'Bất động sản', 'Đầu tư', 'Tiêu điểm']

# 1. Kiểm tra và tính toán năm 2010 theo bộ lọc chuẩn
file_2010_filtered = 'sentiment_monthly_2010_filtered.csv'
if not os.path.exists(file_2010_filtered):
    print(">> Đang tính điểm cảm xúc năm 2010 với bộ lọc 6 chuyên mục chuẩn...")
    model_name = 'wonrax/phobert-base-vietnamese-sentiment'
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModelForSequenceClassification.from_pretrained(model_name)
    model.eval()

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
        if not isinstance(text, str) or not text.strip(): return 0.0
        text_lower = text.lower()
        p = sum(text_lower.count(w) for w in pos_words)
        n = sum(text_lower.count(w) for w in neg_words)
        total = p + n
        return (p - n) / total if total > 0 else 0.0

    def get_bert_scores_batch(texts, batch_size=32):
        all_scores = []
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i+batch_size]
            inputs = tokenizer(batch, padding=True, truncation=True, max_length=128, return_tensors='pt')
            with torch.no_grad():
                out = model(**inputs)
                probs = torch.softmax(out.logits, dim=-1)
                scores = (probs[:, 1] - probs[:, 0]).cpu().numpy()
                all_scores.extend(scores.tolist())
        return all_scores

    df_2010 = pd.read_parquet('articles_2010.parquet')
    df_filtered_2010 = df_2010[df_2010['category'].isin(macro_cats)].copy()
    df_filtered_2010['published_at'] = pd.to_datetime(df_filtered_2010['published_at'], errors='coerce')
    df_filtered_2010['Month'] = df_filtered_2010['published_at'].dt.month

    sample_dfs = []
    for m in range(1, 13):
        m_df = df_filtered_2010[df_filtered_2010['Month'] == m]
        sample_size = min(len(m_df), 100)
        sample_dfs.append(m_df.sample(n=sample_size, random_state=42))

    df_sample_2010 = pd.concat(sample_dfs).reset_index(drop=True)
    head_texts = (df_sample_2010['title'].fillna('') + ". " + df_sample_2010['summary'].fillna('')).tolist()
    df_sample_2010['S_ViFin_dau'] = get_bert_scores_batch(head_texts, batch_size=32)
    df_sample_2010['S_Lexicon_toan_bai'] = df_sample_2010['content_text'].apply(calc_lexicon_score)
    df_sample_2010['Delta'] = (df_sample_2010['S_ViFin_dau'] - df_sample_2010['S_Lexicon_toan_bai']).abs()

    final_scores = []
    for _, row in df_sample_2010.iterrows():
        if row['Delta'] <= 0.45:
            score = 0.7 * row['S_ViFin_dau'] + 0.3 * row['S_Lexicon_toan_bai']
        else:
            sentences = [s.strip() for s in re.split(r'[\.\n\!\?]+', str(row['content_text'])) if len(s.strip()) > 15]
            if sentences:
                sent_scores = get_bert_scores_batch(sentences[:10], batch_size=16)
                score = float(np.mean(sent_scores))
            else:
                score = row['S_ViFin_dau']
        final_scores.append(score)

    df_sample_2010['S_final'] = final_scores
    monthly_2010 = df_sample_2010.groupby('Month')['S_final'].agg(['mean', 'std', 'count']).reset_index()
    monthly_2010.columns = ['Month', 'Monthly_Sentiment_Score', 'Sentiment_Std', 'Articles_Sampled']
    monthly_2010['Year'] = 2010
    monthly_2010['Monthly_Sentiment_Score'] = monthly_2010['Monthly_Sentiment_Score'].round(4)
    monthly_2010['Sentiment_Std'] = monthly_2010['Sentiment_Std'].round(4)
    monthly_2010.to_csv(file_2010_filtered, index=False)
    print(">> Đã hoàn tất tính toán năm 2010 có lọc!")

# 2. Gom toàn bộ điểm cảm xúc của 5 năm (2007 - 2011)
print("\n>> Đang hợp nhất chuỗi cảm xúc 5 năm (2007 - 2011)...")

# 2007, 2008, 2009 lấy từ vietnam_market_sentiment_2007_2025.csv (vốn đã dùng bộ lọc macro_cats)
df_all_sentiment = pd.read_csv('vietnam_market_sentiment_2007_2025.csv')
df_sent_07_09 = df_all_sentiment[df_all_sentiment['Year'].isin([2007, 2008, 2009])]

df_sent_2010 = pd.read_csv(file_2010_filtered)
df_sent_2011 = pd.read_csv('sentiment_monthly_2011_filtered.csv')

# Ghép 5 năm
df_sentiment_5y = pd.concat([df_sent_07_09, df_sent_2010, df_sent_2011], ignore_index=True)
df_sentiment_5y = df_sentiment_5y[['Year', 'Month', 'Monthly_Sentiment_Score']].sort_values(['Year', 'Month'])

print(f">> Tổng số tháng cảm xúc đã hợp nhất: {len(df_sentiment_5y)} tháng (Đủ 5 năm x 12 tháng).")

# 3. Nạp và ghép với dữ liệu kinh tế vĩ mô
print(">> Đang ghép nối với số liệu kinh tế vĩ mô...")
df_macro = pd.read_csv('vietnam_macro_monthly_2007_2025.csv')
df_macro['Date'] = pd.to_datetime(df_macro['Date'])
df_macro_5y = df_macro[(df_macro['Year'] >= 2007) & (df_macro['Year'] <= 2011)].copy()

# Ghép nối (Merge)
df_master = pd.merge(df_macro_5y, df_sentiment_5y, on=['Year', 'Month'], how='left')

# Đổi tên Date thành chuỗi chuẩn YYYY-MM
df_master['Date'] = df_master['Date'].dt.strftime('%Y-%m')

# Sắp xếp lại thứ tự các cột cho trực quan
cols_order = [
    'Date', 'Year', 'Month',
    'Monthly_Sentiment_Score',
    'SBV_Policy_Rate_%',
    'CPI_YoY_%',
    'GDP_Growth_Estimated_%',
    'Unemployment_Rate_%',
    'Public_Investment_Disbursed_Trillion_VND',
    'State_Budget_Tax_Revenue_Trillion_VND'
]
df_master = df_master[cols_order]

output_master = 'dataset_macro_sentiment_2007_2011.csv'
df_master.to_csv(output_master, index=False)

print("\n" + "="*65)
print(f"🎉 ĐÃ HOÀN TẤT BẢNG DỮ LIỆU TỔNG THỂ: {output_master}")
print(f">> Kích thước dữ liệu: {len(df_master)} dòng x {len(df_master.columns)} cột.")
print("="*65)
print("\n--- MẪU DỮ LIỆU CÁC THÁNG BẢN LỀ (CUỐI 2008 & 2011) ---")
sample_preview = df_master[(df_master['Year'] == 2008) & (df_master['Month'].isin([10, 11, 12])) | 
                           (df_master['Year'] == 2011) & (df_master['Month'].isin([10, 11, 12]))]
print(sample_preview[['Date', 'Monthly_Sentiment_Score', 'SBV_Policy_Rate_%', 'CPI_YoY_%', 'Unemployment_Rate_%']])

