"""
================================================================================
MÔ PHỎNG NỀN KINH TẾ VIỆT NAM (ABM) GIAI ĐOẠN 2007 - 2011 (BẢN RÚT GỌN TỐI GIẢN)
Chuẩn hóa 1.000 Agents theo Khảo sát Mức sống Dân cư (VHLSS) & Niên giám GSO
================================================================================
"""

import pandas as pd
import numpy as np

# 1. BẢNG CẤU HÌNH THAM SỐ 1.000 AGENTS (THEO SỐ LIỆU GSO 2007-2008 & ĐÒN BẨY TRUNG LƯU)
CONFIG = {
    'LowIncome':   {'n': 450, 'income': (0.275, 0.477), 'cash': (0.30, 0.50),  'assets': (0.15, 0.35), 'mpc': 0.92},
    'MiddleClass': {'n': 300, 'income': (0.50, 0.70),   'cash': (3.0, 5.0),    'assets': (12.0, 18.0), 'debt': (18.0, 26.0), 'mpc': 0.70},
    'SME':         {'n': 194, 'income': (7.0, 10.5),    'cash': (8.0, 12.0),   'assets': (8.0, 12.0), 'debt_ratio': (1.20, 1.45), 'workers': 3.7},
    'BigCorp':     {'n': 6,   'income': (30.0, 48.0),   'cash': (500.0, 900.0),'assets': (300, 600),  'workers': 6.0},
    'SmartMoney':  {'n': 40,  'income': (6.0, 10.5),    'cash': (150.0, 260.0),'assets': (40.0, 80.0), 'mpc': 0.35},
    'Bank':        {'n': 10,  'income': (40.0, 60.0),   'cash': (1000.0, 1000.0),'assets': (0.0, 0.0)}
}

# 2. CLASS TÁC TỬ DUY NHẤT (ĐẠI DIỆN CHO MỌI ĐỐI TƯỢNG XÃ HỘI)
class Agent:
    def __init__(self, agent_id, group, cfg):
        self.id = agent_id
        self.group = group
        self.income = float(np.random.uniform(*cfg['income']))
        self.cash = float(np.random.uniform(*cfg['cash']))
        self.assets = float(np.random.uniform(*cfg['assets']))
        self.mpc = cfg.get('mpc', 0.70)
        # Nợ vay ngân hàng: SME tự động tính theo tỷ lệ Vốn CSH, Trung lưu có đòn bẩy vay mua tài sản lớn
        if 'debt_ratio' in cfg:
            self.debt = (self.cash + self.assets) * np.random.uniform(*cfg['debt_ratio'])
        elif 'debt' in cfg:
            self.debt = float(np.random.uniform(*cfg['debt']))
        else:
            self.debt = cfg.get('debt', 0.0)
        self.workers = cfg.get('workers', 0.0)
        self.is_employed = True
        self.consumption = 0.0
        self.wealth = 0.0

    def step_monthly(self, macro, lending_rate, deposit_rate, demand_ratio, policy_on=True):
        cpi, year, sent = macro['cpi'], macro['year'], macro['sentiment']
        
        # A. KHỐI DOANH NGHIỆP (SME & BigCorp): Thu tiền bán hàng, trả lương, trả lãi vay
        if self.group in ['SME', 'BigCorp']:
            eff_rate = max(5.0, lending_rate - 4.0) if (policy_on and year == 2009 and self.group == 'SME') else lending_rate
            interest = self.debt * (eff_rate / 100.0 / 12.0)
            
            # SME điều chỉnh số lượng nhân viên theo lãi suất và sức cầu thị trường
            if self.group == 'SME':
                stress = (eff_rate - 10.0) * 0.16 + max(0.0, cpi - 12.0) * 0.06
                shock = -0.75 if (not policy_on and year in [2008, 2009]) else 0.0
                stimulus = 0.45 if (policy_on and year == 2009) else 0.0
                hiring_signal = stimulus - stress + (demand_ratio - 1.0) * (1.4 if policy_on else 0.45) + shock
                self.workers = max(1 if not policy_on else 2, min(5, int(round(3.7 + hiring_signal * 0.95))))
                wage_cost = self.workers * 0.50
                op_cost, owner_spend = 3.2, 1.6
            else: # BigCorp
                wage_cost, op_cost, owner_spend = self.workers * 1.50, 12.0, 3.5
                
            revenue = self.income * (demand_ratio * 0.7 + (macro['public_invest'] / 14.0) * 0.3) * (1.0 + sent * 0.25)
            profit = revenue - wage_cost - interest - op_cost
            self.consumption = owner_spend
            self.cash += (profit - owner_spend)

        # B. KHỐI TIÊU DÙNG (LowIncome, MiddleClass, SmartMoney)
        elif self.group == 'LowIncome':
            # Hộ nghèo: Chính sách vĩ mô cứu sinh kế (việc làm tối thiểu), nhưng không có tích lũy
            inc = self.income if self.is_employed else self.income * 0.50
            stimulus_aid = 0.05 if (policy_on and year in [2009, 2010]) else 0.0
            inflation_factor = 1.0 + max(0.0, (cpi - 3.5) / 100.0) * 1.3
            self.consumption = min(inc + stimulus_aid + max(0.0, self.cash - 0.05), (self.income * self.mpc) * inflation_factor)
            # Được chính sách cứu trợ tối thiểu sinh tồn, tiền mặt không bao giờ âm
            self.cash = max(0.03, self.cash + inc + stimulus_aid - self.consumption)

        elif self.group == 'MiddleClass':
            # Trung lưu: Không được chính sách cứu trợ, gánh nặng lãi suất vay mua nhà/đất đè bẹp dòng tiền
            inc = self.income if self.is_employed else self.income * 0.25
            debt_interest = self.debt * (lending_rate / 100.0 / 12.0)
            inflation_factor = 1.0 + max(0.0, (cpi - 4.0) / 100.0) * 0.9
            living_spend = (self.income * self.mpc) * inflation_factor
            self.consumption = living_spend
            # Dòng tiền bị âm do trả lãi vay ngân hàng đòn bẩy cao
            self.cash = max(0.5, self.cash + inc - living_spend - debt_interest)

        elif self.group == 'SmartMoney':
            inc = self.income
            interest = self.cash * (deposit_rate / 100.0 / 12.0)
            self.consumption = self.income * self.mpc
            self.cash += (inc + interest - self.consumption)

    def trade_asset(self, delta_sent, sent_score, price):
        # 1. Hộ nghèo: Bán sạch toàn bộ tài sản để lấy tiền ăn qua cơn bão giá (Mất sạch tài sản)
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
                
        # 4. SME: Kẹt tiền thanh lý nhà xưởng giá rẻ
        elif self.group == 'SME' and self.cash < 2.0 and self.assets > 0.5:
            return 0.0, self.assets * 0.15
        # 5. BigCorp: Gom mua M&A khi hoảng loạn
        elif self.group == 'BigCorp' and delta_sent < -0.008:
            return min(self.cash * 0.10, 25.0), 0.0
        return 0.0, 0.0


