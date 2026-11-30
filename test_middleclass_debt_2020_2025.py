import pandas as pd
import numpy as np

# Đọc dữ liệu vĩ mô 2020-2025
df_macro = pd.read_csv('dataset_macro_sentiment_2020_2025.csv')

# Cấu hình 1.000 Agents chuẩn hóa thời giá 2020-2025 (Triệu VNĐ)
CONFIG_2020_2025 = {
    'LowIncome':   {'n': 450, 'income': (4.5, 6.5),    'cash': (5.0, 10.0),   'assets': (1.5, 3.5),   'mpc': 0.92},
    'MiddleClass': {'n': 300, 'income': (12.0, 18.0),  'cash': (40.0, 70.0),  'assets': (30.0, 50.0), 'debt': (450.0, 650.0), 'mpc': 0.75},
    'SME':         {'n': 194, 'income': (85.0, 120.0), 'cash': (150.0, 250.0),'assets': (150.0, 250.0),'debt_ratio': (1.20, 1.45), 'workers': 3.8},
    'BigCorp':     {'n': 6,   'income': (500.0, 800.0),'cash': (8000.0, 15000.0),'assets': (5000.0, 10000.0), 'workers': 25.0},
    'SmartMoney':  {'n': 40,  'income': (80.0, 140.0), 'cash': (2500.0, 4500.0),'assets': (800.0, 1500.0),  'mpc': 0.35},
    'Bank':        {'n': 10,  'income': (400.0, 600.0),'cash': (15000.0, 15000.0),'assets': (0.0, 0.0)}
}

