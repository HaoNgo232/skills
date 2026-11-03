# Định dạng đầu vào

Mọi file được đọc local. Không có API trả phí. Script bỏ qua dòng trống và tự
chuẩn hóa số kiểu `1.234`, `1,234`, `1 234`.

## 1. TikTok Studio — CSV

Nơi export: https://www.tiktok.com/creator-center/analytics (Analytics > Content > Export CSV).

Cần một dòng tiêu đề có ít nhất hai cột khớp (không phân biệt dấu/hoa thường):

| Trường | Tên cột thường gặp | Bắt buộc |
|---|---|---|
| Tiêu đề | `Video title`, `Tiêu đề` | Không (thiếu thì dùng nhãn theo ngày) |
| Link | `Video link`, `Link video` | Không (thiếu thì không có link) |
| Ngày đăng | `Post time`, `Thời gian đăng` | Có |
| Lượt xem | `Total views`, `Lượt xem` | Có |
| Like | `Total likes`, `Lượt thích` | Không |
| Bình luận | `Total comments`, `Bình luận` | Không |
| Chia sẻ | `Total shares`, `Chia sẻ` | Không |

## 2. Meta Business Suite — CSV

Nơi export: https://business.facebook.com/latest/insights/content (Insights > Content > Export CSV).

Header mẫu của bản export tiếng Việt:

- `ID tài sản video`
- `Tiêu đề` (thường trống)
- `Thời gian đăng`
- `Số người tiếp cận`
- `Lượt xem video trong tối thiểu 3 giây`
- `Cảm xúc`, `Bình luận`, `Lượt chia sẻ`
- `Permalink` / `Liên kết` nếu có

Lưu ý:

- Nhiều bản export **không có** cột permalink. Script để trống link thay vì tự
  ghép URL từ ID video.
- Nhiều bản export **không có tiêu đề**. Script dùng
  `Video Facebook Reels ngày DD/MM/YYYY`.
- Ngày có thể là `MM/DD/YYYY` hoặc `DD/MM/YYYY`; script tự nhận từ dữ liệu.
  Nếu cả hai thành phần đều có giá trị >12, script báo lỗi thay vì đoán.

## 3. YouTube — JSON

Nơi export: https://studio.youtube.com (Analytics > Content), hoặc
`yt-dlp --dump-single-json <kênh>`.

Nhận file JSON do `yt-dlp --dump-single-json` tạo, hoặc mảng entry có các khóa:

- `id`, `title`, `webpage_url`
- `upload_date` (`YYYYMMDD`) hoặc `timestamp`
- `view_count`, `like_count`, `comment_count`

Nếu truyền URL (`http://` hoặc `https://`), script gọi `yt-dlp`; cần cài
`pip install yt-dlp`. Không có `yt-dlp` thì xuất JSON trước rồi truyền đường dẫn.

Nếu entry không có `webpage_url` hoặc `url`, cột Link để trống thay vì tự ghép
`youtube.com/shorts/<id>`; quy tắc không bịa link áp dụng cho mọi nền tảng.

## 4. Người theo dõi — CSV hoặc JSON

Nguồn export:

- Facebook: Meta Business Suite > Insights > Followers
  (`https://business.facebook.com/latest/insights/followers`)
- TikTok: TikTok Studio > Analytics > Followers
  (`https://www.tiktok.com/creator-center/analytics/followers`)
- YouTube: YouTube Studio > Analytics > Audience (`https://studio.youtube.com`)

CSV tối thiểu 3 cột:

```csv
Nền tảng,Ngày,Người theo dõi
TikTok,31/05/2026,1200
TikTok,30/06/2026,1560
Facebook,31/05/2026,300
Facebook,30/06/2026,540
YouTube,31/05/2026,10
YouTube,30/06/2026,18
```

Tên cột chấp nhận: `platform`/`nền tảng`/`kênh`, `date`/`ngày`,
`followers`/`người theo dõi`.

JSON:

```json
{
  "snapshots": [
    {"platform": "TikTok", "date": "31/05/2026", "followers": 1200},
    {"platform": "TikTok", "date": "30/06/2026", "followers": 1560}
  ]
}
```

Quy tắc tính:

- Mỗi kỳ lấy ảnh chụp cuối cùng **tại hoặc trước** ngày bắt đầu làm mốc đầu,
  và ảnh chụp cuối cùng **tại hoặc trước** ngày kết thúc làm mốc cuối.
- Thiếu ảnh chụp đầu kỳ → cột tăng ghi “Chưa có dữ liệu”, không mặc định 0.
- Nên có ảnh chụp ở cuối tháng hoặc đầu tháng, đủ cho mọi kỳ báo cáo.

## 5. Mốc thời gian — JSON

```json
{
  "facebook_first_1000_views": {
    "date": "29/07/2026",
    "title": "Video Facebook đầu tiên đạt 1.000 lượt xem",
    "note": "Mốc do khách hàng xác nhận."
  },
  "messaging_enabled": {
    "date": "15/08/2026",
    "note": "Ngày bật nút mở tin nhắn."
  }
}
```

- `facebook_first_1000_views` là tùy chọn. Không có thì script suy ra từ video
  Facebook đầu tiên có lượt xem lũy kế ≥ 1.000 và ghi rõ “Suy ra từ dữ liệu xuất”.
- `messaging_enabled` **không thể suy ra** từ file export. Không có ngày thì báo
  cáo ghi “Chưa có dữ liệu” và trỏ tới Meta Business Suite > Hộp thư.

## 6. Config JSON

```json
{
  "report_type": "overview",
  "brand": "Tên thương hiệu",
  "agency": "Đơn vị thực hiện",
  "period": "01/06/2026 - 30/10/2026",
  "groups": "6-7,8,9,10",
  "tiktok": "inputs/Content.csv",
  "facebook": "inputs/Meta.csv",
  "youtube": "inputs/yt.json",
  "followers": "inputs/followers.csv",
  "milestones": "inputs/milestones.json",
  "top_n": 5,
  "output_dir": "output",
  "theme": "kami",
  "sources": ["TikTok Studio", "Meta Business Suite"],
  "notes": ["Ghi chú riêng của người lập báo cáo."]
}
```

Đường dẫn tương đối được tính từ thư mục chứa file config. Tham số CLI cùng tên
sẽ ghi đè config.

Tên file mặc định do skill đặt: `<PREFIX>_<THƯƠNG HIỆU>_<ĐƠN VỊ>_<YYYY-MM-DD>`,
không dấu, viết hoa, nối bằng `_`. `PREFIX` là `BAO_CAO_TONG_QUAN` hoặc
`BAO_CAO_CHI_TIET`. `theme` nhận `kami` (mặc định) hoặc `classic`.

## 7. Quy tắc tính

- Lọc video theo **cả hai biên** của chu kỳ.
- Loại trùng theo cặp `(nền tảng, video_id)`.
- Tương tác = like + bình luận + chia sẻ.
- ER = tương tác / lượt xem × 100.
- TB lượt xem/video = tổng lượt xem / số video.
- Số hiển thị kiểu Việt Nam: `.` phân cách nghìn, `,` phân cách thập phân.
- Không nội suy, không điền 0 cho dữ liệu thiếu.
