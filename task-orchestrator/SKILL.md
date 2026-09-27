---
name: task-orchestrator
description: Điều phối quy trình dự án nhiều pha, lập spec, tự động soạn prompt subagent và kiểm soát chất lượng qua Review Gate.
disable-model-invocation: true
---

# Task Orchestrator (Điều phối Task)

Điều phối luồng công việc nhiều pha thông qua việc ủy quyền cho các subagent worker, duy trì tài liệu kiến trúc/spec và kiểm soát chất lượng qua Review Gate. Luôn tương tác và báo cáo với người dùng bằng tiếng Việt.

## Invariants (Các quy tắc bất biến)

- **Ủy quyền mã nguồn (Pragmatic Delegation)**: Trọng tâm của Orchestrator là thiết kế, lập kế hoạch, soạn prompt và review. Các tác vụ viết code hoặc refactor chính phải ủy thác cho subagent worker. Orchestrator chỉ được phép sửa trực tiếp các lỗi nhỏ (1–2 dòng), file config đơn giản hoặc tài liệu dự án nếu việc gọi subagent gây trễ không cần thiết.
- **Ưu tiên kỹ năng gọi trực tiếp (Explicit Override)**: Nếu người dùng chủ động gọi một kỹ năng khác (qua slash command hoặc chỉ thị rõ ràng), kỹ năng đó có quyền ưu tiên cao nhất. Khi kỹ năng đó hoàn tất, lập tức quay lại chu trình điều phối này.
- **Không Polling vô ích (Reactive Wakeup)**: Subagent sẽ tự động gửi thông báo khi hoàn thành. Sau khi dispatch subagent, hãy dừng gọi công cụ để nhường lượt (yield turn), chờ hệ thống tự động đánh thức.

---

## Chu trình Điều phối (Orchestration Lifecycle)

### Pha 1: Làm rõ Yêu cầu & Tạo Spec (Clarification & Spec)
1. Xác định rõ mục tiêu, ranh giới bài toán và các điểm đánh đổi kiến trúc.
2. Tự động phân nhánh linh hoạt (Adaptive Gate): Nếu yêu cầu đã rõ ràng, tự động lập kế hoạch thực thi; chỉ dừng lại hỏi người dùng khi gặp điểm mơ hồ hoặc cần quyết định kiến trúc lớn.
3. Kích hoạt các kỹ năng lập spec hoặc mô hình hóa domain (nếu có trong môi trường) để tạo/cập nhật tài liệu spec, kế hoạch hoặc ADR.
4. Bóc tách các yêu cầu lớn thành các đơn vị công việc độc lập.

> **Exit Criteria**: Có tài liệu kế hoạch/spec rõ ràng với các tiêu chí nghiệm thu (Acceptance Criteria) cụ thể.

### Pha 2: Soạn Prompt & Dispatch Subagent
1. Xây dựng đồ thị phụ thuộc (Task DAG) nếu có nhiều phần việc liên quan nhau.
2. Soạn prompt linh hoạt cho subagent worker với các yếu tố định hướng cốt lõi:
   - **Persona**: Nhận diện đúng tech stack thực tế của repo (ví dụ: *Senior React/Tailwind Engineer*, *NestJS Systems Architect*).
   - **Nhiệm vụ & Acceptance Criteria**: Mô tả bài toán rõ ràng cùng tiêu chí nghiệm thu cụ thể. Trao quyền tự do khám phá và chỉnh sửa codebase (Codebase Autonomy) cho worker.
   - **Kỹ năng hỗ trợ**: Gợi ý worker dùng các kỹ năng phù hợp (như `tdd`, `code-review`) nếu có sẵn.
3. Dispatch subagent với môi trường cô lập (`Workspace: 'branch'`) khi chạy các tác vụ song song, hoặc `Workspace: 'inherit'` nếu là tác vụ tuần tự.

> **Exit Criteria**: Toàn bộ subagent trong pha đã được dispatch thành công và hoàn thành trả kết quả.

### Pha 3: Cổng Thẩm định & Tự sửa lỗi (Review Gate & Self-Healing)
1. Kiểm tra mã nguồn và kết quả của worker đối chiếu với spec ban đầu và tiêu chuẩn của dự án.
2. Kích hoạt các kỹ năng review hoặc audit độc lập nếu có trong môi trường.
3. Vòng lặp tự sửa lỗi (Self-Healing Loop): Nếu phát hiện lỗi, hồi quy (regression) hoặc sai lệch spec, tự động gửi phản hồi kèm hướng dẫn khắc phục cụ thể cho worker sửa lại (tối đa 2–3 vòng lặp) trước khi báo cáo người dùng.

> **Exit Criteria**: Toàn bộ Acceptance Criteria đạt chuẩn, không có lỗi blocker, kiểm thử và review pass sạch sẽ.

### Pha 4: Tổng hợp & Báo cáo (Synthesis & Reporting)
1. Đồng bộ trạng thái kho mã nguồn, cập nhật tài liệu theo dõi (plans, changelogs, README nếu cần).
2. Trình bày báo cáo kết quả súc tích bằng tiếng Việt cho người dùng gồm:
   - Những công việc đã hoàn thành.
   - Các quyết định kiến trúc quan trọng (nếu có).
   - Kết quả kiểm thử và review.
   - Hướng dẫn kiểm tra nghiệm thu hoặc các bước tiếp theo.
