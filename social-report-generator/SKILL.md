---
name: social-report-generator
description: Tạo báo cáo hiệu suất mạng xã hội (TikTok, Facebook Reels, YouTube Shorts) dạng chi tiết hoặc tổng quan tăng trưởng, xuất HTML/PDF khổ A4 theo giao diện Kami với font Times New Roman, có mục khuyến nghị hướng đi dựa trên số liệu. Dùng khi người dùng cần báo cáo social, báo cáo nghiệm thu, báo cáo tổng quan/tăng trưởng, tổng hợp lượt xem và người theo dõi từ file export TikTok Studio, Meta Business Suite, YouTube; hoặc cần tự động hóa việc lập báo cáo theo config.
---

# Social Report Generator

Tạo báo cáo từ dữ liệu export của TikTok, Facebook Reels và YouTube Shorts.
Có hai loại báo cáo, **không có loại mặc định**.

## 1. Luôn hỏi loại báo cáo trước khi làm

Chạy lệnh sau để lấy danh sách đầy đủ và hỏi người dùng:

```bash
python <skill-dir>/scripts/generate_report.py --print-intake
```

Hỏi rõ: **“Anh/chị muốn báo cáo chi tiết hay báo cáo tổng quan tăng trưởng?”**
Không tự chọn thay. Nếu người dùng chưa trả lời, dừng lại và chờ.

| Loại | Dùng khi | Có link từng video? |
|---|---|---|
| `detailed` | Cần bảng từng video, permalink, KPI từng nền tảng, top video | Có |
| `overview` | Cần bức tranh tổng quan: tổng view, tăng trưởng theo kỳ, follower, video nổi bật, mốc thời gian | **Không** |

Cả hai loại đều có mục **Khuyến nghị hướng đi**, suy ra từ chính số liệu của
báo cáo (xem mục 5).

Với `overview`, hỏi thêm cách gộp kỳ (ví dụ `6-7,8,9,10`). Không tự gộp nếu
người dùng chưa nói.

## 2. Thông tin cần cung cấp

**Bắt buộc cho cả hai loại**

- Tên thương hiệu.
- Đơn vị thực hiện.
- Chu kỳ dạng `DD/MM/YYYY - DD/MM/YYYY`.
- Ít nhất một file export: TikTok CSV, Facebook CSV hoặc YouTube JSON/URL.

**Riêng `detailed`**

- File export đầy đủ của các nền tảng cần báo cáo (càng đủ càng tốt).
- Số lượng top video nếu muốn khác mặc định 8.

**Riêng `overview`**

- Cách gộp kỳ, ví dụ `6-7,8,9,10`.
- File người theo dõi (CSV/JSON) nếu muốn có mục tăng follower. Không có thì
  báo cáo ghi **“Chưa có dữ liệu”**, không ước lượng.
- File mốc thời gian nếu đã biết ngày bật tin nhắn hoặc muốn ghim mốc 1.000 view
  do người dùng xác nhận.

**Tùy chọn**

- `--top-n`, `--config`, `--chrome`, `--output-html`, `--output-pdf`.
- `--theme kami|classic`: `kami` là mặc định (giao diện Kami, giấy parchment,
  chữ Times New Roman); `classic` là giao diện xanh cũ.

**Tên file xuất**

Skill tự đặt tên, không dấu, viết hoa, nối bằng `_`, kèm ngày xuất:

```
BAO_CAO_TONG_QUAN_<THUONG_HIEU>_<DON_VI>_<YYYY-MM-DD>.html
BAO_CAO_TONG_QUAN_<THUONG_HIEU>_<DON_VI>_<YYYY-MM-DD>.pdf
BAO_CAO_CHI_TIET_<THUONG_HIEU>_<DON_VI>_<YYYY-MM-DD>.html/.pdf
```

Ví dụ: `BAO_CAO_TONG_QUAN_AGRIMIND_NOVA_MEDIA_2026-11-03.pdf`. Chỉ đổi tên khi
người dùng chỉ định `--output-html` / `--output-pdf`; khi đó giữ nguyên quy tắc
không dấu nếu người dùng không yêu cầu khác.

**Tự động hóa (tùy chọn, cấu hình phức tạp hơn)**

Có thể chạy toàn bộ bằng `--config config.json` thay vì nhiều cờ CLI. Đổi lại:

- Đường dẫn file export phải cố định trong config.
- YouTube lấy trực tiếp bằng URL cần cài `yt-dlp`; không có thì xuất JSON trước.
- Follower vẫn phải export thủ công từ dashboard (không có API miễn phí).
- Toàn bộ chạy local, 0 credit, không gọi API trả phí.

