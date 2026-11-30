import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

df = pd.read_csv('abm_simulation_results_2007_2011.csv')

plt.figure(figsize=(14, 10), dpi=300)
plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')

# Subplot 1: Lạm phát CPI (Mô phỏng vs Thực tế)
plt.subplot(2, 1, 1)
plt.plot(df['Date'], df['Real_CPI_%'], 'o-', color='#d62728', linewidth=2.5, label='Lạm phát Thực Tế GSO (%)')
plt.plot(df['Date'], df['Simulated_CPI_%'], 's--', color='#1f77b4', linewidth=2.0, alpha=0.85, label='Lạm phát Mô Phỏng từ 1.000 Bot (%)')
plt.title('1. ĐỐI CHỨNG LẠM PHÁT: KẾT QUẢ MÔ PHỎNG ABM vs THỰC TẾ LỊCH SỬ VIỆT NAM (2007 - 2011)', fontsize=12, fontweight='bold')
plt.ylabel('CPI YoY (%)', fontsize=10, fontweight='bold')
plt.xticks(df['Date'][::4], rotation=45)
plt.legend(frameon=True, fontsize=10)

# Subplot 2: Tỷ lệ thất nghiệp (Mô phỏng vs Thực tế)
plt.subplot(2, 1, 2)
plt.plot(df['Date'], df['Real_Unemployment_%'], 'o-', color='#ff7f0e', linewidth=2.5, label='Thất nghiệp Thực Tế GSO (%)')
plt.plot(df['Date'], df['Simulated_Unemployment_%'], '^--', color='#2ca02c', linewidth=2.0, alpha=0.85, label='Thất nghiệp Mô Phỏng từ 1.000 Bot (%)')
plt.title('2. ĐỐI CHỨNG THẤT NGHIỆP: KẾT QUẢ MÔ PHỎNG ABM vs THỰC TẾ LỊCH SỬ VIỆT NAM (2007 - 2011)', fontsize=12, fontweight='bold')
plt.ylabel('Tỷ lệ Thất nghiệp (%)', fontsize=10, fontweight='bold')
plt.xlabel('Thời Gian (Tháng / Năm)', fontsize=10, fontweight='bold')
plt.xticks(df['Date'][::4], rotation=45)
plt.legend(frameon=True, fontsize=10)

plt.tight_layout()
chart_file = 'abm_validation_chart.png'
plt.savefig(chart_file)
plt.close()
print(f">> Đã lưu biểu đồ đối chứng kiểm định ABM: {chart_file}")