class Agent:
    def __init__(self, aid, grp, cfg):
        self.id = aid
        self.group = grp
        self.income = float(np.random.uniform(*cfg['income']))
        self.cash = float(np.random.uniform(*cfg['cash']))
        self.assets = float(np.random.uniform(*cfg['assets']))
        self.mpc = cfg.get('mpc', 0.70)
        if 'debt_ratio' in cfg:
            self.debt = (self.cash + self.assets) * np.random.uniform(*cfg['debt_ratio'])
        elif 'debt' in cfg:
            self.debt = float(np.random.uniform(*cfg['debt']))
        else:
            self.debt = 0.0
        self.workers = cfg.get('workers', 0.0)
        self.is_employed = True
        self.consumption = 0.0
        self.wealth = 0.0

    def step_monthly(self, macro, lend_rate, dep_rate, demand_ratio, policy_on=True):
        cpi, year, sent = macro['cpi'], macro['year'], macro['sentiment']
        
        # 1. Khối Doanh nghiệp (SME & BigCorp)
        if self.group in ['SME', 'BigCorp']:
            eff_rate = max(5.5, lend_rate - 1.5) if (policy_on and year in [2020, 2023, 2024] and self.group == 'SME') else lend_rate
            interest = self.debt * (eff_rate / 100.0 / 12.0)
            
            if self.group == 'SME':
                stress = (eff_rate - 8.5) * 0.18 + max(0.0, cpi - 4.0) * 0.08
                hiring_signal = (demand_ratio - 1.0) * 1.5 - stress
                self.workers = max(2, min(6, int(round(3.8 + hiring_signal * 1.1))))
                wage_cost = self.workers * 6.0
                op_cost, owner_spend = 45.0, 25.0
            else: # BigCorp
                wage_cost, op_cost, owner_spend = self.workers * 18.0, 180.0, 50.0
                
            pub_factor = (macro['public_invest'] / 50.0) * 0.35
            revenue = self.income * (demand_ratio * 0.65 + pub_factor) * (1.0 + sent * 0.22)
            profit = revenue - wage_cost - interest - op_cost
            self.consumption = owner_spend
            self.cash += (profit - owner_spend)
            
        # 2. Hộ thu nhập thấp
        elif self.group == 'LowIncome':
            inc = self.income if self.is_employed else self.income * 0.35
            stimulus_aid = 0.8 if (policy_on and year in [2020, 2021]) else 0.0
            inflation_factor = 1.0 + max(0.0, (cpi - 3.2) / 100.0) * 1.25
            living_cost = (self.income * self.mpc) * inflation_factor
            self.consumption = living_cost
            # Tiền mặt sinh tồn dao động quanh 2.0 - 7.0 tr (chuẩn VHLSS), không thể tích lũy
            self.cash = max(1.5, min(12.0, self.cash + inc + stimulus_aid - living_cost))
            
        # 3. Hộ Trung lưu
        elif self.group == 'MiddleClass':
            inc = self.income if self.is_employed else self.income * 0.40
            debt_interest = self.debt * (lend_rate / 100.0 / 12.0)
            inflation_factor = 1.0 + max(0.0, (cpi - 3.2) / 100.0) * 0.90
            living_spend = (self.income * self.mpc) * inflation_factor
            self.consumption = living_spend
            # Dòng tiền âm hoặc sát ngưỡng do trả nợ lãi suất cao
            net_cf = inc - living_spend - debt_interest
            self.cash = max(8.0, self.cash + net_cf)
            
        # 4. Smart Money
        elif self.group == 'SmartMoney':
            inc = self.income
            interest = self.cash * (dep_rate / 100.0 / 12.0)
            self.consumption = 45.0
            self.cash += (inc + interest - self.consumption)

    def trade_asset(self, delta_sent, sent_score, price, year):
        # 1. Hộ nghèo: Bán sạch toàn bộ tài sản để sinh tồn qua dịch COVID & suy thoái
        if self.group == 'LowIncome' and self.assets > 0.005:
            if self.cash < 4.0 or delta_sent < -0.003:
                return 0.0, self.assets * 0.35
                
        # 2. Trung lưu: FOMO đu đỉnh 2020-2021, Cắt lỗ tháo chạy cuối 2022-2023
        elif self.group == 'MiddleClass':
            # Năm 2020-2021: Lãi suất rẻ, FOMO đu đỉnh BĐS & Chứng khoán
            if year in [2020, 2021] and delta_sent > 0.005 and sent_score > 0.22 and self.cash > 15.0:
                fomo_spend = self.cash * 0.25
                # Vay thêm nợ đòn bẩy để đu đỉnh
                self.debt += fomo_spend * 0.80
                return fomo_spend, 0.0
            # Cuối 2022 - 2023: Khủng hoảng SCB/Trái phiếu, lãi suất 14%, bán tháo cắt lỗ ở đáy
            elif (year in [2022, 2023] and delta_sent < -0.006) or self.cash < 15.0:
                if self.assets > 0.5:
                    return 0.0, self.assets * 0.35
                    
        # 3. Smart Money: Chốt lời đỉnh 2021, Bắt đáy gom sạch 2022-2023
        elif self.group == 'SmartMoney':
            # Cuối 2021: Chốt lời đỉnh
            if year == 2021 and sent_score > 0.28 and delta_sent > 0.005:
                return 0.0, self.assets * 0.15
            # Cuối 2022 - đầu 2023: Vét sạch đáy tài sản rẻ
            elif (year in [2022, 2023] and (delta_sent < -0.005 or sent_score < 0.26)) or price < 9.5:
                return min(self.cash * 0.45, self.cash * 0.32 + abs(delta_sent) * 2500.0), 0.0
                
        elif self.group == 'SME' and self.cash < 40.0 and self.assets > 20.0:
            return 0.0, self.assets * 0.12
        elif self.group == 'BigCorp' and delta_sent < -0.010:
            return min(self.cash * 0.08, 400.0), 0.0
        return 0.0, 0.0

# Chạy thử nghiệm mô phỏng
np.random.seed(42)
agents = []
aid = 0
for grp, cfg in CONFIG_2020_2025.items():
    for _ in range(cfg['n']):
        agents.append(Agent(aid, grp, cfg))
        aid += 1

prev_sent, prev_demand = df_macro.iloc[0]['Monthly_Sentiment_Score'], 1.0
asset_price = 10.0

