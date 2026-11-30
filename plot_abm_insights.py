import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

# Cấu hình phong cách đồ họa chuyên nghiệp
plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
plt.rcParams['font.sans-serif'] = ['DejaVu Sans', 'Arial', 'Segoe UI']
plt.rcParams['axes.edgecolor'] = '#cccccc'
plt.rcParams['axes.linewidth'] = 0.8

df = pd.read_csv('abm_simulation_results_2007_2011.csv')
x_dates = df['Date']

# ==============================================================================
# HÌNH 1: MINH CHỨNG INSIGHT - KHỦNG HOẢNG LÀ CƠ HỘI ĐỂ NGƯỜI GIÀU GOM TÀI SẢN,
#         TRONG KHI NGƯỜI NGHÈO BỊ QUÉT SẠCH TIỀN TIẾT KIỆM
# ==============================================================================
fig, axes = plt.subplots(3, 1, figsize=(15, 14), dpi=300, sharex=True)

# 1.1 Diễn biến Tài sản ròng Smart Money vs Trung lưu (Wealth Divergence)
ax1 = axes[0]
ax1.plot(x_dates, df['SmartMoney_Avg_Wealth_M_VND'], color='#1f77b4', linewidth=2.8, label='Tài sản Bình quân Smart Money (Top 4%) [Triệu VNĐ]')
ax1_twin = ax1.twinx()
ax1_twin.plot(x_dates, df['MiddleClass_Avg_Wealth_M_VND'], color='#ff7f0e', linewidth=2.2, linestyle='--', label='Tài sản Bình quân Trung lưu (30%) [Triệu VNĐ]')

# Highlight các vùng khủng hoảng
ax1.axvspan('2008-01', '2008-12', color='#ffcccc', alpha=0.35, label='Khủng hoảng Toàn cầu 2008 (Lehman sụp đổ & CPI 23%)')
ax1.axvspan('2011-01', '2011-12', color='#ffe6cc', alpha=0.35, label='Khủng hoảng Lạm phát 2011 (Lãi suất siết 15-20%)')

ax1.set_title('1. PHÂN HÓA TÀI SẢN RÒNG: NGƯỜI GIÀU TĂNG TRƯỞNG PHI MÃ SAU MỖI ĐỢT KHỦNG HOẢNG', fontsize=12, fontweight='bold', pad=10)
ax1.set_ylabel('Tài sản Smart Money (Tr VNĐ)', color='#1f77b4', fontweight='bold', fontsize=10)
ax1_twin.set_ylabel('Tài sản Trung lưu (Tr VNĐ)', color='#ff7f0e', fontweight='bold', fontsize=10)
ax1.grid(True, linestyle=':', alpha=0.6)

# Gộp legend 2 trục
lines_1, labels_1 = ax1.get_legend_handles_labels()
lines_2, labels_2 = ax1_twin.get_legend_handles_labels()
ax1.legend(lines_1 + lines_2, labels_1 + labels_2, loc='upper left', frameon=True, fontsize=9)


# 1.2 Tiền tiết kiệm Hộ thu nhập thấp bị "quét sạch" qua 2 đợt khủng hoảng
ax2 = axes[1]
ax2.plot(x_dates, df['LowIncome_Avg_Savings_M_VND'], color='#d62728', linewidth=2.5, marker='o', markersize=4, label='Tiền tiết kiệm Hộ thu nhập thấp (45% dân số) [Triệu VNĐ]')
max_sav = df['LowIncome_Avg_Savings_M_VND'].max()
min_sav_2008 = df.loc[df['Date']=='2008-11', 'LowIncome_Avg_Savings_M_VND'].values[0]
min_sav_2011 = df.loc[df['Date']=='2011-10', 'LowIncome_Avg_Savings_M_VND'].values[0]
rec_sav_2009 = df.loc[df['Date']=='2009-12', 'LowIncome_Avg_Savings_M_VND'].values[0]

ax2.axhline(0.10, color='black', linestyle=':', linewidth=1.2, label='Ngưỡng cạn kiệt tiền mặt (100 nghìn VNĐ)')
ax2.axvspan('2008-01', '2008-12', color='#ffcccc', alpha=0.35)
ax2.axvspan('2011-01', '2011-12', color='#ffe6cc', alpha=0.35)

# Chú thích các điểm cạn tiền
ax2.annotate(f'Bị quét sạch tiết kiệm\n(còn {min_sav_2008*1000:.0f}k VNĐ ở đáy Lehman)', 
             xy=('2008-11', min_sav_2008), xytext=('2008-03', max_sav * 0.75),
             arrowprops=dict(facecolor='#d62728', shrink=0.08, width=1.5, headwidth=6),
             fontweight='bold', fontsize=9, color='#d62728', bbox=dict(boxstyle="round,pad=0.3", fc="#fff0f0", ec="#d62728", lw=1))

