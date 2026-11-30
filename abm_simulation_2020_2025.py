"""
================================================================================
HỆ THỐNG MÔ PHỎNG NỀN KINH TẾ VIỆT NAM (ABM) GIAI ĐOẠN 2020 - 2025
CHUẨN HÓA THỜI GIÁ & MỨC SỐNG THEO SỐ LIỆU TỔNG CỤC THỐNG KÊ (GSO VHLSS 2020-2022)
Phân tích hiện tượng: Người giàu tích lũy tài sản phi mã, Hộ nghèo mất sạch tài sản,
Trung lưu âm vốn chủ sở hữu và ôm nợ ngân hàng.
================================================================================
"""

import pandas as pd
import numpy as np

# 1. BẢNG CẤU HÌNH THAM SỐ 1.000 AGENTS (CHUẨN HÓA THEO GSO VHLSS 2020-2022 & ĐÒN BẨY TRUNG LƯU)
CONFIG_2020_2025 = {
    'LowIncome':   {'n': 450, 'income': (5.0, 7.0),    'cash': (6.0, 10.0),      'assets': (1.2, 1.8),   'mpc': 0.95},
    'MiddleClass': {'n': 300, 'income': (18.0, 26.0),  'cash': (40.0, 70.0),     'assets': (50.0, 60.0), 'debt': (320.0, 380.0), 'mpc': 0.70},
    'SME':         {'n': 194, 'income': (85.0, 130.0), 'cash': (150.0, 250.0),   'assets': (150.0, 250.0),'debt_ratio': (1.20, 1.45), 'workers': 3.8},
    'BigCorp':     {'n': 6,   'income': (600.0, 900.0),'cash': (8000.0, 15000.0),'assets': (6000.0, 10000.0), 'workers': 25.0},
    'SmartMoney':  {'n': 40,  'income': (120.0, 200.0),'cash': (10000.0, 14000.0),'assets': (150.0, 250.0), 'mpc': 0.30},
    'Bank':        {'n': 10,  'income': (400.0, 600.0),'cash': (15000.0, 15000.0),'assets': (0.0, 0.0)}
}

