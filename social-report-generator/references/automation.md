# Automation và giới hạn

## Chạy lại bằng một lệnh

Đặt toàn bộ tham số vào `config.json` (xem `examples/config.json`), sau đó:

```bash
python <skill-dir>/scripts/generate_report.py --config "duong/dan/config.json"
```

Đường dẫn tương đối trong config được tính từ thư mục chứa config, nên có thể
đóng gói cả thư mục khách hàng và chạy ở máy khác mà không sửa lệnh.

Tham số CLI ghi đè config, ví dụ đổi chu kỳ:

```bash
python <skill-dir>/scripts/generate_report.py \
  --config "khach-hang/config.json" \
  --period "01/11/2026 - 30/11/2026"
```

## Mức độ tự động của từng nguồn

| Nguồn | Tự động? | Cách làm |
|---|---|---|
| YouTube | Có, nếu có `yt-dlp` | `--youtube "https://www.youtube.com/channel/<id>/shorts"` |
| TikTok | Một phần | Tải CSV export về đúng thư mục; config trỏ tới file |
| Facebook | Một phần | Tải CSV export từ Meta Business Suite; config trỏ tới file |
| Người theo dõi | Không hoàn toàn | Export từ dashboard hoặc nhập tay CSV/JSON |
| Ngày bật tin nhắn | Không | Xem Meta Business Suite > Hộp thư, ghi vào milestones JSON |

TikTok và Facebook không có API công khai miễn phí cho số liệu follower/lượt xem
của trang. Các dịch vụ bên thứ ba có thể tự động hóa nhưng phát sinh chi phí và
điều khoản sử dụng; skill này không gọi dịch vụ trả phí.

## Quy trình automation gợi ý

1. Tạo thư mục khách hàng, ví dụ `khach-hang/agrimind/inputs/`.
2. Đặt file export với tên cố định: `tiktok.csv`, `facebook.csv`, `youtube.json`.
3. Tạo `config.json` trỏ tới các tên cố định đó.
4. Mỗi kỳ, thay file export rồi chạy lại đúng một lệnh.
5. Lưu output vào `output/` để giữ lịch sử. Tên file tự động có dạng
   `<PREFIX>_<THƯƠNG HIỆU>_<ĐƠN VỊ>_<YYYY-MM-DD>` nên các kỳ không ghi đè nhau.

Có thể đặt lệnh trong Task Scheduler (Windows) hoặc cron, miễn là file export đã
có sẵn. Không tự động tải file từ tài khoản người dùng khi chưa được phép.

## Đánh đổi

- **Thủ công:** ít cấu hình, nhưng mỗi kỳ phải truyền nhiều đường dẫn.
- **Automation:** chạy lại nhanh, ít sai sót, nhưng cần giữ đúng cấu trúc thư
  mục, đúng tên file, và cài `yt-dlp` nếu lấy YouTube trực tiếp.
- **Follower:** dù chọn cách nào, số follower vẫn phải lấy từ dashboard. Không có
  file thì báo cáo để trống, không ước lượng.

## Bảo mật và chi phí

- Toàn bộ xử lý local; không gửi dữ liệu lên dịch vụ ngoài.
- Không cần credit/API key.
- File export có thể chứa dữ liệu nội bộ; chỉ đọc, không sửa file gốc.
- Script không tự tải, không đăng nhập, không gọi API của TikTok/Facebook.

## Lỗi thường gặp

| Hiện tượng | Nguyên nhân | Xử lý |
|---|---|---|
| `Không tìm thấy dòng tiêu đề` | Export đổi ngôn ngữ/cột | Đối chiếu `references/input-contract.md`, hoặc đổi header về tên chuẩn |
| `Không tìm thấy yt-dlp` | Chưa cài | `pip install yt-dlp` hoặc xuất JSON trước |
| `Không tìm thấy Chrome/Edge` | Không có trình duyệt | Truyền `--chrome` hoặc `--html-only` |
| Follower hiện “Chưa có dữ liệu” | Thiếu ảnh chụp đầu kỳ | Bổ sung mốc trước ngày bắt đầu kỳ |
| Ngày Facebook lệch | File dùng DD/MM thay vì MM/DD | Kiểm tra cột ngày; script tự nhận nếu dữ liệu đủ rõ |