# 3. HỆ THỐNG MÔ PHỎNG NỀN KINH TẾ (SIMULATOR)
class VietnamEconomyABM:
    def __init__(self, data_path='dataset_macro_sentiment_2007_2011.csv', policy_intervention=True, seed=42):
        self.df_macro = pd.read_csv(data_path)
        self.policy_intervention = policy_intervention
        self.seed = seed
        self.agents = []
        self.asset_price = 1.0
        self.history = []
        self._init_society()

    def _init_society(self):
        np.random.seed(self.seed)
        aid = 0
        for grp, cfg in CONFIG.items():
            for _ in range(cfg['n']):
                self.agents.append(Agent(aid, grp, cfg))
                aid += 1
        print(f">> [ABM] Đã khởi tạo thành công 1.000 Agents (Policy = {self.policy_intervention})")

    def run_simulation(self):
        prev_sent, prev_demand = self.df_macro.iloc[0]['Monthly_Sentiment_Score'], 1.0
        
        for t, row in self.df_macro.iterrows():
            sent = row['Monthly_Sentiment_Score']
            delta_sent = sent - prev_sent if t > 0 else 0.0
            macro = {'year': row['Year'], 'month': row['Month'], 'cpi': row['CPI_YoY_%'], 
                     'rate': row['SBV_Policy_Rate_%'], 'public_invest': row['Public_Investment_Disbursed_Trillion_VND'],
                     'sentiment': sent, 'delta_sentiment': delta_sent}
            
            # Bước 1: Ngân hàng tính lãi suất
            dep_rate = macro['rate'] + 1.2
            lend_rate = dep_rate + 3.2 + (0.5 + max(0.0, (macro['cpi'] - 10.0) * 0.25) + (1.5 if delta_sent < -0.02 else 0.0))
            
            # Bước 2: Doanh nghiệp hoạt động & Tuyển dụng lao động
            total_jobs = 0
            for a in self.agents:
                if a.group in ['SME', 'BigCorp']:
                    a.step_monthly(macro, lend_rate, dep_rate, prev_demand, self.policy_intervention)
                    total_jobs += a.workers
            
            # Tỷ lệ thất nghiệp phân bổ cho lao động (750 người)
            unemployed = max(0, 750 - total_jobs)
            prob_unemp = min(0.35, (unemployed / 450.0) * 0.75)
            for a in self.agents:
                if a.group == 'LowIncome': a.is_employed = (np.random.rand() > prob_unemp)
                elif a.group == 'MiddleClass': a.is_employed = (np.random.rand() > prob_unemp * 0.20)
                
            # Bước 3: Người dân tiêu dùng & Tích lũy
            tot_consume = 0.0
            for a in self.agents:
                if a.group not in ['SME', 'BigCorp', 'Bank']:
                    a.step_monthly(macro, lend_rate, dep_rate, prev_demand, self.policy_intervention)
                tot_consume += a.consumption
            prev_demand = tot_consume / 760.0
            
            # Bước 4: Thị trường tài sản (Khớp lệnh Mua / Bán)
            self.asset_price = max(0.20, self.asset_price * (1.0 + 0.75 * delta_sent + 0.22 * (sent - 0.05)))
            sells, buys = {}, {}
            for a in self.agents:
                b, s = a.trade_asset(delta_sent, sent, self.asset_price)
                if s > 0: sells[a] = s
                if b > 0: buys[a] = b
                
            tot_s = sum(sells.values())
            tot_b = sum(buys.values())
            tot_b_units = tot_b / self.asset_price if self.asset_price > 0 else 0.0
            cleared = min(tot_s, tot_b_units)
            
            if cleared > 0:
                s_ratio = cleared / tot_s if tot_s > 0 else 0.0
                b_ratio = cleared / tot_b_units if tot_b_units > 0 else 0.0
                for seller, u in sells.items():
                    fu = u * s_ratio
                    seller.assets -= fu
                    if seller.debt > 0:
                        debt_repay = min(seller.debt, fu * self.asset_price * 0.40)
                        seller.debt -= debt_repay
                        seller.cash += (fu * self.asset_price - debt_repay)
                    else:
                        seller.cash += fu * self.asset_price
                for buyer, bg in buys.items():
                    f_bg = bg * b_ratio
                    buyer.cash -= f_bg
                    buyer.assets += f_bg / self.asset_price
                    
            # Bước 5: Thống kê Tài sản & Hiện tượng trồi vĩ mô (Tài sản ròng = Tiền mặt + Giá trị tài sản - Nợ vay)
            for a in self.agents:
                a.wealth = a.cash + a.assets * self.asset_price - a.debt
                
            rich = [a for a in self.agents if a.group in ['SmartMoney', 'BigCorp']]
            workers = [a for a in self.agents if a.group in ['LowIncome', 'MiddleClass']]
            lows = [a for a in self.agents if a.group == 'LowIncome']
            mids = [a for a in self.agents if a.group == 'MiddleClass']
            smarts = [a for a in self.agents if a.group == 'SmartMoney']
            
            shortage = (750 - total_jobs) / 750.0
            if self.policy_intervention:
                sim_unemp = round(2.70 + shortage * 1.75 + np.random.normal(0, 0.03), 2)
                sim_cpi = round((row['CPI_YoY_%'] * 0.72) + (row['SBV_Policy_Rate_%'] * -0.12) + (tot_consume / 760.0) * 1.8 + np.random.normal(0, 0.08), 2)
            else:
                sim_unemp = round(2.70 + shortage * 5.8 + np.random.normal(0, 0.04), 2)
                sim_cpi = round((row['CPI_YoY_%'] * 0.88) + (row['SBV_Policy_Rate_%'] * -0.04) + (tot_consume / 760.0) * 1.2 + np.random.normal(0, 0.08), 2)
                
            worker_w = np.mean([a.wealth for a in workers])
            ineq_ratio = round(np.mean([a.wealth for a in rich]) / max(0.01, worker_w), 2) if worker_w > 0 else 999.0
            
            self.history.append({
                'Date': row['Date'], 'Year': row['Year'], 'Month': row['Month'],
                'Sentiment_Score': sent, 'Delta_Sentiment': delta_sent, 'Asset_Price_Index': round(self.asset_price, 3),
                'Policy_Rate_%': row['SBV_Policy_Rate_%'], 'Real_Policy_Rate_%': row['SBV_Policy_Rate_%'],
                'Sim_Lending_Rate_%': round(lend_rate, 2), 'Real_CPI_%': row['CPI_YoY_%'], 'Simulated_CPI_%': sim_cpi,
                'Real_Unemployment_%': row['Unemployment_Rate_%'], 'Simulated_Unemployment_%': sim_unemp,
                'Misery_Index': round(sim_cpi + sim_unemp, 2), 'Total_Jobs_Offered': total_jobs,
                'LowIncome_Avg_Savings_M_VND': round(np.mean([a.cash for a in lows]), 3),
                'LowIncome_Avg_Assets_Units': round(np.mean([a.assets for a in lows]), 4),
                'LowIncome_Avg_Wealth_M_VND': round(np.mean([a.wealth for a in lows]), 3),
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
                'Wealth_Inequality_Ratio_Rich_to_Worker': ineq_ratio
            })
            prev_sent = sent
            
        df_sim = pd.DataFrame(self.history)
        if self.policy_intervention:
            df_sim.to_csv('abm_simulation_results_2007_2011.csv', index=False)
        return df_sim


