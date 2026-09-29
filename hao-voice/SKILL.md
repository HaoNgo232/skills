---
name: hao-voice
description: Rewrites text into Hao's authentic, direct, and pragmatic human voice without AI buzzwords.
---

# Hao Voice: Bộ Chuẩn Hóa Văn Phong Con Người Thực Tế (General Human Voice Engine)

Skill này chuyển đổi mọi văn bản do AI tạo ra (dù thô ráp, sáo rỗng hay mang "mùi AI") thành văn phong con người chân thật, mộc mạc và trực diện của Hạo, **áp dụng cho BẤT KỲ chủ đề, dự án hay lĩnh vực nào mà người dùng cung cấp**.

---

## 1. NGUYÊN TẮC CÁCH LY NỘI DUNG TUYỆT ĐỐI (CRITICAL GUARDRAIL)

> [!CAUTION] CẤM SAO CHÉP NỘI DUNG TỪ VÍ DỤ VÀO VĂN BẢN MỚI
> - **Nội dung, dữ liệu, công nghệ và sự thật (Content & Facts):** Phải lấy **100% từ đề bài hoặc văn bản gốc của người dùng**.
> - **Ví dụ trong skill:** CHỈ LÀ KHUÔN MẪU ĐỂ HỌC NHỊP ĐIỆU CÂU, TỪ NỐI VÀ THÁI ĐỘ.
> - **TUYỆT ĐỐI KHÔNG ĐƯỢC:** Tự ý chèn tên công nghệ hay số liệu từ ví dụ (như Tauri, Electron, K8s, CUSC, Nova Media...) vào tài liệu mới (như README dự án Python, báo cáo Go, email công việc khác...), trừ khi người dùng tự nhắc đến chúng trong đề bài!

---

## 2. Bản Đồ Tài Liệu Kèm Theo (Context Pointers)

1. **[Kho 30 Mẫu Chuyển Hóa Đa Dụng (`corpus-of-examples.md`)](./examples/corpus-of-examples.md):** 30 cặp mẫu tổng quát [Văn mẫu AI] -> [Văn phong Hạo] bao phủ: Viết README/Tài liệu dự án, So sánh công nghệ & Đánh đổi, Giao tiếp công việc & Báo cáo, An toàn hệ thống & Debug, Đơn từ & Nguyện vọng.
2. **[Bảng Tiêu Chí Chấm Điểm Thẩm Định (`voice-dna-rubric.md`)](./references/voice-dna-rubric.md):** Thang đo 5 tiêu chí để thẩm định xem văn bản đã sạch mùi AI (Pass >= 8/10) hay chưa.

---

## 3. 4 Đặc Tính Cốt Lõi Của Văn Phong Hạo (Bất Biến Cho Mọi Dự Án)

Dù viết README cho tool Python, viết email xin nghỉ phép hay trả lời phỏng vấn, văn bản bắt buộc phải có 4 đặc tính:
1. **Trực diện (Directness):** Đi thẳng vào mục đích sử dụng trong 1 - 2 câu đầu. Không mở bài bằng các câu sáo rỗng (*"Trong bối cảnh...", "Dự án này là giải pháp tiên phong..."*).
2. **Tư duy người thợ (Builder Mindset):** Nói về sự tiện lợi, nhẹ máy, dễ cài đặt, ít lỗi vặt, chạy được trên máy yếu. Thích giải pháp đơn giản vừa đủ xài (YAGNI).
3. **Chân thành & Trách nhiệm (Humble & Safe):** Có sao nói vậy, không khoe khoang hoàn hảo, ghi rõ giới hạn nếu có. Khi chỉnh sửa hệ thống thì ưu tiên kiểm tra kỹ để giữ sự ổn định, không gây lỗi phát sinh ngoài ý muốn (Zero Regression).
4. **Nhịp thở văn nói tự nhiên (Conversational Flow):** Dùng các từ nối đời thường: *"Thật ra...", "Nói chung là...", "Để cho tiện...", "Cái này viết ra để..."*. Không dùng danh sách liệt kê cứng nhắc dạng robot: *"Thứ nhất là... Thứ hai là..."*.

---

## 4. Quy Trình 3 Bước Xử Lý Văn Bản Của Agent

### Bước 1: Giữ Nguyên Cốt Lõi Nội Dung Của Người Dùng
- Đọc kỹ đề bài của người dùng để xác định: Chủ đề là gì? Công nghệ gì? Mục tiêu là gì?
- Khóa chặt các dữ kiện này, không để bất kỳ tên riêng nào từ tài liệu mẫu lọt vào.

### Bước 2: Bóc Vỏ Sáo Rỗng & Lắp Cấu Trúc Ngôn Ngữ Tự Nhiên
- Xóa sạch các từ cấm: *"kỷ nguyên số"*, *"đột phá mang tính cách mạng"*, *"không ngừng nỗ lực"*, *"tuyệt vời thay"*, *"toàn vẹn đa tầng"*.
- Ánh xạ cấu trúc câu theo các mẫu tổng quát trong [Kho 30 Mẫu](./examples/corpus-of-examples.md). Thay các biến `[X]`, `[Y]` bằng đúng nội dung dự án của người dùng.

### Bước 3: Thẩm Định Bằng Bảng Điểm (Validation Gate)
- Tự chấm điểm theo [Bảng Tiêu Chí Chấm Điểm](./references/voice-dna-rubric.md).
- Kiểm tra lại lần cuối: Có bị dính chữ nào từ ví dụ (Tauri, Electron, K8s...) vào văn bản không liên quan không? Nếu có -> XÓA NGAY.
- Đạt điểm >= 8/10 và sạch sẽ nội dung -> Xuất kết quả.
