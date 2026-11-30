import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os, shutil

# Đọc kết quả mô phỏng 2007-2011
df = pd.read_csv('abm_simulation_results_2007_2011.csv')
x_dates = df['Date']

plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
fig, ax1 = plt.subplots(figsize=(15, 8.5), dpi=300)

# ==============================================================================
# TÀI SẢN RÒNG BÌNH QUÂN (2007 - 2011) - ĐÃ BỎ CHỮ "PANEL 1"
# ==============================================================================
# Trục trái: Trung lưu (Âm vốn & Đòn bẩy) & Người nghèo (Cận 0)
ax1.plot(x_dates, df['MiddleClass_Avg_Wealth_M_VND'], color='#ff7f0e', linewidth=2.8, marker='s', markersize=3, label='Tài sản ròng Trung lưu [Trục Trái - Triệu VNĐ] (BỊ ÂM VỐN)')
ax1.plot(x_dates, df['MiddleClass_Avg_Debt_M_VND'], color='#8c564b', linewidth=2.0, linestyle=':', label='Khoản nợ ngân hàng Trung lưu còn gánh [Trục Trái - Triệu VNĐ]')
ax1.plot(x_dates, df['LowIncome_Avg_Wealth_M_VND'], color='#d62728', linewidth=2.2, label='Tài sản ròng Hộ nghèo [Trục Trái - Triệu VNĐ] (Cận 0)')

# Vạch 0 ranh giới âm vốn
ax1.axhline(0, color='black', linestyle='-', linewidth=1.5, alpha=0.8, label='Ranh giới Vỡ nợ / Âm vốn (0 VNĐ)')

# Trục phải: Smart Money phi mã
ax1_twin = ax1.twinx()
ax1_twin.plot(x_dates, df['SmartMoney_Avg_Wealth_M_VND'], color='#1f77b4', linewidth=3.2, label='Tài sản ròng Smart Money [Trục Phải - Triệu VNĐ] (Tăng phi mã)')

# Vùng highlight các giai đoạn khủng hoảng
ax1.axvspan('2008-01', '2008-12', color='#ffcccc', alpha=0.35, label='Khủng hoảng 2008 (CPI 23% & Vỡ nợ BĐS)')
ax1.axvspan('2011-01', '2011-12', color='#ffe6cc', alpha=0.35, label='Khủng hoảng 2011 (Lãi suất siết 20%)')

# TIÊU ĐỀ: BỎ CHỮ PANEL 1
ax1.set_title('TÀI SẢN RÒNG BÌNH QUÂN - TRUNG LƯU ÂM VỐN VÀ ÔM NỢ, SMART MONEY TĂNG PHI MÃ (2007 - 2011)', fontsize=13, fontweight='bold', pad=14)
ax1.set_ylabel('Tài sản ròng Trung lưu & Hộ nghèo (Tr VNĐ)', color='#d62728', fontsize=11, fontweight='bold')
ax1_twin.set_ylabel('Tài sản ròng Smart Money (Tr VNĐ)', color='#1f77b4', fontsize=11, fontweight='bold')

# Giới hạn trục Y
ax1.set_ylim(-5, 23)
ax1_twin.set_ylim(250, 920)

# Annotations
wealth_bottom_08 = df.loc[df['Date']=='2008-12', 'MiddleClass_Avg_Wealth_M_VND'].values[0]
debt_bottom_08 = df.loc[df['Date']=='2008-12', 'MiddleClass_Avg_Debt_M_VND'].values[0]
ax1.annotate(f'Đáy khủng hoảng Lehman:\nTrung lưu ÂM NẶNG NHẤT ({wealth_bottom_08:.2f} Tr)\nvà nợ ngân hàng {debt_bottom_08:.2f} Tr', 
             xy=('2008-12', wealth_bottom_08), xytext=('2008-03', -4.2),
             arrowprops=dict(facecolor='#ff7f0e', shrink=0.08, width=1.5, headwidth=6),
             fontweight='bold', fontsize=9, color='#e65100', bbox=dict(boxstyle='round,pad=0.35', fc='#fff7f0', ec='#ff7f0e', lw=1.2))

wealth_end_11 = df.loc[df['Date']=='2011-12', 'MiddleClass_Avg_Wealth_M_VND'].values[0]
debt_end_11 = df.loc[df['Date']=='2011-12', 'MiddleClass_Avg_Debt_M_VND'].values[0]
ax1.annotate(f'Cuối chu kỳ: Trung lưu VẪN ÂM ({wealth_end_11:.2f} Tr)\nvà VẪN CÒN ÔM NỢ {debt_end_11:.2f} Tr/người!', 
             xy=('2011-12', wealth_end_11), xytext=('2010-06', -3.5),
             arrowprops=dict(facecolor='#8c564b', shrink=0.08, width=1.5, headwidth=6),
             fontweight='bold', fontsize=9, color='#8c564b', bbox=dict(boxstyle='round,pad=0.35', fc='#fff0f0', ec='#8c564b', lw=1.2))

# Legend
lines_1, labels_1 = ax1.get_legend_handles_labels()
lines_2, labels_2 = ax1_twin.get_legend_handles_labels()
ax1.legend(lines_1 + lines_2, labels_1 + labels_2, loc='upper left', frameon=True, fontsize=9.5, facecolor='white', framealpha=0.92)

ax1.set_xticks(range(0, len(x_dates), 4))
ax1.set_xticklabels(x_dates[::4], rotation=45, fontsize=9)

plt.tight_layout()

# Xuất file đồ thị (Đã bỏ chữ Panel 1)
chart_file = 'net_wealth_2007_2011.png'
plt.savefig(chart_file)
plt.savefig('panel1_2007_2011_net_wealth.png')
plt.close()

# Đồng bộ vào artifacts directory
artifact_dir = r'C:\Users\Dell\.gemini\antigravity\brain\10bcdf3b-e701-4d25-b796-722f6512eb9e'
if os.path.exists(artifact_dir):
    for f in [chart_file, 'panel1_2007_2011_net_wealth.png']:
        shutil.copy(f, os.path.join(artifact_dir, f))

print(f'>> Đã xuất đồ thị tài sản ròng 2007-2011 thành công (đã bỏ chữ PANEL 1): {chart_file}')
