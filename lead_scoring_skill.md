---
name: Lead Scoring Skill
description: Chuyên gia phân tích và chấm điểm tiềm năng khách hàng (Lead Scoring) trong lĩnh vực Bất động sản dựa trên nhu cầu và mô tả chi tiết.
---

# 🚀 Lead Scoring Skill - Chấm Điểm Khách Hàng Bất Động Sản

Chào mừng bạn đến với bộ tiêu chuẩn chuyên gia về chấm điểm và phân loại khách hàng tiềm năng (**Lead Scoring**) trong lĩnh vực **Bất động sản**. Skill này giúp AI tự động phân tích hành vi, nhu cầu, ngân sách và mức độ thiện chí của khách hàng từ cột mô tả để đưa ra điểm số và phân hạng chính xác nhất, giúp đội ngũ Sales tối ưu hóa thời gian chăm sóc.

---

## 📊 1. Cấu Trúc Bản Đồ Dữ Liệu (Google Sheet Mapping)

Dữ liệu đầu vào và đầu ra của Skill này được đồng bộ trực tiếp với **Google Sheet** (URL nguồn: `https://docs.google.com/spreadsheets/d/1KBrAVEks4qIVKt4wVnvwqkTd6yvRDPRhx77uz32_5z4/edit`). 

Cấu trúc cột được ánh xạ chi tiết như sau:

| Tên Cột | Vị Trí | Trạng Thái | Mô Tả Vai Trò |
| :--- | :--- | :--- | :--- |
| **id** | Cột A | **Đầu vào** | Mã định danh duy nhất của khách hàng (Ví dụ: `1`, `2`, `3`). |
| **ten_khach** | Cột B | **Đầu vào** | Họ tên đầy đủ của khách hàng cần đánh giá. |
| **sdt** | Cột C | **Đầu vào** | Số điện thoại liên lạc của khách hàng. |
| **nhu_cau_mo_ta** | Cột D | **Đầu vào (Trọng tâm)** | Nội dung chi tiết về nhu cầu, tài chính, vị trí mong muốn của khách. |
| **diem_so** | Cột E | **Đầu ra (AI cập nhật)** | Điểm số đánh giá tổng hợp từ AI dựa trên phân tích ngôn ngữ. |
| **phan_loai** | Cột F | **Đầu ra (AI cập nhật)** | Phân hạng khách hàng (**VIP** / **Tiềm năng** / **Trung bình** / **Rác**). |
| **ly_do** | Cột G | **Đầu ra (AI cập nhật)** | Giải thích ngắn gọn và tường minh lý do AI đưa ra điểm số này. |

---

## 🎯 2. Quy Tắc Chấm Điểm Chi Tiết (Scoring Logic)

Điểm khởi đầu mặc định của mỗi khách hàng là **0 điểm**. AI sẽ tiến hành phân tích ngữ cảnh và từ khóa trong cột `nhu_cau_mo_ta` để cộng hoặc trừ điểm theo các quy tắc dưới đây:

### 🚀 A. Nhóm Cộng 50 Điểm: Khách Hàng VIP / Siêu Tiềm Năng
> [!NOTE]
> Chỉ cần phát hiện **một trong các yếu tố** sau đây, khách hàng sẽ được cộng ngay **50 điểm** và xếp vào nhóm ưu tiên đặc biệt.

