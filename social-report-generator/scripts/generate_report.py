#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CLI for social-report-generator: detailed or overview growth reports."""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path

from sr_core import (
    ReportError,
    Totals,
    analyse_groups,
    fold,
    group_videos,
    load_followers,
    load_milestones,
    load_videos,
    parse_groups,
    parse_period,
)
from sr_render import render_detailed, render_overview, render_pdf

INTAKE = """BÁO CÁO MẠNG XÃ HỘI — CHỌN LOẠI BÁO CÁO (không có mặc định)

1) detailed — Báo cáo chi tiết
   Dùng khi cần bảng từng video, link bài viết, KPI từng nền tảng và top video.
   Bắt buộc:
   - Tên thương hiệu, đơn vị thực hiện, chu kỳ (DD/MM/YYYY - DD/MM/YYYY).
   - File export TikTok Studio (CSV), Meta Business Suite (CSV),
     YouTube Studio/yt-dlp (JSON). Có thể chỉ gửi nền tảng đang có.
   Tùy chọn: file người theo dõi, file mốc thời gian, số lượng top video.

2) overview — Báo cáo tổng quan tăng trưởng
   Dùng khi cần bức tranh tổng quan: tổng view, số video, tăng trưởng theo kỳ,
   tăng người theo dõi, video nổi bật (không kèm link), mốc 1.000 view Facebook
   và mốc bật tin nhắn.
   Bắt buộc:
   - Tên thương hiệu, đơn vị thực hiện, chu kỳ.
   - File export của ít nhất một nền tảng.
   - Cách gộp kỳ (ví dụ: 6-7,8,9,10) nếu muốn gộp tháng.
   Nên có:
   - File người theo dõi theo mốc thời gian (CSV/JSON). Không có thì mục tăng
     người theo dõi sẽ ghi “Chưa có dữ liệu”, không ước lượng.
   - File milestones JSON cho ngày bật tin nhắn (và ngày Facebook đạt 1.000 view
     nếu muốn dùng mốc do người dùng xác nhận thay vì suy ra).

CẢ HAI LOẠI ĐỀU CÓ
- Mục “Khuyến nghị hướng đi”: 2-5 gợi ý suy ra từ chính số liệu của báo cáo
  (hiệu quả theo nền tảng, tập trung video, xu hướng kỳ, nhịp đăng, dữ liệu thiếu),
  kèm căn cứ số liệu và hành động thử nghiệm. Không dùng dữ liệu ngoài.
- Giao diện Kami (giấy parchment, chữ Times New Roman). Dùng --theme classic nếu
  cần giao diện cũ màu xanh.
- Tên file xuất tự động: <PREFIX>_<THUONG_HIEU>_<DON_VI>_<YYYY-MM-DD>.html/.pdf,
  không dấu, viết hoa, nối bằng dấu gạch dưới.

CÁCH LẤY DỮ LIỆU (mở link, export CSV/JSON)
- TikTok: https://www.tiktok.com/creator-center/analytics
  Analytics > Content > Export CSV.
- Facebook: https://business.facebook.com/latest/insights/content
  Insights > Content > Export CSV.
- YouTube: https://studio.youtube.com
  Analytics > Content, hoặc yt-dlp --dump-single-json <kênh>.
- Người theo dõi: export từ dashboard từng nền tảng, hoặc nhập tay CSV:
  Facebook > Meta Business Suite > Insights > Followers
    (https://business.facebook.com/latest/insights/followers)
  TikTok > TikTok Studio > Analytics > Followers
    (https://www.tiktok.com/creator-center/analytics/followers)
  YouTube > YouTube Studio > Analytics > Audience (https://studio.youtube.com)
- Ngày bật tin nhắn: Meta Business Suite > Hộp thư
  (https://business.facebook.com/latest/inbox).

AUTOMATION (tùy chọn, cấu hình phức tạp hơn)
- YouTube có thể lấy trực tiếp bằng URL nếu máy có yt-dlp: --youtube <URL>.
- TikTok/Facebook không có API công khai miễn phí; automation dùng file export
  đặt đúng thư mục và một file config JSON để chạy lại cùng một lệnh.
- Toàn bộ chạy local, 0 credit. Đổi lại: cần cấu hình đường dẫn, yt-dlp và
  Chrome/Edge; dữ liệu người theo dõi vẫn phải export từ dashboard.

GIAO DIỆN KAMI
- Template Kami dùng sẵn nằm trong templates/kami/ của skill này; có thể sửa
  trực tiếp HTML/CSS ở đó thay vì sửa file PDF.
- Nếu máy đã cài skill Kami, có thể tham chiếu bộ template đầy đủ của Kami.
  Nếu chưa có, cài tại https://github.com/tw93/kami.
"""


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Tạo báo cáo mạng xã hội dạng detailed hoặc overview.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--print-intake", action="store_true",
                        help="In danh sách loại báo cáo và thông tin cần cung cấp.")
    parser.add_argument("--report-type", choices=("detailed", "overview"),
                        help="Bắt buộc: detailed hoặc overview (không có mặc định).")
    parser.add_argument("--theme", choices=("kami", "classic"), default=None,
                        help="Giao diện: kami (mặc định) hoặc classic.")
    parser.add_argument("--config", help="File JSON cấu hình cho chế độ automation.")
    parser.add_argument("--brand")
    parser.add_argument("--agency")
    parser.add_argument("--period", help="DD/MM/YYYY - DD/MM/YYYY")
    parser.add_argument("--groups", help="Ví dụ 6-7,8,9,10 (chỉ dùng cho overview).")
    parser.add_argument("--tiktok", help="CSV export TikTok Studio.")
    parser.add_argument("--facebook", help="CSV export Meta Business Suite.")
    parser.add_argument("--youtube", help="JSON metadata hoặc URL kênh cho yt-dlp.")
    parser.add_argument("--followers", help="CSV/JSON ảnh chụp người theo dõi.")
    parser.add_argument("--milestones", help="JSON mốc thời gian.")
    parser.add_argument("--top-n", type=int, default=None, help="Số video nổi bật (mặc định 8).")
    parser.add_argument("--output-dir", default=None, help="Thư mục ghi output (mặc định '.').")
    parser.add_argument("--output-html", default=None)
    parser.add_argument("--output-pdf", default=None)
    parser.add_argument("--html-only", action="store_true", help="Không xuất PDF.")
    parser.add_argument("--chrome", help="Đường dẫn chrome.exe/msedge.exe.")
    return parser


