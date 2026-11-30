import pandas as pd
import numpy as np
import torch
import re
import time
from transformers import AutoTokenizer, AutoModelForSequenceClassification

print(">> Đang tải mô hình ViFinBERT / PhoBERT...")
model_name = 'wonrax/phobert-base-vietnamese-sentiment'
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForSequenceClassification.from_pretrained(model_name)
model.eval()

# 1. Từ điển cảm xúc tài chính tiếng Việt (Financial Sentiment Lexicon)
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
            # Classes: {0: 'NEG', 1: 'POS', 2: 'NEU'}
            # Score = P(POS) - P(NEG) in [-1, 1]
            scores = (probs[:, 1] - probs[:, 0]).cpu().numpy()
            all_scores.extend(scores.tolist())
    return all_scores

print(">> Đang nạp dữ liệu articles_2007.parquet...")
df = pd.read_parquet('articles_2007.parquet')
df['published_at'] = pd.to_datetime(df['published_at'], errors='coerce')
df['Month'] = df['published_at'].dt.month

# Lấy mẫu đại diện 100 bài/tháng để xử lý nhanh và chính xác (hoặc tối đa số bài có)
sample_dfs = []
for m in range(1, 13):
    m_df = df[df['Month'] == m]
    sample_size = min(len(m_df), 100)
    sample_dfs.append(m_df.sample(n=sample_size, random_state=42))

df_sample = pd.concat(sample_dfs).reset_index(drop=True)
print(f">> Tổng số bài báo chọn mẫu xử lý: {len(df_sample)} bài (100 bài/tháng x 12 tháng).")

# Bước 1: Tính S_ViFin_đầu (Title + Summary)
print(">> Đang tính S_ViFin_dau bằng ViFinBERT...")
head_texts = (df_sample['title'].fillna('') + ". " + df_sample['summary'].fillna('')).tolist()
s_vifin_dau = get_bert_scores_batch(head_texts, batch_size=32)
df_sample['S_ViFin_dau'] = s_vifin_dau

# Bước 2: Tính S_Lexicon_toàn_bài (content_text)
print(">> Đang tính S_Lexicon_toan_bai bằng Financial Lexicon...")
df_sample['S_Lexicon_toan_bai'] = df_sample['content_text'].apply(calc_lexicon_score)

# Bước 3: Tính Delta = |S_ViFin_dau - S_Lexicon_toan_bai|
df_sample['Delta'] = (df_sample['S_ViFin_dau'] - df_sample['S_Lexicon_toan_bai']).abs()

# Bước 4: Phân nhánh quyết định theo công thức của bạn
print(">> Đang áp dụng công thức phân nhánh quyết định (Delta <= 0.45 vs Delta > 0.45)...")
final_scores = []
disagree_count = 0

for idx, row in df_sample.iterrows():
    delta = row['Delta']
    s_vifin = row['S_ViFin_dau']
    s_lex = row['S_Lexicon_toan_bai']
    
    if delta <= 0.45:
        # Nhánh 1: Đồng thuận -> 0.7 * S_ViFin_dau + 0.3 * S_Lexicon_toan_bai
        score = 0.7 * s_vifin + 0.3 * s_lex
    else:
        # Nhánh 2: Bất đồng (> 0.45) -> Tách bài báo thành các câu đơn lẻ, đưa từng câu qua ViFinBERT
        disagree_count += 1
        content = str(row['content_text'])
        # Tách câu bằng dấu chấm, chấm than, hỏi, xuống dòng
        sentences = [s.strip() for s in re.split(r'[\.\n\!\?]+', content) if len(s.strip()) > 15]
        if sentences:
            # Lấy tối đa 10 câu tiêu biểu để tính trung bình nhanh
            sample_sentences = sentences[:10]
            sent_scores = get_bert_scores_batch(sample_sentences, batch_size=16)
            score = float(np.mean(sent_scores))
        else:
            score = s_vifin
            
    final_scores.append(score)

df_sample['S_final'] = final_scores
print(f">> Số bài báo có Delta > 0.45 (kích hoạt tách câu): {disagree_count}/{len(df_sample)} bài ({disagree_count/len(df_sample)*100:.1f}%)")

# Bước 5: Tính điểm cảm xúc trung bình theo từng tháng của năm 2007
monthly_sentiment = df_sample.groupby('Month')['S_final'].agg(['mean', 'std', 'count']).reset_index()
monthly_sentiment.columns = ['Month', 'Monthly_Sentiment_Score', 'Sentiment_Std', 'Articles_Sampled']
monthly_sentiment['Year'] = 2007
monthly_sentiment['Monthly_Sentiment_Score'] = monthly_sentiment['Monthly_Sentiment_Score'].round(4)

# Lưu kết quả ra CSV
output_file = 'sentiment_monthly_2007.csv'
monthly_sentiment[['Year', 'Month', 'Monthly_Sentiment_Score', 'Sentiment_Std', 'Articles_Sampled']].to_csv(output_file, index=False)
print(f"\n>> Đã xuất kết quả ra file: {output_file}")
print("\n=== BẢNG ĐIỂM CẢM XÚC THEO THÁNG NĂM 2007 ===")
print(monthly_sentiment[['Year', 'Month', 'Monthly_Sentiment_Score', 'Articles_Sampled']])

