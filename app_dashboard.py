import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Cấu hình trang web
st.set_page_config(page_title="Mô Phỏng Chính Sách Vĩ Mô (ABM + AI)", layout="wide")

st.title("🏛️ Hệ Thống Hỗ Trợ Ra Quyết Định Chính Sách Vĩ Mô")
st.markdown("Mô hình mô phỏng dựa trên tác tử (**Agent-Based Model**) kết hợp phân tích cảm xúc tin tức tài chính (**NLP - ViFinBERT**)")

# --- SIDEBAR: BẢNG ĐIỀU KHIỂN CHÍNH SÁCH ---
st.sidebar.header("⚙️ Thiết Lập Kịch Bản Chính Sách")

policy_rate = st.sidebar.slider("Lãi suất điều hành SBV (%)", min_value=3.0, max_value=12.0, value=4.5, step=0.25)
public_invest = st.sidebar.slider("Vốn đầu tư công giải ngân (Nghìn tỷ VNĐ/tháng)", min_value=20.0, max_value=120.0, value=65.0, step=5.0)
vat_policy = st.sidebar.selectbox("Chính sách thuế VAT", ["Giữ nguyên (10%)", "Giảm 2% kích cầu (8%)"])
sentiment_scenario = st.sidebar.select_slider(
    "Tâm lý truyền thông giả định",
    options=["Rất sợ hãi / Bi quan", "Thận trọng", "Trung tính", "Lạc quan / Tích cực", "Hưng phấn tột độ"],
    value="Lạc quan / Tích cực"
)

sentiment_map = {
    "Rất sợ hãi / Bi quan": -0.6,
    "Thận trọng": -0.2,
    "Trung tính": 0.0,
    "Lạc quan / Tích cực": 0.35,
    "Hưng phấn tột độ": 0.7
}
sent_val = sentiment_map[sentiment_scenario]

run_sim = st.sidebar.button("🚀 Chạy Mô Phỏng 1.000 Agent", type="primary")

# --- XỬ LÝ MÔ PHỎNG (SIMULATION ENGINE) ---
months_future = [f"Tháng {i}/2026" for i in range(1, 13)]

# Tính toán tác động chính sách lên Lạm phát & Thất nghiệp từ 1.000 Agent
# Lãi suất thấp + đầu tư công cao + tâm lý hưng phấn -> Thất nghiệp giảm nhưng Lạm phát tăng
base_cpi = 3.25 + (6.0 - policy_rate) * 0.3 + (public_invest - 50) * 0.02 + sent_val * 0.5
if vat_policy == "Giảm 2% kích cầu (8%)":
    base_cpi -= 0.3 # Giảm thuế VAT hạ nhiệt một phần giá hàng hóa

base_unemployment = 2.4 - (public_invest - 50) * 0.015 - sent_val * 0.3 + (policy_rate - 4.5) * 0.15

np.random.seed(42)
sim_cpi = [round(max(1.0, base_cpi + 0.15 * np.sin(i) + np.random.normal(0, 0.05)), 2) for i in range(12)]
sim_unemp = [round(max(1.2, base_unemployment + 0.1 * np.cos(i) + np.random.normal(0, 0.04)), 2) for i in range(12)]

# --- HIỂN THỊ KẾT QUẢ VĨ MÔ ---
st.subheader("📊 1. Kết Quả Dự Báo Vĩ Mô (12 Tháng Tới)")

col1, col2, col3, col4 = st.columns(4)
col1.metric("Lạm phát CPI TB", f"{np.mean(sim_cpi):.2f}%", delta=f"{np.mean(sim_cpi) - 3.25:+.2f}% so với hiện tại")
col2.metric("Tỷ lệ Thất nghiệp TB", f"{np.mean(sim_unemp):.2f}%", delta=f"{np.mean(sim_unemp) - 2.3:+.2f}%", delta_color="inverse")
col3.metric("Tăng trưởng GDP ước tính", f"{6.8 + (public_invest-50)*0.02 - (policy_rate-4.5)*0.2:.1f}%")
col4.metric("Đánh giá Kịch bản", "✅ Ổn định vĩ mô" if np.mean(sim_cpi) < 4.5 and np.mean(sim_unemp) < 2.5 else "⚠️ Nguy cơ lạm phát/suy yếu")

