import urllib.request
import json
import pandas as pd

print(">> Đang tải dữ liệu kinh tế vĩ mô Việt Nam từ World Bank API...")

# Danh mục các chỉ số vĩ mô quan trọng cho mô hình ABM
indicators = {
    'CPI_Inflation_%': 'FP.CPI.TOTL.ZG',          # Lạm phát CPI hàng năm
    'GDP_Growth_%': 'NY.GDP.MKTP.KD.ZG',          # Tăng trưởng GDP
    'Lending_Interest_Rate_%': 'FR.INR.LEND',     # Lãi suất cho vay
    'Household_Consumption_%GDP': 'NE.CON.PRVT.ZS' # Chi tiêu tiêu dùng của hộ gia đình (% GDP)
}

data = {}
for name, code in indicators.items():
    url = f"http://api.worldbank.org/v2/country/VNM/indicator/{code}?date=2006:2024&format=json&per_page=100"
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req) as response:
            res = json.loads(response.read().decode('utf-8'))
            if len(res) > 1 and res[1]:
                data[name] = {item['date']: item['value'] for item in res[1] if item['value'] is not None}
    except Exception as e:
        print(f"Lỗi tải {name}: {e}")

# Chuyển đổi thành DataFrame
df_macro = pd.DataFrame(data).sort_index()
df_macro.index.name = 'Year'

print("\n--- BẢNG DỮ LIỆU KINH TẾ VĨ MÔ VIỆT NAM (2006 - 2024) ---")
print(df_macro.tail(10))

# Lưu ra file CSV
output_file = "vietnam_macro_worldbank.csv"
df_macro.to_csv(output_file)
print(f"\n>> Đã lưu thành công dữ liệu vào file: {output_file}")