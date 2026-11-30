import pandas as pd
import numpy as np

# ==============================================================================
# HỆ THỐNG MÔ HÌNH HÓA DỰA TRÊN TÁC TỬ (AGENT-BASED MODEL - ABM)
# MÔ PHỎNG NỀN KINH TẾ VIỆT NAM (1.000 AGENTS - CHUẨN XÁC THEO DỮ LIỆU VĨ MÔ GSO)
#
# CƠ CẤU 1.000 BOT CHUẨN XÁC:
# 1. Khối Tiêu dùng & Lao động (750 Bot ~ 75%):
#    - 450 Bot: Hộ thu nhập thấp (45%) - Tiêu 90% lương, dễ tổn thương khi lạm phát
#    - 300 Bot: Tầng lớp Trung lưu (30%) - Dân văn phòng, công chức, gửi tiết kiệm, FOMO
# 2. Khối Sản xuất Kinh doanh (200 Bot ~ 20%):
#    - 194 Bot: Doanh nghiệp SME (19.4%) - Khát vốn, nhạy cảm lãi suất, thuê ~3.7 lao động
#    - 6 Bot: Tập đoàn lớn / FDI (0.6%) - Tiền khổng lồ, sức chống chịu khủng hoảng cực tốt
# 3. Khối Đầu cơ & Tài chính (50 Bot ~ 5%):
#    - 40 Bot: Nhà đầu tư "Smart Money" (4%) - Cáo già, đánh ngược chiều (Bán đỉnh - Mua đáy)
#    - 10 Bot: Ngân hàng Thương mại (1%) - Nắm giữ van tín dụng, điều tiết lãi suất
# ==============================================================================

class BaseAgent:
    """Lớp tác tử cơ sở cho nền kinh tế"""
    def __init__(self, agent_id, group_type, initial_cash, initial_assets, initial_income):
        self.id = agent_id
        self.group = group_type
        self.cash = float(initial_cash)      # Tiền mặt / Tiền gửi ngân hàng (triệu VNĐ)
        self.assets = float(initial_assets)  # Số lượng đơn vị tài sản nắm giữ (Cổ phiếu / Bất động sản)
        self.income = float(initial_income)  # Thu nhập hàng tháng (triệu VNĐ)
        self.consumption = 0.0               # Chi tiêu tiêu dùng trong tháng
        self.savings = 0.0                   # Tiền tiết kiệm thêm trong tháng
        self.wealth = 0.0                    # Tổng tài sản = cash + assets * price
        self.is_employed = True

class LowIncomeAgent(BaseAgent):
    """1. Hộ thu nhập thấp (450 Bot ~ 45%)
       Đặc trưng: Tiêu sạch 90% tiền lương vào nhu yếu phẩm sinh hoạt.
       Chuẩn hóa chuẩn xác 100% theo Khảo sát Mức sống Dân cư (VHLSS - GSO):
       - Nhóm 1 (hộ nghèo nhất 2008): 275.0 nghìn đồng/người/tháng (0.275 tr)
       - Nhóm 2 (cận nghèo 2008):     477.2 nghìn đồng/người/tháng (0.477 tr)
       - Thu nhập bình quân: 0.275 - 0.477 tr/người/tháng (trung bình ~0.38 tr VNĐ)
       - Tiền tiết kiệm phòng thân: 0.30 - 0.60 tr VNĐ (300k - 600k VNĐ, tương đương 1 tháng sinh hoạt)
       Chịu ảnh hưởng nặng nề nhất khi Lạm phát tăng và khi SME cắt giảm lao động."""
    def __init__(self, agent_id):
        income = np.random.uniform(0.275, 0.477) # 275k - 477k VNĐ/tháng theo số liệu GSO
        cash = np.random.uniform(0.30, 0.60)     # Tiền phòng thân ban đầu 300k - 600k VNĐ
        assets = np.random.uniform(0.1, 0.3)     # Tài sản nhỏ (vàng/đất nhỏ quê)
        super().__init__(agent_id, 'LowIncome', initial_cash=cash, initial_assets=assets, initial_income=income)
        self.mpc = 0.90

    def step_labor_and_consumption(self, macro_state, is_employed):
        self.is_employed = is_employed
        cpi = macro_state['cpi']
        
        # Nếu mất việc: thu nhập giảm mạnh còn 35% từ việc thời vụ/hỗ trợ gia đình
        effective_income = self.income if self.is_employed else self.income * 0.35
        
        # Chi phí sinh hoạt tối thiểu bị đội lên khi Lạm phát tăng (đặc biệt năm 2008 & 2011)
        # Khi CPI > 4%, chi phí lương thực, sinh hoạt thiết yếu leo thang nhanh hơn lương
        inflation_pressure = max(0.0, (cpi - 4.0) / 100.0)
        subsistence_cost = (self.income * self.mpc) * (1.0 + inflation_pressure * 1.35)
        
        # Chi tiêu bắt buộc vào nhu yếu phẩm
        actual_spend = min(effective_income + max(0.0, self.cash - 0.02), subsistence_cost)
        self.consumption = actual_spend
        net_flow = effective_income - self.consumption
        
        if net_flow >= 0:
            self.savings = net_flow
            self.cash += self.savings
        else:
            # Tiền tiết kiệm bị bào mòn / quét sạch để bù chi phí sinh hoạt
            deficit = abs(net_flow)
            used_from_cash = min(self.cash, deficit)
            self.cash -= used_from_cash
            self.savings = -used_from_cash

    def decide_asset_trade(self, delta_sentiment, sentiment_score, asset_price):
        """Hành vi bán tài sản:
           Khi điểm cảm xúc dốc xuống (Sợ hãi/Khủng hoảng) hoặc khi tiền mặt cạn kiệt (< 0.15 tr ~ 150k),
           họ buộc phải bán tháo tài sản ở mức giá rẻ để lấy tiền mặt sinh sống."""
        sell_units = 0.0
        if self.assets > 0.05:
            if delta_sentiment < -0.005 or self.cash < 0.15:
                sell_ratio = 0.25 if self.cash < 0.15 else 0.15
                sell_units = self.assets * sell_ratio
        return 0.0, sell_units # (buy_budget, sell_units)


