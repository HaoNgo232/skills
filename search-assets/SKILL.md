---
name: search-assets
description: Tra cứu, tìm kiếm và tải tài nguyên hình ảnh, video stock bản quyền miễn phí (Pexels, Pixabay, Unsplash, Wikimedia Commons) và ảnh tư liệu lịch sử độc lập toàn cục (Global & Standalone).
argument-hint: "[stock --type <photo|video> --query <string> | historical --search <string> | setup]"
license: MIT
---

# Search Assets Skill (Global & Standalone)

Skill này cung cấp bộ công cụ CLI độc lập (không phụ thuộc vào bất kỳ thư mục hay dự án cụ thể nào) để tìm kiếm, tải về và tiền xử lý tài nguyên đa phương tiện:
1. **Ảnh stock & Video stock 9:16:** Kết nối Pexels, Pixabay, Unsplash, Wikimedia Commons. Tự động chuẩn hóa video dọc 1080x1920, cắt thời lượng, tắt âm thanh; tự động tạo placeholder làm mờ 120px cho ảnh.
2. **Ảnh tư liệu lịch sử:** Tìm kiếm Wikimedia Commons & Wikipedia (100% miễn phí, Public Domain / CC, không cần API key).
3. **Cơ chế Env độc lập toàn cục:** Tự động nhận diện cấu hình từ môi trường hệ thống, `.env` dự án hiện tại, hoặc `~/.agents/.env` để chạy mọi lúc mọi nơi.

---

## 1. Cài Đặt & Cấu Hình Môi Trường (Setup & Environment)

### A. Kiểm tra môi trường (Doctor / Setup):
Chạy lệnh kiểm tra kết nối API và công cụ xử lý multimedia (FFmpeg):
```bash
node ~/.agents/skills/search-assets/scripts/setup.mjs
```

### B. Cấu hình API Keys toàn cục (Chỉ cần làm 1 lần):
Để skill hoạt động trong **mọi dự án** mà không cần tạo file `.env` lặp lại, hãy lưu API keys vào `~/.agents/.env`:

```env
# ~/.agents/.env
PEXELS_API_KEY=your_pexels_key
PIXABAY_API_KEY=your_pixabay_key
UNSPLASH_ACCESS_KEY=your_unsplash_access_key
```

> **Mẹo đồng bộ nhanh:** Nếu bạn đã có `.env` trong một project, có thể chạy lệnh đồng bộ tự động:
> ```bash
> node ~/.agents/skills/search-assets/scripts/setup.mjs --sync-from ./path/to/project/.env
> ```

Thứ tự ưu tiên nạp `.env` của skill:
1. Biến môi trường hệ thống (`process.env`)
2. Flag chỉ định rõ: `--env <path>`
3. Thư mục hiện tại (CWD) và các thư mục cha (lên tới 6 cấp)
4. Thư mục đích `--dest`
5. File cấu hình toàn cục `~/.agents/.env` hoặc `~/.env`

---

## 2. Tìm Kiếm Tài Nguyên Stock Chung (Pexels, Pixabay, Unsplash, Wikimedia)

Sử dụng:
- Trực tiếp qua Node: `node ~/.agents/skills/search-assets/scripts/search-stock-assets.mjs`
- Hoặc qua binary/CMD: `~/.agents/skills/search-assets/bin/search-assets.cmd stock`

### A. Tìm kiếm & Tải Ảnh Stock (Photo):
```bash
# 1. Tải ảnh về đường dẫn cụ thể (Standalone mode):
node ~/.agents/skills/search-assets/scripts/search-stock-assets.mjs --type photo --query "misty forest morning sunlight" --dest "./my_assets/forest.jpg"

# 2. Tải ảnh vào dự án Remotion (sẽ tự lưu vào public/<slug>/ và sinh file blur placeholder 120px):
node ~/.agents/skills/search-assets/scripts/search-stock-assets.mjs --type photo --query "misty forest morning sunlight" --slug 2026-09-18-cho-di-nhan-lai --name forest-sun

# 3. Chỉ tìm kiếm kiểm tra danh sách kết quả JSON (không tải về):
node ~/.agents/skills/search-assets/scripts/search-stock-assets.mjs --type photo --query "misty forest morning sunlight" --limit 5
```

