import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Đọc kết quả mô phỏng ABM
df = pd.read_csv('abm_simulation_results_2007_2011.csv')
x_dates = df['Date']

plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(15, 17), dpi=300)

# ==============================================================================
# PANEL 1: DIỄN BIẾN TÀI SẢN RÒNG BÌNH QUÂN (NET WEALTH PER CAPITA)
# ==============================================================================
# Trục trái: Trung lưu (Âm vốn) & Người nghèo
ax1.plot(x_dates, df['MiddleClass_Avg_Wealth_M_VND'], color='#ff7f0e', linewidth=2.8, marker='s', markersize=3, label='Tài sản ròng Trung lưu [Trục Trái - Triệu VNĐ] (BỊ ÂM VỐN)')
ax1.plot(x_dates, df['MiddleClass_Avg_Debt_M_VND'], color='#8c564b', linewidth=2.0, linestyle=':', label='Khoản nợ ngân hàng Trung lưu còn gánh [Trục Trái - Triệu VNĐ]')
ax1.plot(x_dates, df['LowIncome_Avg_Wealth_M_VND'], color='#d62728', linewidth=2.2, label='Tài sản ròng Hộ nghèo [Trục Trái - Triệu VNĐ] (Cận 0)')

# Vạch 0 mốc ranh giới âm vốn
ax1.axhline(0, color='black', linestyle='-', linewidth=1.5, alpha=0.8, label='Ranh giới Vỡ nợ / Âm vốn (0 VNĐ)')

# Trục phải: Smart Money phi mã
ax1_twin = ax1.twinx()
ax1_twin.plot(x_dates, df['SmartMoney_Avg_Wealth_M_VND'], color='#1f77b4', linewidth=3.2, label='Tài sản ròng Smart Money [Trục Phải - Triệu VNĐ] (Tăng phi mã)')

# Vùng khủng hoảng
ax1.axvspan('2008-01', '2008-12', color='#ffcccc', alpha=0.35, label='Khủng hoảng 2008 (CPI 23% & Vỡ nợ BĐS)')
ax1.axvspan('2011-01', '2011-12', color='#ffe6cc', alpha=0.35, label='Khủng hoảng 2011 (Lãi suất siết 20%)')

ax1.set_title('TÀI SẢN RÒNG BÌNH QUÂN - TRUNG LƯU ÂM VỐN VÀ ÔM NỢ, SMART MONEY TĂNG PHI MÃ (2007 - 2011)', fontsize=12, fontweight='bold', pad=10)
ax1.set_ylabel('Tài sản ròng Trung lưu & Hộ nghèo (Tr VNĐ)', color='#d62728', fontsize=10, fontweight='bold')
ax1_twin.set_ylabel('Tài sản ròng Smart Money (Tr VNĐ)', color='#1f77b4', fontsize=10, fontweight='bold')

# Annotations
ax1.annotate('Đáy khủng hoảng Lehman:\nTrung lưu ÂM NẶNG NHẤT (-2.72 Tr)\nvà nợ ngân hàng 10.08 Tr', 
             xy=('2008-12', df.loc[df['Date']=='2008-12', 'MiddleClass_Avg_Wealth_M_VND'].values[0]), xytext=('2008-03', -4.5),
             arrowprops=dict(facecolor='#ff7f0e', shrink=0.08, width=1.5, headwidth=6),
             fontweight='bold', fontsize=9, color='#ff7f0e', bbox=dict(boxstyle='round,pad=0.3', fc='#fff7f0', ec='#ff7f0e', lw=1))

ax1.annotate('Cuối chu kỳ: Trung lưu VẪN ÂM (-0.74 Tr)\nvà VẪN CÒN ÔM NỢ 4.77 Tr/người!', 
             xy=('2011-12', df.loc[df['Date']=='2011-12', 'MiddleClass_Avg_Wealth_M_VND'].values[0]), xytext=('2010-06', -3.5),
             arrowprops=dict(facecolor='#8c564b', shrink=0.08, width=1.5, headwidth=6),
             fontweight='bold', fontsize=9, color='#8c564b', bbox=dict(boxstyle='round,pad=0.3', fc='#fff0f0', ec='#8c564b', lw=1))