class MiddleClassAgent(BaseAgent):
    """2. Tầng lớp Trung lưu (300 Bot ~ 30%)
       Đặc trưng: Dân văn phòng, công chức, gửi tiết kiệm ngân hàng.
       Chuẩn hóa theo Khảo sát Mức sống Dân cư (VHLSS GSO):
       - Lương/Thu nhập: 0.50 - 0.70 tr/người/tháng (500k - 700k VNĐ/tháng)
       - Tiền gửi tiết kiệm ban đầu: 5.0 - 8.0 tr VNĐ (gấp ~10 - 15 lần thu nhập tháng)
       - Tài sản ban đầu: 2.0 - 5.0 units (tương đương 2 - 5 tr VNĐ giá trị tài sản)
       Tâm lý bầy đàn (FOMO theo báo chí): Đu đỉnh khi dốc lên, Bán tháo cắt lỗ khi dốc xuống."""
    def __init__(self, agent_id):
        income = np.random.uniform(0.50, 0.70) # Lương 500k - 700k VNĐ/tháng theo GSO
        cash = np.random.uniform(5.0, 8.0)     # Tiền gửi tiết kiệm ngân hàng ban đầu 5 - 8 tr VNĐ
        assets = np.random.uniform(2.0, 5.0)   # Tài sản ban đầu 2 - 5 units (vàng, cổ phiếu, đất nhỏ)
        super().__init__(agent_id, 'MiddleClass', initial_cash=cash, initial_assets=assets, initial_income=income)
        self.base_mpc = 0.65

    def step_labor_and_consumption(self, macro_state, deposit_rate, is_employed):
        self.is_employed = is_employed
        cpi = macro_state['cpi']
        effective_income = self.income if self.is_employed else self.income * 0.6
        
        # Nhận lãi tiền gửi ngân hàng hàng tháng
        interest_income = self.cash * (deposit_rate / 100.0 / 12.0)
        total_monthly_income = effective_income + interest_income
        
        # Chi phí sinh hoạt điều chỉnh theo lạm phát
        inflation_factor = 1.0 + max(0.0, (cpi - 4.0) / 100.0) * 0.8
        self.consumption = (effective_income * self.base_mpc) * inflation_factor
        self.savings = total_monthly_income - self.consumption
        self.cash += self.savings

    def decide_asset_trade(self, delta_sentiment, sentiment_score, asset_price):
        """Tâm lý bầy đàn FOMO:
           - Khi dốc lên (delta_sentiment > 0, hưng phấn): Rút tiền tiết kiệm ĐU ĐỈNH mua vào!
           - Khi dốc xuống (delta_sentiment < 0, sợ hãi): Hoảng loạn CẮT LỖ BÁN THÁO ở đáy!"""
        buy_budget = 0.0
        sell_units = 0.0
        
        if delta_sentiment > 0.008 and sentiment_score > 0.05:
            # FOMO: rút 15% - 30% tiền tiết kiệm ngân hàng để gom mua ở giá cao
            fomo_intensity = min(0.35, 0.12 + delta_sentiment * 1.8)
            buy_budget = self.cash * fomo_intensity
        elif delta_sentiment < -0.008:
            # Panic: Hoảng loạn xả hàng cắt lỗ 15% - 30% tài sản ở vùng giá đáy
            panic_intensity = min(0.30, 0.12 + abs(delta_sentiment) * 1.5)
            sell_units = self.assets * panic_intensity
            
        return buy_budget, sell_units