for t, row in df_macro.iterrows():
    sent = row['Monthly_Sentiment_Score']
    delta_sent = sent - prev_sent if t > 0 else 0.0
    macro = {'year': int(row['Year']), 'month': int(row['Month']), 'cpi': float(row['CPI_YoY_%']), 
             'rate': float(row['SBV_Policy_Rate_%']), 'public_invest': float(row['Public_Investment_Disbursed_Trillion_VND']),
             'sentiment': sent, 'delta_sentiment': delta_sent}
             
    dep_rate = macro['rate'] + 1.6
    risk_premium = 0.6 + max(0.0, (macro['cpi'] - 3.5) * 0.20)
    if macro['year'] == 2022 and delta_sent < -0.015:
        risk_premium += 2.2 # Đột biến SCB cuối 2022
    elif macro['year'] in [2023, 2024, 2025]:
        risk_premium = max(0.4, risk_premium - 0.5)
    lend_rate = dep_rate + 3.2 + risk_premium
    
    # Doanh nghiệp
    total_jobs = 0
    for a in agents:
        if a.group in ['SME', 'BigCorp']:
            a.step_monthly(macro, lend_rate, dep_rate, prev_demand, True)
            total_jobs += a.workers
            
    unemployed = max(0, 750 - total_jobs)
    prob_unemp = min(0.30, (unemployed / 450.0) * 0.70)
    for a in agents:
        if a.group == 'LowIncome': a.is_employed = (np.random.rand() > prob_unemp)
        elif a.group == 'MiddleClass': a.is_employed = (np.random.rand() > prob_unemp * 0.18)
        
    tot_consume = 0.0
    for a in agents:
        if a.group not in ['SME', 'BigCorp', 'Bank']:
            a.step_monthly(macro, lend_rate, dep_rate, prev_demand, True)
        tot_consume += a.consumption
    prev_demand = tot_consume / 8500.0
    
    # Thị trường tài sản
    price_change = 0.65 * delta_sent + 0.20 * (sent - 0.25)
    asset_price = max(3.0, asset_price * (1.0 + price_change))
    
    sells, buys = {}, {}
    for a in agents:
        b, s = a.trade_asset(delta_sent, sent, asset_price, macro['year'])
        if s > 0: sells[a] = s
        if b > 0: buys[a] = b
        
    tot_s = sum(sells.values())
    tot_b = sum(buys.values())
    tot_b_units = tot_b / asset_price if asset_price > 0 else 0.0
    cleared = min(tot_s, tot_b_units)
    
    if cleared > 0:
        s_ratio = cleared / tot_s if tot_s > 0 else 0.0
        b_ratio = cleared / tot_b_units if tot_b_units > 0 else 0.0
        for seller, u in sells.items():
            fu = u * s_ratio
            seller.assets -= fu
            if seller.debt > 0:
                # Trả nợ ngân hàng 70% số tiền bán được, nhưng bán ở đáy nên nợ gốc vẫn còn
                debt_repay = min(seller.debt, fu * asset_price * 0.70)
                seller.debt -= debt_repay
                seller.cash += (fu * asset_price - debt_repay)
            else:
                seller.cash += fu * asset_price
        for buyer, bg in buys.items():
            f_bg = bg * b_ratio
            buyer.cash -= f_bg
            buyer.assets += f_bg / asset_price
            
    for a in agents:
        a.wealth = a.cash + a.assets * asset_price - a.debt
        
    lows = [a for a in agents if a.group == 'LowIncome']
    mids = [a for a in agents if a.group == 'MiddleClass']
    smarts = [a for a in agents if a.group == 'SmartMoney']
    
    if row['Date'] in ['2020-01-01', '2021-12-01', '2022-12-01', '2023-06-01', '2024-12-01', '2025-12-01']:
        print(f"[{row['Date']}] P_Asset={asset_price:.2f}")
        print(f"  + LowIncome:   Assets={np.mean([a.assets for a in lows]):.4f} | Cash={np.mean([a.cash for a in lows]):.2f} tr | Wealth={np.mean([a.wealth for a in lows]):.2f} tr")
        print(f"  + MiddleClass: Assets={np.mean([a.assets for a in mids]):.2f} | Cash={np.mean([a.cash for a in mids]):.2f} tr | Debt={np.mean([a.debt for a in mids]):.2f} tr | Wealth={np.mean([a.wealth for a in mids]):.2f} tr")
        print(f"  + SmartMoney:  Assets={np.mean([a.assets for a in smarts]):.2f} | Cash={np.mean([a.cash for a in smarts]):.2f} tr | Wealth={np.mean([a.wealth for a in smarts]):.2f} tr")
    prev_sent = sent
