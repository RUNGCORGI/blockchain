import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import os
import shutil

# 1. Đọc dữ liệu
df = pd.read_csv('dataset_macro_sentiment_2020_2025.csv')
df['Date_dt'] = pd.to_datetime(df['Date'])

# Cấu hình đồ họa chuyên nghiệp
plt.figure(figsize=(15, 7.5), dpi=300)
plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
plt.rcParams['font.sans-serif'] = ['DejaVu Sans', 'Arial', 'Segoe UI']

dates = df['Date_dt'].values
sent = df['Monthly_Sentiment_Score'].values

# Đường tâm lý thị trường
plt.plot(dates, sent, color='#1f77b4', linewidth=2.5, marker='o', markersize=4.5, label='Điểm Tâm Lý Thị Trường ($S_t$)')

# Đường mức trung bình
avg_sent = np.mean(sent)
plt.axhline(avg_sent, color='#ff7f0e', linestyle=':', linewidth=1.5, alpha=0.8, label=f'Trung bình 6 năm (+{avg_sent:.3f})')
plt.axhline(0.20, color='gray', linestyle='--', linewidth=1.0, alpha=0.5, label='Ngưỡng trung tính (0.20)')

# Tô màu vùng biến động
plt.fill_between(dates, sent, 0.20, where=(sent >= 0.20), color='#2ca02c', alpha=0.20, label='Vùng Hưng Phấn / Lạc Quan')
plt.fill_between(dates, sent, 0.20, where=(sent < 0.20), color='#d62728', alpha=0.25, label='Vùng Thận Trọng / Lo Ngại')

# Chú thích các sự kiện lịch sử trọng đại 2020 - 2025
annotations = [
    ('2020-01-01', 0.1579, '01/2020: COVID-19 bùng phát\nTâm lý thị trường thận trọng'),
    ('2021-12-01', 0.3570, '12/2021: Sóng F0 & Tiền rẻ\nVN-Index lập đỉnh 1.500+ điểm'),
    ('2022-09-01', 0.2172, '09-10/2022: Cú sốc Trái phiếu & SCB\nLãi suất tăng, VN-Index về 873đ'),
    ('2023-02-01', 0.1506, '02/2023: Đáy tâm lý đóng băng BĐS\nÁp lực đáo hạn trái phiếu lớn'),
    ('2023-09-01', 0.3854, '09/2023: SBV 4 lần hạ lãi suất\nChính phủ gỡ khó pháp lý'),
    ('2025-05-01', 0.4909, '05/2025: Đỉnh lạc quan tăng trưởng\nGiải ngân đầu tư công bứt phá')
]

for d_str, y_val, text in annotations:
    d_dt = pd.to_datetime(d_str)
    plt.annotate(
        text,
        xy=(mdates.date2num(d_dt), y_val),
        xytext=(mdates.date2num(d_dt), y_val + (0.055 if y_val < 0.35 else -0.065)),
        arrowprops=dict(facecolor='black', arrowstyle='->', lw=1.2),
        fontsize=8.5, fontweight='bold', ha='center',
        bbox=dict(boxstyle='round,pad=0.35', facecolor='#ffffcc', edgecolor='#cccc99', alpha=0.92)
    )

plt.title('DIỄN BIẾN ĐIỂM CẢM XÚC THỊ TRƯỜNG TÀI CHÍNH & KINH TẾ VĨ MÔ VIỆT NAM (2020 - 2025)\n(Trích xuất từ 6.400 bài báo kinh tế qua mô hình ViFinBERT & Financial Sentiment Lexicon)', fontsize=13, fontweight='bold', pad=15)
plt.xlabel('Thời Gian (Tháng / Năm)', fontsize=11, fontweight='bold')
plt.ylabel('Chỉ Số Cảm Xúc Thị Trường [-1.0 đến +1.0]', fontsize=11, fontweight='bold')
plt.ylim(0.08, 0.55)

# Định dạng trục ngày tháng
plt.gca().xaxis.set_major_locator(mdates.MonthLocator(interval=4))
plt.gca().xaxis.set_major_formatter(mdates.DateFormatter('%m/%Y'))
plt.xticks(rotation=40)
plt.legend(loc='upper left', frameon=True, fontsize=9.5)
plt.tight_layout()

output_png = 'sentiment_chart_2020_2025.png'
plt.savefig(output_png, dpi=300)
print(f">> [PLOT] Đã lưu biểu đồ cảm xúc: {output_png}")

# Sao chép vào thư mục artifact
artifact_dir = r"C:\Users\Dell\.gemini\antigravity\brain\10bcdf3b-e701-4d25-b796-722f6512eb9e"
if os.path.exists(artifact_dir):
    shutil.copy(output_png, os.path.join(artifact_dir, output_png))
    print(f">> [PLOT] Đã sao chép sang thư mục Artifact: {os.path.join(artifact_dir, output_png)}")
