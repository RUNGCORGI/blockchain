import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import shutil
import os

# Cấu hình phong cách đồ họa chuyên nghiệp
plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
plt.rcParams['font.sans-serif'] = ['DejaVu Sans', 'Arial', 'Segoe UI']
plt.rcParams['axes.edgecolor'] = '#cccccc'
plt.rcParams['axes.linewidth'] = 0.8

df = pd.read_csv('abm_policy_comparison_2007_2011.csv')
x_dates = df['Date']

fig, axes = plt.subplots(4, 1, figsize=(16, 18), dpi=300, sharex=True)

# ==============================================================================
# PANEL 1: SO SÁNH LẠM PHÁT (CPI YOY %)
# ==============================================================================
ax1 = axes[0]
ax1.plot(x_dates, df['Real_CPI_%'], 'o', color='#7f7f7f', markersize=3.5, alpha=0.5, label='Lạm phát Thực tế GSO (%)')
ax1.plot(x_dates, df['With_CPI_%'], color='#1f77b4', linewidth=2.8, label='Kịch bản CÓ Can thiệp (SBV tăng lãi suất 14% dập lạm phát)')
ax1.plot(x_dates, df['No_CPI_%'], color='#d62728', linewidth=2.5, linestyle='--', label='Kịch bản KHÔNG Can thiệp (Thả nổi tiền tệ -> Lạm phát phi mã)')

# Tô vùng chênh lệch lạm phát
ax1.fill_between(x_dates, df['With_CPI_%'], df['No_CPI_%'], where=(df['No_CPI_%'] >= df['With_CPI_%']),
                 color='#ffcccc', alpha=0.45, label='Nguy cơ Siêu lạm phát được dập tắt nhờ SBV thắt chặt tiền tệ')

ax1.axvline('2008-06', color='blue', linestyle=':', linewidth=1.5)
ax1.text('2008-06', 29.0, ' 06/2008: SBV tăng lãi suất lên 14%\n (Ngăn chặn CPI leo thang 32%)', fontsize=9, fontweight='bold', color='blue')

ax1.axvline('2011-02', color='purple', linestyle=':', linewidth=1.5)
ax1.text('2011-02', 24.0, ' 02/2011: Nghị quyết 11/NQ-CP\n (Siết tín dụng, hạ nhiệt lạm phát)', fontsize=9, fontweight='bold', color='purple')

ax1.set_title('1. ĐỐI CHỨNG LẠM PHÁT: NHÀ NƯỚC CAN THIỆP ĐÃ DẬP TẮT VÒNG XOÁY SIÊU LẠM PHÁT (>31%) NĂM 2008 & 2011', fontsize=12, fontweight='bold', pad=10)
ax1.set_ylabel('Lạm phát CPI (%)', fontweight='bold', fontsize=10)
ax1.legend(loc='upper right', frameon=True, fontsize=9.5)
ax1.grid(True, linestyle=':', alpha=0.6)


# ==============================================================================
# PANEL 2: SO SÁNH THẤT NGHIỆP & CỨU VIỆC LÀM CHO DOANH NGHIỆP
# ==============================================================================
ax2 = axes[1]
ax2.plot(x_dates, df['With_Unemployment_%'], color='#2ca02c', linewidth=2.8, label='Kịch bản CÓ Can thiệp (Gói kích cầu 1 tỷ USD bù lãi suất 4%)')
ax2.plot(x_dates, df['No_Unemployment_%'], color='#ff7f0e', linewidth=2.5, linestyle='--', label='Kịch bản KHÔNG Can thiệp (SME thiếu vốn sa thải ồ ạt)')

# Tô vùng việc làm bị mất
ax2.fill_between(x_dates, df['With_Unemployment_%'], df['No_Unemployment_%'], where=(df['No_Unemployment_%'] >= df['With_Unemployment_%']),
                 color='#ffe6cc', alpha=0.55, label='Tỷ lệ Thất nghiệp tăng thêm nếu không có gói cứu trợ Nhà nước')

