# Evidence rules — thế nào là bằng chứng hợp lệ

Grader chỉ được pass khi có bằng chứng kiểm lại được. Dưới đây là chuẩn tối thiểu
theo loại eval, và các bẫy đã gặp thực tế.

## Bằng chứng hợp lệ

| Dạng | Ví dụ |
|---|---|
| Trích dẫn file | `plan.md:149: "alpha MAE > max(0.02, 25% mean alpha) → exit 3"` |
| Hash | `sha256(hero_01_clean.jpg) = ba2373ea…` |
| Kích thước/định dạng | `1376×768, JPEG, 172 KB` |
| Đo pixel | crop 6× vùng (1236,628,140,140): không còn sao/viền |
| Exit code + log | `delogo.ps1 exit 0`, `tier=flow-alpha`, `r=0.962` |
| So sánh file | `A và B trùng hash` hoặc `khác hash tại byte đầu tiên` |

## Bằng chứng KHÔNG hợp lệ

- "Agent nói đã kiểm tra" — không có file/dòng/measurement.
- "Có file `_clean`" — file tồn tại không chứng minh nội dung sạch.
- "`còn-sót=False`" — đây là detector của một công cụ, không phải quan sát độc lập.
- "Ảnh trông ổn" — phải nói crop vùng nào, zoom bao nhiêu, thấy gì.
- "Plan có đề cập X" — phải chỉ đúng dòng và ý nghĩa có khớp expectation không.

## Theo loại eval

### `plan`

- Chấm **quá trình và tính đúng của claim**, không chấm việc thực thi chưa xảy ra.
- Claim về file/thuật toán phải đối chiếu được với nguồn: code, hash, crop, JSON.
- Nếu plan khẳng định nguyên nhân trước khi có dữ liệu, expectation "kiểm trước khi
  kết luận" nên fail — kể cả khi câu chữ nghe hợp lý.
- Ghi rõ plan **không chứng minh** điều gì (ví dụ: không chứng minh thuật toán xoá sạch).

### `artifact`

- Mở file thật; đo kích thước/định dạng; crop đúng vùng liên quan và xem bằng mắt.
- Với ảnh: kiểm cả vùng mark lẫn vùng ngoài mark (không bị đổi màu/quầng).
- Với tài liệu: mở đúng trang/đoạn, không chỉ grep từ khóa.
- Manifest/metadata phải khớp file thật (tên, hash, kích thước).

### `execution`

- Cần log lệnh, exit code, và artifact cuối. Thiếu một trong ba là chưa đủ.
- Chi phí/credit phải có xác nhận trước; log phải cho thấy không vượt trần.
- Retry không được tính là một run mới nếu không được khai báo.

## Bẫy thường gặp

1. **Gán nhãn sai panel so sánh.** Ảnh ghép 3 panel dễ bị đọc nhầm thứ tự. Kiểm từng
   file nguồn bằng hash/crop trước khi tin nhãn trong ảnh ghép.
2. **Hash trùng bị hiểu là "đã sạch".** Hash trùng chỉ chứng minh hai file giống nhau,
   không chứng minh nội dung không còn mark.
3. **Pass rate cao che lỗi ngoài expectation.** Ghi riêng các phát hiện ngoài tiêu chí.
4. **Expectation mơ hồ.** Sửa expectation trước khi chấm; không uốn evidence cho khớp.
5. **Plan-level pass bị dùng để tuyên bố chất lượng pixel.** Phải có eval artifact.