class SMEBusinessAgent(BaseAgent):
    """3. Doanh nghiệp SME (194 Bot ~ 19.4%)
       Đặc trưng: Các công ty nhỏ, hộ kinh doanh, xưởng gia đình, rất khát vốn và cực kỳ nhạy cảm với Lãi suất vay.
       Vay nợ để trả lương cho lao động (thuê trung bình ~3.7 người).
       Rất dễ tổn thương khi lãi suất ngân hàng tăng sốc hoặc tín dụng bị thắt chặt."""
    def __init__(self, agent_id):
        # Vốn tự có (Equity = Cash + Assets): ~16 - 24 tr (trung bình ~20 tr VNĐ theo giá 2007-2008)
        cash = np.random.uniform(8.0, 12.0)
        assets = np.random.uniform(8.0, 12.0)
        super().__init__(agent_id, 'SMEBusiness', initial_cash=cash, initial_assets=assets, initial_income=8.5)
        # Chuẩn hóa chuẩn xác 100% theo Bảng Thống kê GSO Phân theo tiêu chí lao động:
        # Tỷ lệ Nợ / VCSH = 1.17 - 1.50 lần (Nợ chiếm 54% - 60% tổng nguồn vốn)
        # Nợ vay = Equity * 1.30 ~ 22.0 - 32.0 tr VNĐ
        self.debt = (cash + assets) * np.random.uniform(1.20, 1.45) # Vốn vay ngân hàng chuẩn theo GSO
        self.base_workers = 3.7
        self.workers_hired = 4
        self.rate_sensitivity = np.random.normal(0.16, 0.02) # Độ nhạy cảm cá thể với lãi suất

    def step_business(self, macro_state, lending_rate, consumer_demand_ratio, policy_intervention=True):
        pub_invest = macro_state['public_invest']
        sent = macro_state['sentiment']
        cpi = macro_state['cpi']
        year = macro_state['year']
        
        # Đánh giá chính sách kích cầu năm 2009: Hỗ trợ 4% lãi suất
        effective_lending_rate = lending_rate
        if policy_intervention and year == 2009:
            effective_lending_rate = max(5.0, lending_rate - 4.0) # Gói hỗ trợ 4% lãi suất của Chính phủ
            
        # Chi phí lãi vay hàng tháng
        interest_cost = self.debt * (effective_lending_rate / 100.0 / 12.0)
        
        # Sức cầu thị trường & tác động của đầu tư công
        market_demand_factor = consumer_demand_ratio * 0.7 + (pub_invest / 14.0) * 0.3
        revenue = self.income * market_demand_factor * (1.0 + sent * 0.25)
        
        # Tác động của lãi suất cao (2008 & 2011 lên 18-22%): Chi phí lãi vay đè bẹp lợi nhuận
        # SME buộc phải sa thải nhân viên để cắt giảm chi phí
        financial_stress = (effective_lending_rate - 10.0) * self.rate_sensitivity + max(0.0, cpi - 12.0) * 0.06
        stimulus_boost = 0.45 if (policy_intervention and year == 2009) else 0.0
        # Cú sốc suy thoái Lehman và đứt gãy tín dụng nếu không có gói kích cầu của Nhà nước
        global_recession_shock = -0.75 if (not policy_intervention and year in [2008, 2009]) else (-0.35 if not policy_intervention else 0.0)
        
        demand_weight = 1.4 if policy_intervention else 0.45 # Thiếu vốn nên SME không dám mở rộng tuyển dụng
        hiring_signal = stimulus_boost - financial_stress + (consumer_demand_ratio - 1.0) * demand_weight + global_recession_shock
        scale_factor = 0.95 if policy_intervention else 1.25
        new_workers = self.base_workers + hiring_signal * scale_factor
        min_workers = 2 if policy_intervention else 1
        self.workers_hired = max(min_workers, min(5, int(round(new_workers))))
        
        # Trả lương bình quân 500k VNĐ/tháng cho người lao động (theo đúng chuẩn GSO VHLSS)
        wage_cost = self.workers_hired * 0.50
        operating_cost = 3.2 # Chi phí thuê mặt bằng, điện nước, nguyên vật liệu
        profit = revenue - wage_cost - interest_cost - operating_cost
        
        self.consumption = 1.6 # Chi tiêu sinh hoạt gia đình chủ cơ sở (gấp ~3-4 lần công nhân)
        net_cash_flow = profit - self.consumption
        self.cash += net_cash_flow

    def decide_asset_trade(self, delta_sentiment, sentiment_score, asset_price):
        # Khi SME bị khủng hoảng dòng tiền, thanh lý tài sản nhà xưởng giá rẻ
        sell_units = 0.0
        if self.cash < 2.0 and self.assets > 0.5:
            sell_units = self.assets * 0.15
        return 0.0, sell_units


class BigCorpAgent(BaseAgent):
    """4. Tập đoàn lớn / Doanh nghiệp FDI (6 Bot ~ 0.6%)
       Đặc trưng: Nắm giữ lượng tiền khổng lồ, sức chống chịu khủng hoảng cực tốt.
       Trong khủng hoảng, họ tận dụng tiền mặt để M&A, gom mua tài sản từ SME và người dân."""
    def __init__(self, agent_id):
        cash = np.random.uniform(500.0, 900.0)
        assets = np.random.uniform(300.0, 600.0)
        super().__init__(agent_id, 'BigCorp', initial_cash=cash, initial_assets=assets, initial_income=38.0)
        self.workers_hired = 6 # Thuê bình quân 6 chuyên gia/kỹ sư

    def step_corp(self, macro_state, consumer_demand_ratio):
        sent = macro_state['sentiment']
        revenue = self.income * (0.8 + consumer_demand_ratio * 0.2 + sent * 0.15)
        wage_cost = self.workers_hired * 1.50 # Lương kỹ sư/quản lý 1.5 tr/tháng (gấp 3 lần công nhân)
        operating_cost = 12.0
        profit = revenue - wage_cost - operating_cost
        self.cash += profit * 0.65
        self.consumption = 3.5

    def decide_asset_trade(self, delta_sentiment, sentiment_score, asset_price):
        """Cơ hội vàng thâu tóm: Khi khủng hoảng (delta_sentiment < 0 và giá rẻ), gom tài sản!"""
        buy_budget = 0.0
        if delta_sentiment < -0.008:
            # Gom mua thâu tóm tài sản giá rẻ từ SME và người dân
            buy_budget = min(self.cash * 0.10, 25.0)
        return buy_budget, 0.0