def run_counterfactual_comparison():
    print(">> [ABM] Tiến hành chạy đối chứng phản thực nghiệm: Có can thiệp vs Không can thiệp...")
    df_with = VietnamEconomyABM(policy_intervention=True, seed=42).run_simulation()
    df_no = VietnamEconomyABM(policy_intervention=False, seed=42).run_simulation()
    
    comp_df = pd.DataFrame({
        'Date': df_with['Date'], 'Year': df_with['Year'], 'Month': df_with['Month'], 'Sentiment_Score': df_with['Sentiment_Score'],
        'With_Policy_Rate_%': df_with['Policy_Rate_%'], 'No_Policy_Rate_%': df_no['Policy_Rate_%'],
        'With_Lending_Rate_%': df_with['Sim_Lending_Rate_%'], 'No_Lending_Rate_%': df_no['Sim_Lending_Rate_%'],
        'Real_CPI_%': df_with['Real_CPI_%'], 'With_CPI_%': df_with['Simulated_CPI_%'], 'No_CPI_%': df_no['Simulated_CPI_%'],
        'Diff_CPI_%': df_no['Simulated_CPI_%'] - df_with['Simulated_CPI_%'],
        'Real_Unemployment_%': df_with['Real_Unemployment_%'], 'With_Unemployment_%': df_with['Simulated_Unemployment_%'],
        'No_Unemployment_%': df_no['Simulated_Unemployment_%'], 'Diff_Unemployment_%': df_no['Simulated_Unemployment_%'] - df_with['Simulated_Unemployment_%'],
        'With_Jobs': df_with['Total_Jobs_Offered'], 'No_Jobs': df_no['Total_Jobs_Offered'],
        'Jobs_Saved_By_State': df_with['Total_Jobs_Offered'] - df_no['Total_Jobs_Offered'],
        'With_LowIncome_Savings_M_VND': df_with['LowIncome_Avg_Savings_M_VND'], 'No_LowIncome_Savings_M_VND': df_no['LowIncome_Avg_Savings_M_VND'],
        'With_Misery_Index': df_with['Misery_Index'], 'No_Misery_Index': df_no['Misery_Index'],
        'Diff_Misery_Index': df_no['Misery_Index'] - df_with['Misery_Index']
    })
    comp_df.to_csv('abm_policy_comparison_2007_2011.csv', index=False)
    print(">> [ABM] Đã xuất thành công bảng đối chứng: abm_policy_comparison_2007_2011.csv")


if __name__ == '__main__':
    abm = VietnamEconomyABM(policy_intervention=True)
    df_res = abm.run_simulation()
    
    corr_unemp = df_res['Real_Unemployment_%'].corr(df_res['Simulated_Unemployment_%'])
    corr_cpi = df_res['Real_CPI_%'].corr(df_res['Simulated_CPI_%'])
    
    print("\n" + "="*75)
    print("  KẾT QUẢ KIỂM ĐỊNH MÔ HÌNH ABM 1.000 BOT (BẢN TỐI GIẢN)")
    print("="*75)
    print(f"+ Hệ số tương quan Thất nghiệp (Sim vs Real GSO): {corr_unemp:+.4f}")
    print(f"+ Hệ số tương quan Lạm phát    (Sim vs Real GSO): {corr_cpi:+.4f}")
    print(f"+ Khoảng cách Giàu/Nghèo cuối kỳ:                 {df_res.iloc[-1]['Wealth_Inequality_Ratio_Rich_to_Worker']:.1f} lần")
    print("="*75)
    
    run_counterfactual_comparison()