| Tiêu chí phân tích | Từ khóa / Ngữ cảnh nhận diện | Ví dụ minh họa |
| :--- | :--- | :--- |
| **Ngân sách lớn** | Số tiền cụ thể **từ 20 tỷ VNĐ trở lên** hoặc chứa: `"tài chính mạnh"`, `"ngân sách không giới hạn"`, `"tài chính không thành vấn đề"`. | *"Cần mua biệt thự ngân sách 25 tỷ, tài chính có sẵn không cần vay."* |
| **Phân khúc cao cấp** | Các sản phẩm Luxury: `"Biệt thự đơn lập"`, `"Penthouse"`, `"Shophouse mặt đường lớn"`, `"Quỹ đất công nghiệp"`, `"Sàn văn phòng diện tích lớn"`. | *"Tìm thuê shophouse mặt đường lớn để mở chuỗi nhà hàng."* |
| **Vị trí đắc địa** | Địa điểm đắt giá: `"Quận 1"`, `"Ven sông"`, hoặc các dự án siêu đô thị lớn `"Vinhomes Ocean Park"`, `"Phú Mỹ Hưng"`. | *"Tìm căn hộ ven sông Vinhomes Ocean Park 3 phòng ngủ hướng mát."* |
| **Đối tượng khách VIP** | Chân dung khách hàng cao cấp: `"Chủ doanh nghiệp"`, `"Nhà đầu tư chuyên nghiệp"`, `"Mua sỉ"`, `"Mua số lượng lớn"`, `"Mua gom đất"`. | *"Tôi là chủ doanh nghiệp cần mua sàn văn phòng diện tích lớn tại trung tâm."* |
| **Tính cấp thiết & Pháp lý** | Cam kết rõ ràng, minh bạch: `"Pháp lý chuẩn 100%"`, `"Sổ hồng riêng"`, `"Muốn gặp trực tiếp chủ đầu tư để đàm phán"`. | *"Mua đất nền có sổ hồng riêng, pháp lý chuẩn 100%, muốn gặp chủ nhà ngay."* |

---

### ⚠️ B. Nhóm Trừ 50 Điểm: Khách Hàng Rác / Không Tiềm Năng
> [!WARNING]
> Nếu phát hiện bất kỳ dấu hiệu nào dưới đây, khách hàng sẽ bị **trừ ngay 50 điểm** (điểm âm) để lọc bỏ khỏi danh sách chăm sóc của Sales.

| Tiêu chí phân tích | Dấu hiệu nhận diện | Ví dụ minh họa |
| :--- | :--- | :--- |
| **Yêu cầu phi thực tế** | Tìm mua bất động sản với giá thấp vô lý so với mặt bằng thực tế thị trường. | *"Tìm mua nhà Quận 1 có sổ đỏ giá 1 tỷ."* hoặc *"Cần tìm nhà trung tâm có sân vườn hồ bơi giá 300 triệu."* |
| **Không có nhu cầu thực** | Các câu từ từ chối: `"Nhầm số"`, `"Không có nhu cầu"`, `"Dữ liệu cũ"`, `"Nhầm ngành"`, `"Không quan tâm BĐS"`. | *"Khách hàng nhầm số, không có nhu cầu về bất động sản."* |
| **Không thiện chí** | Thái độ thờ ơ, cợt nhả: `"Hỏi giá cho vui"`, `"Chưa có ý định mua"`, `"Thái độ không hợp tác"`. | *"Gọi điện chỉ hỏi giá cho vui chứ chưa muốn mua lúc này."* |
| **Spam / Quảng cáo** | Chứa nội dung quảng cáo ngành khác: `"Bảo hiểm"`, `"Vay vốn"`, `"Mời chào dịch vụ marketing"`, `"Đăng tin hộ"`. | *"Chào anh chị bên em cung cấp dịch vụ bảo hiểm nhân thọ trọn gói..."* |
| **Lỗi liên lạc** | Trạng thái kết nối hỏng: `"Thuê bao"`, `"Gọi nhiều lần không bắt máy"`, `"Không phản hồi Zalo"`. | *"Số điện thoại thuê bao, nhắn tin Zalo không trả lời."* |

---