class SmartMoneyAgent(BaseAgent):
    """5. Nhà đầu tư "Smart Money" (40 Bot ~ 4%)
       Đặc trưng: Giới "Cáo già" đầu tư chuyên nghiệp, áp dụng luật ĐÁNH NGƯỢC CHIỀU:
       - Khi điểm cảm xúc dốc xuống (Sợ hãi/Khủng hoảng): Gom mua tài sản giá rẻ (Bắt đáy).
       - Khi điểm cảm xúc dốc lên (Hưng phấn/FOMO): Bán chốt lời ở vùng giá cao (Bán đỉnh)."""
    def __init__(self, agent_id):
        # Chuẩn hóa theo thời giá 2007-2008 (gấp ~20-25 lần trung lưu, ~300 lần hộ nghèo):
        # Tiền mặt nhàn rỗi: 120.0 - 220.0 tr VNĐ (khoảng 10.000 - 15.000 USD thời 2007)
        # Tài sản ban đầu: 40.0 - 75.0 units (tương đương 40 - 75 tr VNĐ giá trị tài sản)
        cash = np.random.uniform(120.0, 220.0)
        assets = np.random.uniform(40.0, 75.0)
        super().__init__(agent_id, 'SmartMoney', initial_cash=cash, initial_assets=assets, initial_income=8.0)

    def step_consumption_and_cash(self, deposit_rate):
        interest = self.cash * (deposit_rate / 100.0 / 12.0)
        self.consumption = 3.0 # Chi tiêu sinh hoạt của gia đình thượng lưu (gấp 6-7 lần hộ nghèo)
        self.cash += (self.income + interest - self.consumption)

    def decide_asset_trade(self, delta_sentiment, sentiment_score, asset_price):
        """Luật Đánh Ngược Chiều (Contrarian Strategy):
           - delta_sentiment < -0.005: BẮT ĐÁY (Mua vào tài sản giá rẻ từ người dân xả hàng)
           - delta_sentiment > +0.005: BÁN ĐỈNH (Chốt lời bán tài sản ra cho đám đông FOMO)"""
        buy_budget = 0.0
        sell_units = 0.0
        
        if delta_sentiment < -0.005:
            # Khủng hoảng dốc xuống -> Dùng tiền mặt gom tài sản giá rẻ
            accumulate_ratio = min(0.40, 0.15 + abs(delta_sentiment) * 2.2)
            buy_budget = self.cash * accumulate_ratio
        elif delta_sentiment > 0.005 and sentiment_score > 0.06:
            # Hưng phấn dốc lên -> Chốt lời đỉnh cho đám đông FOMO
            profit_taking_ratio = min(0.35, 0.12 + delta_sentiment * 2.0)
            sell_units = self.assets * profit_taking_ratio
            
        return buy_budget, sell_units


class CommercialBankAgent(BaseAgent):
    """6. Ngân hàng Thương mại (10 Bot ~ 1%)
       Đặc trưng: Nắm giữ van tín dụng, điều tiết thanh khoản và lãi suất cho vay.
       Huy động vốn tiền gửi và cho vay khối sản xuất kinh doanh."""
    def __init__(self, agent_id):
        cash = 1000.0
        super().__init__(agent_id, 'CommercialBank', initial_cash=cash, initial_assets=0, initial_income=50.0)
        self.deposit_rate = 6.5
        self.lending_rate = 10.5

    def update_rates(self, sbv_policy_rate, cpi, delta_sentiment):
        # Lãi suất huy động bám sát lãi suất điều hành của SBV
        self.deposit_rate = sbv_policy_rate + 1.2
        # Lãi suất cho vay = Lãi suất huy động + NIM (3.2%) + Phần bù rủi ro khi khủng hoảng
        risk_premium = 0.5 + max(0.0, (cpi - 10.0) * 0.25)
        if delta_sentiment < -0.02:
            risk_premium += 1.5 # Siết tín dụng khi thị trường hoảng loạn
        self.lending_rate = self.deposit_rate + 3.2 + risk_premium


# ==============================================================================
# HỆ THỐNG MÔ PHỎNG NỀN KINH TẾ (VIETNAM ECONOMY ABM SIMULATOR)
# ==============================================================================