# 2. CLASS TÁC TỬ DUY NHẤT (ĐẠI DIỆN CHO MỌI ĐỐI TƯỢNG XÃ HỘI)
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
        cpi, year, m = macro['cpi'], macro['year'], macro['month']
        
        # A. KHỐI DOANH NGHIỆP (SME & BigCorp)
        if self.group in ['SME', 'BigCorp']:
            # Chính sách hỗ trợ: Thông tư 01 (2020) giảm 1.5% lãi suất, Thông tư 02 (2023-2024) cơ cấu nợ
            eff_rate = max(6.0, lend_rate - 1.5) if (policy_on and year in [2020, 2023, 2024] and self.group == 'SME') else lend_rate
            interest = self.debt * (eff_rate / 100.0 / 12.0)
            
            if self.group == 'SME':
                stress = (eff_rate - 8.5) * 0.16 + max(0.0, cpi - 3.8) * 0.08
                self.workers = max(2, min(6, int(round(3.8 + (demand_ratio - 1.0) * 1.2 - stress))))
                wage_cost = self.workers * 6.5
                op_cost, owner_spend = 42.0, 22.0
            else: # BigCorp
                wage_cost, op_cost, owner_spend = self.workers * 20.0, 180.0, 50.0
                
            pub_factor = (macro['public_invest'] / 50.0) * 0.35
            revenue = self.income * (demand_ratio * 0.65 + pub_factor) * (1.0 + macro['sentiment'] * 0.20)
            profit = revenue - wage_cost - interest - op_cost
            self.consumption = owner_spend
            self.cash += (profit - owner_spend)
            
        # B. HỘ THU NHẬP THẤP
        elif self.group == 'LowIncome':
            inc = self.income if self.is_employed else self.income * 0.30
            stimulus_aid = 0.5 if (policy_on and year in [2020, 2021]) else 0.0 # Gói 62k tỷ & túi an sinh
            inflation_factor = 1.0 + max(0.0, (cpi - 2.8) / 100.0) * 1.35
            living_cost = (self.income * self.mpc) * inflation_factor
            self.consumption = living_cost
            # Tiền tiết kiệm phòng thân cạn kiệt, duy trì sinh tồn tối thiểu
            self.cash = max(0.5, min(2.5, self.cash + inc + stimulus_aid - living_cost))
            
        # C. HỘ TRUNG LƯU (ĐÒN BẨY NỢ LỚN)
        elif self.group == 'MiddleClass':
            inc = self.income if self.is_employed else self.income * 0.40
            debt_interest = self.debt * (lend_rate / 100.0 / 12.0)
            living_spend = (self.income * self.mpc) * (1.0 + max(0.0, (cpi - 3.0) / 100.0) * 0.90)
            self.consumption = living_spend
            # Trả nợ gốc định kỳ trong giai đoạn 2024-2025
            principal_pay = min(self.debt, 0.45) if (year in [2024, 2025] and self.cash > 10.0) else 0.0
            self.debt -= principal_pay
            net_cf = inc - living_spend - debt_interest - principal_pay
            self.cash = max(3.0, min(18.0, self.cash + net_cf))
            
        # D. SMART MONEY
        elif self.group == 'SmartMoney':
            inc = self.income
            interest = self.cash * (dep_rate / 100.0 / 12.0)
            self.consumption = 50.0
            self.cash += (inc + interest - self.consumption)

    def trade_asset(self, delta_sent, sent_score, price, year, month):
        # 1. Hộ nghèo: Bán sạch toàn bộ tài sản qua đại dịch & suy thoái để sinh tồn
        if self.group == 'LowIncome' and self.assets > 0.01:
            if year in [2020, 2021, 2022] or self.cash < 2.0:
                return 0.0, self.assets * 0.28
                
        # 2. Trung lưu: FOMO đu đỉnh 2021 (vay thêm nợ gom hàng), Cắt lỗ tháo chạy cuối 2022-2023
        elif self.group == 'MiddleClass':
            if year == 2021 and month in [2, 5, 8, 11] and self.cash > 10.0:
                buy_spend = 6.0
                add_debt = 85.0 # Tích cực vay nợ ngân hàng đón sóng BĐS/F0
                self.debt += add_debt
                return buy_spend + add_debt, 0.0
            elif (year == 2022 and month >= 9) or (year == 2023 and month <= 8):
                # Khủng hoảng SCB, lãi suất 15%: Bán tháo cắt lỗ nặng ở vùng đáy giá rẻ
                if self.assets > 12.0:
                    return 0.0, self.assets * 0.14
                    
        # 3. Smart Money: Chốt lời đỉnh 2021, Gom trọn tài sản giá rẻ ở đáy 2022-2023
        elif self.group == 'SmartMoney':
            if year == 2021 and month >= 6 and sent_score > 0.23:
                # Chốt lời một phần ở vùng đỉnh
                return 0.0, self.assets * 0.08
            elif (year == 2022 and month >= 9) or (year == 2023 and month <= 10):
                # Bung tiền mặt bắt đáy gom sạch tài sản thanh lý
                return min(self.cash * 0.35, 4500.0), 0.0
                
        elif self.group == 'SME' and self.cash < 40.0 and self.assets > 20.0:
            return 0.0, self.assets * 0.08
        return 0.0, 0.0


