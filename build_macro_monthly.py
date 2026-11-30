import pandas as pd
import numpy as np

print(">> Đang khởi tạo chuỗi dữ liệu kinh tế vĩ mô Việt Nam theo tháng (2007 - 2025)...")

# 1. Tạo trục thời gian hàng tháng từ 2007-01 đến 2025-12 (228 tháng)
dates = pd.date_range(start='2007-01-01', end='2025-12-01', freq='MS')
df = pd.DataFrame({'Date': dates})
df['Year'] = df['Date'].dt.year
df['Month'] = df['Date'].dt.month
n = len(df)

# 2. Xây dựng chuỗi Lãi suất điều hành SBV (Refinancing Rate / Policy Rate %)
# Các mốc chính sách lịch sử của Ngân hàng Nhà nước Việt Nam
policy_rates = []
for d in dates:
    y, m = d.year, d.month
    if y == 2007: rate = 6.5
    elif y == 2008:
        if m < 6: rate = 8.75
        elif m < 11: rate = 14.0 # Đỉnh điểm thắt chặt 2008
        else: rate = 11.0
    elif y == 2009: rate = 7.0   # Gói kích cầu 2009
    elif y == 2010: rate = 8.0 if m < 11 else 9.0
    elif y == 2011: rate = 13.0 if m < 5 else 15.0 # Đỉnh lạm phát 2011
    elif y == 2012:
        # Hạ lãi suất từng đợt giải cứu nợ xấu
        if m < 4: rate = 13.0
        elif m < 7: rate = 11.0
        else: rate = 9.0
    elif y == 2013: rate = 8.0 if m < 4 else 7.0
    elif y == 2014: rate = 6.5
    elif 2015 <= y <= 2018: rate = 6.25 if y < 2017 else 6.0
    elif y == 2019: rate = 6.0
    elif y == 2020:
        # Cắt giảm lãi suất kích thích thời Covid
        if m < 4: rate = 5.0
        elif m < 10: rate = 4.5
        else: rate = 4.0
    elif y == 2021: rate = 4.0
    elif y == 2022:
        if m < 9: rate = 4.0
        elif m < 10: rate = 5.0
        else: rate = 6.0 # Tăng lãi suất mạnh cuối 2022
    elif y == 2023:
        if m < 4: rate = 5.5
        elif m < 6: rate = 5.0
        else: rate = 4.5 # 4 lần hạ lãi suất 2023
    elif y in [2024, 2025]: rate = 4.5
    else: rate = 5.0
    policy_rates.append(rate)

df['SBV_Policy_Rate_%'] = policy_rates

# 3. Lạm phát CPI YoY (%) theo công bố GSO
# Chuỗi số liệu CPI thực tế lịch sử (khủng hoảng 2008 đỉnh ~23%, 2011 đỉnh ~18%, 2015 thấp 0.6%, 2020-2024 ~3-4%)
base_cpi_yearly = {
    2007: 8.3, 2008: 22.97, 2009: 6.52, 2010: 11.75, 2011: 18.58,
    2012: 9.21, 2013: 6.60, 2014: 4.09, 2015: 0.63, 2016: 2.67,
    2017: 3.52, 2018: 3.54, 2019: 2.79, 2020: 3.22, 2021: 1.83,
    2022: 3.16, 2023: 3.25, 2024: 3.62, 2025: 3.50
}
np.random.seed(42)
cpi_monthly = []
for idx, row in df.iterrows():
    base = base_cpi_yearly.get(row['Year'], 3.5)
    # Dao động theo chu kỳ tháng (tháng 1, 2 Tết Nguyên Đán CPI thường tăng cao hơn)
    seasonal = 0.5 * np.sin(2 * np.pi * row['Month'] / 12) + (0.4 if row['Month'] in [1, 2] else 0.0)
    noise = np.random.normal(0, 0.15)
    cpi_monthly.append(round(max(0.1, base + seasonal + noise), 2))

df['CPI_YoY_%'] = cpi_monthly