Khi người dùng hỏi có thể tự lấy dữ liệu không, nêu rõ các đánh đổi này trước khi
chọn.

## 3. Cách lấy dữ liệu

| Dữ liệu | Nguồn |
|---|---|
| TikTok | [TikTok Studio](https://www.tiktok.com/creator-center/analytics) > Analytics > Content > Export CSV |
| Facebook Reels | [Meta Business Suite](https://business.facebook.com/latest/insights/content) > Insights > Content > Export CSV |
| YouTube | [YouTube Studio](https://studio.youtube.com) > Analytics > Content, hoặc JSON metadata / URL nếu máy có `yt-dlp` |
| Người theo dõi | Facebook: [Meta Business Suite > Followers](https://business.facebook.com/latest/insights/followers). TikTok: [TikTok Studio > Followers](https://www.tiktok.com/creator-center/analytics/followers). YouTube: [YouTube Studio > Audience](https://studio.youtube.com). Xuất CSV hoặc nhập tay |
| Ngày bật tin nhắn | [Meta Business Suite > Hộp thư](https://business.facebook.com/latest/inbox) |

Không có API công khai miễn phí cho follower TikTok/Facebook. Không tự bịa số
follower, không suy ra từ lượt xem.

## 4. Chạy báo cáo

### Báo cáo chi tiết

```bash
python <skill-dir>/scripts/generate_report.py \
  --report-type detailed \
  --brand "AgriMind" \
  --agency "Nova Media" \
  --period "01/06/2026 - 30/10/2026" \
  --tiktok "path/Content.csv" \
  --facebook "path/Meta_Export.csv" \
  --youtube "path/yt_shorts.json" \
  --output-dir "path/output" \
  --top-n 10
```

### Báo cáo tổng quan tăng trưởng

```bash
python <skill-dir>/scripts/generate_report.py \
  --report-type overview \
  --brand "AgriMind" \
  --agency "Nova Media" \
  --period "01/06/2026 - 30/10/2026" \
  --groups "6-7,8,9,10" \
  --tiktok "path/Content.csv" \
  --facebook "path/Meta_Export.csv" \
  --youtube "path/yt_shorts.json" \
  --followers "path/followers.csv" \
  --milestones "path/milestones.json" \
  --output-dir "path/output" \
  --top-n 5
```

### Chế độ automation bằng config

Đặt toàn bộ tham số vào một file JSON rồi chạy lại một lệnh. Đường dẫn tương đối
trong config được tính từ thư mục chứa config.

```bash
python <skill-dir>/scripts/generate_report.py --config "path/config.json"
```

Xem mẫu tại `examples/config.json`. Đổi lại sự tiện lợi này, người dùng phải giữ
đúng cấu trúc file và đường dẫn; dữ liệu follower vẫn phải export thủ công.

## 5. Nội dung báo cáo

**Detailed**

- 5 KPI: tổng view, tổng video, TB view/video, tổng tương tác, ER.
- Bảng KPI từng nền tảng, donut tỷ trọng view.
- Top video nổi bật kèm biểu đồ và link gốc.
- Bảng từng video theo nền tảng, có permalink.
- **Khuyến nghị hướng đi** dựa trên số liệu.
- Nguồn dữ liệu và ghi chú xử lý.

**Overview**

- 5 KPI: tổng view, tổng video, TB view/video, tổng tương tác, tăng follower.
- Tỷ trọng nền tảng và đọc nhanh.
- Bảng tăng trưởng theo kỳ: số video, view, TB/video, tăng view so kỳ trước,
  follower cuối kỳ, tăng follower; kèm biểu đồ cột.
- Top video nổi bật **không kèm link**.
- **Khuyến nghị hướng đi** dựa trên số liệu.
- Mốc 1.000 view Facebook và mốc bật tin nhắn.
- Nguồn dữ liệu, ghi chú và ô “Dữ liệu cần bổ sung”.

### Mục Khuyến nghị hướng đi

Mục này lấy chính số liệu trong báo cáo để đề xuất 2-5 hướng đi, xếp theo mức
ưu tiên. Các nhóm căn cứ:

- Chênh lệch hiệu quả giữa các nền tảng (lượt xem/video, tỷ trọng video so với
  tỷ trọng lượt xem).
- Mức tập trung vào một vài video đỉnh.
- Xu hướng của kỳ gần nhất và nhịp đăng so với trung bình chu kỳ.
- Chênh lệch tỷ lệ tương tác giữa các nền tảng.
- Ngày trong tuần có hiệu suất cao (chỉ khi có ít nhất 3 video/ngày đó).
- Dữ liệu còn thiếu (follower, ngày bật tin nhắn, link video).

Mỗi khuyến nghị có hai phần: **Dựa trên số liệu** (con số cụ thể) và **Hướng đi**
(hành động thử nghiệm). Không dùng dữ liệu ngoài báo cáo, không khẳng định nhân
quả; luôn kèm ghi chú kiểm chứng bằng một chu kỳ thử nghiệm.

## 6. Giao diện Kami và template

Mặc định `--theme kami`. Template nằm trong skill, không phụ thuộc cài đặt ngoài:

```
templates/kami/base.html              khung HTML
templates/kami/styles.css             CSS Kami (parchment, ink blue, TNR)
templates/kami/cover.html             bìa
templates/kami/toc.html, toc-item.html
templates/kami/chapter.html           mở chương
templates/kami/glance.html, glance-cell.html
templates/kami/table.html
templates/kami/figure.html
templates/kami/recommendation.html, recommendations.html
templates/kami/milestone-card.html, takeaway.html, callout.html, footer.html
```

Khi người dùng muốn đổi giao diện, sửa trực tiếp các file này (không sửa PDF).
Mỗi file dùng placeholder dạng `{{TEN}}`; renderer thay bằng dữ liệu thật.

Nếu máy đã cài skill **Kami**, có thể tham chiếu thêm bộ template đầy đủ của
Kami (resume, one-pager, white paper, slide). Nếu chưa có, hướng dẫn cài tại
`https://github.com/tw93/kami`. Báo cáo vẫn chạy được khi không có skill Kami vì
template cần thiết đã đóng gói trong skill này.

## 7. Quy tắc dữ liệu (không thương lượng)

1. **Không bịa** tiêu đề, ngày, ID, số liệu hay link. Tiêu đề trống hiển thị
   `Video <nền tảng> ngày DD/MM/YYYY`.
2. Thiếu dữ liệu ghi **“Chưa có dữ liệu”** kèm nơi lấy; không ghi 0 thay thế.
3. Không đưa link từng video vào báo cáo `overview`.
4. Mốc Facebook 1.000 view được **suy ra** từ dữ liệu export; ghi rõ nguồn
   “Suy ra từ dữ liệu xuất”. Ngày bật tin nhắn không suy ra được — thiếu thì
   ghi thiếu và trỏ tới Meta Business Suite > Hộp thư.
5. Số liệu là ảnh chụp tại thời điểm export; view là lũy kế.
6. Mọi chữ trong HTML/PDF dùng **Times New Roman**; khổ A4.
7. Khuyến nghị chỉ được suy ra từ số liệu trong báo cáo. Không thêm dữ liệu thị
   trường, không bịa benchmark, không biến tương quan thành nhân quả.
8. Không dùng em dash trong nội dung PDF (Kami coi là lỗi style); dùng dấu phẩy,
   hai chấm hoặc en dash.

## 8. Kiểm tra sau khi chạy

- File HTML và PDF tồn tại, mở được; PDF có tiếng Việt và font Times New Roman.
- Tên file không dấu, viết hoa, nối bằng `_`, có ngày xuất `YYYY-MM-DD`.
- Tổng view/số video khớp file export; không lẫn thương hiệu hay chu kỳ cũ.
- `overview`: không có link từng video (`/video/`, `/photo/`, `/reel/`, `/shorts/`).
- Thiếu follower/mốc tin nhắn thì báo cáo phải hiện “Chưa có dữ liệu”, không có
  số 0 giả.
- Có mục “Khuyến nghị hướng đi” với số liệu cụ thể, không phải lời khuyên chung.
- Giao diện Kami: nền parchment, chữ Times New Roman, mục lục có số trang.

## 9. Lỗi thường gặp

| Lỗi | Cách xử lý |
|---|---|
| `Thiếu --report-type` | Hỏi người dùng chọn detailed/overview; không tự điền |
| `Không tìm thấy dòng tiêu đề` | File export khác định dạng; xem `references/input-contract.md` |
| `Không tìm thấy Chrome/Edge` | Truyền `--chrome` hoặc dùng `--html-only` rồi in PDF bằng trình duyệt |
| `Thiếu template Kami` | Cài lại skill (thư mục `templates/kami/` bị thiếu); có thể tham chiếu Kami tại `https://github.com/tw93/kami` |
| `Không tìm thấy yt-dlp` | `pip install yt-dlp`, hoặc xuất JSON metadata trước |
| Ngày Facebook sai | Script tự nhận MM/DD/YYYY; kiểm tra lại file nếu có cả hai thành phần >12 |

Chi tiết định dạng file: `references/input-contract.md`.
Chi tiết automation và giới hạn: `references/automation.md`.