# Trục phụ biểu thị số việc làm được cứu
ax2_twin = ax2.twinx()
ax2_twin.plot(x_dates, df['Jobs_Saved_By_State'], color='#8c564b', linewidth=1.8, linestyle='-.', alpha=0.7, label='Số Việc làm được Nhà nước cứu sống (Jobs)')
ax2_twin.set_ylabel('Số việc làm cứu sống (Jobs)', color='#8c564b', fontweight='bold', fontsize=10)

ax2.axvline('2009-02', color='green', linestyle=':', linewidth=1.5)
ax2.annotate('Gói kích cầu 1 tỷ USD phát huy tác dụng:\nCứu sống 400 việc làm, kéo thất nghiệp về 2.5%', 
             xy=('2009-10', df.loc[df['Date']=='2009-10', 'With_Unemployment_%'].values[0]),
             xytext=('2009-04', 5.5),
             arrowprops=dict(facecolor='green', shrink=0.08, width=1.5, headwidth=6),
             fontweight='bold', fontsize=9, color='green', bbox=dict(boxstyle="round,pad=0.3", fc="#f0fff0", ec="green", lw=1))

ax2.set_title('2. ĐỐI CHỨNG VIỆC LÀM: GÓI KÍCH CẦU 2009 ĐÃ CỨU HÀNG TRĂM VIỆC LÀM KHỎI LÀN SÓNG PHÁ SẢN CỦA SME', fontsize=12, fontweight='bold', pad=10)
ax2.set_ylabel('Tỷ lệ Thất nghiệp (%)', fontweight='bold', fontsize=10)

lines_u1, labels_u1 = ax2.get_legend_handles_labels()
lines_u2, labels_u2 = ax2_twin.get_legend_handles_labels()
ax2.legend(lines_u1 + lines_u2, labels_u1 + labels_u2, loc='upper left', frameon=True, fontsize=9)
ax2.grid(True, linestyle=':', alpha=0.6)


# ==============================================================================
# PANEL 3: SO SÁNH TIỀN TIẾT KIỆM HỘ NGHÈO (NGHÌN VNĐ)
# ==============================================================================
ax3 = axes[2]
ax3.plot(x_dates, df['With_LowIncome_Savings_M_VND'] * 1000.0, color='#17becf', linewidth=2.8, marker='o', markersize=3.5, label='Tiết kiệm CÓ Can thiệp (Hồi phục lên 280k VNĐ nhờ việc làm mới)')
ax3.plot(x_dates, df['No_LowIncome_Savings_M_VND'] * 1000.0, color='#9467bd', linewidth=2.5, linestyle='--', marker='x', markersize=3.5, label='Tiết kiệm KHÔNG Can thiệp (Bị đóng băng nghèo đói kéo dài < 45k VNĐ)')

ax3.axhline(100.0, color='black', linestyle=':', linewidth=1.2, label='Ngưỡng sinh tồn tối thiểu (100 nghìn VNĐ)')
ax3.fill_between(x_dates, df['With_LowIncome_Savings_M_VND'] * 1000.0, df['No_LowIncome_Savings_M_VND'] * 1000.0,
                 where=(df['With_LowIncome_Savings_M_VND'] >= df['No_LowIncome_Savings_M_VND']),
                 color='#e0f7fa', alpha=0.6, label='Thặng dư sinh kế người nghèo giữ được nhờ can thiệp vĩ mô')

ax3.annotate('Nhờ việc làm hồi phục từ kích cầu:\nTiết kiệm phục hồi từ 21k lên 280k VNĐ', 
             xy=('2009-10', df.loc[df['Date']=='2009-10', 'With_LowIncome_Savings_M_VND'].values[0]*1000.0),
             xytext=('2009-02', 320.0),
             arrowprops=dict(facecolor='#17becf', shrink=0.08, width=1.5, headwidth=6),
             fontweight='bold', fontsize=9, color='#006064', bbox=dict(boxstyle="round,pad=0.3", fc="#e0f7fa", ec="#006064", lw=1))

