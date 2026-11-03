---
name: skill-eval-gate
description: Validates an AI skill under development by running delta evals (with vs without skill), regression vs baseline, cross-model/tool stability, fresh-context portability, and token cost; returns a KEEP / REWRITE / DROP verdict. Use when the user is creating or editing a skill and asks whether it is worth keeping, needs a rewrite, or is unnecessary. Triggers on "eval skill", "đánh giá skill", "skill có đáng dùng không", "skill-eval-gate", "benchmark skill".
---

# Skill Eval Gate

## Mục đích
Trả lời đúng 3 câu hỏi (theo chuẩn Google/Anthropic/OpenAI/Nvidia):
1. Gắn skill vào có thực sự tốt hơn lúc chưa gắn không?
2. Sau khi sửa, chất lượng đi lên hay đi xuống?
3. Khi đổi model / tool / fresh context, skill còn chạy đúng không?

## Nguyên tắc bất biến (KHÔNG drift)
1. **Chỉ dùng harness + bộ test có sẵn của user.** Không tự dựng harness mới, không bịa kết quả, không chạy ngầm.
2. **Mọi kết luận phải kèm số liệu thật từ harness.** Không "chạy vài lần thấy ổn".
3. **Không thực thi gì trước khi xác nhận với user** (harness ở đâu, lệnh chạy, bộ test, baseline, ngưỡng).
4. **Đo theo từng tiêu chí**, không chỉ điểm tổng  đặc biệt correctness.
5. **Delta là thước đo chuẩn**  bật/tắt đều pass thì skill vô tác dụng.

## Bước 0  Thu thập context (hỏi trước, không đoán)
Hỏi user và chờ xác nhận:
- Skill hiện tại: path / version / mô tả ngắn
- Baseline: snapshot bản trước, hoặc "không có skill"
- Harness: vị trí + lệnh chạy + bộ test hiện có (số case, tiêu chí pass/fail)
- Ngưỡng chấp nhận: `delta_min`, `cost_max`, model/tool đích cần kiểm
- Có cần kiểm **fresh context** (session mới, không kế thừa context session này) không?

Nếu thiếu bất kỳ mục nào  **dừng, báo thiếu, không tự suy diễn**.

## Bước 1  Delta có-skill vs không-skill
Chạy cùng bộ test ở 2 nhánh trên harness hiện có:
- Nhánh A: baseline (không skill / bản cũ)
- Nhánh B: có skill hiện tại
So sánh **từng tiêu chí**.
 Delta  0 ở mọi tiêu chí  skill vô tác dụng (xem BỎ).

## Bước 2  Regression so với baseline
Chạy bộ test cũ trên bản skill mới, so baseline.
 Tiêu chí nào tụt  ghi rõ regression, chỉ ra phần skill gây tụt.

## Bước 3  Cross-model / cross-tool
Chạy lại bộ test trên model/tool đích (nếu khác môi trường hiện tại).
 Pass trên A, fail trên B  skill không portable; ghi rõ giới hạn hoặc viết lại.

## Bước 4  Fresh context
Chạy lại trong **session mới / context sạch** (không kế thừa hội thoại đang tạo skill).
 Nếu chỉ pass khi có context session hiện tại  skill phụ thuộc context, cần viết lại cho self-contained.

## Bước 5  Cost
Đo token/chi phí cả 2 nhánh.
 Cost tăng mà delta không tăng tương ứng  không đáng.

## Bước 6  Verdict (chọn đúng 1)
- **GIỮ**: delta > `delta_min` ở 1 tiêu chí quan trọng, không regression, portable (model/tool + fresh context), cost  `cost_max`.
- **VIẾT LẠI**: có regression / không portable / cost vượt ngưỡng / delta dương nhưng < `delta_min`.
- **BỎ**: delta  0 ở mọi tiêu chí (tắt skill vẫn pass), hoặc cost tăng mà không có lợi ích đo được.

## Cấm kỵ
- Không chạy lệnh/benchmark khi chưa xác nhận harness + lệnh với user.
- Không tuyên bố "đã test" nếu chưa thực thi harness thật.
- Không suy diễn kết quả từ vài lần chạy tay.
- Không tự thêm tiêu chí/ngưỡng ngoài dữ liệu user cung cấp  thiếu thì hỏi.
- Không bỏ số liệu gốc khi báo cáo.
- Không đổi quy trình giữa các lần chạy (drift).

## Checklist trước khi kết luận
- [ ] Đã hỏi + xác nhận harness, lệnh chạy, bộ test, baseline, ngưỡng
- [ ] Đã chạy cả baseline và có-skill trên harness thật
- [ ] So sánh theo từng tiêu chí, không chỉ tổng
- [ ] Đã kiểm cross-model/tool nếu có yêu cầu
- [ ] Đã kiểm fresh context nếu có yêu cầu
- [ ] Đã đo cost
- [ ] Verdict khớp số liệu, không có kết luận thiếu căn cứ