ax2.annotate(f'Cạn kiệt lần 2\n(còn {min_sav_2011*1000:.0f}k VNĐ - Nghị quyết 11)', 
             xy=('2011-10', min_sav_2011), xytext=('2011-02', max_sav * 0.65),
             arrowprops=dict(facecolor='#d62728', shrink=0.08, width=1.5, headwidth=6),
             fontweight='bold', fontsize=9, color='#d62728', bbox=dict(boxstyle="round,pad=0.3", fc="#fff0f0", ec="#d62728", lw=1))

ax2.annotate(f'Hồi phục nhờ Gói kích cầu\n({rec_sav_2009*1000:.0f}k VNĐ)', 
             xy=('2009-12', rec_sav_2009), xytext=('2009-06', max_sav * 1.1),
             arrowprops=dict(facecolor='#2ca02c', shrink=0.08, width=1.5, headwidth=6),
             fontweight='bold', fontsize=9, color='#2ca02c', bbox=dict(boxstyle="round,pad=0.3", fc="#f0fff0", ec="#2ca02c", lw=1))

ax2.set_title('2. TIỀN TIẾT KIỆM HỘ NGHÈO: BỊ QUÉT SẠCH VỀ GẦN 0 TRONG CÁC GIAI ĐOẠN LẠM PHÁT ĐỈNH ĐIỂM (THEO CHUẨN GSO VHLSS)', fontsize=12, fontweight='bold', pad=10)
ax2.set_ylabel('Tiết kiệm bình quân (Tr VNĐ)', fontweight='bold', fontsize=10)
ax2.legend(loc='upper right', frameon=True, fontsize=9)
ax2.grid(True, linestyle=':', alpha=0.6)


# 1.3 Cơ chế gom tài sản (Asset Holdings): Smart Money Bắt đáy vs Trung lưu FOMO Đu đỉnh
ax3 = axes[2]
ax3.plot(x_dates, df['SmartMoney_Avg_Assets_Units'], color='#2ca02c', linewidth=2.5, label='Lượng Tài sản Smart Money nắm giữ (Bắt đáy dốc xuống, chốt lời dốc lên)')
ax3.plot(x_dates, df['MiddleClass_Avg_Assets_Units'], color='#9467bd', linewidth=2.2, linestyle='--', label='Lượng Tài sản Trung lưu nắm giữ (FOMO mua đỉnh dốc lên, cắt lỗ dốc xuống)')
ax3.axvspan('2008-01', '2008-12', color='#ffcccc', alpha=0.35)
ax3.axvspan('2011-01', '2011-12', color='#ffe6cc', alpha=0.35)

ax3.set_title('3. CHUYỂN DỊCH TÀI SẢN: SMART MONEY TÍCH LŨY TÀI SẢN GIÁ RẺ Ở ĐÁY TỪ TAY TRUNG LƯU HOẢNG LOẠN', fontsize=12, fontweight='bold', pad=10)
ax3.set_ylabel('Số lượng Tài sản (Units)', fontweight='bold', fontsize=10)
ax3.set_xlabel('Thời Gian (Tháng / Năm)', fontweight='bold', fontsize=11)
ax3.legend(loc='upper right', frameon=True, fontsize=9)
ax3.grid(True, linestyle=':', alpha=0.6)

plt.xticks(x_dates[::4], rotation=45)
plt.tight_layout()
chart_insight_file = 'abm_insight_wealth_inequality.png'
plt.savefig(chart_insight_file)
plt.close()
print(f">> Đã xuất biểu đồ Insight Phân hóa Giàu - Nghèo: {chart_insight_file}")


# ==============================================================================
# HÌNH 2: ĐÁNH GIÁ HIỆU QUẢ CHÍNH SÁCH VĨ MÔ CỦA NHÀ NƯỚC (2007 - 2011)
# ==============================================================================
fig, axes = plt.subplots(2, 1, figsize=(15, 10), dpi=300, sharex=True)

# 2.1 Đánh giá Chính sách Tiền tệ & Lạm phát CPI
ax_cpi = axes[0]
ax_cpi.plot(x_dates, df['Real_CPI_%'], 'o-', color='#d62728', linewidth=2.5, label='Lạm phát Thực tế GSO (%)')
ax_cpi.plot(x_dates, df['Simulated_CPI_%'], 's--', color='#1f77b4', linewidth=2.0, alpha=0.85, label='Lạm phát Mô phỏng ABM (%)')
ax_cpi_rate = ax_cpi.twinx()
ax_cpi_rate.step(x_dates, df['Real_Policy_Rate_%'], color='#7f7f7f', linewidth=1.8, linestyle=':', label='Lãi suất Điều hành SBV (%)')