### B. Tìm kiếm & Tải Video Stock 9:16 (Video):
Tự động trim video theo thời lượng (`--duration`), tắt âm thanh gốc (`-an`), chuẩn hóa tỉ lệ dọc 9:16 (1080x1920) qua FFmpeg:
```bash
# Tải video cắt 8 giây lưu vào đường dẫn bất kỳ:
node ~/.agents/skills/search-assets/scripts/search-stock-assets.mjs --type video --query "misty forest trees" --duration 8 --dest "./videos/trees_vertical.mp4"

# Tải video vào dự án Remotion (tự động vào public/<slug>/scenes/):
node ~/.agents/skills/search-assets/scripts/search-stock-assets.mjs --type video --query "misty forest trees" --slug 2026-09-18-cho-di-nhan-lai --name morning-trees --duration 12
```

### C. Tải trực tiếp bằng Download URL hoặc Asset ID:
```bash
node ~/.agents/skills/search-assets/scripts/search-stock-assets.mjs --type video --download-url "https://..." --dest "./videos/clip.mp4" --duration 10
```

---

## 3. Tìm Kiếm Ảnh Tư Liệu Lịch Sử (Wikimedia Commons / Wikipedia)

Hoàn toàn miễn phí, thuộc phạm vi công cộng (Public Domain / CC), không cần API key.

Sử dụng script:
- `node ~/.agents/skills/search-assets/scripts/search-historical-assets.mjs`
- Hoặc: `~/.agents/skills/search-assets/bin/search-assets.cmd historical`

### A. Tra cứu danh sách ảnh tư liệu:
```bash
node ~/.agents/skills/search-assets/scripts/search-historical-assets.mjs --search "Albert Einstein 1921" --limit 5
```

### B. Tự động tìm ảnh độ phân giải cao nhất và tải về:
```bash
# Lưu vào file bất kỳ:
node ~/.agents/skills/search-assets/scripts/search-historical-assets.mjs --auto "Alexander Graham Bell telephone" --dest "./assets/bell_telephone.jpg"

# Lưu vào dự án Remotion:
node ~/.agents/skills/search-assets/scripts/search-historical-assets.mjs --auto "Alexander Graham Bell telephone" --slug my-video --name bell_telephone
```

### C. Tải ảnh cụ thể qua URL hoặc tên file Wikimedia:
```bash
node ~/.agents/skills/search-assets/scripts/search-historical-assets.mjs --download "File:Morsetaste.jpg" --dest "./assets/morse_key.jpg"
```

---

## 4. Tóm Tắt Tham Số CLI (Options Reference)

| Flag | Ý nghĩa | Mặc định |
| --- | --- | --- |
| `--type <photo\|video>` | Loại tài nguyên stock | `photo` |
| `--query <string>` | Từ khóa tìm kiếm stock | `""` |
| `--dest, --out <path>` | File đích hoặc thư mục xuất kết quả | `./assets/` |
| `--slug <name>` | Tên slug dự án (tương thích Remotion/HyperFrames) | `null` |
| `--name <name>` | Tên file gốc (không đuôi) | `asset_<timestamp>` |
| `--duration <sec>` | Số giây cắt video | `5` |
| `--provider <name>` | Nhà cung cấp: `pexels`, `unsplash`, `pixabay`, `wikimedia`, `auto` | `auto` |
| `--orientation <dir>` | Hướng khung hình: `portrait`, `landscape`, `all` | `portrait` cho video |
| `--no-blur` | Bỏ qua việc tạo ảnh làm mờ placeholder | `false` |
| `--env <path>` | Chỉ định file `.env` cụ thể | Tự động dò |