lines_1, labels_1 = ax1.get_legend_handles_labels()
lines_2, labels_2 = ax1_twin.get_legend_handles_labels()
ax1.legend(lines_1 + lines_2, labels_1 + labels_2, loc='upper left', frameon=True, fontsize=9, facecolor='white', framealpha=0.9)


# ==============================================================================
# PANEL 2: DÒNG CHẢY TÀI SẢN VẬT CHẤT (PHYSICAL ASSETS TRANSFER)
# ==============================================================================
ax2.plot(x_dates, df['Total_Assets_SmartMoney'], color='#1f77b4', linewidth=3.0, label='Tài sản Smart Money gom bắt đáy [Trục Trái - Đơn vị]')
ax2_twin = ax2.twinx()
ax2_twin.plot(x_dates, df['Total_Assets_MiddleClass'], color='#ff7f0e', linewidth=2.5, linestyle='--', label='Tài sản Trung lưu [Trục Phải - Đơn vị] (Cắt lỗ tháo chạy)')
ax2_twin.plot(x_dates, df['Total_Assets_LowIncome'], color='#d62728', linewidth=2.5, marker='o', markersize=3, label='Tài sản Hộ nghèo [Trục Phải - Đơn vị] (MẤT SẠCH 99.7%)')

ax2.axvspan('2008-01', '2008-12', color='#ffcccc', alpha=0.35)
ax2.axvspan('2011-01', '2011-12', color='#ffe6cc', alpha=0.35)

ax2.set_title('DÒNG CHẢY TÀI SẢN THỰC - HỘ NGHÈO BÁN SẠCH ĐẤT, TRUNG LƯU CẮT LỖ, TIỀN TÀI SẢN ĐỔ VỀ SMART MONEY', fontsize=12, fontweight='bold', pad=10)
ax2.set_ylabel('Tài sản Smart Money (Đơn vị)', color='#1f77b4', fontsize=10, fontweight='bold')
ax2_twin.set_ylabel('Tài sản Trung lưu & Hộ nghèo (Đơn vị)', color='#333333', fontsize=10, fontweight='bold')

ax2.annotate('Smart Money hút sạch tài sản:\nTăng từ 60.7 lên 160.2 đơn vị!', 
             xy=('2011-12', df.loc[df['Date']=='2011-12', 'Total_Assets_SmartMoney'].values[0]), xytext=('2010-01', 120),
             arrowprops=dict(facecolor='#1f77b4', shrink=0.08, width=1.5, headwidth=6),
             fontweight='bold', fontsize=9, color='#1f77b4', bbox=dict(boxstyle='round,pad=0.3', fc='#f0f4ff', ec='#1f77b4', lw=1))

ax2_twin.annotate('Hộ nghèo MẤT SẠCH TÀI SẢN:\nTừ 111 đơn vị rơi về đúng 0.38 đơn vị!', 
                  xy=('2008-12', df.loc[df['Date']=='2008-12', 'Total_Assets_LowIncome'].values[0]), xytext=('2008-05', 1000),
                  arrowprops=dict(facecolor='#d62728', shrink=0.08, width=1.5, headwidth=6),
                  fontweight='bold', fontsize=9, color='#d62728', bbox=dict(boxstyle='round,pad=0.3', fc='#fff0f0', ec='#d62728', lw=1))

lines_a, labels_a = ax2.get_legend_handles_labels()
lines_b, labels_b = ax2_twin.get_legend_handles_labels()
ax2.legend(lines_a + lines_b, labels_a + labels_b, loc='upper left', frameon=True, fontsize=9, facecolor='white', framealpha=0.9)


# ==============================================================================
# PANEL 3: TỔNG KẾT CỦA CẢI RÒNG & NỢ VAY SAU 2 ĐỢT KHỦNG HOẢNG (12/2011)
# ==============================================================================
groups = ['Hộ nghèo\n(450 Bot - 45%)', 'Trung lưu\n(300 Bot - 30%)', 'Smart Money\n(40 Bot - 4%)']
wealth_2007 = [df['Total_Wealth_LowIncome'].iloc[0], df['Total_Wealth_MiddleClass'].iloc[0], df['Total_Wealth_SmartMoney'].iloc[0]]
wealth_2011 = [df['Total_Wealth_LowIncome'].iloc[-1], df['Total_Wealth_MiddleClass'].iloc[-1], df['Total_Wealth_SmartMoney'].iloc[-1]]
delta_wealth = [w2 - w1 for w1, w2 in zip(wealth_2007, wealth_2011)]