# Mốc chính sách
ax_cpi.axvline('2008-06', color='blue', linestyle='--', linewidth=1.5)
ax_cpi.text('2008-06', 25.5, ' 06/2008: SBV tăng lãi suất lên 14%\n (Thắt chặt kiềm chế lạm phát)', fontsize=8.5, fontweight='bold', color='blue')

ax_cpi.axvline('2009-02', color='green', linestyle='--', linewidth=1.5)
ax_cpi.text('2009-02', 15.0, ' 02/2009: Gói kích cầu 1 tỷ USD\n (Hỗ trợ lãi suất 4%)', fontsize=8.5, fontweight='bold', color='green')

ax_cpi.axvline('2011-02', color='purple', linestyle='--', linewidth=1.5)
ax_cpi.text('2011-02', 25.0, ' 02/2011: Nghị quyết 11/NQ-CP\n (Siết tín dụng, lãi suất lên 15%)', fontsize=8.5, fontweight='bold', color='purple')

ax_cpi.set_title('1. ĐÁNH GIÁ KIỂM SOÁT LẠM PHÁT: HIỆU LỰC CỦA CÁC ĐỢT TĂNG LÃI SUẤT ĐIỀU HÀNH SBV', fontsize=12, fontweight='bold', pad=10)
ax_cpi.set_ylabel('CPI YoY (%)', fontweight='bold', fontsize=10)
ax_cpi_rate.set_ylabel('Lãi suất điều hành (%)', fontweight='bold', fontsize=10, color='#555555')
ax_cpi.grid(True, linestyle=':', alpha=0.6)

lines_c1, labels_c1 = ax_cpi.get_legend_handles_labels()
lines_c2, labels_c2 = ax_cpi_rate.get_legend_handles_labels()
ax_cpi.legend(lines_c1 + lines_c2, labels_c1 + labels_c2, loc='upper left', frameon=True, fontsize=9)


# 2.2 Đánh giá Chính sách Kích cầu & Tỷ lệ Thất nghiệp
ax_unemp = axes[1]
ax_unemp.plot(x_dates, df['Simulated_Unemployment_%'], '^--', color='#2ca02c', linewidth=2.2, label='Tỷ lệ Thất nghiệp Mô phỏng ABM (%)')
ax_unemp.plot(x_dates, df['Real_Unemployment_%'], 'o-', color='#ff7f0e', linewidth=2.0, alpha=0.75, label='Tỷ lệ Thất nghiệp Thực tế GSO (%)')
ax_unemp_jobs = ax_unemp.twinx()
ax_unemp_jobs.plot(x_dates, df['Total_Jobs_Offered'], color='#8c564b', linewidth=1.5, linestyle='-.', alpha=0.6, label='Tổng việc làm tạo ra bởi 194 SME & 6 BigCorp')

ax_unemp.axvline('2008-06', color='blue', linestyle='--', linewidth=1.5)
ax_unemp.axvline('2009-02', color='green', linestyle='--', linewidth=1.5)
ax_unemp.axvline('2011-02', color='purple', linestyle='--', linewidth=1.5)

ax_unemp.annotate('Gói kích cầu 2009 phát huy hiệu quả:\nSME tăng tuyển dụng -> Thất nghiệp giảm sâu', 
                  xy=('2009-05', 2.10), xytext=('2009-08', 2.95),
                  arrowprops=dict(facecolor='green', shrink=0.08, width=1.5, headwidth=6),
                  fontweight='bold', fontsize=9, color='green', bbox=dict(boxstyle="round,pad=0.3", fc="#f0fff0", ec="green", lw=1))

ax_unemp.set_title('2. ĐÁNH GIÁ VIỆC LÀM: TÁC ĐỘNG CỦA LÃI SUẤT VAY VÀ GÓI KÍCH CẦU ĐẾN TUYỂN DỤNG CỦA SME', fontsize=12, fontweight='bold', pad=10)
ax_unemp.set_ylabel('Tỷ lệ Thất nghiệp (%)', fontweight='bold', fontsize=10)
ax_unemp_jobs.set_ylabel('Số việc làm tạo ra (Jobs)', fontweight='bold', fontsize=10, color='#8c564b')
ax_unemp.set_xlabel('Thời Gian (Tháng / Năm)', fontweight='bold', fontsize=11)
ax_unemp.grid(True, linestyle=':', alpha=0.6)

lines_u1, labels_u1 = ax_unemp.get_legend_handles_labels()
lines_u2, labels_u2 = ax_unemp_jobs.get_legend_handles_labels()
ax_unemp.legend(lines_u1 + lines_u2, labels_u1 + labels_u2, loc='upper left', frameon=True, fontsize=9)

plt.xticks(x_dates[::4], rotation=45)
plt.tight_layout()
chart_policy_file = 'abm_policy_evaluation.png'
plt.savefig(chart_policy_file)
plt.close()
print(f">> Đã xuất biểu đồ Đánh giá Hiệu quả Chính sách: {chart_policy_file}")

