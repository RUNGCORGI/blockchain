import pandas as pd
import numpy as np

# Load macro data
df_macro = pd.read_csv('dataset_macro_sentiment_2020_2025.csv')

# Test asset price modeling
# Realistic index: Jan 2020 = 10.0
# Peak in Nov 2021 = ~18.5
# Trough in Dec 2022 - Feb 2023 = ~9.5
# Recovery to Dec 2025 = ~14.8

dates = df_macro['Date'].tolist()
years = df_macro['Year'].tolist()
months = df_macro['Month'].tolist()
sentiments = df_macro['Monthly_Sentiment_Score'].tolist()
sbv_rates = df_macro['SBV_Policy_Rate_%'].tolist()
cpis = df_macro['CPI_YoY_%'].tolist()

asset_prices = []
p = 10.0

for i in range(len(dates)):
    y = years[i]
    m = months[i]
    s = sentiments[i]
    r = sbv_rates[i]
    
    # Fundamental drivers:
    # 2020-2021: rate is 4.0% (easy money), asset bubble
    # 2022 late: rate jumped to 6.0%, SCB / bond crash
    # 2023-2025: rate 4.5%, gradual recovery
    if y == 2020:
        target = 10.0 + (m / 12.0) * 3.5  # 10.0 -> 13.5
    elif y == 2021:
        target = 13.5 + (m / 12.0) * 5.0  # 13.5 -> 18.5 (Peak F0 fever)
    elif y == 2022:
        if m <= 8:
            target = 18.5 - (m / 8.0) * 2.5 # 18.5 -> 16.0 (cool off)
        else:
            # SCB bond shock late 2022
            target = 16.0 - ((m - 8) / 4.0) * 6.5 # 16.0 -> 9.5 (crash!)
    elif y == 2023:
        if m <= 4:
            target = 9.5 - 0.2 + 0.4 * (m / 4.0) # Bottoming around 9.5
        else:
            target = 9.7 + ((m - 4) / 8.0) * 1.5 # 9.7 -> 11.2 (easing begins)
    elif y == 2024:
        target = 11.2 + (m / 12.0) * 1.8 # 11.2 -> 13.0
    else: # 2025
        target = 13.0 + (m / 12.0) * 1.8 # 13.0 -> 14.8
        
    # Add sentiment fluctuation
    fluct = (s - 0.30) * 1.2
    p_actual = round(target + fluct, 2)
    asset_prices.append(p_actual)

for idx in [0, 11, 23, 35, 47, 59, 71]:
    print(f"{dates[idx]}: Asset Price Index = {asset_prices[idx]}")