ax3.set_title('3. ĐỐI CHỨNG AN SINH XÃ HỘI: TIỀN TIẾT KIỆM HỘ NGHÈO PHỤC HỒI NHỜ CÓ VIỆC LÀM THAY VÌ RƠI VÀO BẪY ĐÓI', fontsize=12, fontweight='bold', pad=10)
ax3.set_ylabel('Tiết kiệm bình quân (Nghìn VNĐ)', fontweight='bold', fontsize=10)
ax3.legend(loc='upper right', frameon=True, fontsize=9.5)
ax3.grid(True, linestyle=':', alpha=0.6)


# ==============================================================================
# PANEL 4: CHỈ SỐ KHỐN KHỔ XÃ HỘI (MISERY INDEX = CPI + THẤT NGHIỆP)
# ==============================================================================
ax4 = axes[3]
ax4.plot(x_dates, df['With_Misery_Index'], color='#3f51b5', linewidth=2.8, label='Chỉ số Khốn khổ CÓ Can thiệp (Đỉnh 19.5 - 26.3 điểm)')
ax4.plot(x_dates, df['No_Misery_Index'], color='#e91e63', linewidth=2.5, linestyle='--', label='Chỉ số Khốn khổ KHÔNG Can thiệp (Đỉnh vọt lên 38.1 điểm)')

ax4.fill_between(x_dates, df['With_Misery_Index'], df['No_Misery_Index'],
                 where=(df['No_Misery_Index'] >= df['With_Misery_Index']),
                 color='#fce4ec', alpha=0.6, label='Mức độ tổn thương và khốn khổ xã hội được triệt tiêu nhờ chính sách')

ax4.annotate('Đỉnh khốn khổ nếu không can thiệp:\n38.14 điểm (Lạm phát phi mã 31.4% + Thất nghiệp 6.7%)', 
             xy=('2008-11', df.loc[df['Date']=='2008-11', 'No_Misery_Index'].values[0]),
             xytext=('2008-03', 34.0),
             arrowprops=dict(facecolor='#e91e63', shrink=0.08, width=1.5, headwidth=6),
             fontweight='bold', fontsize=9, color='#880e4f', bbox=dict(boxstyle="round,pad=0.3", fc="#fce4ec", ec="#880e4f", lw=1))

ax4.set_title('4. CHỈ SỐ KHỐN KHỔ (ARTHUR OKUN\'S MISERY INDEX): ĐÁNH GIÁ TỔNG THỂ TỔN THẤT PHÚC LỢI XÃ HỘI', fontsize=12, fontweight='bold', pad=10)
ax4.set_ylabel('Misery Index (Điểm)', fontweight='bold', fontsize=10)
ax4.set_xlabel('Thời Gian (Tháng / Năm)', fontweight='bold', fontsize=11)
ax4.legend(loc='upper right', frameon=True, fontsize=9.5)
ax4.grid(True, linestyle=':', alpha=0.6)

plt.xticks(x_dates[::4], rotation=45)
plt.tight_layout()

output_chart = 'abm_policy_counterfactual_comparison.png'
plt.savefig(output_chart)
plt.close()
print(f">> [PLOT] Đã xuất biểu đồ so sánh phản thực nghiệm: {output_chart}")

# Đồng bộ sang thư mục Artifact
art_dir = r'C:\Users\Dell\.gemini\antigravity\brain\10bcdf3b-e701-4d25-b796-722f6512eb9e'
if os.path.exists(art_dir):
    art_path = os.path.join(art_dir, output_chart)
    shutil.copy2(output_chart, art_path)
    print(f">> [PLOT] Đã sao chép sang thư mục Artifact: {art_path}")