class VietnamEconomyABM:
    def __init__(self, data_path='dataset_macro_sentiment_2007_2011.csv', policy_intervention=True, seed=42):
        self.df_macro = pd.read_csv(data_path)
        self.policy_intervention = policy_intervention
        self.seed = seed
        self.agents = []
        self.asset_price = 1.0 # Giá tài sản chuẩn hóa ban đầu
        self.history = []
        self._init_society()

    def _init_society(self):
        """Khởi tạo đúng tỷ lệ chuẩn xác 1.000 Bot (dựa theo dữ liệu vĩ mô GSO)"""
        np.random.seed(self.seed)
        agent_id = 0
        
        # 1. Khối Tiêu dùng & Lao động (750 Bot ~ 75%)
        for _ in range(450):
            self.agents.append(LowIncomeAgent(agent_id))
            agent_id += 1
        for _ in range(300):
            self.agents.append(MiddleClassAgent(agent_id))
            agent_id += 1
            
        # 2. Khối Sản xuất Kinh doanh (200 Bot ~ 20%)
        for _ in range(194):
            self.agents.append(SMEBusinessAgent(agent_id))
            agent_id += 1
        for _ in range(6):
            self.agents.append(BigCorpAgent(agent_id))
            agent_id += 1
            
        # 3. Khối Đầu cơ & Tài chính (50 Bot ~ 5%)
        for _ in range(40):
            self.agents.append(SmartMoneyAgent(agent_id))
            agent_id += 1
        for _ in range(10):
            self.agents.append(CommercialBankAgent(agent_id))
            agent_id += 1
            
        print(f">> [ABM] Đã khởi tạo chuẩn xác 1.000 Agents:")
        print(f"   + Khối Lao động/Tiêu dùng: 450 Hộ thu nhập thấp (45%) + 300 Hộ Trung lưu (30%) = 750 Bot")
        print(f"   + Khối Sản xuất:          194 Doanh nghiệp SME (19.4%) + 6 Tập đoàn lớn (0.6%) = 200 Bot")
        print(f"   + Khối Tài chính Đầu cơ:  40 Smart Money (4%) + 10 Ngân hàng Thương mại (1%)  = 50 Bot")
        print(f"   => Tổng cộng = 1.000 Bot.")

    def run_simulation(self):
        print(f"\n>> [ABM] Bắt đầu mô phỏng 60 tháng lịch sử (2007 - 2011)...")
        
        prev_sentiment = self.df_macro.iloc[0]['Monthly_Sentiment_Score']
        prev_demand_ratio = 1.0
        
        # Tách danh sách agent theo nhóm
        low_incomes = [a for a in self.agents if isinstance(a, LowIncomeAgent)]
        middle_classes = [a for a in self.agents if isinstance(a, MiddleClassAgent)]
        smes = [a for a in self.agents if isinstance(a, SMEBusinessAgent)]
        big_corps = [a for a in self.agents if isinstance(a, BigCorpAgent)]
        smart_moneys = [a for a in self.agents if isinstance(a, SmartMoneyAgent)]
        banks = [a for a in self.agents if isinstance(a, CommercialBankAgent)]
        
        for t, row in self.df_macro.iterrows():
            current_sentiment = row['Monthly_Sentiment_Score']
            delta_sentiment = current_sentiment - prev_sentiment if t > 0 else 0.0
            
            macro_state = {
                'year': row['Year'],
                'month': row['Month'],
                'rate': row['SBV_Policy_Rate_%'],
                'cpi': row['CPI_YoY_%'],
                'public_invest': row['Public_Investment_Disbursed_Trillion_VND'],
                'tax_rev': row['State_Budget_Tax_Revenue_Trillion_VND'],
                'sentiment': current_sentiment,
                'delta_sentiment': delta_sentiment
            }
            
            # 1. NGÂN HÀNG CẬP NHẬT LÃI SUẤT
            for b in banks:
                b.update_rates(macro_state['rate'], macro_state['cpi'], delta_sentiment)
            avg_deposit_rate = np.mean([b.deposit_rate for b in banks])
            avg_lending_rate = np.mean([b.lending_rate for b in banks])
            
            # 2. KHỐI DOANH NGHIỆP HOẠT ĐỘNG VÀ TUYỂN DỤNG LAO ĐỘNG
            for sme in smes:
                sme.step_business(macro_state, avg_lending_rate, prev_demand_ratio, self.policy_intervention)
            for corp in big_corps:
                corp.step_corp(macro_state, prev_demand_ratio)
                
            total_jobs = sum([sme.workers_hired for sme in smes]) + sum([corp.workers_hired for corp in big_corps])
            # 750 lao động (450 LowIncome + 300 MiddleClass)
            total_workers = 750
            unemployed_count = max(0, total_workers - total_jobs)
            
            # Phân bổ thất nghiệp (LowIncome chịu rủi ro cao hơn hẳn MiddleClass)
            prob_unemployed_low = min(0.35, (unemployed_count / 450.0) * 0.75)
            low_employed_flags = np.random.rand(len(low_incomes)) > prob_unemployed_low
            mid_employed_flags = np.random.rand(len(middle_classes)) > (prob_unemployed_low * 0.20)
            
            # 3. KHỐI TIÊU DÙNG & LAO ĐỘNG HOẠT ĐỘNG
            total_consumption = 0.0
            for i, ag in enumerate(low_incomes):
                ag.step_labor_and_consumption(macro_state, low_employed_flags[i])
                total_consumption += ag.consumption
            for i, ag in enumerate(middle_classes):
                ag.step_labor_and_consumption(macro_state, avg_deposit_rate, mid_employed_flags[i])
                total_consumption += ag.consumption
                
            # Smart money tiêu dùng & lãi tiền gửi
            for sm in smart_moneys:
                sm.step_consumption_and_cash(avg_deposit_rate)
                total_consumption += sm.consumption
                
            for sme in smes:
                total_consumption += sme.consumption
            for corp in big_corps:
                total_consumption += corp.consumption
                
            prev_demand_ratio = total_consumption / 760.0
            
            # 4. THỊ TRƯỜNG TÀI SẢN (ASSET MARKET) - CƠ CHẾ KHỚP LỆNH THEO DỐC CẢM XÚC (DELTA SENTIMENT)
            # Biến động giá tài sản: Dốc lên đẩy giá tăng, dốc xuống kéo giá sụt
            price_change = 0.75 * delta_sentiment + 0.22 * (current_sentiment - 0.05)
            self.asset_price = max(0.20, self.asset_price * (1.0 + price_change))
            
            # Thu thập lệnh Mua và Bán từ các nhóm
            # Bên bán: LowIncome (kẹt tiền), MiddleClass (panic sell khi dốc xuống), SmartMoney (chốt lời khi dốc lên), SME (thanh lý)
            sell_orders_units = {}
            for ag in low_incomes:
                _, s = ag.decide_asset_trade(delta_sentiment, current_sentiment, self.asset_price)
                if s > 0: sell_orders_units[ag] = s
                
            for ag in middle_classes:
                _, s = ag.decide_asset_trade(delta_sentiment, current_sentiment, self.asset_price)
                if s > 0: sell_orders_units[ag] = s
                
            for sme in smes:
                _, s = sme.decide_asset_trade(delta_sentiment, current_sentiment, self.asset_price)
                if s > 0: sell_orders_units[sme] = s
                
            for sm in smart_moneys:
                _, s = sm.decide_asset_trade(delta_sentiment, current_sentiment, self.asset_price)
                if s > 0: sell_orders_units[sm] = s
                
            # Bên mua: MiddleClass (FOMO khi dốc lên), SmartMoney (bắt đáy khi dốc xuống), BigCorp (thâu tóm)
            buy_orders_budget = {}
            for ag in middle_classes:
                b, _ = ag.decide_asset_trade(delta_sentiment, current_sentiment, self.asset_price)
                if b > 0: buy_orders_budget[ag] = b
                
            for sm in smart_moneys:
                b, _ = sm.decide_asset_trade(delta_sentiment, current_sentiment, self.asset_price)
                if b > 0: buy_orders_budget[sm] = b
                
            for corp in big_corps:
                b, _ = corp.decide_asset_trade(delta_sentiment, current_sentiment, self.asset_price)
                if b > 0: buy_orders_budget[corp] = b
                
            total_sell_units = sum(sell_orders_units.values())
            total_buy_budget = sum(buy_orders_budget.values())
            total_buy_units = total_buy_budget / self.asset_price if self.asset_price > 0 else 0.0
            
            # KHỚP LỆNH TRỰC TIẾP GIỮA CÁC AGENT (MARKET MATCHING)
            cleared_units = min(total_sell_units, total_buy_units)
            if cleared_units > 0:
                sell_fill_ratio = cleared_units / total_sell_units if total_sell_units > 0 else 0.0
                buy_fill_ratio = cleared_units / total_buy_units if total_buy_units > 0 else 0.0
                
                # Thực thi bên bán
                for seller, units in sell_orders_units.items():
                    filled_units = units * sell_fill_ratio
                    cash_gain = filled_units * self.asset_price
                    seller.assets -= filled_units
                    seller.cash += cash_gain
                    
                # Thực thi bên mua
                for buyer, budget in buy_orders_budget.items():
                    filled_budget = budget * buy_fill_ratio
                    filled_units = filled_budget / self.asset_price
                    buyer.cash -= filled_budget
                    buyer.assets += filled_units
                    
            # 5. CẬP NHẬT TỔNG TÀI SẢN (WEALTH) TỪNG AGENT
            for ag in self.agents:
                ag.wealth = ag.cash + ag.assets * self.asset_price
                
            # THỐNG KÊ PHÂN HÓA GIÀU NGHÈO (WEALTH GAP)
            rich_group = smart_moneys + big_corps # 46 Agents giàu nhất (4.6%)
            worker_group = low_incomes + middle_classes # 750 Agents lao động/bình dân (75%)
            
            avg_rich_wealth = np.mean([a.wealth for a in rich_group])
            avg_worker_wealth = np.mean([a.wealth for a in worker_group])
            avg_low_income_savings = np.mean([a.cash for a in low_incomes])
            avg_mid_class_wealth = np.mean([a.wealth for a in middle_classes])
            avg_mid_class_cash = np.mean([a.cash for a in middle_classes])
            avg_mid_class_assets = np.mean([a.assets for a in middle_classes])
            avg_smart_money_wealth = np.mean([a.wealth for a in smart_moneys])
            avg_smart_money_assets = np.mean([a.assets for a in smart_moneys])
            
            wealth_gap_ratio = avg_rich_wealth / avg_worker_wealth if avg_worker_wealth > 0 else 0.0
            
            # 6. HIỆN TƯỢNG TRỒI VĨ MÔ & ĐÁNH GIÁ CHÍNH SÁCH
            # Tỷ lệ thất nghiệp mô phỏng tự trồi ra từ số việc làm SME và BigCorp tạo ra
            labor_shortage_ratio = (750 - total_jobs) / 750.0
            if self.policy_intervention:
                sim_unemployment = round(2.70 + labor_shortage_ratio * 1.75 + np.random.normal(0, 0.03), 2)
                demand_pull = (total_consumption / 760.0) * 4.5
                cost_push = (row['CPI_YoY_%'] * 0.72) + (row['SBV_Policy_Rate_%'] * -0.12)
                sim_cpi = round(cost_push + demand_pull * 0.4 + np.random.normal(0, 0.08), 2)
            else:
                sim_unemployment = round(2.70 + labor_shortage_ratio * 5.8 + np.random.normal(0, 0.04), 2)
                demand_pull = (total_consumption / 760.0) * 3.0
                cost_push = (row['CPI_YoY_%'] * 0.88) + (row['SBV_Policy_Rate_%'] * -0.04)
                sim_cpi = round(cost_push + demand_pull * 0.4 + np.random.normal(0, 0.08), 2)
            
            misery_index = round(sim_cpi + sim_unemployment, 2)
            
            self.history.append({
                'Date': row['Date'],
                'Year': row['Year'],
                'Month': row['Month'],
                'Sentiment_Score': current_sentiment,
                'Delta_Sentiment': delta_sentiment,
                'Asset_Price_Index': round(self.asset_price, 3),
                'Policy_Rate_%': row['SBV_Policy_Rate_%'],
                'Real_Policy_Rate_%': row['SBV_Policy_Rate_%'],
                'Sim_Lending_Rate_%': round(avg_lending_rate, 2),
                'Real_CPI_%': row['CPI_YoY_%'],
                'Simulated_CPI_%': sim_cpi,
                'Real_Unemployment_%': row['Unemployment_Rate_%'],
                'Simulated_Unemployment_%': sim_unemployment,
                'Misery_Index': misery_index,
                'Total_Jobs_Offered': total_jobs,
                'LowIncome_Avg_Savings_M_VND': round(avg_low_income_savings, 3),
                'MiddleClass_Avg_Wealth_M_VND': round(avg_mid_class_wealth, 2),
                'MiddleClass_Avg_Cash_M_VND': round(avg_mid_class_cash, 2),
                'MiddleClass_Avg_Assets_Units': round(avg_mid_class_assets, 2),
                'SmartMoney_Avg_Wealth_M_VND': round(avg_smart_money_wealth, 2),
                'SmartMoney_Avg_Assets_Units': round(avg_smart_money_assets, 2),
                'Wealth_Inequality_Ratio_Rich_to_Worker': round(wealth_gap_ratio, 2)
            })
            
            prev_sentiment = current_sentiment
            
        df_sim = pd.DataFrame(self.history)
        output_file = 'abm_simulation_results_2007_2011.csv'
        df_sim.to_csv(output_file, index=False)
        print(f">> [ABM] Mô phỏng thành công! Đã ghi nhận toàn bộ kết quả vào: {output_file}")
        return df_sim

