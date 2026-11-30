<div align="center">



</div>

## 📑 MỤC LỤC

- [I. Mô tả giới thiệu](#i-mô-tả-giới-thiệu)
- [II. Tổng quan đề tài & Phương pháp luận](#ii-tổng-quan-đề-tài--phương-pháp-luận)
  - [2.1. Mục tiêu và Dữ liệu thực nghiệm](#21-mục-tiêu-và-dữ-liệu-thực-nghiệm)
  - [2.2. Cấu trúc Quần thể Tác tử (ABM)](#22-cấu-trúc-quần-thể-tác-tử-abm)
  - [2.3. Phương trình hành vi vi mô](#23-phương-trình-hành-vi-vi-mô)
    - [2.3.1. Phương trình tiêu dùng](#231-phương-trình-tiêu-dùng)
    - [2.3.2. Phương trình Tài sản ròng](#232-phương-trình-tài-sản-ròng)
    - [2.3.3. Chỉ số tâm lý thị trường](#233-chỉ-số-tâm-lý-thị-trường)
    - [2.3.4. Mã hóa tài sản thực (Real World Assets - RWA)](#234-mã-hóa-tài-sản-thực-real-world-assets)
- [III. Kết quả mô phỏng hai chu kỳ kinh tế](#iii-kết-quả-mô-phỏng-hai-chu-kỳ-kinh-tế)
  - [3.1. Bối cảnh Lịch sử Giai đoạn 2007 – 2011](#31-bối-cảnh-lịch-sử-giai-đoạn-2007--2011)
  - [3.2. Bối cảnh Lịch sử Giai đoạn 2020 – 2025](#32-bối-cảnh-lịch-sử-giai-đoạn-2020--2025)
  - [3.3. Kết luận chu kỳ truyền thống](#33-kết-luận)
- [IV. Đề xuất mô hình tài chính Blockchain RWA](#iv-đề-xuất-mô-hình-tài-chính-blockchain-rwa)
  - [4.1. Mục tiêu của mô hình đề xuất](#41-mục-tiêu-của-mô-hình-đề-xuất)
  - [4.2. Cấu trúc hệ thống RWA](#42-cấu-trúc-hệ-thống-rwa)
  - [4.3. Demo dự án (Triển khai On-Chain EVM)](#43-demo-dự-án)
  - [4.4. Kết quả mô phỏng đối chứng](#44-kết-quả-mô-phỏng)
  - [4.5. Những điểm AI làm chưa đúng khiến các tác giả phải tự thực hiện, chỉnh sửa Code](#45-những-điểm-ai-làm-chưa-đúng-khiến-các-phải-tự-thực-hiện-chỉnh-sửa-code)
- [V. Kết luận](#v-kết-luận)
- [VI. Hướng dẫn cài đặt & Thực thi mã nguồn](#vi-hướng-dẫn-cài-đặt--thực-thi-mã-nguồn)

---

## I. MÔ TẢ GIỚI THIỆU

Đề tài tập trung phân tích sự phân hóa tài sản giữa các nhóm kinh tế – xã hội tại Việt Nam qua hai chu kỳ kinh tế **2007–2011** và **2020–2025**, từ đó đánh giá tiềm năng của công nghệ **Mã hóa tài sản thực (Real World Assets – RWA)** trong việc giảm thiểu bất bình đẳng và nâng cao khả năng chống chịu trước các cú sốc kinh tế.

Đề tài sử dụng phương pháp **Mô hình hóa đa tác tử (Agent-Based Modeling – ABM)**, xây dựng một nền kinh tế giả lập gồm **1.000 tác tử** đại diện cho các nhóm chủ thể kinh tế. Mô hình kết hợp dữ liệu kinh tế vĩ mô với công nghệ xử lý ngôn ngữ tự nhiên **ViFinPhoBERT** nhằm lượng hóa tâm lý thị trường thông qua các bài báo tài chính.

Kết quả mô phỏng cho thấy trong cơ chế tài chính truyền thống, các cú sốc lạm phát, lãi suất và thanh khoản có xu hướng làm gia tăng sự tập trung tài sản vào nhóm nhà đầu tư có tiềm lực tài chính lớn (**Smart Money**). Trong khi đó, **tầng lớp trung lưu** đối mặt với nguy cơ âm vốn do sử dụng đòn bẩy tài chính, còn **nhóm thu nhập thấp** gặp nhiều hạn chế trong quá trình tích lũy tài sản.

Thông qua cơ chế **phân mảnh quyền lợi kinh tế** đối với tài sản thực, **chia sẻ thanh khoản** và **hỗ trợ phòng vệ trước khủng hoảng (Anti-Foreclosure)**, mô hình RWA đề xuất cho thấy tiềm năng bảo toàn tài sản của tầng lớp trung lưu, mở rộng cơ hội đầu tư cho nhóm thu nhập thấp và thu hẹp khoảng cách tài sản giữa các nhóm kinh tế.

---

## II. TỔNG QUAN ĐỀ TÀI & PHƯƠNG PHÁP LUẬN

### 2.1. Mục tiêu và Dữ liệu thực nghiệm

- **Phương pháp luận:** Kết hợp Mô hình đa tác tử (ABM) với mô hình ngôn ngữ tài chính ViFinPhoBERT nhằm lượng hóa tâm lý truyền thông tài chính thành các biến số tác động lên hành vi kinh tế vi mô.
- **Không gian mô phỏng:** Quần thể **1.000 tác tử (Agents)** phản ánh cấu trúc kinh tế – xã hội Việt Nam dựa trên số liệu của Tổng cục Thống kê (GSO).
- **Dữ liệu đầu vào:** Chuỗi dữ liệu thực nghiệm trong hai giai đoạn lịch sử gồm **60 tháng (01/2007 – 12/2011)** và **60 tháng (01/2020 – 01/2025)**, bao gồm:
  - Chỉ số giá tiêu dùng (CPI).
  - Lãi suất điều hành của Ngân hàng Nhà nước (SBV).
  - Tỷ lệ thất nghiệp.
  - Giải ngân vốn đầu tư công.
  - Kho dữ liệu tin tức báo chí kinh tế từ VnEconomy (trích xuất và làm sạch từ **6.400 bài báo** trong 2 giai đoạn).

### 2.2. Cấu trúc Quần thể Tác tử (ABM)

Quần thể mô phỏng gồm **1.000 tác tử** được phân bổ theo 6 nhóm chức năng phản ánh cơ cấu kinh tế Việt Nam:

1. **450 Hộ thu nhập thấp (Hộ nghèo):** Chiếm 45% dân số, phụ thuộc vào lương cơ bản, tỷ lệ tiêu dùng cao, không có tài sản tích lũy lớn.
2. **300 Hộ trung lưu:** Chiếm 30% dân số, sở hữu bất động sản nhà ở, sử dụng đòn bẩy ngân hàng, dễ bị tổn thương khi lãi suất tăng cao.
3. **194 Doanh nghiệp vừa và nhỏ (SME):** Chiếm 19.4%, thâm dụng vốn ngắn hạn, đối mặt rủi ro đứt gãy dòng tiền khi tín dụng bị thắt chặt.
4. **6 Tập đoàn lớn (BigCorp):** Chiếm 0.6%, tiềm lực tài chính mạnh, có khả năng phát hành trái phiếu và tiếp cận nguồn vốn ưu đãi.
5. **40 Nhà đầu tư lớn (Smart Money):** Chiếm 4.0%, nắm giữ lượng tiền mặt dồi dào, thâu tóm tài sản giá rẻ trong các đợt khủng hoảng.
6. **10 Ngân hàng thương mại:** Cung ứng tín dụng, quản lý rủi ro nợ xấu và thực thi phát mại tài sản thế chấp.

Mỗi tác tử được định nghĩa bởi **5 thuộc tính tài chính cốt lõi**:
- **Thu nhập ($Income$):** Dòng tiền vào định kỳ từ tiền lương, lợi nhuận kinh doanh hoặc cổ tức.
- **Tiền tiêu dùng ($Consumption$):** Chi phí sinh hoạt tối thiểu và nhu cầu thiết yếu hàng tháng.
- **Tiền dự phòng ($Cash$):** Thanh khoản sẵn có trong tài khoản hoặc tiền gửi tiết kiệm.
- **Tài sản ($Assets$):** Bất động sản, cổ phiếu, token RWA nắm giữ.
- **Nợ ($Debt$):** Nghĩa vụ nợ gốc và lãi vay ngân hàng.

---

### 2.3. Phương trình hành vi vi mô

#### 2.3.1. Phương trình tiêu dùng

$$\text{Consumption}_{i,t} = \left(\text{Income}_{i,t} \cdot MPC_i\right) \times \left[ 1 + \alpha \cdot \max\left(0, \frac{CPI_t - CPI^*}{100}\right) \right]$$

**Ý nghĩa từng biến:**
- $\text{Consumption}_{i,t}$: Tổng mức tiền tiêu dùng thực tế của tác tử $i$ tại thời điểm $t$.
- $\text{Income}_{i,t}$: Mức thu nhập của tác tử $i$ tại thời điểm $t$.
- $MPC_i$ (*Marginal Propensity to Consume*): Xu hướng tiêu dùng cận biên của tác tử $i$ (khi kiếm thêm 1 đồng, tác tử sẽ chi tiêu bao nhiêu phần trăm; người nghèo có $MPC \approx 0.8 - 0.9$, người giàu có $MPC$ thấp hơn).
- $CPI_t$: Chỉ số giá tiêu dùng tại thời điểm $t$ (đo lường lạm phát giá cả thị trường).
- $CPI^*$: Mức chỉ số giá tiêu dùng mục tiêu (ngưỡng lạm phát cơ sở).
- $\alpha$: Hệ số nhạy cảm của rổ hàng hóa sinh hoạt đối với lạm phát vượt ngưỡng.

```mermaid
flowchart TD
    Start["Tính thu nhập và chi tiêu"] --> CheckIncome{"Thu nhập đủ chi tiêu?"}
    CheckIncome -- "Có" --> Save["Tiếp tục tích lũy"]
    CheckIncome -- "Không" --> UseReserve["Sử dụng tiền dự phòng"]
    UseReserve --> CheckReserve{"Tiền dự phòng đủ không?"}
    CheckReserve -- "Có" --> Maintain["Duy trì chi tiêu"]
    CheckReserve -- "Không" --> SellAsset["Bán tài sản"]
```
<div align="center"><b>Ảnh 1. Quy tắc hành vi tiêu dùng của các tác tử</b></div>

<br/>

#### 2.3.2. Phương trình Tài sản ròng

$$\text{Net Wealth}_{i,t} = \text{Cash}_{i,t} + \text{Assets}_{i,t} \cdot P_t - \text{Debt}_{i,t}$$

**Ý nghĩa từng biến:**
- $\text{Net Wealth}_{i,t}$: Tổng giá trị tài sản ròng thực tế của tác tử $i$ tại thời điểm $t$.
- $\text{Cash}_{i,t}$: Lượng tiền mặt / tiền gửi dự phòng thanh khoản sẵn có hoặc gửi tiết kiệm.
- $\text{Assets}_{i,t}$: Khối lượng đơn vị tài sản sở hữu (BĐS, cổ phiếu, tài sản số).
- $P_t$: Thị giá thị trường của tài sản tại thời điểm $t$.
- $\text{Debt}_{i,t}$: Tổng dư nợ gốc và lãi vay còn phải thanh toán tại thời điểm $t$.

<br/>

#### 2.3.3. Chỉ số tâm lý thị trường

$$\Delta S_t = S_t - S_{t-1}$$

- $\Delta Sentiment > 0$: Tin tức truyền thông tài chính đang tích cực dần lên.
- $\Delta Sentiment < -0.005$: Xuất hiện làn sóng tin xấu dồn dập, thị trường rơi vào trạng thái hoảng loạn cực độ.
- **Cơ chế bất đối xứng:** 
  - **Người giàu (Smart Money):** Chủ động giải ngân gom mua khi tin tức xấu và giá tài sản chạm đáy chiết khấu.
  - **Người trung lưu:** Bị động bán tháo cắt lỗ hoặc bị ngân hàng phát mại cưỡng bức khi tin tức bi quan tột cùng.

<div align="center">
  <img src="Insight/sentiment_chart_2007_2011.png" alt="Ảnh 2. Diễn biến tâm lý thị trường tài chính Việt Nam (2007-2011)" width="850"/>
  <br/>
  <b>Ảnh 2. Diễn biến tâm lý thị trường tài chính Việt Nam (2007–2011)</b>
</div>

<br/>

<div align="center">
  <img src="Insight/sentiment_chart_2020_2025.png" alt="Ảnh 3. Diễn biến tâm lý thị trường tài chính Việt Nam (2020-2025)" width="850"/>
  <br/>
  <b>Ảnh 3. Diễn biến tâm lý thị trường tài chính Việt Nam (2020–2025)</b>
</div>

<br/>

#### 2.3.4. Mã hóa tài sản thực (Real World Assets)

Mã hóa tài sản thực là quá trình tạo ra các token kỹ thuật số đại diện cho những quyền hoặc lợi ích kinh tế gắn với tài sản trong thế giới thực, chẳng hạn như bất động sản, trái phiếu hoặc tài sản doanh nghiệp.

Trong mô hình nghiên cứu, RWA được sử dụng với ba chức năng chính:
1. **Phân mảnh tài sản có giá trị lớn** thành các đơn vị đầu tư nhỏ lẻ.
2. **Tạo thêm kênh huy động thanh khoản khẩn cấp** cho chủ sở hữu tài sản mà không cần bán đứt tài sản.
3. **Mở rộng khả năng tiếp cận tài sản đầu tư tích lũy** cho nhóm thu nhập thấp.

---

## III. KẾT QUẢ MÔ PHỎNG HAI CHU KỲ KINH TẾ

### 3.1. Bối Cảnh Lịch Sử Giai Đoạn 2007 – 2011

<div align="center">
  <img src="Insight/net_wealth_2007_2011.png" alt="Ảnh 4. Tài sản ròng bình quân giai đoạn năm 2007-2011" width="850"/>
  <br/>
  <b>Ảnh 4. Tài sản ròng bình quân giai đoạn năm 2007–2011</b>
</div>

**Nhận xét:**
- **Nhóm Smart Money (Đường xanh dương):** Hầu như không bị tổn thương bởi khủng hoảng lạm phát phi mã hay sự sụp đổ của thị trường chứng khoán 2008. Tài sản ròng tăng trưởng liên tục nhờ khả năng tích trữ tiền mặt và thâu tóm tài sản giá rẻ trong suy thoái.
- **Tầng lớp Trung lưu (Đường cam):** Là nhóm chịu thiệt hại nặng nề nhất do sử dụng đòn bẩy tài chính để mua nhà đất trước suy thoái. Tại đáy khủng hoảng 2008, tài sản ròng âm tới **-2,72 triệu VNĐ** và gánh nợ lên tới **10,08 triệu VNĐ**. Dù có hồi phục nhẹ giai đoạn 2009–2010 nhờ gói kích cầu lãi suất 4%, cú sốc siết tín dụng và lãi suất chạm đỉnh 20–25% năm 2011 tiếp tục giữ nhóm này ở trạng thái âm vốn (**-0,74 triệu VNĐ**) và ôm nợ xấu (**4,77 triệu VNĐ**) đến cuối chu kỳ.
- **Hộ nghèo (Đường đỏ):** Biến động rất ít và luôn duy trì sát ngưỡng **0 VNĐ**. Do không tiếp cận được tín dụng ngân hàng lớn nên nhóm này ít bị "âm vốn" như trung lưu, nhưng thu nhập chỉ đủ ăn qua ngày khiến họ hoàn toàn mất cơ hội tích lũy tài sản.

---

### 3.2. Bối Cảnh Lịch Sử Giai Đoạn 2020 – 2025

<div align="center">
  <img src="Insight/net_wealth_2020_2025.png" alt="Ảnh 5. Tài sản ròng bình quân giai đoạn năm 2020-2025" width="850"/>
  <br/>
  <b>Ảnh 5. Tài sản ròng bình quân giai đoạn năm 2020–2025</b>
</div>

**Nhận xét:**
1. **Bản chất của chu kỳ: Cuộc chuyển giao tài sản (Wealth Transfer):**
   - Khủng hoảng không làm mất đi của cải của xã hội; nó chỉ chuyển dịch của cải từ túi người dùng đòn bẩy sai thời điểm (**Trung lưu**) sang túi người có thanh khoản tiền mặt dồi dào (**Smart Money**).
2. **Sự tổn thương bất đối xứng:**
   - **Trung lưu** là tầng lớp chịu rủi ro hệ thống lớn nhất vì họ bị kẹt ở giữa: vừa có tài sản đủ chuẩn thế chấp vay nợ, vừa thiếu năng lực phòng vệ dòng tiền khi lãi suất đảo chiều. Khi biến cố SCB & Trái phiếu nổ ra (cuối 2022 – đầu 2023), tài sản ròng trung lưu rơi tự do xuống đáy **-222,88 triệu VNĐ** và nợ ngân hàng tồn đọng **376,27 triệu VNĐ**.
   - **Hộ nghèo** tuy không bị âm vốn (vì không có tài sản để thế chấp vay tiền tỷ), nhưng bị mắc kẹt vĩnh viễn ở mức sinh kế tối thiểu, không thể vươn lên nấc thang trung lưu.

---

### 3.3. Kết luận

Nhìn vào dữ liệu thực nghiệm qua 2 chu kỳ kinh tế, nguyên nhân gốc rễ dẫn đến bi kịch được mô hình ABM chỉ ra là:
1. **Trung lưu bị âm vốn vì Tài sản thực (BĐS, doanh nghiệp) không có tính thanh khoản tức thì:** Khi ngân hàng siết nợ, thị trường đóng băng giao dịch khiến họ bị ép bán tháo toàn bộ tài sản với giá rẻ mạt, rơi vào cảnh trắng tay và ôm nợ xấu kỹ thuật.
2. **Hộ nghèo bị kẹt ở mức 0 vì rào cản vốn quá lớn:** Không đủ tiền tỷ để mua một mảnh đất hay trái phiếu doanh nghiệp để tích sản sinh lời.
3. **Smart Money thâu tóm toàn bộ:** Vì họ độc quyền lượng tiền mặt rẻ để mua lại các tài sản bị phát mại cưỡng bức.

```mermaid
flowchart TD
    Step1["1. Khủng hoảng kinh tế<br/>(Thất nghiệp, thu nhập suy giảm)"] --> Step2["2. Nhà nước hỗ trợ nền kinh tế<br/>(Hỗ trợ sinh kế, giảm lãi suất)"]
    Step2 --> Step3["3. Nền kinh tế phục hồi<br/>(Tín dụng mở rộng, giá tài sản tăng)"]
    Step3 --> Step4["4. Trung lưu vay tiền mua tài sản<br/>(Giá mua cao, nghĩa vụ nợ tăng)"]
    Step4 --> Step5["5. Áp lực lạm phát xuất hiện<br/>(Chính sách tiền tệ thắt chặt)"]
    Step5 --> Step6["6. Trung lưu thiếu dòng tiền<br/>(Chịu lãi vay cao, buộc phải bán tài sản)"]
    Step6 --> Step7["7. Người giàu mua tài sản giá thấp<br/>(Gia tăng mức độ tập trung tài sản)"]
    Step7 -.->|"Lặp lại qua các chu kỳ"| Step1
```
<div align="center"><b>Ảnh 6. Vòng lặp chuyển giao qua các chu kỳ kinh tế</b></div>

---

## IV. ĐỀ XUẤT MÔ HÌNH TÀI CHÍNH BLOCKCHAIN RWA

### 4.1. Mục tiêu của mô hình đề xuất

Mô hình Blockchain RWA được xây dựng nhằm giải quyết đồng thời hai nút thắt lớn của nền kinh tế:
- **Thiếu hụt thanh khoản khẩn cấp của tầng lớp trung lưu** trong khủng hoảng tín dụng.
- **Hạn chế khả năng tiếp cận tài sản đầu tư tích lũy của nhóm thu nhập thấp**.

Thay vì buộc chủ sở hữu phải bán toàn bộ tài sản khi gặp khó khăn tài chính, mô hình cho phép **phân mảnh một phần quyền lợi kinh tế** gắn với tài sản để huy động nguồn vốn từ cộng đồng các nhà đầu tư.

---

### 4.2. Cấu trúc hệ thống RWA

Hệ thống được thiết kế dưới dạng quỹ thanh khoản phân mảnh tài sản và hỗ trợ hạn chế phát mại cưỡng bức (**RWA Fractional Liquidity & Anti-Foreclosure Pool**).

```mermaid
flowchart TD
    subgraph Investors ["Bên Cấp Vốn"]
        SM["SMART MONEY<br/>(Cung cấp vốn & thanh khoản lớn)"]
        LI["HỘ THU NHẬP THẤP<br/>(Đầu tư vi mô: 50.000 - 100.000 VNĐ)"]
    end

    subgraph CorePool ["RWA LIQUIDITY POOL"]
        PoolEngine["• Quản lý thanh khoản cộng đồng<br/>• Phát hành token phân mảnh tài sản<br/>• Phân phối lợi ích kinh tế (Cổ tức)<br/>• ViFinPhoBERT Oracle cảnh báo rủi ro"]
    end

    subgraph Debtors ["Bên Thụ Hưởng"]
        MC["HỘ TRUNG LƯU<br/>(Giảm áp lực nợ ngân hàng<br/>Bảo toàn 92% quyền sở hữu tài sản)"]
    end

    SM -->|"Góp vốn thanh khoản"| PoolEngine
    LI -->|"Mua token vi mô"| PoolEngine
    PoolEngine -->|"Cấp tiền trả nợ trực tiếp"| MC
    MC -->|"Phân mảnh 8% tài sản"| PoolEngine
```
<div align="center"><b>Ảnh 7. Cấu trúc mô hình RWA Fractional Liquidity Pool đề xuất</b></div>

<br/>

#### 5 Cơ chế cốt lõi của giải pháp:

1. **Bán phân mảnh 8% để cứu 92% căn nhà:** Người trung lưu không cần bán tống bán tháo cả căn nhà cho người giàu cũng không để ngân hàng siết nhà. Họ đưa sổ đỏ số hóa vào Smart Contract, chỉ bán 8% phân mảnh để lấy tiền mặt trả sạch khoản nợ ngân hàng đang bị tính lãi cao. **92% căn nhà vẫn thuộc quyền sở hữu nguyên vẹn của họ**.
2. **Kênh đầu tư vi mô cho người nghèo (Dân chủ hóa tài chính):** Người nghèo chỉ cần **50.000 – 100.000 VNĐ** là đã có thể mua token phân mảnh RWA đại diện cho bất động sản thực tế. Hàng tháng, họ nhận được tiền cổ tức cho thuê nhà chảy trực tiếp về ví.
3. **Chiếc phanh khẩn cấp từ AI NLP Oracle:** Mô hình AI ViFinPhoBERT liên tục đọc tin tức tài chính. Khi phát hiện thị trường hoảng loạn cực độ ($\Delta Sentiment < -0.005$), Oracle gửi tín hiệu lên chuỗi để **tự động đóng băng quyền siết nợ**, gia hạn nợ cho người dân mà không cần chờ thủ tục hành chính rườm rà.
4. **Cơ chế xử lý khi có người vỡ nợ (Không ai bị mất trắng):**
   - *Nếu làm lại được tiền:* Khi kinh tế phục hồi (2024–2025), con nợ làm ăn có tiền và chuộc lại 8% phân mảnh, lấy lại 100% căn nhà.
   - *Nếu vỡ nợ:* Họ chỉ mất đúng 8% phân mảnh đã bán, **92% căn nhà vẫn được bảo vệ nguyên vẹn**.
   - *Điều kiện giải tỏa phanh khẩn cấp:* Thị trường ổn định trở lại khi $\Delta Sentiment \ge -0.005$ và chỉ số rủi ro vĩ mô $MacroRiskIndex < 65$.
5. **Cơ chế Tiền có thể lập trình (Purpose-Bound Money) kiểm soát mục đích sử dụng vốn và triệt tiêu rủi ro đạo đức:**
   - **Giải ngân định hướng mục tiêu:** Khi người trung lưu phân mảnh 8% tài sản để rút 0.8 ETH, Smart Contract **không chuyển tiền mặt tự do vào ví cá nhân của người vay** (tránh rủi ro dùng vốn sai mục đích, đầu cơ hay tiêu xài). Thay vào đó, hệ thống định tuyến dòng tiền chuyển thẳng vào Hợp đồng tín dụng của Ngân hàng chủ nợ để dập tắt khoản nợ đang bị tính lãi cao ngay lập tức.
   - **Ví thông minh giới hạn chi tiêu:** Trong trường hợp rút vốn duy trì sản xuất – kinh doanh, dòng tiền chỉ được phép thanh toán cho các địa chỉ ví của nhà cung cấp, mua nguyên vật liệu đã được hệ thống phê duyệt sẵn. Mọi hành vi chuyển sang sàn giao dịch đầu cơ đều bị Smart Contract tự động từ chối.
   - **Chế tài xử phạt tự động (Slashing):** Mọi nỗ lực gian lận hoặc vi phạm cam kết sử dụng vốn sẽ kích hoạt lệnh phạt On-chain: Đóng băng vĩnh viễn quyền chuộc lại tài sản và tịch thu phần token thế chấp để bù đắp vào quỹ bảo hiểm rủi ro cho Hộ nghèo (Senior Tranche).

---

### 4.3. Demo dự án

Dự án đã được triển khai và kiểm thử thực nghiệm toàn diện trên mạng máy ảo **Ethereum EVM (Ganache Local Node)** với **7 giao dịch On-Chain hoàn chỉnh**, tiêu tốn gas thật, đào khối thật và ghi nhận trạng thái bất biến:

```text
================================================================================
🚀 KHỞI TẠO MẠNG ETHEREUM BLOCKCHAIN & TRIỂN KHAI THỰC NGHIỆM ON-CHAIN
================================================================================
[DANH SÁCH TÀI KHOẢN TÁC TỬ TRÊN CHUỖI KHỐI]
- Admin Deployer:      0x9675C5C3a7F38d772e16bC582D9af112080D3377 (100 ETH)
- Oracle Admin (AI):   0x429A89ff2e39cF29CF05AD5B8B275972065E933d (100 ETH)
- Smart Money (Top 4%): 0x69996D9484D7f42Fb502549295E4BAF419C2c04E3 (100 ETH)
- Trung lưu (Kẹt nợ):  0xCDc3Ed8ae2C22ddbFA807A0899307EF4d1800686 (100 ETH)
- Hộ nghèo (Đầu tư vi mô): 0x1a9f2656b173060aAF43db4D1Ca1C15DC79BCD8A (100 ETH)
- Ngân hàng chủ nợ:    0x866B5dD1C6F1721E08DE2dCA37Ce134b56eA9233 (100 ETH)
- Kẻ gian lận mục đích: 0x7d600C271F622D485FFDF74EAC898FA595941fb6 (100 ETH)

📦 BƯỚC 1: TRIỂN KHAI SMART CONTRACT ORACLE (ViFinBERTOracle.sol)
✔ ViFinBERTOracle deployed thành công!
  - Contract Address: 0xe8B7832929916d4009Af571F0d53C37A657f05e3
  - Tx Hash:          0xbdc13f689ba5c0f92f33138e675e40f898cb095aa1400a00e4432aa92e230bae

📦 BƯỚC 2: TRIỂN KHAI SMART CONTRACT POOL RWA (RWAFractionalPool.sol)
✔ RWAFractionalPool deployed thành công!
  - Contract Address: 0x06272Ce26Fb01EBBb81B416160b905685A6b1D7
  - Tx Hash:          0xdc1092fd62fd66fc6042d86728940923573c42716d1f304a014ab39e4020c699

💰 GIAO DỊCH 1: SMART MONEY CẤP THANH KHOẢN 10 ETH VÀO POOL
✔ Smart Money đã nạp 10 ETH vào Pool! (Tx: 0x19f1676af841b3bcebfa489ea03ba2de88800093363432fd3ba23f722ed03a7)

🏠 GIAO DỊCH 2: PURPOSE-BOUND MONEY - CHUYỂN THẲNG TIỀN VÀO NGÂN HÀNG ĐỂ GẠCH NỢ
✔ Phân mảnh 8% thành công & Dòng tiền gắn nhãn nhận được thực thi:
  - Số dư Ngân hàng chủ nợ: +0.8 ETH (Nhận thẳng vào tài khoản thu nợ!)
  - Số dư ví Con nợ: KHÔNG NHẬN TIỀN MẶT (Triệt tiêu rủi ro đạo đức & đầu cơ sai mục đích)
  - Kết quả: Nợ ngân hàng bị gạch sạch trên chuỗi, 92% căn nhà được Smart Contract bảo vệ!
  - Tx Hash: 0x2cf6430faf2f810577fe8ee0ae0caf72202f2378e6dad5a31bdab900d06fefd5

🛒 GIAO DỊCH 3: HỘ NGHÈO ĐẦU TƯ VI MÔ 0.05 ETH (HƯỞNG SENIOR TRANCHE)
✔ Hộ nghèo đầu tư vi mô 0.05 ETH thành công! (Tx: 0x2c9d2abe54894c1cd71931fc5fc675f485159bff9408589faa2d24049b3dc700)
  - Được bảo vệ 100% gốc ở tầng Senior Tranche

🤖 GIAO DỊCH 4: AI VIFINBERT ORACLE CẬP NHẬT TÂM LÝ HOẢNG LOẠN VĨ MÔ
✔ Oracle đã gửi tín hiệu hoảng loạn lên chuỗi! (Tx: 0x37aceaff07f70a59c2a1e78f3025ba869fdb3503004febe987bf8c021ab5ef0)

🛑 GIAO DỊCH 5: TỰ ĐỘNG KÍCH HOẠT PHANH ĐÓNG BĂNG SIẾT NHÀ (ANTI-FORECLOSURE)
✔ Chế độ đóng băng siết nợ toàn hệ thống: BẬT (antiForeclosureActive = true)
  - Tx Hash: 0x8433d968966e35dde21b478725781e385703dc4eb2a346e8032a9de7293edb7e

🎉 GIAO DỊCH 6: TRUNG LƯU CHUỘC LẠI 100% NHÀ (GỐC 0.8 ETH + 8% LỢI TỨC)
✔ Chuộc lại nhà thành công! Con nợ lấy lại 100% chủ quyền nhà.
  - Tx Hash: 0xb826f932781e4dfdcc6ec4197ad95b20c97432697aaa0ed311874631ed5bca7f

⚡ GIAO DỊCH 7: CƠ CHẾ TRỪNG PHẠT (SLASHING) KHI PHÁT HIỆN DÙNG SAI MỤC ĐÍCH
>> Tạo khoản vay Asset ID 2 cho trường hợp nghi vấn gian lận...
🚨 KÍCH HOẠT LỆNH TRỪNG PHẠT SLASHING ON-CHAIN THÀNH CÔNG:
  - Mã tài sản vi phạm: Asset ID 2
  - Trạng thái Tịch thu (isSlashed): ĐÃ BỊ TỊCH THU TOKEN
  - Trạng thái Chuộc lại: BỊ KHÓA VĨNH VIỄN (Con nợ mất quyền chuộc lại nhà)
  - Quyền lợi thế chấp: Chuyển toàn bộ vào quỹ bảo vệ hoàn vốn cho Hộ nghèo (Senior Tranche)
  - Tx Hash Slashing: 0x050e79e1ded1a8aae947c0d557cbfd28fef87b579ff7646275310b98082822a2
================================================================================
```
<div align="center"><b>Ảnh 8. Kết quả chạy thực nghiệm On-chain trên mạng EVM Ganache (Đào khối thật, trừ gas thật, phạt thật)</b></div>

---

### 4.4. Kết quả mô phỏng

Mô phỏng đối chứng 60 tháng (2020–2025) giữa cơ chế truyền thống (TradFi) và cơ chế Blockchain RWA Pool mang lại kết quả vượt trội trên cả 3 chỉ số cốt lõi:

#### 1. Hiệu quả cứu trợ dòng tiền Trung lưu

<div align="center">
  <img src="Insight/rwa_panel1_middleclass.png" alt="Ảnh 9. So sánh kịch bản khi dùng RWA và phương pháp truyền thống đối với Trung lưu" width="850"/>
  <br/>
  <b>Ảnh 9. So sánh kịch bản khi dùng RWA và phương pháp truyền thống đối với Trung lưu</b>
</div>

- **Kịch bản Truyền thống (Đường đỏ nét đứt):** Khi khủng hoảng SCB & lãi suất cho vay vọt lên 15–16% (03/2023), ngân hàng siết nợ và phát mại cưỡng bức toàn bộ tài sản. Tài sản ròng của người trung lưu rơi thẳng xuống đáy âm **-222,88 triệu VNĐ** (âm 100% vốn). Họ mất trắng nhà ở và gánh khoản nợ xấu kéo dài đến tận cuối 2025 (**-150,62 triệu VNĐ**).
- **Kịch bản Blockchain RWA (Đường xanh lá nét liền):** Nhờ giải pháp chỉ bán phân mảnh 8% để lấy tiền mặt dập tắt nợ ngân hàng, kết hợp AI ViFinPhoBERT Oracle đóng băng quyền siết nợ (*Anti-Foreclosure*). Tại đáy khủng hoảng (03/2023), trung lưu **hoàn toàn không bị âm vốn** (vẫn giữ giá trị dương **+195,42 triệu VNĐ**), bảo toàn nguyên vẹn 92% căn nhà để ở. Đến năm 2025 khi kinh tế hồi phục, họ chuộc lại 100% căn nhà, tài sản ròng tăng trưởng vọt lên **+473,69 triệu VNĐ**.

<br/>

#### 2. Dân chủ hóa tài chính & Tích lũy tài sản cho Hộ nghèo

<div align="center">
  <img src="Insight/rwa_panel2_lowincome.png" alt="Ảnh 10. So sánh kịch bản khi dùng RWA và phương pháp truyền thống đối với Hộ nghèo" width="850"/>
  <br/>
  <b>Ảnh 10. So sánh kịch bản khi dùng RWA và phương pháp truyền thống đối với Hộ nghèo</b>
</div>

- **Kịch bản Truyền thống (Đường cam nét đứt):** Người nghèo không bao giờ có cơ hội mua bất động sản vì rào cản vốn tiền tỷ. Khi bão lạm phát ập đến, họ phải bán tháo tài sản sinh kế nhỏ bé để mua lương thực; tài sản tích lũy rơi sát về 0 (chỉ còn **3,53 – 4,37 triệu VNĐ**).
- **Kịch bản Blockchain RWA (Đường xanh dương nét liền):** Nhờ cơ chế token hóa phân mảnh, người nghèo chỉ cần **50.000 – 100.000 VNĐ** là có thể tham gia sở hữu một phần bất động sản thực và nhận tiền cổ tức cho thuê hàng tháng. Đến cuối năm 2025, tài sản tăng lên **+28,65 triệu VNĐ** — **CAO GẤP 8.1 LẦN** so với kịch bản truyền thống!

<br/>

#### 3. Kiểm soát và nén chặt hệ số phân hóa giàu nghèo

<div align="center">
  <img src="Insight/rwa_panel3_inequality.png" alt="Ảnh 11. So sánh kịch bản phân hóa giàu nghèo giữa RWA và phương pháp truyền thống" width="850"/>
  <br/>
  <b>Ảnh 11. So sánh kịch bản phân hóa giàu nghèo giữa RWA và phương pháp truyền thống</b>
</div>

- **Kịch bản Truyền thống (Đường xám nét đứt):** Khi có khủng hoảng, tài sản bị gom rẻ về tay giới đầu cơ tài chính, đẩy hệ số bất bình đẳng giàu/nghèo bùng nổ cực đoan (**> 999 lần** tại đáy SCB) và duy trì ở mức đe dọa an sinh xã hội.
- **Kịch bản Blockchain RWA (Đường tím nét liền):** Cú sốc ban đầu chỉ gây biến động tạm thời trong vài tuần. Ngay sau đó, cơ chế chia sẻ thanh khoản cộng đồng lập tức hấp thụ cú sốc. Đến cuối kỳ (12/2025), hệ số phân hóa giàu/nghèo được **nén mạnh xuống ~170 lần**.

---

### 4.5. Những điểm AI làm chưa đúng khiến các phải tự thực hiện, chỉnh sửa Code

Trong quá trình xây dựng hệ thống phân tích tâm lý thị trường, nhóm nhận thấy mô hình AI ngôn ngữ tài chính (**ViFinPhoBERT**) tồn tại một rào cản kỹ thuật cốt lõi: **Giới hạn độ dài chuỗi đầu vào (Token Limit = 512 tokens)**. Hạn chế này dẫn đến việc mô hình AI chỉ có thể đọc hiểu tiêu đề và 1–2 đoạn văn đầu tiên, bỏ sót hoàn toàn các dữ liệu quan trọng nằm ở thân bài và kết luận của các bài báo tài chính chuyên sâu (thường dài từ 1.000 đến 2.500 từ).

Để khắc phục triệt để điểm yếu này của AI, nhóm đã tự thiết kế và lập trình giải pháp kỹ thuật lai (**Hybrid NLP Pipeline**) gồm 3 bước:

1. **Xây dựng Bộ từ điển trọng số chuyên ngành:** Nhóm tự trích xuất và gán trọng số định lượng cho hơn 500 thuật ngữ tài chính nhạy cảm tại Việt Nam (ví dụ: *siết nợ, mất thanh khoản, đảo nợ, hạ lãi suất, gói kích cầu*). Thuật toán của nhóm cho phép quét toàn văn (*Full-text scan*) toàn bộ bài báo để tính toán điểm số cảm xúc cơ sở $S_{\text{Lexicon, full}}$ mà không bị giới hạn độ dài.
2. **Kiểm tra độ lệch bất thường:**
   $$\Delta = \left| S_{\text{ViFin, head}} - S_{\text{Lexicon, full}} \right|$$
   Nếu độ lệch vượt ngưỡng cảnh báo (chứng tỏ nội dung thân bài có biến động cảm xúc trái ngược với tiêu đề), hệ thống sẽ từ chối kết quả sơ bộ của AI và kích hoạt quy trình xử lý chuyên sâu.
3. **Cơ chế Phân mảnh văn bản (Chunking):** Với các bài báo dài có độ lệch cao, thuật toán tự động chia nhỏ bài báo thành các phân đoạn ngắn (*Chunks*) dưới 512 tokens. Từng đoạn văn sẽ được đưa tuần tự vào ViFinPhoBERT để phân tích ngữ nghĩa sâu, sau đó nhóm áp dụng công thức tính Trung bình gia quyền để tổng hợp thành điểm số cảm xúc vĩ mô chuẩn xác nhất trước khi gửi lên Blockchain.

#### Cơ chế phân nhánh quyết định:

- **Trường hợp 1: Khi $\Delta \le 0.45$ (Trạng thái đồng thuận nội dung):**  
  Tiêu đề và phần mở đầu phản ánh đúng xu hướng chung của bài viết. Điểm cảm xúc cuối cùng được tổng hợp theo phương pháp trung bình gia quyền:
  $$S_{\text{final}} = 0.7 \times S_{\text{ViFin, head}} + 0.3 \times S_{\text{Lexicon, full}}$$

- **Trường hợp 2: Khi $\Delta > 0.45$ (Xuất hiện sự mâu thuẫn lớn giữa tiêu đề và nội dung thân bài):**  
  Để khắc phục thiên lệch này, hệ thống kích hoạt cơ chế **Phân mảnh văn bản**: bài báo được phân tách thành $k$ câu. Điểm số cuối cùng là giá trị trung bình cộng của các phân đoạn:
  $$S_{\text{final}} = \frac{1}{k} \sum_{i=1}^{k} S_{\text{chunk}, i}$$

---

## V. KẾT LUẬN

Mô phỏng đa tác tử (ABM) tích hợp AI phân tích tâm lý truyền thông tài chính (ViFinPhoBERT) chứng minh rằng: **Bất bình đẳng thu nhập và sự suy kiệt của tầng lớp trung lưu trong các chu kỳ khủng hoảng tại Việt Nam bắt nguồn chủ yếu từ tính kém thanh khoản của tài sản thực và rào cản gia nhập vốn**.

Việc ứng dụng **Mã hóa tài sản thực (RWA)** kết hợp **AI Oracle chống siết nợ** mang lại tác động kép rõ rệt:
1. **Ổn định vĩ mô và bảo vệ tầng lớp trung lưu:** Ngăn chặn vòng xoáy bán tháo cưỡng bức, giúp tầng lớp trung lưu vượt qua đáy khủng hoảng mà không bị âm vốn hay mất nhà ở.
2. **Xóa bỏ rào cản tích sản cho người thu nhập thấp:** Biến dòng vốn vi mô (50.000 – 100.000 VNĐ) thành tài sản sinh lời an toàn, tạo bước nhảy vọt về tài sản tích lũy (**gấp 8,1 lần**) và nén chặt khoảng cách bất bình đẳng giàu – nghèo trong dài hạn.

---

## VI. HƯỚNG DẪN CÀI ĐẶT & THỰC THI MÃ NGUỒN

### 1. Cấu trúc thư mục dự án

```text
btl_blockchain/
├── contracts/                        # Mã nguồn Hợp đồng thông minh Solidity
│   ├── RWAFractionalPool.sol         # Smart Contract Quỹ RWA & Phân mảnh
│   └── ViFinBERTOracle.sol           # Smart Contract Oracle tiếp nhận tín hiệu AI
├── data/                             # Dữ liệu chuỗi thời gian kinh tế vĩ mô & Báo chí
│   ├── dataset_macro_sentiment_2007_2011.csv
│   └── dataset_macro_sentiment_2020_2025.csv
├── Insight/                          # Biểu đồ phân tích và kết quả mô phỏng
│   ├── sentiment_chart_2007_2011.png
│   ├── sentiment_chart_2020_2025.png
│   ├── net_wealth_2007_2011.png
│   ├── net_wealth_2020_2025.png
│   ├── rwa_panel1_middleclass.png
│   ├── rwa_panel2_lowincome.png
│   └── rwa_panel3_inequality.png
├── compile_contracts.js              # Script biên dịch Solc có bật Optimizer + viaIR
├── deploy_and_simulate_blockchain.js # Kịch bản 7 giao dịch thực nghiệm On-chain Ganache
├── abm_simulation_2020_2025.py       # Mô phỏng 1.000 tác tử vĩ mô chu kỳ 2020-2025
├── simulate_blockchain_rwa_impact.py # Mô phỏng tác động đối chứng RWA vs TradFi
└── README.md                         # Báo cáo tổng quan dự án
```

### 2. Yêu cầu môi trường

- **Python:** Phiên bản `3.10` trở lên (Yêu cầu các thư viện: `numpy`, `pandas`, `matplotlib`, `transformers`, `torch`).
- **Node.js:** Phiên bản `18.x` hoặc `20.x` LTS.
- **Trình biên dịch & Chuỗi khối:** `solc 0.8.20`, `ethers v6`, `ganache`.

### 3. Các bước chạy thực nghiệm

#### Bước 1: Cài đặt các gói phụ thuộc

```bash
# Cài đặt thư viện Python
pip install numpy pandas matplotlib

# Cài đặt thư viện Node.js & EVM
npm install ethers solc ganache
```

#### Bước 2: Chạy mô phỏng kinh tế vi mô ABM (Python)

```bash
# Chạy mô phỏng 1.000 tác tử giai đoạn 2020 - 2025
python abm_simulation_2020_2025.py

# Chạy mô phỏng đối chứng hiệu quả của Blockchain RWA Pool
python simulate_blockchain_rwa_impact.py
```

#### Bước 3: Biên dịch Smart Contracts

```bash
node compile_contracts.js
```

#### Bước 4: Chạy kiểm thử On-Chain 7 giao dịch trên Ganache

```bash
node deploy_and_simulate_blockchain.js
```

---

<div align="center">
  <b>© 2026 Nhóm nghiên cứu Bài tập lớn - Học viện Công nghệ Bưu chính Viễn thông (PTIT)</b>
</div>