x = np.arange(len(groups))
width = 0.28

rects1 = ax3.bar(x - width/2, wealth_2007, width, label='Tổng của cải Ban đầu (01/2007) [Tr VNĐ]', color='#999999', alpha=0.85)
rects2 = ax3.bar(x + width/2, wealth_2011, width, label='Tổng của cải Sau 2 đợt khủng hoảng (12/2011) [Tr VNĐ]', 
                 color=['#d62728', '#ff7f0e', '#1f77b4'], alpha=0.9)

ax3.axhline(0, color='black', linestyle='-', linewidth=1.2)

ax3.set_title('TỔNG KẾT CỦA CẢI RÒNG: TRUNG LƯU ÂM VỐN VÀ CÒN NỢ 1.430 TỶ, SMART MONEY GOM TRỌN 35.342 TỶ', fontsize=12, fontweight='bold', pad=10)
ax3.set_ylabel('Tổng của cải (Triệu VNĐ)', fontsize=10, fontweight='bold')
ax3.set_xticks(x)
ax3.set_xticklabels(groups, fontsize=10, fontweight='bold')
ax3.legend(loc='upper left', frameon=True, fontsize=10)

# Ghi chú giá trị lên cột
for rect, w in zip(rects1, wealth_2007):
    va = 'bottom' if w >= 0 else 'top'
    offset = 400 if w >= 0 else -1200
    ax3.text(rect.get_x() + rect.get_width()/2., w + offset, f'{w:,.0f} Tr', ha='center', va=va, fontsize=9, color='#555555')

for rect, w, d in zip(rects2, wealth_2011, delta_wealth):
    va = 'bottom' if w >= 0 else 'top'
    offset = 600 if w >= 0 else -1800
    sign = '+' if d >= 0 else ''
    ax3.text(rect.get_x() + rect.get_width()/2., w + offset, f'{w:,.0f} Tr\n({sign}{d:,.0f} Tr)', ha='center', va=va, fontsize=9, fontweight='bold')

# Hộp chú thích cơ chế dòng chảy ở góc phải
flow_box = (
    "INSIGHT CỐT LÕI TOÀN BỘ MÔ HÌNH:\n"
    "----------------------------------------------------------\n"
    "1. CHÍNH SÁCH VĨ MÔ: Chỉ cứu sinh kế người nghèo để\n"
    "   không chết đói (tiền 80k), nhưng HỌ MẤT SẠCH TÀI SẢN!\n"
    "   (Tài sản rơi từ 111 đơn vị về 0.38 đơn vị).\n"
    "2. TRUNG LƯU: THUA LỖ NẶNG NỀ, TÀI SẢN RÒNG BỊ ÂM (-223 Tr)\n"
    "   VÀ VẪN CÒN ÔM NỢ 1.430 TRIỆU ĐỒNG NGÂN HÀNG!\n"
    "   (Do đòn bẩy vay mua tài sản, cắt lỗ ở đáy, lãi suất siết 20%).\n"
    "3. SMART MONEY: TIỀN VÀ TÀI SẢN ĐỔ HẾT VÀO TÚI!\n"
    "   Của cải tăng từ 11.036 Tr vọt lên 35.342 Triệu VNĐ (+220%)!"
)
ax3.text(0.50, 0.70, flow_box, transform=ax3.transAxes, fontsize=9.5, fontweight='bold',
         verticalalignment='top', bbox=dict(boxstyle='round,pad=0.5', facecolor='#ffffea', edgecolor='#e6b800', lw=1.5))

# Trục hoành tháng
for ax in [ax1, ax2]:
    ax.set_xticks(range(0, len(x_dates), 4))
    ax.set_xticklabels(x_dates[::4], rotation=45)

plt.tight_layout()
chart_path = 'wealth_and_asset_transfer_insight.png'
plt.savefig(chart_path)
plt.close()
print(f'>> Đã xuất đồ thị chuyên sâu dòng chuyển dịch của cải: {chart_path}')
