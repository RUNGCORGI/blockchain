import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Đọc kết quả mô phỏng 2020-2025 đã chuẩn hóa
df = pd.read_csv('abm_simulation_results_2020_2025.csv')
x_dates = df['Date']

plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
fig, ax1 = plt.subplots(figsize=(15, 8.5), dpi=300)

# ==============================================================================
# PANEL 2: TÀI SẢN RÒNG BÌNH QUÂN (2020 - 2025)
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
ax1.axvspan('2020-03-01', '2021-11-01', color='#ffcccc', alpha=0.30, label='COVID-19 & Sốt đất / Làn sóng F0 (2020 - 2021)')
ax1.axvspan('2022-09-01', '2023-08-01', color='#ffe6cc', alpha=0.35, label='Khủng hoảng Trái phiếu / Vụ SCB & Lãi suất tăng sốc (2022 - 2023)')

# TIÊU ĐỀ: BỎ CHỮ PANEL 2
ax1.set_title('TÀI SẢN RÒNG BÌNH QUÂN - TRUNG LƯU ÂM VỐN VÀ ÔM NỢ, SMART MONEY TĂNG PHI MÃ (2020 - 2025)', fontsize=13, fontweight='bold', pad=14)
ax1.set_ylabel('Tài sản ròng Trung lưu & Hộ nghèo (Tr VNĐ)', color='#d62728', fontsize=11, fontweight='bold')
ax1_twin.set_ylabel('Tài sản ròng Smart Money (Tr VNĐ)', color='#1f77b4', fontsize=11, fontweight='bold')

# Mở rộng giới hạn trục Y để annotation và legend không bị đè hay cắt
ax1.set_ylim(-320, 850)
ax1_twin.set_ylim(10000, 36000)

# Annotations (Vị trí chuẩn xác, không bị che khuất)
# 1. Đỉnh F0 2021
wealth_peak_f0 = df.loc[df['Date']=='2021-12-01', 'MiddleClass_Avg_Wealth_M_VND'].values[0]
debt_peak_f0 = df.loc[df['Date']=='2021-12-01', 'MiddleClass_Avg_Debt_M_VND'].values[0]
ax1.annotate(f'Đỉnh hưng phấn F0 & Sốt đất (12/2021):\nTrung lưu đạt đỉnh (+{wealth_peak_f0:.1f} Tr)\nnhưng vay nợ vọt lên {debt_peak_f0:.1f} Tr!', 
             xy=('2021-12-01', wealth_peak_f0), xytext=('2021-03-01', 580),
             arrowprops=dict(facecolor='#ff7f0e', shrink=0.08, width=1.5, headwidth=6),
             fontweight='bold', fontsize=9, color='#e65100', bbox=dict(boxstyle='round,pad=0.35', fc='#fff7f0', ec='#ff7f0e', lw=1.2))

# 2. Đáy SCB 2023
wealth_bottom = df.loc[df['Date']=='2023-03-01', 'MiddleClass_Avg_Wealth_M_VND'].values[0]
debt_bottom = df.loc[df['Date']=='2023-03-01', 'MiddleClass_Avg_Debt_M_VND'].values[0]
ax1.annotate(f'Đáy khủng hoảng SCB & Trái phiếu (03/2023):\nTrung lưu ÂM NẶNG NHẤT ({wealth_bottom:.2f} Tr)\nvà nợ ngân hàng còn {debt_bottom:.2f} Tr', 
             xy=('2023-03-01', wealth_bottom), xytext=('2022-03-01', -250),
             arrowprops=dict(facecolor='#d62728', shrink=0.08, width=1.5, headwidth=6),
             fontweight='bold', fontsize=9, color='#d62728', bbox=dict(boxstyle='round,pad=0.35', fc='#fff0f0', ec='#d62728', lw=1.2))

# 3. Cuối chu kỳ 2025
wealth_end = df.loc[df['Date']=='2025-12-01', 'MiddleClass_Avg_Wealth_M_VND'].values[0]
debt_end = df.loc[df['Date']=='2025-12-01', 'MiddleClass_Avg_Debt_M_VND'].values[0]
ax1.annotate(f'Cuối chu kỳ (12/2025): Trung lưu VẪN ÂM ({wealth_end:.2f} Tr)\nvà VẪN CÒN ÔM NỢ {debt_end:.2f} Tr/người!', 
             xy=('2025-12-01', wealth_end), xytext=('2024-03-01', -90),
             arrowprops=dict(facecolor='#8c564b', shrink=0.08, width=1.5, headwidth=6),
             fontweight='bold', fontsize=9, color='#8c564b', bbox=dict(boxstyle='round,pad=0.35', fc='#fff0f0', ec='#8c564b', lw=1.2))

# Legend
lines_1, labels_1 = ax1.get_legend_handles_labels()
lines_2, labels_2 = ax1_twin.get_legend_handles_labels()
ax1.legend(lines_1 + lines_2, labels_1 + labels_2, loc='upper left', frameon=True, fontsize=9.5, facecolor='white', framealpha=0.92)

ax1.set_xticks(range(0, len(x_dates), 6))
ax1.set_xticklabels([d[:7] for d in x_dates[::6]], rotation=45, fontsize=9)

plt.tight_layout()

# Xuất file đồ thị (Đã bỏ chữ Panel 2)
chart_file = 'panel2_2020_2025_net_wealth.png'
plt.savefig(chart_file)
plt.savefig('net_wealth_2020_2025.png')
plt.savefig('panel1_2020_2025_net_wealth.png')
try:
    plt.savefig('abm_insight_2020_2025.png')
except Exception:
    pass
plt.close()

import os, shutil
artifact_dir = r'C:\Users\Dell\.gemini\antigravity\brain\10bcdf3b-e701-4d25-b796-722f6512eb9e'
if os.path.exists(artifact_dir):
    for f in [chart_file, 'net_wealth_2020_2025.png', 'panel1_2020_2025_net_wealth.png']:
        shutil.copy(f, os.path.join(artifact_dir, f))

print(f'>> Đã xuất đồ thị tài sản ròng 2020-2025 thành công (đã bỏ chữ PANEL 2): {chart_file}')