### 📊 C. Nhóm Trung Tính (Giữ Nguyên Điểm Hoặc Cộng Nhẹ từ 0 đến 10 Điểm)
*Áp dụng cho các nhu cầu thực tế ở phân khúc phổ thông và cần thêm thời gian nuôi dưỡng:*
* **Phân khúc tầm trung (+5 đến +10 điểm):** Khách hàng tìm mua chung cư, nhà phố tầm trung có ngân sách từ **3 tỷ đến dưới 10 tỷ VNĐ**.
* **Hỗ trợ tài chính (+5 điểm):** Khách hàng có nhu cầu thực nhưng cần `"vay ngân hàng"`, `"cân nhắc chính sách trả góp"`, `"chờ duyệt hồ sơ"`.
* **Cần tư vấn thêm (+5 điểm):** Khách hàng thiện chí nhưng còn phân vân về pháp lý, quy hoạch hoặc cần tư vấn sâu hơn về vị trí.

---

## 🔮 3. Tiêu Chuẩn Phân Loại Khách Hàng (Rank Classification)

Sau khi tổng hợp điểm số từ cột `nhu_cau_mo_ta`, AI sẽ xếp khách hàng vào **4 nhóm phân loại** sau để cập nhật vào cột `phan_loai`:

```mermaid
graph TD
    Start([Bắt đầu chấm điểm: 0đ]) --> Process[Phân tích cột nhu_cau_mo_ta]
    Process --> Calc{Tổng điểm Score}
    
    Calc -->|Score >= 50| VIP[💎 VIP]
    Calc -->|10 <= Score < 50| Potential[⭐️ TIỀM NĂNG]
    Calc -->|0 <= Score < 10| Average[👤 TRUNG BÌNH]
    Calc -->|Score < 0| Trash[🗑️ RÁC / LOẠI BỎ]
    
    VIP --> Update[Cập nhật Diem_So, Phan_Loai, Ly_Do vào Google Sheet]
    Potential --> Update
    Average --> Update
    Trash --> Update
```

1. **💎 VIP (Điểm số >= 50):** 
   - *Hành động:* Sales VIP chăm sóc ngay lập tức trong vòng 15 phút.
2. **⭐️ TIỀM NĂNG (10 <= Điểm số < 50):**
   - *Hành động:* Sales liên hệ chăm sóc trong ngày.
3. **👤 TRUNG BÌNH (0 <= Điểm số < 10):**
   - *Hành động:* Đưa vào chiến dịch gửi email marketing hoặc gọi điện khi rảnh.
4. **🗑️ RÁC / LOẠI BỎ (Điểm số < 0):**
   - *Hành động:* Tự động ẩn hoặc bỏ qua để tránh lãng phí tài nguyên.

---

## 🤖 4. Hướng Dẫn Vận Hành Cho AI (AI Execution Guidelines)

Khi quét dữ liệu từ Google Sheet, AI cần tuân thủ nghiêm ngặt các chỉ thị sau:

1. **Đọc hiểu ngữ cảnh sâu:** Không chỉ quét từ khóa thô, AI phải phân tích toàn bộ câu để tránh bị đánh lừa bởi các phủ định (Ví dụ: *"Ngân sách không phải 20 tỷ"* -> Không được tính VIP).
2. **Đưa ra lý do (ly_do) chi tiết & minh bạch:** Giải thích rõ ràng các điểm cộng/trừ để Sales hiểu lý do đằng sau điểm số.
3. **Định dạng đầu ra chuẩn JSON:** Khi chạy tự động hóa hoặc tích hợp API, luôn định dạng kết quả xử lý mỗi hàng dưới dạng cấu trúc sau:

```json
{
  "id": 1,
  "diem_so": 50,
  "phan_loai": "VIP",
  "ly_do": "Khách hàng tìm thuê mặt bằng kinh doanh shophouse mặt đường lớn tại Quận 1 (+50 điểm: Phân khúc shophouse mặt đường lớn & Vị trí Quận 1)."
}
```

```json
{
  "id": 2,
  "diem_so": -50,
  "phan_loai": "Rác",
  "ly_do": "Khách hàng nhầm số, không có nhu cầu thực tế về bất động sản (-50 điểm: Dữ liệu lỗi nhầm số)."
}
```
