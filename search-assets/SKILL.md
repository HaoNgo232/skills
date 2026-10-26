---
name: search-assets
description: Tìm và tải ảnh/video stock bản quyền (Pexels, Pixabay, Unsplash) hoặc ảnh tư liệu lịch sử/nhân vật/sự kiện (Wikimedia Commons), tự động tiền xử lý tỉ lệ dọc 9:16 và thumbnail mờ.
argument-hint: "[stock --type <photo|video> --query <string> | historical --search <string> | setup]"
license: MIT
---

# Search Assets

Bộ công cụ tìm kiếm, thẩm định thị giác và tiền xử lý tài nguyên media (ảnh stock, video stock 9:16, ảnh tư liệu lịch sử). Chạy độc lập trên toàn hệ thống hoặc tích hợp trong Remotion/HyperFrames.

---

## 1. Setup & Environment

Kiểm tra trạng thái kết nối API và công cụ FFmpeg:
```bash
node "$HOME/.agents/skills/search-assets/scripts/setup.mjs"
```

Cấu hình API Keys toàn cục tại `$HOME/.agents/.env` (chỉ cần làm 1 lần cho mọi project):
```env
PEXELS_API_KEY=your_key
PIXABAY_API_KEY=your_key
UNSPLASH_ACCESS_KEY=your_key
```
*(Wikimedia Commons là kho lưu trữ công cộng, hoạt động 100% miễn phí mà không cần bất kỳ API key nào).*

---

## 2. Quy trình Thẩm định 3 Bước (Semantic Vetting Protocol)

Để tránh lấy nhầm ảnh rác, ảnh spam tags hoặc bị mất chủ thể khi cắt tỉa 9:16, Agent bắt buộc tuân thủ quy trình 3 bước:

```
[1. Search List] ──> [2. Visual Preview Check] ──> [3. Targeted Download]
```

### Bước 1: Tra cứu danh sách ứng viên (Search List)
Lấy danh sách ứng viên JSON kèm metadata (kích thước, previewUrl, tác giả):
```bash
# Stock Media:
node "$HOME/.agents/skills/search-assets/scripts/search-stock-assets.mjs" --type photo --query "cyberpunk city street" --limit 5

# Video dọc:
node "$HOME/.agents/skills/search-assets/scripts/search-stock-assets.mjs" --type video --orientation portrait --query "ocean waves" --limit 3

# Tư liệu lịch sử:
node "$HOME/.agents/skills/search-assets/scripts/search-historical-assets.mjs" --search "Albert Einstein 1921" --limit 4
```

### Bước 2: Thẩm định thị giác qua Preview (Visual Inspection)
Trước khi tải file gốc nặng hàng chục MB, tải nhanh ảnh thu nhỏ (`--preview`, chỉ ~20-40KB) để Agent kiểm tra trực tiếp bằng Vision:
```bash
# Tải nhanh preview kiểm tra:
node "$HOME/.agents/skills/search-assets/scripts/search-stock-assets.mjs" --type photo --id 11273144 --preview --dest "./temp/check.jpg"
```
**3 câu hỏi thẩm định bắt buộc:**
1. **Nội dung thực tế:** Ảnh có đúng với ngữ cảnh kịch bản không, hay bị spam keywords?
2. **Bố cục khung hình (Center Framing):** Chủ thể có nằm ở giữa không để khi cắt 9:16 (1080x1920) không bị mất đầu/mất người?
3. **Thẩm mỹ (Tone & Mood):** Phong cách có đồng nhất với video không (tránh lẫn lộn ảnh 3D hoạt hình vào phóng sự tài liệu)?

### Bước 3: Tải chính xác tài nguyên đã duyệt (Targeted Download)
Khi đã chọn được asset đạt chuẩn, tải bản gốc chất lượng cao theo ID hoặc Download URL:
```bash
# Tải ảnh stock chuẩn vào dự án:
node "$HOME/.agents/skills/search-assets/scripts/search-stock-assets.mjs" --type photo --id 11273144 --dest "./assets/hero.jpg"

# Tải video stock, tự động cắt 8 giây, tắt âm thanh, ép chuẩn dọc 1080x1920:
node "$HOME/.agents/skills/search-assets/scripts/search-stock-assets.mjs" --type video --id 30762707 --duration 8 --dest "./assets/bg.mp4"

# Tải tư liệu lịch sử:
node "$HOME/.agents/skills/search-assets/scripts/search-historical-assets.mjs" --download "https://upload.wikimedia.org/..." --dest "./assets/einstein.jpg"
```

---

## 3. Chế độ Remotion / Project Mode

Khi chạy trong dự án Remotion hoặc video có cấu trúc `public/<slug>/`, dùng cờ `--slug` và `--name`:
- **Ảnh:** Tự động lưu vào `public/<slug>/<name>.<ext>` và tạo ảnh mờ placeholder 120px `<name>_blur.jpg`.
- **Video:** Tự động cắt chuẩn 1080x1920 và lưu vào `public/<slug>/scenes/<name>.mp4`.
- **Tư liệu lịch sử:** Tự động lưu vào `public/<slug>/real_images/<name>.<ext>`.

Ví dụ:
```bash
node "$HOME/.agents/skills/search-assets/scripts/search-stock-assets.mjs" --type photo --query "misty mountains" --slug my-video --name bg-mountain
```

---

## 4. Completion Criteria

Một lượt tìm và tải tài nguyên được coi là hoàn tất thành công khi thỏa mãn toàn bộ các điều kiện sau:
1. Command trả về mã thoát `0`.
2. Đầu ra in JSON chứa `"status": "ready"`.
3. File tại đường dẫn `"path"` đã tồn tại trên đĩa và có kích thước `> 0 bytes`.
4. Nếu tải ảnh trong Project Mode (`--slug`), file blur thumbnail tương ứng cũng phải được tạo thành công.