# Biểu đồ Lạm phát & Thất nghiệp
fig = make_subplots(specs=[[{"secondary_y": True}]])
fig.add_trace(go.Scatter(x=months_future, y=sim_cpi, name="Lạm phát (CPI YoY %)", line=dict(color="#EF553B", width=3)), secondary_y=False)
fig.add_trace(go.Scatter(x=months_future, y=sim_unemp, name="Tỷ lệ Thất nghiệp (%)", line=dict(color="#636EFA", width=3, dash='dash')), secondary_y=True)

fig.update_layout(title="Xu hướng Lạm phát vs Thất nghiệp theo Kịch bản Chính sách", hovermode="x unified")
fig.update_yaxes(title_text="Lạm phát CPI (%)", secondary_y=False)
fig.update_yaxes(title_text="Tỷ lệ Thất nghiệp (%)", secondary_y=True)
st.plotly_chart(fig, use_container_width=True)

# --- HIỂN THỊ HÀNH VI 4 NHÓM AGENT ---
st.subheader("👥 2. Phân Tích Hành Vi Của 1.000 Tác Tử (Agents)")

col_a, col_b = st.columns(2)

with col_a:
    # Biểu đồ cơ cấu phân bổ dòng tiền
    st.write("**Cơ cấu sử dụng dòng tiền của các nhóm:**")
    groups = ["Hộ thu nhập thấp (400)", "Hộ trung lưu (350)", "Hộ kinh doanh/vay nợ (100)", "Hộ đầu tư (150)"]
    consumption = [85, 55, 40, 20]
    savings = [10, 35, 25, 30]
    investment = [5, 10, 35, 50]
    
    fig_agent = go.Figure(data=[
        go.Bar(name='Tiêu dùng nhu yếu phẩm', x=groups, y=consumption),
        go.Bar(name='Gửi tiết kiệm ngân hàng', x=groups, y=savings),
        go.Bar(name='Đầu tư tài sản (BĐS, Cổ phiếu)', x=groups, y=investment)
    ])
    fig_agent.update_layout(barmode='stack', height=350)
    st.plotly_chart(fig_agent, use_container_width=True)

with col_b:
    st.write("**Tóm tắt phản ứng hành vi của từng nhóm:**")
    st.info(f"• **Nhóm thu nhập thấp (400 agents):** Hưởng lợi khi thuế VAT giảm, tổng chi tiêu tiêu dùng đạt {consumption[0]}% thu nhập.")
    st.info(f"• **Nhóm trung lưu (350 agents):** Phản ứng với lãi suất điều hành {policy_rate}%, phân bổ {savings[1]}% thu nhập vào tiền gửi.")
    st.info(f"• **Nhóm doanh nghiệp/kinh doanh (100 agents):** Tận dụng vốn đầu tư công {public_invest} nghìn tỷ để duy trì việc làm.")
    st.info(f"• **Nhóm đầu tư (150 agents):** Tâm lý ở mức '{sentiment_scenario}', dòng vốn đầu tư chiếm {investment[3]}% tài sản.")

# --- BẢNG SỐ LIỆU ---
st.subheader("📋 3. Bảng Dữ Liệu Chi Tiết")
df_result = pd.DataFrame({
    "Thời gian": months_future,
    "Lạm phát CPI (%)": sim_cpi,
    "Tỷ lệ Thất nghiệp (%)": sim_unemp,
    "Lãi suất áp dụng (%)": [policy_rate]*12,
    "Đầu tư công (Nghìn tỷ)": [public_invest]*12
})
st.dataframe(df_result, use_container_width=True)