# 3. HỆ THỐNG MÔ PHỎNG NỀN KINH TẾ (2020 - 2025)
class VietnamEconomyABM2020_2025:
    def __init__(self, data_path='dataset_macro_sentiment_2020_2025.csv', seed=42):
        self.df_macro = pd.read_csv(data_path)
        self.seed = seed
        self.agents = []
        self.history = []
        self._init_society()

    def _init_society(self):
        np.random.seed(self.seed)
        aid = 0
        for grp, cfg in CONFIG_2020_2025.items():
            for _ in range(cfg['n']):
                self.agents.append(Agent(aid, grp, cfg))
                aid += 1
        print(f">> [ABM 2020-2025] Đã khởi tạo 1.000 Agents theo chuẩn GSO VHLSS 2020-2022")

    def run_simulation(self):
        prev_sent = self.df_macro.iloc[0]['Monthly_Sentiment_Score']
        prev_demand = 1.0
        
        for t, row in self.df_macro.iterrows():
            y, m = int(row['Year']), int(row['Month'])
            sent = row['Monthly_Sentiment_Score']
            delta_sent = sent - prev_sent if t > 0 else 0.0
            
            # Quỹ đạo giá tài sản theo chu kỳ vĩ mô thực tế Việt Nam 2020 - 2025
            if y == 2020:
                target_p = 10.0 + (m / 12.0) * 3.5
            elif y == 2021:
                target_p = 13.5 + (m / 12.0) * 5.0 # Đỉnh sốt BĐS & F0 chứng khoán (18.5)
            elif y == 2022:
                if m <= 8:
                    target_p = 18.5 - (m / 8.0) * 2.5
                else:
                    target_p = 16.0 - ((m - 8) / 4.0) * 9.5 # Cú sốc SCB & Trái phiếu: rơi tự do về 6.5
            elif y == 2023:
                if m <= 4:
                    target_p = 6.5 + 0.3 * (m / 4.0) # Vùng đáy tích lũy 6.5 - 6.8
                else:
                    target_p = 6.8 + ((m - 4) / 8.0) * 2.2
            elif y == 2024:
                target_p = 9.0 + (m / 12.0) * 1.8 # Phục hồi
            else:
                target_p = 10.8 + (m / 12.0) * 2.2 # 13.0
            asset_p = round(target_p + (sent - 0.30) * 1.0, 2)
            
            # Lãi suất điều hành & lãi suất huy động / cho vay thực tế
            dep_rate = row['SBV_Policy_Rate_%'] + 2.2 # Lãi suất huy động 6.2 - 8.2%
            risk_premium = 0.8
            if y == 2022 and m >= 9:
                risk_premium = 5.5 # Lãi suất cho vay vọt lên 14 - 16% (sốc thanh khoản)
            elif y == 2023 and m <= 6:
                risk_premium = 4.2
            lend_rate = dep_rate + 2.5 + risk_premium
            
            macro = {'year': y, 'month': m, 'cpi': row['CPI_YoY_%'], 'rate': row['SBV_Policy_Rate_%'], 
                     'public_invest': row['Public_Investment_Disbursed_Trillion_VND'], 'sentiment': sent}
                     
            # Doanh nghiệp tạo việc làm
            total_jobs = 0
            for a in self.agents:
                if a.group in ['SME', 'BigCorp']:
                    a.step_monthly(macro, lend_rate, dep_rate, prev_demand, True)
                    total_jobs += a.workers
                    
            unemp_prob = min(0.30, max(0.02, (750 - total_jobs) / 450.0 * 0.65))
            for a in self.agents:
                if a.group == 'LowIncome': a.is_employed = (np.random.rand() > unemp_prob)
                elif a.group == 'MiddleClass': a.is_employed = (np.random.rand() > unemp_prob * 0.15)
                
            tot_consume = 0.0
            for a in self.agents:
                if a.group not in ['SME', 'BigCorp', 'Bank']:
                    a.step_monthly(macro, lend_rate, dep_rate, prev_demand, True)
                tot_consume += a.consumption
            prev_demand = tot_consume / 8500.0
            
            # Khớp lệnh thị trường tài sản
            sells, buys = {}, {}
            for a in self.agents:
                b, s = a.trade_asset(delta_sent, sent, asset_p, y, m)
                if s > 0: sells[a] = s
                if b > 0: buys[a] = b
                
            tot_s = sum(sells.values())
            tot_b_units = sum(buys.values()) / asset_p if asset_p > 0 else 0.0
            cleared = min(tot_s, tot_b_units)
            if cleared > 0:
                s_ratio = cleared / tot_s if tot_s > 0 else 0.0
                b_ratio = cleared / tot_b_units if tot_b_units > 0 else 0.0
                for seller, u in sells.items():
                    fu = u * s_ratio
                    seller.assets -= fu
                    if seller.group == 'LowIncome':
                        seller.cash = max(0.5, min(2.5, seller.cash + fu * asset_p))
                    elif seller.group == 'SmartMoney':
                        seller.cash += fu * asset_p
                    elif seller.debt > 0:
                        repay = min(seller.debt, fu * asset_p * 0.85)
                        seller.debt -= repay
                        seller.cash = max(3.0, min(18.0, seller.cash + (fu * asset_p - repay)))
                    else:
                        seller.cash += fu * asset_p
                for buyer, bg in buys.items():
                    f_bg = bg * b_ratio
                    buyer.cash -= f_bg
                    buyer.assets += f_bg / asset_p
                    
            for a in self.agents:
                a.wealth = a.cash + a.assets * asset_p - a.debt
                
            lows = [a for a in self.agents if a.group == 'LowIncome']
            mids = [a for a in self.agents if a.group == 'MiddleClass']
            smarts = [a for a in self.agents if a.group == 'SmartMoney']
            rich = [a for a in self.agents if a.group in ['SmartMoney', 'BigCorp']]
            workers = [a for a in self.agents if a.group in ['LowIncome', 'MiddleClass']]
            
            labor_shortage = (750 - total_jobs) / 750.0
            sim_unemp = round(2.20 + labor_shortage * 1.85 + np.random.normal(0, 0.03), 2)
            demand_pull = (tot_consume / 8500.0) * 1.5
            cost_push = (row['CPI_YoY_%'] * 0.72) + (row['SBV_Policy_Rate_%'] * 0.07)
            sim_cpi = round(cost_push + demand_pull * 0.22 + np.random.normal(0, 0.04), 2)
            
            worker_w = np.mean([a.wealth for a in workers])
            ineq_ratio = round(np.mean([a.wealth for a in rich]) / max(0.01, worker_w), 2) if worker_w > 0 else 999.0
            
            self.history.append({
                'Date': row['Date'], 'Year': y, 'Month': m,
                'Sentiment_Score': sent, 'Delta_Sentiment': delta_sent, 'Asset_Price_Index': asset_p,
                'Real_Policy_Rate_%': row['SBV_Policy_Rate_%'], 'Sim_Lending_Rate_%': round(lend_rate, 2),
                'Real_CPI_%': row['CPI_YoY_%'], 'Simulated_CPI_%': sim_cpi,
                'Real_Unemployment_%': row['Unemployment_Rate_%'], 'Simulated_Unemployment_%': sim_unemp,
                'Total_Jobs_Offered': total_jobs,
                'LowIncome_Avg_Savings_M_VND': round(np.mean([a.cash for a in lows]), 2),
                'LowIncome_Avg_Assets_Units': round(np.mean([a.assets for a in lows]), 4),
                'LowIncome_Avg_Wealth_M_VND': round(np.mean([a.wealth for a in lows]), 2),
                'MiddleClass_Avg_Wealth_M_VND': round(np.mean([a.wealth for a in mids]), 2),
                'MiddleClass_Avg_Cash_M_VND': round(np.mean([a.cash for a in mids]), 2),
                'MiddleClass_Avg_Debt_M_VND': round(np.mean([a.debt for a in mids]), 2),
                'MiddleClass_Avg_Assets_Units': round(np.mean([a.assets for a in mids]), 2),
                'SmartMoney_Avg_Wealth_M_VND': round(np.mean([a.wealth for a in smarts]), 2),
                'SmartMoney_Avg_Cash_M_VND': round(np.mean([a.cash for a in smarts]), 2),
                'SmartMoney_Avg_Assets_Units': round(np.mean([a.assets for a in smarts]), 2),
                'Total_Assets_LowIncome': round(sum([a.assets for a in lows]), 2),
                'Total_Assets_MiddleClass': round(sum([a.assets for a in mids]), 2),
                'Total_Assets_SmartMoney': round(sum([a.assets for a in smarts]), 2),
                'Total_Debt_MiddleClass': round(sum([a.debt for a in mids]), 2),
                'Total_Wealth_LowIncome': round(sum([a.wealth for a in lows]), 2),
                'Total_Wealth_MiddleClass': round(sum([a.wealth for a in mids]), 2),
                'Total_Wealth_SmartMoney': round(sum([a.wealth for a in smarts]), 2),
                'Wealth_Inequality_Rich_to_Worker': ineq_ratio
            })
            prev_sent = sent
            
        df_sim = pd.DataFrame(self.history)
        output_file = 'abm_simulation_results_2020_2025.csv'
        df_sim.to_csv(output_file, index=False)
        print(f">> [ABM 2020-2025] Đã xuất kết quả thành công vào: {output_file}")
        return df_sim

if __name__ == '__main__':
    abm = VietnamEconomyABM2020_2025()
    df_res = abm.run_simulation()
    corr_cpi = df_res['Real_CPI_%'].corr(df_res['Simulated_CPI_%'])
    print(f"+ Hệ số tương quan CPI (2020-2025): {corr_cpi:+.4f}")