def _load_config(path: str | None) -> dict:
    if not path:
        return {}
    file_path = Path(path)
    if not file_path.exists():
        raise ReportError(f"Không tìm thấy file config: {file_path}")
    try:
        data = json.loads(file_path.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as exc:
        raise ReportError(f"Config JSON không hợp lệ: {exc}") from exc
    if not isinstance(data, dict):
        raise ReportError("Config phải là JSON object.")
    return data


def _pick(args, config: dict, name: str, default=None):
    cli_value = getattr(args, name, None)
    if cli_value is not None:
        return cli_value
    for key in (name, name.replace("_", "-")):
        if key in config and config[key] not in (None, ""):
            return config[key]
    return default


def _config_path(config: dict, config_file: str | None, name: str) -> str | None:
    value = config.get(name) or config.get(name.replace("_", "-"))
    if not value:
        return None
    path = Path(str(value))
    if path.is_absolute() or not config_file:
        return str(path)
    return str((Path(config_file).resolve().parent / path).resolve())


def _slug(value: str, limit: int = 48) -> str:
    text = re.sub(r"[^a-z0-9]+", "_", fold(value)).strip("_")
    text = text.upper()[:limit].strip("_")
    return text or "BAO_CAO"


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.print_intake:
        print(INTAKE)
        return 0

    config = _load_config(args.config)
    report_type = _pick(args, config, "report_type")
    if not report_type:
        print(INTAKE, file=sys.stderr)
        print("LỖI: Thiếu --report-type. Phải chọn detailed hoặc overview; không có mặc định.",
              file=sys.stderr)
        return 2
    if report_type not in ("detailed", "overview"):
        print("LỖI: --report-type chỉ nhận detailed hoặc overview.", file=sys.stderr)
        return 2

    brand = str(_pick(args, config, "brand", "") or "").strip()
    agency = str(_pick(args, config, "agency", "") or "").strip()
    period_text = str(_pick(args, config, "period", "") or "").strip()
    missing = [label for label, value in (("--brand", brand), ("--agency", agency), ("--period", period_text)) if not value]
    if missing:
        raise ReportError("Thiếu thông tin bắt buộc: " + ", ".join(missing) + ". Chạy --print-intake để xem danh sách.")

    tiktok = args.tiktok if args.tiktok is not None else _config_path(config, args.config, "tiktok")
    facebook = args.facebook if args.facebook is not None else _config_path(config, args.config, "facebook")
    youtube = args.youtube if args.youtube is not None else _config_path(config, args.config, "youtube")
    if not any((tiktok, facebook, youtube)):
        raise ReportError("Cần ít nhất một nguồn: --tiktok, --facebook hoặc --youtube.")

    period = parse_period(period_text)
    result = load_videos(
        tiktok=str(tiktok or ""),
        facebook=str(facebook or ""),
        youtube=str(youtube or ""),
        period=period,
    )
    if not result.videos:
        raise ReportError("Không có video nào trong chu kỳ đã chọn. Kiểm tra lại --period và file export.")

    totals = Totals.from_videos(result.videos)
    top_n = int(_pick(args, config, "top_n", 8) or 8)
    generated = date.today().strftime("%d/%m/%Y")

    followers_path = args.followers if args.followers is not None else _config_path(config, args.config, "followers")
    milestones_path = args.milestones if args.milestones is not None else _config_path(config, args.config, "milestones")

    snapshots = load_followers(str(followers_path) if followers_path else None)
    fb_milestone, messaging = load_milestones(
        str(milestones_path) if milestones_path else None, result.videos
    )

    sources = []
    if tiktok:
        sources.append(f"TikTok Studio: {Path(str(tiktok)).name}")
    if facebook:
        sources.append(f"Meta Business Suite: {Path(str(facebook)).name}")
    if youtube:
        label = "URL (yt-dlp)" if str(youtube).startswith("http") else Path(str(youtube)).name
        sources.append(f"YouTube: {label}")
    sources.extend(str(item) for item in (config.get("sources") or []))

    notes = list(config.get("notes") or [])
    if result.excluded_before:
        notes.append(f"Đã loại {len(result.excluded_before)} video trước chu kỳ.")
    if result.excluded_after:
        notes.append(f"Đã loại {len(result.excluded_after)} video sau chu kỳ.")
    if result.duplicates:
        notes.append(f"Đã loại {len(result.duplicates)} bản ghi trùng video.")
    if result.fb_date_order == "mdy":
        notes.append("Ngày Facebook trong file export là MM/DD/YYYY và đã được đọc đúng thứ tự.")

    output_dir = Path(str(_pick(args, config, "output_dir", ".") or "."))
    output_dir.mkdir(parents=True, exist_ok=True)
    theme = str(_pick(args, config, "theme", "kami") or "kami").lower()
    if theme not in ("kami", "classic"):
        raise ReportError("--theme chỉ nhận kami hoặc classic.")
    prefix = "BAO_CAO_TONG_QUAN" if report_type == "overview" else "BAO_CAO_CHI_TIET"
    export_day = date.today().strftime("%Y-%m-%d")
    default_name = f"{prefix}_{_slug(brand)}_{_slug(agency)}_{export_day}"

    html_value = _pick(args, config, "output_html")
    html_path = Path(str(html_value)) if html_value else output_dir / f"{default_name}.html"
    pdf_value = _pick(args, config, "output_pdf")
    pdf_path = Path(str(pdf_value)) if pdf_value else html_path.with_suffix(".pdf")

    if report_type == "overview":
        groups_spec = _pick(args, config, "groups")
        groups = parse_groups(groups_spec, period)
        grouped, unassigned = group_videos(result.videos, groups)
        if unassigned:
            notes.append(f"{len(unassigned)} video nằm ngoài các kỳ đã khai báo.")
        analyses = analyse_groups(grouped, snapshots)
        html_text = render_overview(
            brand=brand, agency=agency, period=period, analyses=analyses,
            videos=result.videos, totals=totals, fb_milestone=fb_milestone,
            messaging=messaging, snapshots=snapshots, top_n=max(1, top_n),
            generated=generated, sources=sources, notes=notes, theme=theme,
        )
    else:
        html_text = render_detailed(
            brand=brand, agency=agency, period=period, videos=result.videos,
            totals=totals, top_n=max(1, top_n), generated=generated,
            sources=sources, notes=notes, theme=theme,
        )

    html_path.parent.mkdir(parents=True, exist_ok=True)
    html_path.write_text(html_text, encoding="utf-8")
    pdf_written = None
    if not args.html_only:
        pdf_written = render_pdf(html_path, pdf_path, args.chrome)

    summary = {
        "report_type": report_type,
        "theme": theme,
        "brand": brand,
        "period": period.label,
        "clips": totals.clips,
        "views": totals.views,
        "interactions": totals.interactions,
        "er": round(totals.er, 4),
        "html": str(html_path.resolve()),
        "pdf": str(Path(pdf_written).resolve()) if pdf_written else None,
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except ReportError as exc:
        print(f"LỖI: {exc}", file=sys.stderr)
        raise SystemExit(1)