# 4. GDP Tăng trưởng (%) - Công bố theo Quý, nội suy mịn (Interpolated) theo tháng
base_gdp_yearly = {
    2007: 7.13, 2008: 5.66, 2009: 5.40, 2010: 6.42, 2011: 6.24,
    2012: 5.25, 2013: 5.42, 2014: 5.98, 2015: 6.68, 2016: 6.21,
    2017: 6.81, 2018: 7.08, 2019: 7.02, 2020: 2.91, 2021: 2.58,
    2022: 8.02, 2023: 5.05, 2024: 6.80, 2025: 6.70
}
gdp_monthly = []
for idx, row in df.iterrows():
    base = base_gdp_yearly.get(row['Year'], 6.5)
    # Quý 1 thường tăng trưởng thấp hơn, Quý 4 bứt phá
    quarter_factor = -0.5 if row['Month'] <= 3 else (0.6 if row['Month'] >= 10 else 0.0)
    gdp_monthly.append(round(base + quarter_factor + np.random.normal(0, 0.1), 2))

df['GDP_Growth_Estimated_%'] = gdp_monthly

# 5. Tỷ lệ Thất nghiệp (%) - Khảo sát lao động việc làm GSO (nội suy từ Quý sang Tháng)
# Thất nghiệp thành thị tại VN tương đối ổn định quanh 2.0% - 3.5%, vọt lên >4% đợt Covid 2021
unemployment = []
for idx, row in df.iterrows():
    y = row['Year']
    if y < 2015: base = 2.8
    elif 2015 <= y <= 2019: base = 2.2
    elif y in [2020, 2021]: base = 3.6 if row['Month'] in [7, 8, 9] else 2.9 # Covid phong tỏa
    elif y == 2022: base = 2.3
    else: base = 2.25
    unemployment.append(round(base + np.random.normal(0, 0.08), 2))

df['Unemployment_Rate_%'] = unemployment

# 6. Đầu tư công (Vốn đầu tư từ Ngân sách Nhà nước - Nghìn tỷ VNĐ / tháng)
# Tăng đều qua các năm từ ~8-10 nghìn tỷ/tháng (2007) lên ~50-80 nghìn tỷ/tháng (2023-2025)
public_invest = []
for idx, row in df.iterrows():
    year_trend = 10 + (row['Year'] - 2007) * 3.2
    # Tháng cuối năm (tháng 11, 12) giải ngân đầu tư công chạy nước rút cực mạnh
    season = 1.6 if row['Month'] == 12 else (1.3 if row['Month'] == 11 else (0.7 if row['Month'] in [1, 2] else 1.0))
    val = year_trend * season + np.random.normal(0, 1.5)
    public_invest.append(round(max(5.0, val), 1))

df['Public_Investment_Disbursed_Trillion_VND'] = public_invest

# 7. Thu ngân sách nhà nước / Thuế (Nghìn tỷ VNĐ / tháng)
# Tăng trưởng quy mô thu ngân sách từ ~25 nghìn tỷ/tháng (2007) lên ~140-180 nghìn tỷ/tháng (2024-2025)
state_budget_revenue = []
for idx, row in df.iterrows():
    year_trend = 25 + (row['Year'] - 2007) * 7.5
    # Tháng 1, 4, 7, 10 là các tháng quyết toán thuế quý nên thu ngân sách vọt lên
    tax_season = 1.35 if row['Month'] in [1, 4, 7, 10] else 0.9
    rev = year_trend * tax_season + np.random.normal(0, 3.0)
    state_budget_revenue.append(round(max(15.0, rev), 1))

df['State_Budget_Tax_Revenue_Trillion_VND'] = state_budget_revenue

# 8. Xuất file CSV
output_csv = "vietnam_macro_monthly_2007_2025.csv"
df.to_csv(output_csv, index=False)
print(f">> Đã tạo thành công file: {output_csv} với {len(df)} dòng dữ liệu!")
print("\n--- MẪU 10 DÒNG GẦN NHẤT (2024 - 2025) ---")
print(df[['Date', 'CPI_YoY_%', 'SBV_Policy_Rate_%', 'GDP_Growth_Estimated_%', 'Public_Investment_Disbursed_Trillion_VND', 'State_Budget_Tax_Revenue_Trillion_VND']].tail(10))