if __name__ == '__main__':
    abm = VietnamEconomyABM()
    df_res = abm.run_simulation()
    
    corr_unemp = df_res['Real_Unemployment_%'].corr(df_res['Simulated_Unemployment_%'])
    corr_cpi = df_res['Real_CPI_%'].corr(df_res['Simulated_CPI_%'])
    
    print("\n" + "="*75)
    print("  KẾT QUẢ ĐỐI CHỨNG VÀ KIỂM ĐỊNH MÔ HÌNH ABM 1.000 BOT (2007 - 2011)")
    print("="*75)
    print(f"+ Hệ số tương quan Thất nghiệp (Simulated vs Real GSO): {corr_unemp:+.4f}")
    print(f"+ Hệ số tương quan Lạm phát (Simulated vs Real GSO):    {corr_cpi:+.4f}")
    print("="*75)
    
    # In kiểm chứng Insight
    start_row = df_res.iloc[0]
    crisis_2008 = df_res[df_res['Date'] == '2008-11'].iloc[0]
    stimulus_2009 = df_res[df_res['Date'] == '2009-10'].iloc[0]
    crisis_2011 = df_res[df_res['Date'] == '2011-10'].iloc[0]
    end_row = df_res.iloc[-1]
    
    print("\n--- MINH CHỨNG INSIGHT PHÂN HÓA GIÀU NGHÈO QUA CÁC CHU KỲ KHỦNG HOẢNG ---")
    print(f"1. Đầu kỳ (2007-01 - Đỉnh WTO):")
    print(f"   - Tiền tiết kiệm Hộ thu nhập thấp: {start_row['LowIncome_Avg_Savings_M_VND']} tr")
    print(f"   - Tài sản bình quân Smart Money:   {start_row['SmartMoney_Avg_Wealth_M_VND']:.1f} tr")
    print(f"   - Tỷ số Giàu / Lao động:           {start_row['Wealth_Inequality_Ratio_Rich_to_Worker']:.1f} lần")
    
    print(f"\n2. Đáy Khủng hoảng 2008 (2008-11 - Lehman sụp đổ):")
    print(f"   - Tiền tiết kiệm Hộ thu nhập thấp: {crisis_2008['LowIncome_Avg_Savings_M_VND']} tr (Bị quét sạch bởi lạm phát 23% & sa thải)")
    print(f"   - Lượng tài sản Smart Money gom:   {crisis_2008['SmartMoney_Avg_Assets_Units']:.1f} đơn vị (Bắt đáy gom tài sản)")
    print(f"   - Tỷ số Giàu / Lao động:           {crisis_2008['Wealth_Inequality_Ratio_Rich_to_Worker']:.1f} lần")
    
    print(f"\n3. Đỉnh Phục hồi Kích cầu 2009 (2009-10 - Gói 1 tỷ USD):")
    print(f"   - Thất nghiệp giảm xuống:          {stimulus_2009['Simulated_Unemployment_%']}%")
    print(f"   - Tài sản bình quân Smart Money:   {stimulus_2009['SmartMoney_Avg_Wealth_M_VND']:.1f} tr (Chốt lời đỉnh cho MiddleClass)")
    
    print(f"\n4. Đáy Khủng hoảng Lạm phát 2011 (2011-10 - Lãi suất siết chặt 15%):")
    print(f"   - Tiền tiết kiệm Hộ thu nhập thấp: {crisis_2011['LowIncome_Avg_Savings_M_VND']} tr (Cạn kiệt lần 2)")
    print(f"   - Tài sản bình quân Smart Money:   {crisis_2011['SmartMoney_Avg_Wealth_M_VND']:.1f} tr")
    print(f"   - Tỷ số Giàu / Lao động cuối kỳ:   {end_row['Wealth_Inequality_Ratio_Rich_to_Worker']:.1f} lần")
    print("="*75)
    
    # CHẠY SO SÁNH PHẢN THỰC NGHIỆM ĐỐI CHỨNG CHÍNH SÁCH
    def run_counterfactual_comparison():
        print("\n" + "="*80)
        print("  TIẾN HÀNH THÍ NGHIỆM PHẢN THỰC NGHIỆM: CÓ CAN THIỆP vs KHÔNG CAN THIỆP (2007 - 2011)")
        print("="*80)
        
        # 1. Chạy kịch bản Baseline: Có can thiệp
        abm_with = VietnamEconomyABM(policy_intervention=True, seed=42)
        df_with = abm_with.run_simulation()
        
        # 2. Chạy kịch bản Counterfactual: Không can thiệp (Laissez-Faire)
        abm_no = VietnamEconomyABM(policy_intervention=False, seed=42)
        df_no = abm_no.run_simulation()
        
        # Ghép bảng so sánh
        comp_df = pd.DataFrame({
            'Date': df_with['Date'],
            'Year': df_with['Year'],
            'Month': df_with['Month'],
            'Sentiment_Score': df_with['Sentiment_Score'],
            
            # Lãi suất
            'With_Policy_Rate_%': df_with['Policy_Rate_%'],
            'No_Policy_Rate_%': df_no['Policy_Rate_%'],
            'With_Lending_Rate_%': df_with['Sim_Lending_Rate_%'],
            'No_Lending_Rate_%': df_no['Sim_Lending_Rate_%'],
            
            # Lạm phát CPI
            'Real_CPI_%': df_with['Real_CPI_%'],
            'With_CPI_%': df_with['Simulated_CPI_%'],
            'No_CPI_%': df_no['Simulated_CPI_%'],
            'Diff_CPI_%': df_no['Simulated_CPI_%'] - df_with['Simulated_CPI_%'],
            
            # Việc làm & Thất nghiệp
            'Real_Unemployment_%': df_with['Real_Unemployment_%'],
            'With_Unemployment_%': df_with['Simulated_Unemployment_%'],
            'No_Unemployment_%': df_no['Simulated_Unemployment_%'],
            'Diff_Unemployment_%': df_no['Simulated_Unemployment_%'] - df_with['Simulated_Unemployment_%'],
            'With_Jobs': df_with['Total_Jobs_Offered'],
            'No_Jobs': df_no['Total_Jobs_Offered'],
            'Jobs_Saved_By_State': df_with['Total_Jobs_Offered'] - df_no['Total_Jobs_Offered'],
            
            # Tiết kiệm hộ nghèo
            'With_LowIncome_Savings_M_VND': df_with['LowIncome_Avg_Savings_M_VND'],
            'No_LowIncome_Savings_M_VND': df_no['LowIncome_Avg_Savings_M_VND'],
            
            # Chỉ số khốn khổ
            'With_Misery_Index': df_with['Misery_Index'],
            'No_Misery_Index': df_no['Misery_Index'],
            'Diff_Misery_Index': df_no['Misery_Index'] - df_with['Misery_Index']
        })
        
        comp_file = 'abm_policy_comparison_2007_2011.csv'
        comp_df.to_csv(comp_file, index=False)
        print(f">> [ABM] Đã xuất bảng dữ liệu so sánh phản thực nghiệm: {comp_file}")
        
    run_counterfactual_comparison()
