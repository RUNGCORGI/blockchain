import pandas as pd
import numpy as np

# Đọc dữ liệu vĩ mô
df_macro = pd.read_csv('dataset_macro_sentiment_2007_2011.csv')

# CẤU HÌNH THAM SỐ CHUẨN XÁC THEO INSIGHT
CONFIG = {
    'LowIncome':   {'n': 450, 'income': (0.275, 0.477), 'cash': (0.30, 0.50),  'assets': (0.15, 0.35), 'mpc': 0.92},
    'MiddleClass': {'n': 300, 'income': (0.50, 0.70),   'cash': (3.0, 5.0),    'assets': (12.0, 18.0), 'debt': (18.0, 26.0), 'mpc': 0.70},
    'SME':         {'n': 194, 'income': (7.0, 10.5),    'cash': (8.0, 12.0),   'assets': (8.0, 12.0), 'debt_ratio': (1.20, 1.45), 'workers': 3.7},
    'BigCorp':     {'n': 6,   'income': (30.0, 48.0),   'cash': (500.0, 900.0),'assets': (300, 600),  'workers': 6.0},
    'SmartMoney':  {'n': 40,  'income': (6.0, 10.5),    'cash': (150.0, 260.0),'assets': (40.0, 80.0), 'mpc': 0.35},
    'Bank':        {'n': 10,  'income': (40.0, 60.0),   'cash': (1000.0, 1000.0),'assets': (0.0, 0.0)}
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
        if self.group in ['SME', 'BigCorp']:
            eff_rate = max(5.0, lend_rate - 4.0) if (policy_on and year == 2009 and self.group == 'SME') else lend_rate
            interest = self.debt * (eff_rate / 100.0 / 12.0)
            if self.group == 'SME':
                stress = (eff_rate - 10.0) * 0.16 + max(0.0, cpi - 12.0) * 0.06
                shock = -0.75 if (not policy_on and year in [2008, 2009]) else 0.0
                stimulus = 0.45 if (policy_on and year == 2009) else 0.0
                hiring_signal = stimulus - stress + (demand_ratio - 1.0) * (1.4 if policy_on else 0.45) + shock
                self.workers = max(1 if not policy_on else 2, min(5, int(round(3.7 + hiring_signal * 0.95))))
                wage_cost = self.workers * 0.50
                op_cost, owner_spend = 3.2, 1.6
            else:
                wage_cost, op_cost, owner_spend = self.workers * 1.50, 12.0, 3.5
            revenue = self.income * (demand_ratio * 0.7 + (macro['public_invest'] / 14.0) * 0.3) * (1.0 + sent * 0.25)
            profit = revenue - wage_cost - interest - op_cost
            self.consumption = owner_spend
            self.cash += (profit - owner_spend)
            
        elif self.group == 'LowIncome':
            # Hộ nghèo: Chính sách vĩ mô cứu sinh kế (việc làm tối thiểu), nhưng không có tích lũy
            inc = self.income if self.is_employed else self.income * 0.50
            # Hỗ trợ từ gói chính sách vĩ mô năm 2009
            stimulus_aid = 0.05 if (policy_on and year in [2009, 2010]) else 0.0
            inflation_factor = 1.0 + max(0.0, (cpi - 3.5) / 100.0) * 1.3
            self.consumption = min(inc + stimulus_aid + max(0.0, self.cash - 0.05), (self.income * self.mpc) * inflation_factor)
            # Tiền mặt không bao giờ âm (được cứu trợ tối thiểu), duy trì ngưỡng sinh tồn
            self.cash = max(0.03, self.cash + inc + stimulus_aid - self.consumption)
            
        elif self.group == 'MiddleClass':
            # Trung lưu: Không được chính sách cứu trợ, gánh nặng lãi suất vay mua nhà/đất đè bẹp dòng tiền
            inc = self.income if self.is_employed else self.income * 0.25
            # Lãi vay ngân hàng thả nổi (15% - 21%)
            debt_interest = self.debt * (lend_rate / 100.0 / 12.0)
            inflation_factor = 1.0 + max(0.0, (cpi - 4.0) / 100.0) * 0.9
            living_spend = (self.income * self.mpc) * inflation_factor
            self.consumption = living_spend
            # Dòng tiền bị âm do trả lãi vay ngân hàng
            self.cash = max(0.5, self.cash + inc - living_spend - debt_interest)
            
        elif self.group == 'SmartMoney':
            inc = self.income
            # Hưởng lãi suất tiền gửi ngân hàng cực lớn
            interest = self.cash * (dep_rate / 100.0 / 12.0)
            self.consumption = self.income * self.mpc
            self.cash += (inc + interest - self.consumption)

    def trade_asset(self, delta_sent, sent_score, price):
        # 1. Hộ nghèo: Bán sạch toàn bộ tài sản để lấy tiền ăn qua cơn bão giá
        if self.group == 'LowIncome' and self.assets > 0.001:
            if self.cash < 0.12 or delta_sent < -0.003:
                return 0.0, self.assets * 0.30
                
        # 2. Trung lưu: Cắt lỗ tháo chạy trong hoảng loạn & bán tài sản để trả bớt nợ
        elif self.group == 'MiddleClass' and self.assets > 0.1:
            if delta_sent < -0.005 or self.cash < 1.0:
                # Bán tháo cắt lỗ nặng ở vùng đáy
                return 0.0, self.assets * 0.30
            elif delta_sent > 0.008 and sent_score > 0.05 and self.cash > 2.0:
                # FOMO mua lại khi thị trường hưng phấn
                return self.cash * 0.25, 0.0
                
        # 3. Smart Money: Cá mập bắt đáy - Gom trọn tài sản giá rẻ từ người nghèo và trung lưu
        elif self.group == 'SmartMoney':
            if delta_sent < -0.004 or sent_score < 0.02:
                # Bung tiền gom mạnh tài sản bán tháo ở đáy
                return min(self.cash * 0.50, self.cash * (0.30 + abs(delta_sent) * 3.5)), 0.0
            elif delta_sent > 0.006 and sent_score > 0.06:
                return 0.0, self.assets * 0.12
                
        elif self.group == 'SME' and self.cash < 2.0 and self.assets > 0.5:
            return 0.0, self.assets * 0.15
        elif self.group == 'BigCorp' and delta_sent < -0.008:
            return min(self.cash * 0.10, 25.0), 0.0
        return 0.0, 0.0

# Chạy mô phỏng
np.random.seed(42)
agents = []
aid = 0
for grp, cfg in CONFIG.items():
    for _ in range(cfg['n']):
        agents.append(Agent(aid, grp, cfg))
        aid += 1

prev_sent, prev_demand = df_macro.iloc[0]['Monthly_Sentiment_Score'], 1.0
asset_price = 1.0

for t, row in df_macro.iterrows():
    sent = row['Monthly_Sentiment_Score']
    delta_sent = sent - prev_sent if t > 0 else 0.0
    macro = {'year': row['Year'], 'month': row['Month'], 'cpi': row['CPI_YoY_%'], 
             'rate': row['SBV_Policy_Rate_%'], 'public_invest': row['Public_Investment_Disbursed_Trillion_VND'],
             'sentiment': sent, 'delta_sentiment': delta_sent}
    dep_rate = macro['rate'] + 1.2
    lend_rate = dep_rate + 3.2 + (0.5 + max(0.0, (macro['cpi'] - 10.0) * 0.25) + (1.5 if delta_sent < -0.02 else 0.0))
    
    total_jobs = 0
    for a in agents:
        if a.group in ['SME', 'BigCorp']:
            a.step_monthly(macro, lend_rate, dep_rate, prev_demand, True)
            total_jobs += a.workers
            
    unemployed = max(0, 750 - total_jobs)
    prob_unemp = min(0.35, (unemployed / 450.0) * 0.75)
    for a in agents:
        if a.group == 'LowIncome': a.is_employed = (np.random.rand() > prob_unemp)
        elif a.group == 'MiddleClass': a.is_employed = (np.random.rand() > prob_unemp * 0.20)
        
    tot_consume = 0.0
    for a in agents:
        if a.group not in ['SME', 'BigCorp', 'Bank']:
            a.step_monthly(macro, lend_rate, dep_rate, prev_demand, True)
        tot_consume += a.consumption
    prev_demand = tot_consume / 760.0
    
    asset_price = max(0.20, asset_price * (1.0 + 0.75 * delta_sent + 0.22 * (sent - 0.05)))
    sells, buys = {}, {}
    for a in agents:
        b, s = a.trade_asset(delta_sent, sent, asset_price)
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
            # Bán tài sản lấy tiền mặt, ưu tiên trả bớt 40% nợ gốc
            if seller.debt > 0:
                debt_repay = min(seller.debt, fu * asset_price * 0.40)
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
    
    if row['Date'] in ['2007-01', '2007-12', '2008-06', '2008-12', '2009-12', '2010-12', '2011-12']:
        print(f"[{row['Date']}]")
        print(f"  + LowIncome:   Assets={np.mean([a.assets for a in lows]):.4f} | Cash={np.mean([a.cash for a in lows]):.3f} tr | Wealth={np.mean([a.wealth for a in lows]):.3f} tr")
        print(f"  + MiddleClass: Assets={np.mean([a.assets for a in mids]):.2f} | Cash={np.mean([a.cash for a in mids]):.2f} tr | Debt={np.mean([a.debt for a in mids]):.2f} tr | Wealth={np.mean([a.wealth for a in mids]):.2f} tr")
        print(f"  + SmartMoney:  Assets={np.mean([a.assets for a in smarts]):.2f} | Cash={np.mean([a.cash for a in smarts]):.2f} tr | Wealth={np.mean([a.wealth for a in smarts]):.2f} tr")
    prev_sent = sent
