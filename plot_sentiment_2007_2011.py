import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# 1. Đọc dữ liệu
df = pd.read_csv('dataset_macro_sentiment_2007_2011.csv')
df['Date_dt'] = pd.to_datetime(df['Date'])

# ==============================================================
# PHẦN 1: TẠO ẢNH ĐỒ THỊ PNG ĐẸP BẰNG MATPLOTLIB (ĐỂ CHÈN BÁO CÁO)
# ==============================================================
plt.figure(figsize=(14, 7), dpi=300)
plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')

dates = df['Date_dt'].values
sent = df['Monthly_Sentiment_Score'].values

# Vẽ đường tâm lý
plt.plot(dates, sent, color='#1f77b4', linewidth=2.5, marker='o', markersize=5, label='Điểm Tâm Lý Thị Trường ($S_t$)')

# Đường mức 0 (ranh giới lạc quan / bi quan)
plt.axhline(0, color='red', linestyle='--', linewidth=1.5, alpha=0.7, label='Ngưỡng Cân Bằng (0.0)')

# Tô màu vùng trên 0 (xanh) và vùng dưới 0 (đỏ)
plt.fill_between(dates, sent, 0, where=(sent >= 0), color='#2ca02c', alpha=0.18, interpolate=True)
plt.fill_between(dates, sent, 0, where=(sent < 0), color='#d62728', alpha=0.28, interpolate=True)

# Chú thích các sự kiện lịch sử lớn
annotations = [
    ('2007-03-01', 0.2736, 'Đỉnh WTO 2007\n(VN-Index 1.170đ)'),
    ('2008-12-01', -0.0200, 'Đáy Khủng Hoảng 2008\n(Lehman sụp đổ)'),
    ('2009-10-01', 0.1667, 'Phục hồi Kích cầu\n(Gói 1 tỷ USD)'),
    ('2011-05-01', 0.0963, 'SBV tăng lãi suất\nlên đỉnh 15%'),
    ('2011-11-01', -0.0320, 'Đáy Lạm phát 2011\n(CPI đỉnh 23%)')
]

for d_str, y_val, text in annotations:
    d_dt = pd.to_datetime(d_str)
    y_offset = 35 if y_val >= 0 else -35
    plt.annotate(
        text,
        xy=(mdates.date2num(d_dt), y_val),
        xytext=(mdates.date2num(d_dt), y_val + (0.05 if y_val >= 0 else -0.06)),
        arrowprops=dict(facecolor='black', arrowstyle='->', lw=1.2),
        fontsize=9, fontweight='bold', ha='center',
        bbox=dict(boxstyle='round,pad=0.3', facecolor='#ffffcc', edgecolor='#cccc99', alpha=0.9)
    )

plt.title('DIỄN BIẾN TÂM LÝ THỊ TRƯỜNG TÀI CHÍNH VIỆT NAM (2007 - 2011)\n(Trích xuất từ Báo chí VnEconomy qua ViFinBERT & Financial Lexicon)', fontsize=14, fontweight='bold', pad=15)
plt.xlabel('Thời Gian (Tháng / Năm)', fontsize=11, fontweight='bold')
plt.ylabel('Chỉ Số Tâm Lý Thị Trường [-1.0 đến +1.0]', fontsize=11, fontweight='bold')
plt.ylim(-0.12, 0.35)

# Định dạng trục ngày tháng
plt.gca().xaxis.set_major_locator(mdates.MonthLocator(interval=3))
plt.gca().xaxis.set_major_formatter(mdates.DateFormatter('%m/%Y'))
plt.xticks(rotation=45)

plt.legend(loc='upper right', frameon=True, fontsize=10)
plt.tight_layout()

png_output = 'sentiment_chart_2007_2011.png'
plt.savefig(png_output)
plt.close()
print(f">> Đã lưu biểu đồ ảnh độ nét cao: {png_output}")

# ==============================================================
# PHẦN 2: TẠO BIỂU ĐỒ TƯƠNG TÁC HTML (PLOTLY) ĐỂ MỞ BẰNG TRÌNH DUYỆT
# ==============================================================
fig = make_subplots(
    rows=2, cols=1,
    shared_xaxes=True,
    vertical_spacing=0.1,
    subplot_titles=(
        "<b>1. Chỉ số Tâm lý Thị trường (Sentiment Score)</b>",
        "<b>2. Tương quan với Lạm phát (CPI %) & Lãi suất điều hành SBV (%)</b>"
    )
)

# Subplot 1: Sentiment
fig.add_trace(
    go.Scatter(
        x=df['Date'], y=df['Monthly_Sentiment_Score'],
        mode='lines+markers',
        name='Tâm lý thị trường',
        line=dict(color='#1f77b4', width=3),
        marker=dict(size=6, color=np.where(df['Monthly_Sentiment_Score'] < 0, 'red', '#1f77b4'))
    ),
    row=1, col=1
)
fig.add_hline(y=0, line_dash="dash", line_color="red", row=1, col=1, annotation_text="Ngưỡng 0.0")

# Subplot 2: CPI & SBV Rate
fig.add_trace(
    go.Scatter(x=df['Date'], y=df['CPI_YoY_%'], mode='lines', name='Lạm phát CPI YoY (%)', line=dict(color='#ff7f0e', width=2.5)),
    row=2, col=1
)
fig.add_trace(
    go.Scatter(x=df['Date'], y=df['SBV_Policy_Rate_%'], mode='lines', name='Lãi suất SBV (%)', line=dict(color='#2ca02c', width=2.5, dash='dot')),
    row=2, col=1
)

fig.update_layout(
    height=750,
    title_text="<b>BẢNG TƯƠNG QUAN TÂM LÝ BÁO CHÍ & CHÍNH SÁCH VĨ MÔ VIỆT NAM (2007 - 2011)</b>",
    hovermode="x unified",
    template="plotly_white"
)

html_output = 'sentiment_chart_2007_2011.html'
fig.write_html(html_output)
print(f">> Đã lưu biểu đồ tương tác HTML: {html_output}")

