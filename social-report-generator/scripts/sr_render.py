#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""HTML, SVG charts and PDF rendering for social-report-generator."""
from __future__ import annotations

import html
import re
import shutil
import subprocess
import tempfile
from datetime import date
from pathlib import Path
from typing import Iterable, Sequence

from sr_core import (
    FollowerSnapshot,
    GroupAnalysis,
    Milestone,
    Period,
    ReportError,
    Totals,
    Video,
    fmt_avg,
    fmt_int,
    fmt_pct,
    platform_share,
    platform_totals,
    standout_videos,
    top_days,
)

FONT = "'Times New Roman', Times, serif"
COLORS = ["#1b5e20", "#2e7d32", "#43a047", "#81c784", "#a5d6a7", "#c8e6c9"]

# Kami palette: ink blue first, warm grays behind it.
KAMI_COLORS = ["#1B365D", "#8FA6C0", "#B9C6D6", "#504e49", "#6b6a64", "#DCE3EC"]
KAMI_INK = "#1B365D"
KAMI_STONE = "#6b6a64"
KAMI_TRACK = "#e5e3d8"
KAMI_TEXT = "#141413"

TEMPLATE_DIR = Path(__file__).resolve().parent.parent / "templates" / "kami"


def esc(value) -> str:
    return html.escape(str(value), quote=True)


def badge(platform: str) -> str:
    key = platform.lower()
    if "tiktok" in key:
        cls = "badge-tiktok"
    elif "facebook" in key:
        cls = "badge-facebook"
    elif "youtube" in key:
        cls = "badge-youtube"
    else:
        cls = "badge-other"
    return f'<span class="badge {cls}">{esc(platform)}</span>'


def kpi_card(label: str, value: str, note: str = "") -> str:
    note_html = f'<div class="kpi-note">{esc(note)}</div>' if note else ""
    return (
        f'<div class="kpi"><div class="kpi-label">{esc(label)}</div>'
        f'<div class="kpi-value">{esc(value)}</div>{note_html}</div>'
    )


def table_html(headers: Sequence[str], rows: Sequence[Sequence[str]], table_class: str = "") -> str:
    head = "".join(f"<th>{esc(header)}</th>" for header in headers)
    body = []
    for row in rows:
        cells = "".join(f"<td>{cell}</td>" for cell in row)
        body.append(f"<tr>{cells}</tr>")
    return (
        f'<div class="table-wrap"><table class="{table_class}">'
        f"<thead><tr>{head}</tr></thead><tbody>{''.join(body)}</tbody></table></div>"
    )


CSS = """
@page { size: A4; margin: 14mm 16mm 14mm 16mm; }
* { box-sizing: border-box; }
html, body {
  margin: 0; padding: 0; background: #ffffff; color: #162416;
  font-family: "Times New Roman", Times, serif !important;
  font-size: 10.5pt; line-height: 1.42;
}
body, div, span, p, li, td, th, h1, h2, h3, h4, table, a, strong, em, small, code, pre {
  font-family: "Times New Roman", Times, serif !important;
}
@media screen {
  body { max-width: 210mm; margin: 15px auto; padding: 14mm 16mm; background: #f7faf7; }
}
@media print { body { background: #ffffff; } .no-print { display: none !important; } }
h1, h2, h3, h4 { color: #0d3810; margin: 0; }
h2 { font-size: 15pt; margin: 14pt 0 6pt; padding-bottom: 3pt; border-bottom: 1.5pt solid #1b5e20; break-after: avoid; }
h3 { font-size: 11.5pt; margin: 10pt 0 3pt; break-after: avoid; }
p { margin: 4pt 0; }
ul { margin: 3pt 0 6pt 15pt; padding: 0; }
li { margin: 1pt 0; }
.cover { border-top: 5pt solid #1b5e20; padding-top: 14pt; margin-bottom: 12pt; }
.eyebrow { color: #1b5e20; font-size: 8.5pt; font-weight: bold; letter-spacing: 1.2pt; text-transform: uppercase; margin-bottom: 4pt; }
.title { font-size: 25pt; line-height: 1.12; color: #0d3810; margin: 0 0 5pt; }
.subtitle { font-size: 13pt; color: #2e7d32; margin-bottom: 8pt; }
.meta { font-size: 9.5pt; color: #3d523d; }
.meta strong { color: #162416; }
.kpi-grid { display: grid; grid-template-columns: repeat(5, 1fr); gap: 6pt; margin: 10pt 0 12pt; }
.kpi { border: 0.8pt solid #cfdacb; border-top: 3pt solid #1b5e20; background: #ffffff; padding: 7pt 8pt; break-inside: avoid; }
.kpi-label { font-size: 7.8pt; color: #4d644d; text-transform: uppercase; letter-spacing: 0.4pt; min-height: 18pt; }
.kpi-value { font-size: 19pt; font-weight: bold; color: #1b5e20; line-height: 1.05; margin-top: 2pt; }
.kpi-note { font-size: 7.6pt; color: #607760; margin-top: 2pt; }
.card { border: 0.8pt solid #cfdacb; background: #ffffff; padding: 8pt 10pt; margin: 7pt 0; break-inside: avoid; }
.card-title { font-size: 11pt; font-weight: bold; color: #1b5e20; margin-bottom: 3pt; }
.table-wrap { width: 100%; overflow: hidden; margin: 5pt 0 9pt; }
table { width: 100%; border-collapse: collapse; font-size: 8.4pt; table-layout: auto; }
thead { display: table-header-group; }
th { background: #e8f5e9; color: #0d3810; font-weight: bold; text-align: left; padding: 4pt 4pt; border: 0.6pt solid #cfdacb; }
td { padding: 3.4pt 4pt; border: 0.6pt solid #dce6d9; vertical-align: top; }
tr { break-inside: avoid; }
tbody tr:nth-child(even) { background: #fbfdfb; }
.right { text-align: right; white-space: nowrap; }
.center { text-align: center; }
.badge { display: inline-block; padding: 1pt 5pt; border-radius: 8pt; font-size: 7.4pt; font-weight: bold; white-space: nowrap; }
.badge-tiktok { background: #e8f5e9; color: #1b5e20; }
.badge-facebook { background: #e3f2fd; color: #0d47a1; }
.badge-youtube { background: #ffebee; color: #b71c1c; }
.badge-other { background: #f5f5f5; color: #424242; }
.milestone-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 9pt; margin: 7pt 0; }
.milestone { border: 0.9pt solid #cfdacb; border-left: 4pt solid #1b5e20; background: #ffffff; padding: 9pt 10pt; break-inside: avoid; }
.milestone-date { font-size: 16pt; font-weight: bold; color: #1b5e20; margin: 3pt 0; }
.milestone-detail { font-size: 8.6pt; color: #3d523d; }
.milestone-source { font-size: 7.4pt; color: #607760; margin-top: 4pt; font-style: italic; }
.missing { background: #fff8e1; border: 0.9pt solid #f0c36d; padding: 8pt 10pt; margin: 7pt 0; break-inside: avoid; }
.missing strong { color: #7a4f00; }
.missing a { color: #0d47a1; }
.note { font-size: 8.2pt; color: #4d644d; margin: 4pt 0; }
.small { font-size: 7.8pt; color: #607760; }
.chart { width: 100%; margin: 4pt 0 8pt; break-inside: avoid; }
.chart svg { width: 100%; height: auto; display: block; }
.legend { display: flex; flex-wrap: wrap; gap: 8pt; font-size: 8.2pt; margin: 2pt 0 7pt; }
.legend span { display: inline-flex; align-items: center; gap: 3pt; }
.swatch { width: 8pt; height: 8pt; display: inline-block; border-radius: 2pt; }
.callout { background: #f1f8e9; border: 0.8pt solid #c5e1a5; padding: 7pt 9pt; margin: 6pt 0; font-size: 8.4pt; break-inside: avoid; }
.page-break { page-break-before: always; }
.two-col { display: grid; grid-template-columns: 1fr 1fr; gap: 8pt; }
.footer-note { margin-top: 14pt; padding-top: 5pt; border-top: 0.7pt solid #cfdacb; font-size: 7.6pt; color: #607760; }
a { color: #0d47a1; text-decoration: none; }
"""


# ---------------------------------------------------------------------------
# SVG charts
# ---------------------------------------------------------------------------

def svg_donut(
    parts: Sequence[tuple[str, int, float]],
    center_label: str = "lượt xem",
    *,
    palette: Sequence[str] = COLORS,
    ink: str = "#1b5e20",
    track: str = "#eef5ec",
    muted: str = "#607760",
) -> str:
    size = 190
    center = size / 2
    radius = 68
    stroke = 26
    circumference = 2 * 3.141592653589793 * radius
    total = sum(value for _, value, _ in parts) or 1
    circles = []
    offset = 0.0
    for index, (_, value, _) in enumerate(parts):
        length = circumference * (value / total)
        color = palette[index % len(palette)]
        circles.append(
            f'<circle cx="{center}" cy="{center}" r="{radius}" fill="none" stroke="{color}" '
            f'stroke-width="{stroke}" stroke-dasharray="{length:.2f} {circumference - length:.2f}" '
            f'stroke-dashoffset="{-offset:.2f}" transform="rotate(-90 {center} {center})" />'
        )
        offset += length
    return (
        f'<svg viewBox="0 0 {size} {size}" role="img" aria-label="Cơ cấu lượt xem theo nền tảng">'
        f'<circle cx="{center}" cy="{center}" r="{radius}" fill="none" stroke="{track}" stroke-width="{stroke}" />'
        f'{"".join(circles)}'
        f'<text x="{center}" y="{center - 4}" text-anchor="middle" font-family="{FONT}" '
        f'font-size="17" font-weight="bold" fill="{ink}">{esc(fmt_int(total))}</text>'
        f'<text x="{center}" y="{center + 13}" text-anchor="middle" font-family="{FONT}" '
        f'font-size="8" fill="{muted}">{esc(center_label)}</text>'
        f"</svg>"
    )


def svg_hbar(
    items: Sequence[tuple[str, int, str]],
    width: int = 680,
    *,
    palette: Sequence[str] = COLORS,
    ink: str = "#1b5e20",
    track: str = "#eef5ec",
    label_color: str = "#162416",
    muted: str = "#607760",
) -> str:
    if not items:
        return ""
    row_height = 38
    top = 8
    label_width = 300
    bar_left = label_width + 12
    bar_width = width - bar_left - 80
    height = top + row_height * len(items) + 6
    max_value = max(value for _, value, _ in items) or 1
    parts = [f'<svg viewBox="0 0 {width} {height}" role="img" aria-label="Top video theo lượt xem">']
    for index, (label, value, meta) in enumerate(items):
        y = top + index * row_height
        bar = max(2.0, bar_width * value / max_value)
        color = palette[index % len(palette)]
        parts.append(
            f'<text x="0" y="{y + 12}" font-family="{FONT}" font-size="10.5" fill="{label_color}">'
            f"{esc(label[:52])}</text>"
        )
        parts.append(
            f'<text x="0" y="{y + 24}" font-family="{FONT}" font-size="8" fill="{muted}">'
            f"{esc(meta[:64])}</text>"
        )
        parts.append(
            f'<rect x="{bar_left}" y="{y + 5}" width="{bar_width}" height="17" fill="{track}" rx="2" />'
        )
        parts.append(
            f'<rect x="{bar_left}" y="{y + 5}" width="{bar:.2f}" height="17" fill="{color}" rx="2" />'
        )
        parts.append(
            f'<text x="{width - 4}" y="{y + 18}" text-anchor="end" font-family="{FONT}" '
            f'font-size="10" font-weight="bold" fill="{ink}">{esc(fmt_int(value))}</text>'
        )
    parts.append("</svg>")
    return "".join(parts)


def svg_vbar(
    items: Sequence[tuple[str, int | None, str]],
    width: int = 680,
    height: int = 230,
    *,
    palette: Sequence[str] = COLORS,
    ink: str = "#1b5e20",
    label_color: str = "#3d523d",
    muted: str = "#607760",
) -> str:
    if not items:
        return ""
    values = [value for _, value, _ in items if value is not None]
    if not values:
        return ""
    max_value = max(max(values), 1)
    min_value = min(min(values), 0)
    span = max_value - min_value or 1
    left = 8
    right = width - 8
    top = 22
    bottom = height - 34
    slot = (right - left) / len(items)
    bar_width = min(68.0, slot * 0.55)
    zero_y = bottom - (0 - min_value) / span * (bottom - top)
    parts = [f'<svg viewBox="0 0 {width} {height}" role="img" aria-label="Biểu đồ theo kỳ">']
    for index, (label, value, note) in enumerate(items):
        center_x = left + slot * index + slot / 2
        if value is None:
            parts.append(
                f'<text x="{center_x:.2f}" y="{zero_y - 5}" text-anchor="middle" font-family="{FONT}" '
                f'font-size="9" fill="#8a9a8a">—</text>'
            )
        else:
            bar_top = bottom - (value - min_value) / span * (bottom - top)
            bar_height = max(2.0, zero_y - bar_top)
            color = palette[index % len(palette)]
            parts.append(
                f'<rect x="{center_x - bar_width / 2:.2f}" y="{bar_top:.2f}" width="{bar_width:.2f}" '
                f'height="{bar_height:.2f}" fill="{color}" rx="2" />'
            )
            parts.append(
                f'<text x="{center_x:.2f}" y="{bar_top - 5:.2f}" text-anchor="middle" font-family="{FONT}" '
                f'font-size="9.5" font-weight="bold" fill="{ink}">{esc(fmt_int(value))}</text>'
            )
        parts.append(
            f'<text x="{center_x:.2f}" y="{height - 18}" text-anchor="middle" font-family="{FONT}" '
            f'font-size="9" fill="{label_color}">{esc(label)}</text>'
        )
        if note:
            parts.append(
                f'<text x="{center_x:.2f}" y="{height - 6}" text-anchor="middle" font-family="{FONT}" '
                f'font-size="7.5" fill="{muted}">{esc(note)}</text>'
            )
    parts.append("</svg>")
    return "".join(parts)


# ---------------------------------------------------------------------------
# Shared building blocks
# ---------------------------------------------------------------------------

def fmt_delta(value: float | None) -> str:
    if value is None:
        return "–"
    return f"{value:+.1f}%".replace(".", ",")


def legend_html(parts: Sequence[tuple[str, int, float]], palette: Sequence[str] = COLORS) -> str:
    items = []
    for index, (label, value, share) in enumerate(parts):
        color = palette[index % len(palette)]
        items.append(
            f'<span><i class="swatch" style="background:{color}"></i>{esc(label)} '
            f'· {esc(fmt_int(value))} · {esc(fmt_pct(share))}</span>'
        )
    return f'<div class="legend">{"".join(items)}</div>'


def milestone_card(milestone: Milestone | None) -> str:
    if milestone is None:
        return (
            '<div class="milestone"><div class="card-title">Mốc 1.000 lượt xem đầu tiên trên Facebook</div>'
            '<div class="milestone-date">Chưa có dữ liệu</div>'
            '<div class="milestone-detail">Không có video Facebook nào đạt 1.000 lượt xem trong dữ liệu.</div></div>'
        )
    if milestone.date is None:
        date_text = "Chưa có dữ liệu"
    else:
        date_text = f"{milestone.date:%d/%m/%Y}"
    source_label = {
        "derived": "Suy ra từ dữ liệu xuất",
        "provided": "Người dùng cung cấp",
        "missing": "Thiếu dữ liệu",
    }.get(milestone.source, milestone.source)
    link = ""
    if milestone.link:
        link = f'<div class="milestone-source"><a href="{esc(milestone.link)}">{esc(milestone.link)}</a></div>'
    return (
        f'<div class="milestone"><div class="card-title">{esc(milestone.title)}</div>'
        f'<div class="milestone-date">{esc(date_text)}</div>'
        f'<div class="milestone-detail">{esc(milestone.detail)}</div>'
        f'<div class="milestone-source">Nguồn: {esc(source_label)}</div>{link}</div>'
    )


def footer_html(generated: str, sources: Sequence[str]) -> str:
    source_text = "; ".join(sources) if sources else "Chưa khai báo"
    return (
        f'<div class="footer-note">Báo cáo được lập ngày {esc(generated)}. '
        f'Nguồn dữ liệu: {esc(source_text)}. '
        "Số liệu lấy từ file xuất của từng nền tảng tại thời điểm lập báo cáo; "
        "lượt xem là số lũy kế và có thể tăng sau ngày xuất.</div>"
    )


def missing_data_html(snapshots: Sequence[FollowerSnapshot]) -> str:
    blocks = []
    if not snapshots:
        blocks.append(
            "<strong>Chưa có dữ liệu người theo dõi.</strong> Báo cáo để trống phần này thay vì "
            "ước lượng. Xuất số người theo dõi theo ngày/tháng rồi truyền vào "
            "<code>--followers</code> để có mục tăng trưởng đầy đủ."
        )
    else:
        blocks.append(
            "Dữ liệu người theo dõi là ảnh chụp tại các mốc thời gian được cung cấp, "
            "không phải chuỗi liên tục. Kỳ nào thiếu ảnh chụp đầu kỳ sẽ ghi “Chưa có dữ liệu”."
        )
    links = [
        ("Facebook – Người theo dõi", "https://business.facebook.com/latest/insights/followers"),
        ("TikTok – Người theo dõi", "https://www.tiktok.com/creator-center/analytics/followers"),
        ("YouTube Studio", "https://studio.youtube.com"),
    ]
    link_html = " · ".join(f'<a href="{esc(url)}">{esc(label)}</a>' for label, url in links)
    return (
        f'<div class="missing"><strong>Dữ liệu cần bổ sung.</strong> {" ".join(blocks)}<br>'
        f'Lấy số liệu tại: {link_html}</div>'
    )


# ---------------------------------------------------------------------------
# Recommendations, derived from the report's own numbers
# ---------------------------------------------------------------------------

PRIORITY_HIGH = "Ưu tiên cao"
PRIORITY_MEDIUM = "Ưu tiên vừa"
PRIORITY_LONG = "Dài hạn"
_PRIORITY_RANK = {PRIORITY_HIGH: 0, PRIORITY_MEDIUM: 1, PRIORITY_LONG: 2}

WEEKDAYS = ["thứ Hai", "thứ Ba", "thứ Tư", "thứ Năm", "thứ Sáu", "thứ Bảy", "Chủ nhật"]


def _ratio(value: float) -> str:
    return f"{value:.1f}".replace(".", ",")


def build_recommendations(
    *,
    report_type: str,
    videos: Sequence[Video],
    totals: Totals,
    analyses: Sequence[GroupAnalysis] = (),
    snapshots: Sequence[FollowerSnapshot] = (),
    top_n: int = 8,
    messaging: Milestone | None = None,
) -> list[dict]:
    """Turn the report's own numbers into a short list of concrete next moves.

    Every item carries the figure it is based on. The wording stays at the level
    of a hypothesis to test, never a causal claim.
    """
    recs: list[dict] = []

    def add(title: str, finding: str, action: str, priority: str) -> None:
        recs.append({
            "title": title,
            "finding": finding,
            "action": action,
            "priority": priority,
        })

    platforms = platform_totals(videos)
    overall_avg = totals.avg

    # 1. Platform efficiency gap: best views-per-video vs. its share of output.
    if len(platforms) >= 2 and overall_avg > 0 and totals.views:
        best_name, best = max(platforms.items(), key=lambda item: item[1].avg)
        clip_share = best.clips / totals.clips * 100.0 if totals.clips else 0.0
        view_share = best.views / totals.views * 100.0
        ratio = best.avg / overall_avg
        if ratio >= 1.5 and clip_share < view_share:
            add(
                f"Tăng tỷ trọng nội dung cho {best_name}",
                f"{best_name} đạt trung bình {fmt_int(best.avg)} lượt/video, gấp {_ratio(ratio)} lần "
                f"mức chung toàn kênh ({fmt_int(overall_avg)}), nhưng chỉ chiếm {fmt_pct(clip_share)} "
                f"số video ({fmt_int(best.clips)} video) và {fmt_pct(view_share)} tổng lượt xem.",
                f"Trong kỳ tới, thử tăng 20-30% số video cho {best_name} và giữ nguyên nhịp đăng "
                "các kênh còn lại. Sau 4 tuần, so lượt/video của kênh này với mức hiện tại để kiểm "
                "chứng hiệu quả không đến từ một video đơn lẻ.",
                PRIORITY_HIGH if ratio >= 2 else PRIORITY_MEDIUM,
            )

    # 2. Weak platform: low average despite enough volume to judge.
    if len(platforms) >= 2 and overall_avg > 0:
        weak_name, weak = min(platforms.items(), key=lambda item: item[1].avg)
        if weak.clips >= 3 and weak.avg <= 0.6 * overall_avg:
            share = weak.avg / overall_avg * 100.0
            add(
                f"Đặt ngưỡng thử nghiệm cho {weak_name}",
                f"{weak_name} có {fmt_int(weak.clips)} video nhưng trung bình chỉ "
                f"{fmt_int(weak.avg)} lượt/video, bằng {fmt_pct(share, 0)} mức chung; "
                f"tỷ lệ tương tác {fmt_pct(weak.er, 2)}.",
                "Thử 2-3 định dạng mới trong 4 tuần (hook 3 giây đầu, độ dài, cách đặt tiêu đề) "
                f"và đặt ngưỡng {fmt_int(0.6 * overall_avg)} lượt/video. Nếu không đạt, giảm tần "
                "suất kênh này và dồn nguồn lực sang kênh hiệu quả hơn.",
                PRIORITY_MEDIUM,
            )

    # 3. Concentration: a few videos carry the cycle.
    tops = standout_videos(videos, top_n)
    if tops and totals.views and totals.clips >= 5:
        top_views = sum(video.views for video in tops)
        share = top_views / totals.views * 100.0
        if share >= 30:
            add(
                "Giảm phụ thuộc vào video đỉnh",
                f"{len(tops)} video dẫn đầu chiếm {fmt_pct(share)} tổng lượt xem "
                f"({fmt_int(top_views)} trên {fmt_int(totals.views)}); video cao nhất đạt "
                f"{fmt_int(tops[0].views)} lượt.",
                "Tách công thức của nhóm video này thành hướng dẫn sản xuất (chủ đề, hook, độ dài, "
                "khung giờ) rồi đưa vào lịch đăng đều. Mục tiêu là đưa tỷ trọng top video xuống "
                "dưới 30% trong kỳ sau mà tổng lượt xem không giảm.",
                PRIORITY_HIGH if share >= 40 else PRIORITY_MEDIUM,
            )

    # 4. Trend of the latest period.
    if len(analyses) >= 2:
        last, previous = analyses[-1], analyses[-2]
        delta = last.delta_views_pct
        if delta is not None and delta <= -25:
            add(
                "Chặn đà giảm ở kỳ gần nhất",
                f"{last.group.label} đạt {fmt_int(last.totals.views)} lượt, giảm "
                f"{fmt_pct(abs(delta))} so với {previous.group.label} "
                f"({fmt_int(previous.totals.views)} lượt); số video {fmt_int(last.totals.clips)} "
                f"so với {fmt_int(previous.totals.clips)}.",
                "Tách hai nguyên nhân: nếu số video giảm là chính, khôi phục nhịp tối thiểu "
                f"{fmt_int(round(totals.clips / len(analyses)))} video/kỳ; nếu lượt/video giảm, "
                "rà 3 video thấp nhất của kỳ và thay định dạng ở kỳ tới.",
                PRIORITY_HIGH,
            )
        elif delta is not None and delta >= 25:
            add(
                "Nhân rộng công thức của kỳ tăng",
                f"{last.group.label} đạt {fmt_int(last.totals.views)} lượt, tăng "
                f"{fmt_pct(delta)} so với {previous.group.label}, trung bình "
                f"{fmt_int(last.totals.avg)} lượt/video.",
                f"Xác định 3 video đóng góp nhiều nhất trong {last.group.label}, lặp lại cấu trúc "
                f"ở kỳ tới và đặt mục tiêu giữ mức {fmt_int(last.totals.avg)} lượt/video thay vì "
                "chỉ giữ tổng lượt xem.",
                PRIORITY_MEDIUM,
            )

    # 5. Cadence: output dropped versus the cycle's own average.
    if len(analyses) >= 2:
        average_clips = totals.clips / len(analyses)
        last = analyses[-1]
        if average_clips and last.totals.clips < 0.7 * average_clips:
            add(
                "Khôi phục nhịp đăng",
                f"{last.group.label} chỉ có {fmt_int(last.totals.clips)} video, thấp hơn "
                f"{fmt_pct((1 - last.totals.clips / average_clips) * 100.0)} so với mức "
                f"{_ratio(average_clips)} video/kỳ của cả chu kỳ.",
                f"Đặt lịch tối thiểu {fmt_int(round(average_clips))} video/kỳ trong 2 kỳ tới và "
                "theo dõi riêng lượt/video để phân biệt tác động của số lượng với chất lượng.",
                PRIORITY_MEDIUM,
            )

    # 6. Engagement gap between platforms.
    rated = [(name, item) for name, item in platforms.items() if item.clips >= 3 and item.views >= 1000]
    if len(rated) >= 2:
        high_name, high = max(rated, key=lambda item: item[1].er)
        low_name, low = min(rated, key=lambda item: item[1].er)
        if high.er >= 1.5 * low.er and high.er - low.er >= 0.5:
            add(
                f"Khai thác chênh lệch tương tác giữa {high_name} và {low_name}",
                f"ER của {high_name} là {fmt_pct(high.er, 2)}, cao hơn {low_name} "
                f"({fmt_pct(low.er, 2)}) trên cùng chu kỳ.",
                f"Thêm CTA rõ ràng (câu hỏi, lưu bài, theo dõi) vào 5 video tiếp theo ở {low_name}; "
                f"đo lại ER sau 2 tuần và so với mức {fmt_pct(high.er, 2)} của {high_name}.",
                PRIORITY_MEDIUM,
            )

    # 7. Weekday pattern, only when there is enough volume to read it.
    if overall_avg > 0:
        by_weekday: dict[int, list[int]] = {}
        for video in videos:
            by_weekday.setdefault(video.posted.weekday(), []).append(video.views)
        candidates = [
            (day, len(values), sum(values) / len(values))
            for day, values in by_weekday.items()
            if len(values) >= 3
        ]
        if candidates:
            day, count, average = max(candidates, key=lambda item: item[2])
            ratio = average / overall_avg
            if ratio >= 1.4:
                add(
                    f"Ưu tiên lịch đăng vào {WEEKDAYS[day]}",
                    f"Các video đăng vào {WEEKDAYS[day]} đạt trung bình {fmt_int(average)} lượt/video "
                    f"từ {fmt_int(count)} video, cao gấp {_ratio(ratio)} lần mức chung "
                    f"({fmt_int(overall_avg)}).",
                    f"Trong 4 tuần tới, dồn các video trọng tâm vào {WEEKDAYS[day]} và giữ nguyên "
                    "các ngày khác làm nhóm so sánh. Chỉ kết luận sau khi có ít nhất 8 video "
                    "đăng vào ngày này.",
                    PRIORITY_LONG,
                )

    # 8. Data gaps that block measurement.
    if report_type == "overview" and not snapshots:
        add(
            "Bổ sung dữ liệu người theo dõi",
            "Báo cáo chưa có số người theo dõi, nên không đo được mức tăng follower theo kỳ; "
            "mọi kết luận về tăng trưởng hiện chỉ dựa trên lượt xem.",
            "Export follower hàng tuần từ Meta Business Suite, TikTok Studio và YouTube Studio, "
            "truyền qua --followers. Mục tiêu là có chuỗi 8 tuần liên tục để so sánh với lượt xem.",
            PRIORITY_HIGH,
        )
    if report_type == "overview" and messaging is not None and messaging.date is None:
        add(
            "Chốt ngày bật tính năng mở tin nhắn",
            "Báo cáo đang ghi “Chưa có dữ liệu” cho mốc bật tin nhắn, nên không đánh giá được "
            "tác động của tính năng này lên tương tác.",
            "Lấy ngày bật tại Meta Business Suite > Hộp thư và ghi vào file milestones; sau đó "
            "so sánh lượng tin nhắn và tương tác trước/sau mốc.",
            PRIORITY_LONG,
        )
    if report_type == "detailed":
        missing_links = sum(1 for video in videos if not video.url)
        if totals.clips and missing_links / totals.clips >= 0.25:
            add(
                "Bổ sung link trong file export",
                f"{fmt_int(missing_links)} trên {fmt_int(totals.clips)} video không có link trong "
                "dữ liệu xuất, nên báo cáo không thể dẫn tới bài viết gốc.",
                "Bật cột permalink/link khi export từ TikTok Studio và Meta Business Suite; "
                "không tự ghép URL từ ID vì có thể sai định dạng.",
                PRIORITY_LONG,
            )

    recs.sort(key=lambda item: _PRIORITY_RANK.get(item["priority"], 3))
    return recs[:5]


# ---------------------------------------------------------------------------
# Kami theme: placeholder templates and components
# ---------------------------------------------------------------------------

def kami_template(name: str) -> str:
    path = TEMPLATE_DIR / name
    if not path.exists():
        raise ReportError(
            f"Thiếu template Kami: {path}. Cài lại skill hoặc tải Kami tại "
            "https://github.com/tw93/kami."
        )
    return path.read_text(encoding="utf-8")


def fill(template: str, **values) -> str:
    text = template
    for key, value in values.items():
        text = text.replace("{{" + key + "}}", str(value))
    return text


def kami_text(value: str) -> str:
    """Kami style bans em dashes; keep prose readable with an en dash."""
    return value.replace(" — ", " – ").replace("—", "–")


def kami_style(footer_text: str) -> str:
    return fill(kami_template("styles.css"), FOOTER_TEXT=kami_text(footer_text))


def kami_table(
    headers: Sequence[str],
    rows: Sequence[Sequence[str]],
    *,
    numeric_from: int | None = None,
    table_class: str = "",
) -> str:
    head = "".join(f"<th>{esc(header)}</th>" for header in headers)
    body = []
    for row in rows:
        cells = []
        for index, cell in enumerate(row):
            cls = ' class="num"' if numeric_from is not None and index >= numeric_from else ""
            cells.append(f"<td{cls}>{cell}</td>")
        body.append(f"<tr>{''.join(cells)}</tr>")
    return fill(kami_template("table.html"), CLASS=table_class, HEAD=head, ROWS="".join(body))


def kami_glance(cells: Sequence[tuple[str, str, str]]) -> str:
    cell_html = "".join(
        fill(kami_template("glance-cell.html"), LABEL=esc(label), VALUE=esc(value), NOTE=esc(note))
        for label, value, note in cells
    )
    return fill(kami_template("glance.html"), CELLS=cell_html)


def kami_figure(chart: str, caption: str) -> str:
    return fill(kami_template("figure.html"), CHART=chart, CAPTION=esc(kami_text(caption)))


def kami_chapter(anchor: str, number: int, title: str, content: str) -> str:
    return fill(
        kami_template("chapter.html"),
        ANCHOR=anchor,
        NUM=f"{number:02d}",
        TITLE=esc(title),
        CONTENT=content,
    )


def kami_toc(items: Sequence[tuple[str, str]]) -> str:
    rows = "".join(
        fill(kami_template("toc-item.html"), NUM=f"{index:02d}", ANCHOR=anchor, TITLE=esc(title))
        for index, (title, anchor) in enumerate(items, start=1)
    )
    return fill(kami_template("toc.html"), ITEMS=rows)


def kami_recommendations(recs: Sequence[dict], report_type: str) -> str:
    if not recs:
        return ""
    items = "".join(
        fill(
            kami_template("recommendation.html"),
            INDEX=f"{index:02d}",
            TITLE=esc(rec["title"]),
            PRIORITY=esc(rec["priority"]),
            FINDING=esc(kami_text(rec["finding"])),
            ACTION=esc(kami_text(rec["action"])),
        )
        for index, rec in enumerate(recs, start=1)
    )
    intro = (
        "Phần này đọc lại chính số liệu trong báo cáo để đề xuất hướng đi cho kỳ tiếp theo. "
        f"Mỗi khuyến nghị gồm căn cứ số liệu và một hành động thử nghiệm, xếp theo mức ưu tiên. "
        f"Không có dữ liệu ngoài báo cáo và không có kết luận nhân quả."
    )
    note = (
        "Khuyến nghị là giả thuyết hành động, không phải kết luận. "
        "Kiểm chứng bằng một chu kỳ thử nghiệm 4 tuần trước khi đổi ngân sách hoặc nhân sự."
    )
    return fill(
        kami_template("recommendations.html"),
        INTRO=esc(intro),
        ITEMS=items,
        NOTE=esc(note),
    )


def kami_milestone_card(milestone: Milestone | None) -> str:
    if milestone is None:
        return fill(
            kami_template("milestone-card.html"),
            TITLE="Mốc 1.000 lượt xem đầu tiên trên Facebook",
            DATE="Chưa có dữ liệu",
            DETAIL="Không có video Facebook nào đạt 1.000 lượt xem trong dữ liệu.",
            SOURCE="Thiếu dữ liệu",
        )
    date_text = f"{milestone.date:%d/%m/%Y}" if milestone.date else "Chưa có dữ liệu"
    source_label = {
        "derived": "Suy ra từ dữ liệu xuất",
        "provided": "Người dùng cung cấp",
        "missing": "Thiếu dữ liệu",
    }.get(milestone.source, milestone.source)
    detail_html = esc(kami_text(milestone.detail))
    if milestone.link:
        detail_html += f' <a href="{esc(milestone.link)}">{esc(milestone.link)}</a>'
    return fill(
        kami_template("milestone-card.html"),
        TITLE=esc(milestone.title),
        DATE=esc(date_text),
        DETAIL=detail_html,
        SOURCE=esc(source_label),
    )


def kami_document(*, title: str, description: str, body: str, footer_text: str) -> str:
    return fill(
        kami_template("base.html"),
        LANG="vi",
        TITLE=esc(title),
        DESCRIPTION=esc(description),
        STYLE=kami_style(footer_text),
        BODY=body,
    )


# ---------------------------------------------------------------------------
# Overview / growth report
# ---------------------------------------------------------------------------

def render_kami_overview(
    *,
    brand: str,
    agency: str,
    period: Period,
    analyses: Sequence[GroupAnalysis],
    videos: Sequence[Video],
    totals: Totals,
    fb_milestone: Milestone | None,
    messaging: Milestone,
    snapshots: Sequence[FollowerSnapshot],
    top_n: int,
    generated: str,
    sources: Sequence[str],
    notes: Sequence[str] = (),
) -> str:
    shares = platform_share(videos)
    platforms: dict[str, Totals] = {}
    for video in videos:
        platforms.setdefault(video.platform, Totals()).add(video)

    gains = [
        analysis.followers.gain
        for analysis in analyses
        if analysis.followers and analysis.followers.gain is not None
    ]
    follower_gain = sum(gains) if gains else None
    follower_total = None
    for analysis in analyses:
        if analysis.followers and analysis.followers.total is not None:
            follower_total = analysis.followers.total

    best_platform = max(shares, key=lambda item: item[1]) if shares else None
    best_group = max(analyses, key=lambda item: item.totals.views) if analyses else None
    last_group = analyses[-1] if analyses else None

    recs = build_recommendations(
        report_type="overview", videos=videos, totals=totals, analyses=analyses,
        snapshots=snapshots, top_n=top_n, messaging=messaging,
    )

    # --- Chapter 01: executive summary -------------------------------------
    lead = (
        f"Trong chu kỳ {period.label}, {esc(brand)} đăng <span class=\"hl\">{fmt_int(totals.clips)} video</span> "
        f"trên {len(platforms)} nền tảng và đạt <span class=\"hl\">{fmt_int(totals.views)} lượt xem</span>, "
        f"trung bình {fmt_int(totals.avg)} lượt mỗi video. Tổng tương tác đạt "
        f"{fmt_int(totals.interactions)}, tương đương tỷ lệ tương tác {fmt_pct(totals.er, 2)}."
    )
    bullets = []
    if best_platform:
        bullets.append(
            f"{best_platform[0]} dẫn đầu với {fmt_pct(best_platform[2])} tổng lượt xem "
            f"({fmt_int(best_platform[1])} lượt)."
        )
    if best_group:
        bullets.append(
            f"Kỳ cao nhất là {best_group.group.label} với {fmt_int(best_group.totals.views)} lượt "
            f"từ {fmt_int(best_group.totals.clips)} video."
        )
    if last_group and last_group.delta_views_pct is not None:
        bullets.append(
            f"{last_group.group.label} thay đổi {fmt_delta(last_group.delta_views_pct)} lượt xem "
            f"so với kỳ trước, còn {fmt_int(last_group.totals.views)} lượt."
        )
    if follower_gain is not None:
        bullets.append(f"Người theo dõi ghi nhận tăng {fmt_int(follower_gain)} trong chu kỳ.")
    else:
        bullets.append(
            "Chưa có dữ liệu người theo dõi và ngày bật tin nhắn; báo cáo ghi thiếu thay vì ước lượng."
        )
    summary_content = (
        f'<p class="lead">{lead}</p>'
        + kami_glance([
            ("Tổng lượt xem", fmt_int(totals.views), f"Trên {len(platforms)} nền tảng"),
            ("Video đã đăng", fmt_int(totals.clips), "Trong chu kỳ"),
            ("TB lượt xem/video", fmt_int(totals.avg), "Toàn chu kỳ"),
            ("Tương tác", fmt_int(totals.interactions), f"ER {fmt_pct(totals.er, 2)}"),
        ])
        + "<h2>Điểm chính</h2><ul>"
        + "".join(f"<li>{esc(item)}</li>" for item in bullets)
        + "</ul>"
        + fill(
            kami_template("takeaway.html"),
            LABEL="Câu hỏi báo cáo trả lời",
            TEXT="Nền tảng nào tạo ra phần lớn lượt xem? Kỳ nào tăng, kỳ nào giảm? "
                 "Video nào dẫn đầu và nên ưu tiên hướng nào trong kỳ tới?",
        )
    )

    # --- Chapter 02: platforms ---------------------------------------------
    platform_rows = []
    total_row = [
        "<strong>Tổng</strong>",
        f"<strong>{fmt_int(totals.clips)}</strong>",
        f"<strong>{fmt_int(totals.views)}</strong>",
        "<strong>100%</strong>",
        f"<strong>{fmt_int(totals.avg)}</strong>",
        f"<strong>{fmt_int(totals.interactions)}</strong>",
        f"<strong>{fmt_pct(totals.er, 2)}</strong>",
    ]
    for name, value, share in shares:
        item = platforms[name]
        platform_rows.append([
            esc(name), fmt_int(item.clips), fmt_int(item.views), fmt_pct(share),
            fmt_int(item.avg), fmt_int(item.interactions), fmt_pct(item.er, 2),
        ])
    platform_table = kami_table(
        ["Nền tảng", "Video", "Lượt xem", "Tỷ trọng", "TB/video", "Tương tác", "ER"],
        platform_rows + [total_row],
        numeric_from=1,
    )
    platform_paragraphs = []
    if best_platform:
        item = platforms[best_platform[0]]
        platform_paragraphs.append(
            f"{best_platform[0]} đăng {fmt_int(item.clips)} video, đạt {fmt_int(item.views)} lượt xem "
            f"và {fmt_int(item.interactions)} tương tác. Trung bình mỗi video đạt "
            f"{fmt_int(item.avg)} lượt, cao gấp {_ratio(item.avg / totals.avg)} lần mức chung."
        )
    weakest = min(platforms.items(), key=lambda entry: entry[1].avg) if platforms else None
    if weakest and weakest[0] != (best_platform[0] if best_platform else None):
        item = weakest[1]
        platform_paragraphs.append(
            f"{weakest[0]} có {fmt_int(item.clips)} video nhưng trung bình chỉ {fmt_int(item.avg)} "
            f"lượt/video và tỷ lệ tương tác {fmt_pct(item.er, 2)}. Đây là khoảng trống lớn nhất "
            "về hiệu quả nội dung trong dữ liệu."
        )
    top_share_item = max(shares, key=lambda item: item[2]) if shares else None
    share_caption = (
        f"{top_share_item[0]} chiếm {fmt_pct(top_share_item[2])} lượt xem, cao nhất trong ba nền tảng."
        if top_share_item else "Chưa có dữ liệu nền tảng."
    )
    platforms_content = (
        f'<p class="lead">{esc(platform_paragraphs[0] if platform_paragraphs else "")}</p>'
        + "".join(f"<p>{esc(text)}</p>" for text in platform_paragraphs[1:])
        + kami_figure(
            '<div class="chart-narrow">'
            + svg_donut(shares, palette=KAMI_COLORS, ink=KAMI_INK, track=KAMI_TRACK, muted=KAMI_STONE)
            + "</div>"
            + legend_html(shares, palette=KAMI_COLORS),
            share_caption,
        )
        + platform_table
        + '<p class="source-note">Tỷ trọng tính trên tổng lượt xem của cả chu kỳ. '
          "Trung bình mỗi video = tổng lượt xem chia số video của nền tảng.</p>"
    )

    # --- Chapter 03: period growth -----------------------------------------
    growth_rows = []
    for analysis in analyses:
        followers = analysis.followers
        end_text = fmt_int(followers.total) if followers and followers.total is not None else "Chưa có dữ liệu"
        gain_text = "Chưa có dữ liệu"
        if followers is not None and followers.gain is not None:
            gain_text = f"+{fmt_int(followers.gain)}" if followers.gain >= 0 else f"-{fmt_int(abs(followers.gain))}"
            if followers.partial:
                gain_text += "*"
        growth_rows.append([
            f"<strong>{esc(analysis.group.label)}</strong>",
            f"{analysis.group.start:%d/%m} - {analysis.group.end:%d/%m}",
            fmt_int(analysis.totals.clips),
            fmt_int(analysis.totals.views),
            fmt_int(analysis.totals.avg),
            fmt_delta(analysis.delta_views_pct),
            end_text,
            gain_text,
        ])
    period_paragraphs = []
    for index, analysis in enumerate(analyses):
        text = (
            f"{analysis.group.label}: {fmt_int(analysis.totals.clips)} video, "
            f"{fmt_int(analysis.totals.views)} lượt xem, trung bình "
            f"{fmt_int(analysis.totals.avg)} lượt/video"
        )
        if analysis.delta_views_pct is not None:
            text += f", thay đổi {fmt_delta(analysis.delta_views_pct)} so với kỳ trước"
        period_paragraphs.append(text + ".")
    growth_content = (
        f'<p class="lead">Tăng trưởng theo kỳ dựa trên số video đăng trong kỳ và lượt xem lũy kế '
        f'tại thời điểm xuất dữ liệu. {len(analyses)} kỳ được chia theo yêu cầu.</p>'
        + "".join(f"<p>{esc(text)}</p>" for text in period_paragraphs)
        + kami_table(
            ["Kỳ", "Thời gian", "Video", "Lượt xem", "TB/video", "Tăng view",
             "Follower cuối kỳ", "Tăng follower"],
            growth_rows,
            numeric_from=2,
            table_class="compact",
        )
        + kami_figure(
            svg_vbar(
                [(analysis.group.label, analysis.totals.views, f"{fmt_int(analysis.totals.clips)} video")
                 for analysis in analyses],
                palette=KAMI_COLORS, ink=KAMI_INK, label_color=KAMI_TEXT, muted=KAMI_STONE,
            ),
            f"Tổng lượt xem theo kỳ. Cao nhất: {best_group.group.label} với "
            f"{fmt_int(best_group.totals.views)} lượt." if best_group else "Tổng lượt xem theo kỳ.",
        )
        + '<p class="source-note">Cột tăng view so với kỳ liền trước. * Kỳ có dữ liệu người theo dõi '
          "không đầy đủ cho tất cả nền tảng.</p>"
    )

    # --- Chapter 04: standout videos ---------------------------------------
    tops = standout_videos(videos, top_n)
    top_views = sum(video.views for video in tops)
    top_share = (top_views / totals.views * 100.0) if totals.views else 0.0
    top_rows = []
    for index, video in enumerate(tops, start=1):
        er = (video.interactions / video.views * 100.0) if video.views else 0.0
        top_rows.append([
            str(index), esc(video.platform), f"{video.posted:%d/%m/%Y}",
            esc(video.display_title), fmt_int(video.views), fmt_int(video.interactions),
            fmt_pct(er, 2),
        ])
    top_content = (
        f'<p class="lead">{len(tops)} video dẫn đầu đóng góp {fmt_int(top_views)} lượt, tương đương '
        f'{fmt_pct(top_share)} tổng lượt xem của cả chu kỳ.</p>'
        + kami_figure(
            svg_hbar(
                [(video.display_title, video.views, f"{video.platform} · {video.posted:%d/%m/%Y}")
                 for video in tops],
                palette=KAMI_COLORS, ink=KAMI_INK, track=KAMI_TRACK,
                label_color=KAMI_TEXT, muted=KAMI_STONE,
            ),
            f"Top {len(tops)} video theo lượt xem trong chu kỳ.",
        )
        + kami_table(
            ["#", "Nền tảng", "Ngày đăng", "Nội dung", "Lượt xem", "Tương tác", "ER"],
            top_rows,
            numeric_from=4,
            table_class="compact",
        )
        + '<p class="source-note">Báo cáo tổng quan không kèm link từng video.</p>'
        + fill(
            kami_template("callout.html"),
            TEXT=(f"Mức độ tập trung: {len(tops)} trong {fmt_int(totals.clips)} video tạo ra "
                  f"{fmt_pct(top_share)} lượt xem. Đọc kết quả theo hướng này để tránh nhầm "
                  "mức tăng của một vài video với mức tăng đều của toàn kênh."),
        )
    )

    # --- Chapter 05: recommendations ---------------------------------------
    recs_content = kami_recommendations(recs, "overview")

    # --- Chapter 06: milestones and data -----------------------------------
    follower_date = "Chưa có dữ liệu"
    follower_detail = "Chưa có ảnh chụp số người theo dõi trong dữ liệu."
    follower_source = "Dashboard từng nền tảng"
    if follower_total is not None:
        follower_date = fmt_int(follower_total)
        follower_detail = (
            f"Tổng người theo dõi cuối kỳ ghi nhận {fmt_int(follower_total)}. "
            + (f"Mức tăng trong chu kỳ: +{fmt_int(follower_gain)}." if follower_gain is not None else "")
        )
        follower_source = "Ảnh chụp do người dùng cung cấp"
    follower_card = fill(
        kami_template("milestone-card.html"),
        TITLE="Người theo dõi cuối kỳ",
        DATE=follower_date,
        DETAIL=esc(kami_text(follower_detail)),
        SOURCE=esc(follower_source),
    )
    note_items = "".join(f"<li>{esc(note)}</li>" for note in notes)
    source_items = "".join(f"<li>{esc(item)}</li>" for item in sources)
    milestones_content = (
        '<p class="lead">Hai mốc theo yêu cầu: thời điểm Facebook đạt 1.000 lượt xem đầu tiên '
        "và thời điểm bật tính năng mở tin nhắn.</p>"
        '<div class="milestone-grid">'
        + kami_milestone_card(fb_milestone)
        + kami_milestone_card(messaging)
        + "</div>"
        + follower_card
        + "<h2>Nguồn dữ liệu</h2>"
        + f"<ul>{source_items or '<li>Chưa khai báo nguồn.</li>'}</ul>"
        + "<h2>Ghi chú xử lý</h2>"
        + f"<ul>{note_items or '<li>Không có ghi chú bổ sung.</li>'}</ul>"
        + missing_data_html(snapshots)
        + '<p class="source-note">Số liệu lấy từ file xuất tại thời điểm lập báo cáo. '
          "Không có số liệu nào được nội suy hoặc điền thay.</p>"
    )

    chapters = [
        ("Tóm tắt điều hành", "ch-summary", summary_content),
        ("Tổng quan nền tảng", "ch-platforms", platforms_content),
        ("Tăng trưởng theo kỳ", "ch-growth", growth_content),
        ("Video nổi bật", "ch-standout", top_content),
        ("Khuyến nghị hướng đi", "ch-recommendations", recs_content),
        ("Mốc thời gian và dữ liệu", "ch-milestones", milestones_content),
    ]
    body = (
        fill(
            kami_template("cover.html"),
            EYEBROW="Báo cáo tổng quan tăng trưởng · " + period.end.strftime("%Y"),
            BRAND=esc(brand),
            SUBTITLE=esc(
                f"{fmt_int(totals.clips)} video, {fmt_int(totals.views)} lượt xem và "
                f"{fmt_int(totals.interactions)} tương tác trên {len(platforms)} nền tảng."
            ),
            AGENCY=esc(agency),
            PERIOD=esc(period.label),
            GENERATED=esc(generated),
        )
        + kami_toc([(title, anchor) for title, anchor, _ in chapters])
        + "".join(
            kami_chapter(anchor, index, title, content)
            for index, (title, anchor, content) in enumerate(chapters, start=1)
        )
        + fill(
            kami_template("footer.html"),
            TEXT=(
                f"Báo cáo được lập ngày {generated}. Nguồn dữ liệu: "
                f"{'; '.join(sources) if sources else 'Chưa khai báo'}. "
                "Số liệu là ảnh chụp tại thời điểm xuất; lượt xem là số lũy kế và có thể tăng sau ngày xuất."
            ),
        )
    )
    return kami_document(
        title=f"Báo cáo tổng quan - {brand}",
        description=f"Báo cáo tổng quan tăng trưởng mạng xã hội của {brand}, {period.label}.",
        body=body,
        footer_text=f"Báo cáo tổng quan {brand}",
    )


def render_kami_detailed(
    *,
    brand: str,
    agency: str,
    period: Period,
    videos: Sequence[Video],
    totals: Totals,
    top_n: int,
    generated: str,
    sources: Sequence[str],
    notes: Sequence[str] = (),
) -> str:
    shares = platform_share(videos)
    platforms: dict[str, Totals] = {}
    for video in videos:
        platforms.setdefault(video.platform, Totals()).add(video)

    recs = build_recommendations(
        report_type="detailed", videos=videos, totals=totals, top_n=top_n,
    )

    # --- Chapter 01: summary -----------------------------------------------
    lead = (
        f"Trong chu kỳ {period.label}, {esc(brand)} đăng <span class=\"hl\">{fmt_int(totals.clips)} video</span> "
        f"và đạt <span class=\"hl\">{fmt_int(totals.views)} lượt xem</span>, trung bình "
        f"{fmt_int(totals.avg)} lượt mỗi video. Tổng tương tác {fmt_int(totals.interactions)} "
        f"({fmt_int(totals.likes)} like, {fmt_int(totals.comments)} bình luận, "
        f"{fmt_int(totals.shares)} chia sẻ), ER {fmt_pct(totals.er, 2)}."
    )
    best_platform = max(shares, key=lambda item: item[1]) if shares else None
    tops_preview = standout_videos(videos, top_n)
    bullets = []
    if best_platform:
        bullets.append(
            f"{best_platform[0]} chiếm {fmt_pct(best_platform[2])} tổng lượt xem "
            f"({fmt_int(best_platform[1])} lượt)."
        )
    if tops_preview:
        bullets.append(
            f"Video cao nhất đạt {fmt_int(tops_preview[0].views)} lượt, đăng ngày "
            f"{tops_preview[0].posted:%d/%m/%Y} trên {tops_preview[0].platform}."
        )
    if len(platforms) >= 2:
        weakest = min(platforms.items(), key=lambda entry: entry[1].avg)
        bullets.append(
            f"{weakest[0]} có trung bình {fmt_int(weakest[1].avg)} lượt/video, thấp nhất trong "
            "các nền tảng có dữ liệu."
        )
    summary_content = (
        f'<p class="lead">{lead}</p>'
        + kami_glance([
            ("Tổng lượt xem", fmt_int(totals.views), f"Trên {len(platforms)} nền tảng"),
            ("Tổng video", fmt_int(totals.clips), "Trong chu kỳ"),
            ("TB lượt xem/video", fmt_int(totals.avg), "Toàn chu kỳ"),
            ("Tổng tương tác", fmt_int(totals.interactions),
             f"ER {fmt_pct(totals.er, 2)} · {fmt_int(totals.likes)} like · "
             f"{fmt_int(totals.comments)} bình luận · {fmt_int(totals.shares)} chia sẻ"),
        ])
        + "<h2>Điểm chính</h2><ul>"
        + "".join(f"<li>{esc(item)}</li>" for item in bullets)
        + "</ul>"
        + fill(
            kami_template("takeaway.html"),
            LABEL="Phạm vi báo cáo",
            TEXT="Báo cáo chi tiết giữ link từng video để đối chiếu. Số liệu lấy trực tiếp từ "
                 "file export, không nội suy và không tự ghép URL.",
        )
    )

    # --- Chapter 02: platform performance ----------------------------------
    platform_rows = []
    for name, value, share in shares:
        item = platforms[name]
        platform_rows.append([
            esc(name), fmt_int(item.clips), fmt_int(item.views), fmt_int(item.likes),
            fmt_int(item.comments), fmt_int(item.shares), fmt_int(item.interactions),
            fmt_pct(item.er, 2),
        ])
    reach_text = ""
    if "Facebook Reels" in platforms and platforms["Facebook Reels"].reach:
        reach_text = (
            f'<p class="source-note">Reach Facebook Reels: '
            f'{fmt_int(platforms["Facebook Reels"].reach)}. Reach chỉ có ở dữ liệu Facebook; '
            "các nền tảng khác dùng lượt xem.</p>"
        )
    platforms_content = (
        '<p class="lead">Hiệu suất từng nền tảng, tính trên toàn bộ video trong chu kỳ.</p>'
        + kami_table(
            ["Nền tảng", "Video", "Lượt xem", "Like", "Bình luận", "Chia sẻ", "Tương tác", "ER"],
            platform_rows,
            numeric_from=1,
        )
        + reach_text
        + kami_figure(
            '<div class="chart-narrow">'
            + svg_donut(shares, palette=KAMI_COLORS, ink=KAMI_INK, track=KAMI_TRACK, muted=KAMI_STONE)
            + "</div>"
            + legend_html(shares, palette=KAMI_COLORS),
            "Tỷ trọng lượt xem theo nền tảng.",
        )
        + '<p class="source-note">Tỷ trọng tính trên tổng lượt xem của cả chu kỳ.</p>'
    )

    # --- Chapter 03: top videos --------------------------------------------
    tops = standout_videos(videos, top_n)
    top_rows = []
    for index, video in enumerate(tops, start=1):
        er = (video.interactions / video.views * 100.0) if video.views else 0.0
        link = f'<a href="{esc(video.url)}">Xem</a>' if video.url else "Chưa có link"
        top_rows.append([
            str(index), esc(video.platform), f"{video.posted:%d/%m/%Y}",
            esc(video.display_title), fmt_int(video.views), fmt_int(video.interactions),
            fmt_pct(er, 2), link,
        ])
    top_content = (
        f'<p class="lead">Top {len(tops)} video có lượt xem cao nhất trong chu kỳ, kèm link gốc '
        "khi file export có cột link.</p>"
        + kami_figure(
            svg_hbar(
                [(video.display_title, video.views, f"{video.platform} · {video.posted:%d/%m/%Y}")
                 for video in tops],
                palette=KAMI_COLORS, ink=KAMI_INK, track=KAMI_TRACK,
                label_color=KAMI_TEXT, muted=KAMI_STONE,
            ),
            f"Top {len(tops)} video theo lượt xem.",
        )
        + kami_table(
            ["#", "Nền tảng", "Ngày đăng", "Nội dung", "Lượt xem", "Tương tác", "ER", "Link"],
            top_rows,
            numeric_from=4,
            table_class="compact",
        )
    )

    # --- Chapter 04: per-platform tables -----------------------------------
    detail_parts = ['<p class="lead">Bảng đầy đủ từng video, sắp theo ngày đăng mới nhất.</p>']
    for platform in ("TikTok", "Facebook Reels", "YouTube Shorts"):
        members = sorted(
            [video for video in videos if video.platform == platform],
            key=lambda video: video.posted,
            reverse=True,
        )
        if not members:
            continue
        rows = []
        for index, video in enumerate(members, start=1):
            link = f'<a href="{esc(video.url)}">Xem</a>' if video.url else "Chưa có link"
            rows.append([
                str(index), f"{video.posted:%d/%m/%Y}", esc(video.display_title),
                fmt_int(video.views), fmt_int(video.likes), fmt_int(video.comments),
                fmt_int(video.shares), fmt_int(video.interactions), link,
            ])
        detail_parts.append(f"<h2>{esc(platform)} ({fmt_int(len(members))} video)</h2>")
        detail_parts.append(kami_table(
            ["#", "Ngày đăng", "Nội dung", "Lượt xem", "Like", "Bình luận", "Chia sẻ",
             "Tương tác", "Link"],
            rows,
            numeric_from=3,
            table_class="compact",
        ))
    detail_content = "".join(detail_parts)

    # --- Chapter 05: recommendations ---------------------------------------
    recs_content = kami_recommendations(recs, "detailed")

    # --- Chapter 06: data and method ---------------------------------------
    auto_notes = list(notes)
    missing_titles = sum(1 for video in videos if video.title_missing)
    if missing_titles:
        auto_notes.append(
            f"{fmt_int(missing_titles)} video không có tiêu đề trong file xuất; báo cáo dùng nhãn "
            "“Video <nền tảng> ngày DD/MM/YYYY” thay vì tự đặt tiêu đề."
        )
    missing_links = sum(1 for video in videos if not video.url)
    if missing_links:
        auto_notes.append(
            f"{fmt_int(missing_links)} video không có cột link trong file xuất; cột Link ghi "
            "“Chưa có link” thay vì tạo URL không kiểm chứng."
        )
    source_items = "".join(f"<li>{esc(item)}</li>" for item in sources)
    note_items = "".join(f"<li>{esc(item)}</li>" for item in auto_notes)
    data_content = (
        "<h2>Nguồn dữ liệu</h2>"
        + f"<ul>{source_items or '<li>Chưa khai báo nguồn.</li>'}</ul>"
        + "<h2>Ghi chú xử lý</h2>"
        + f"<ul>{note_items or '<li>Không có ghi chú bổ sung.</li>'}</ul>"
        + '<p class="source-note">Số liệu lấy từ file xuất tại thời điểm lập báo cáo. '
          "Không có số liệu nào được nội suy hoặc điền thay.</p>"
    )

    chapters = [
        ("Tóm tắt điều hành", "ch-summary", summary_content),
        ("Hiệu suất theo nền tảng", "ch-platforms", platforms_content),
        ("Video nổi bật", "ch-standout", top_content),
        ("Chi tiết theo nền tảng", "ch-detail", detail_content),
        ("Khuyến nghị hướng đi", "ch-recommendations", recs_content),
        ("Dữ liệu và phương pháp", "ch-data", data_content),
    ]
    body = (
        fill(
            kami_template("cover.html"),
            EYEBROW="Báo cáo chi tiết hiệu suất nội dung · " + period.end.strftime("%Y"),
            BRAND=esc(brand),
            SUBTITLE=esc(
                f"Hiệu suất video ngắn trên {len(platforms)} nền tảng: {fmt_int(totals.clips)} video, "
                f"{fmt_int(totals.views)} lượt xem."
            ),
            AGENCY=esc(agency),
            PERIOD=esc(period.label),
            GENERATED=esc(generated),
        )
        + kami_toc([(title, anchor) for title, anchor, _ in chapters])
        + "".join(
            kami_chapter(anchor, index, title, content)
            for index, (title, anchor, content) in enumerate(chapters, start=1)
        )
        + fill(
            kami_template("footer.html"),
            TEXT=(
                f"Báo cáo được lập ngày {generated}. Nguồn dữ liệu: "
                f"{'; '.join(sources) if sources else 'Chưa khai báo'}. "
                "Số liệu là ảnh chụp tại thời điểm xuất; lượt xem là số lũy kế và có thể tăng sau ngày xuất."
            ),
        )
    )
    return kami_document(
        title=f"Báo cáo chi tiết - {brand}",
        description=f"Báo cáo chi tiết hiệu suất mạng xã hội của {brand}, {period.label}.",
        body=body,
        footer_text=f"Báo cáo chi tiết {brand}",
    )


def render_overview(
    *,
    brand: str,
    agency: str,
    period: Period,
    analyses: Sequence[GroupAnalysis],
    videos: Sequence[Video],
    totals: Totals,
    fb_milestone: Milestone | None,
    messaging: Milestone,
    snapshots: Sequence[FollowerSnapshot],
    top_n: int,
    generated: str,
    sources: Sequence[str],
    notes: Sequence[str] = (),
    theme: str = "kami",
) -> str:
    if theme == "kami":
        return render_kami_overview(
            brand=brand, agency=agency, period=period, analyses=analyses,
            videos=videos, totals=totals, fb_milestone=fb_milestone,
            messaging=messaging, snapshots=snapshots, top_n=top_n,
            generated=generated, sources=sources, notes=notes,
        )
    shares = platform_share(videos)
    platforms = {}
    for video in videos:
        platforms.setdefault(video.platform, Totals()).add(video)

    gains = [
        analysis.followers.gain
        for analysis in analyses
        if analysis.followers and analysis.followers.gain is not None
    ]
    follower_gain = sum(gains) if gains else None
    follower_total = None
    for analysis in analyses:
        if analysis.followers and analysis.followers.total is not None:
            follower_total = analysis.followers.total

    best_platform = max(shares, key=lambda item: item[1]) if shares else None
    best_group = max(analyses, key=lambda item: item.totals.views) if analyses else None

    narrative = [
        f"Trong chu kỳ {period.label}, thương hiệu đăng {fmt_int(totals.clips)} video trên "
        f"{len(platforms)} nền tảng, đạt {fmt_int(totals.views)} lượt xem "
        f"(trung bình {fmt_avg(totals.avg)} lượt/video) và {fmt_int(totals.interactions)} tương tác."
    ]
    if best_platform:
        narrative.append(
            f"{best_platform[0]} đóng góp {fmt_pct(best_platform[2])} tổng lượt xem, "
            f"tương đương {fmt_int(best_platform[1])} lượt."
        )
    if best_group:
        narrative.append(
            f"Kỳ có lượng xem cao nhất là {best_group.group.label} với "
            f"{fmt_int(best_group.totals.views)} lượt từ {fmt_int(best_group.totals.clips)} video."
        )
    if follower_gain is not None:
        narrative.append(
            f"Tổng người theo dõi ghi nhận tăng {fmt_int(follower_gain)} trong chu kỳ."
        )
    else:
        narrative.append("Chưa có dữ liệu người theo dõi để tính mức tăng trong chu kỳ.")

    follower_card_value = fmt_int(follower_gain) if follower_gain is not None else "Chưa có"
    follower_card_note = (
        f"Tổng cuối kỳ: {fmt_int(follower_total)}" if follower_total is not None else "Thiếu dữ liệu"
    )

    kpis = "".join([
        kpi_card("Tổng lượt xem", fmt_int(totals.views), f"{len(platforms)} nền tảng"),
        kpi_card("Tổng video", fmt_int(totals.clips), "trong chu kỳ"),
        kpi_card("TB lượt xem/video", fmt_avg(totals.avg), "toàn chu kỳ"),
        kpi_card("Tổng tương tác", fmt_int(totals.interactions), f"ER {fmt_pct(totals.er, 2)}"),
        kpi_card("Tăng người theo dõi", follower_card_value, follower_card_note),
    ])

    platform_rows = []
    for platform in ("TikTok", "Facebook Reels", "YouTube Shorts"):
        item = platforms.get(platform)
        if not item or not item.clips:
            continue
        share = next((row[2] for row in shares if row[0] == platform), 0.0)
        platform_rows.append([
            badge(platform),
            fmt_int(item.clips),
            fmt_int(item.views),
            fmt_pct(share),
            fmt_avg(item.avg),
            fmt_int(item.interactions),
            fmt_pct(item.er, 2),
        ])

    overview_block = (
        '<div class="two-col">'
        f'<div><div class="chart">{svg_donut(shares)}</div>{legend_html(shares)}</div>'
        '<div class="card"><div class="card-title">Đọc nhanh</div>'
        + "".join(f"<p>{esc(paragraph)}</p>" for paragraph in narrative)
        + "</div></div>"
        + table_html(
            ["Nền tảng", "Video", "Lượt xem", "Tỷ trọng", "TB/video", "Tương tác", "ER"],
            platform_rows,
        )
    )

    growth_rows = []
    for analysis in analyses:
        followers = analysis.followers
        end_text = "Chưa có dữ liệu"
        gain_text = "Chưa có dữ liệu"
        if followers is not None:
            if followers.total is not None:
                end_text = fmt_int(followers.total)
            if followers.gain is not None:
                gain_text = f"{followers.gain:+,}".replace(",", ".").replace("+", "+")
                if followers.partial:
                    gain_text += "*"
        growth_rows.append([
            f"<strong>{esc(analysis.group.label)}</strong>",
            f"{analysis.group.start:%d/%m} - {analysis.group.end:%d/%m}",
            fmt_int(analysis.totals.clips),
            fmt_int(analysis.totals.views),
            fmt_avg(analysis.totals.avg),
            fmt_delta(analysis.delta_views_pct),
            end_text,
            gain_text,
        ])

    growth_block = (
        '<div class="page-break"></div><h2>Tăng trưởng theo kỳ</h2>'
        '<p class="note">Mỗi kỳ gồm số video đăng trong kỳ, tổng lượt xem lũy kế tại thời điểm xuất dữ liệu, '
        'và biến động người theo dõi. Cột “Tăng view” so với kỳ liền trước.</p>'
        + table_html(
            ["Kỳ", "Thời gian", "Video", "Lượt xem", "TB/video", "Tăng view", "Người theo dõi cuối kỳ", "Tăng người theo dõi"],
            growth_rows,
        )
        + '<div class="chart">'
        + svg_vbar([(analysis.group.label, analysis.totals.views, f"{analysis.totals.clips} video") for analysis in analyses])
        + "</div>"
    )

    tops = standout_videos(videos, top_n)
    top_rows = []
    for index, video in enumerate(tops, start=1):
        er = (video.interactions / video.views * 100.0) if video.views else 0.0
        top_rows.append([
            str(index),
            badge(video.platform),
            f"{video.posted:%d/%m/%Y}",
            esc(video.display_title),
            fmt_int(video.views),
            fmt_int(video.interactions),
            fmt_pct(er, 2),
        ])
    top_chart = svg_hbar([
        (video.display_title, video.views, f"{video.platform} · {video.posted:%d/%m/%Y}")
        for video in tops
    ])
    standout_block = (
        '<div class="page-break"></div>'
        '<h2>Video nổi bật</h2>'
        f'<p class="note">Top {len(tops)} video có lượt xem cao nhất trong chu kỳ. '
        'Báo cáo tổng quan không kèm link từng video.</p>'
        f'<div class="chart">{top_chart}</div>'
        + table_html(
            ["#", "Nền tảng", "Ngày đăng", "Nội dung", "Lượt xem", "Tương tác", "ER"],
            top_rows,
        )
    )

    milestone_block = (
        '<div class="page-break"></div>'
        '<h2>Mốc quan trọng</h2>'
        '<p class="note">Hai mốc theo yêu cầu: thời điểm Facebook đạt 1.000 lượt xem đầu tiên '
        'và thời điểm bật tính năng mở tin nhắn.</p>'
        '<div class="milestone-grid">'
        + milestone_card(fb_milestone)
        + milestone_card(messaging)
        + "</div>"
    )

    source_items = "".join(f"<li>{esc(item)}</li>" for item in sources)
    note_items = "".join(f"<li>{esc(item)}</li>" for item in notes)
    data_block = (
        '<h2>Dữ liệu và phương pháp</h2>'
        '<div class="two-col"><div class="card"><div class="card-title">Nguồn dữ liệu</div>'
        f'<ul>{source_items or "<li>Chưa khai báo nguồn.</li>"}</ul></div>'
        '<div class="card"><div class="card-title">Ghi chú xử lý</div>'
        f'<ul>{note_items or "<li>Không có ghi chú bổ sung.</li>"}</ul></div></div>'
        + missing_data_html(snapshots)
        + '<p class="small">* Kỳ có dữ liệu người theo dõi không đầy đủ cho tất cả nền tảng.</p>'
    )

    body = (
        '<header class="cover">'
        '<div class="eyebrow">Báo cáo tổng quan tăng trưởng</div>'
        f'<h1 class="title">{esc(brand)}</h1>'
        '<div class="subtitle">Tổng quan tăng trưởng kênh mạng xã hội</div>'
        f'<div class="meta"><strong>Chu kỳ:</strong> {esc(period.label)} &nbsp;·&nbsp; '
        f'<strong>Đơn vị thực hiện:</strong> {esc(agency)}<br>'
        f'<strong>Ngày lập:</strong> {esc(generated)}</div></header>'
        f'<div class="kpi-grid">{kpis}</div>'
        '<h2>Tổng quan</h2>'
        + overview_block
        + growth_block
        + standout_block
        + milestone_block
        + data_block
        + footer_html(generated, sources)
    )
    return (
        '<!doctype html><html lang="vi"><head><meta charset="utf-8">'
        f'<title>Báo cáo tổng quan - {esc(brand)}</title><style>{CSS}</style></head>'
        f'<body>{body}</body></html>'
    )


# ---------------------------------------------------------------------------
# Detailed report
# ---------------------------------------------------------------------------

def render_detailed(
    *,
    brand: str,
    agency: str,
    period: Period,
    videos: Sequence[Video],
    totals: Totals,
    top_n: int,
    generated: str,
    sources: Sequence[str],
    notes: Sequence[str] = (),
    theme: str = "kami",
) -> str:
    if theme == "kami":
        return render_kami_detailed(
            brand=brand, agency=agency, period=period, videos=videos, totals=totals,
            top_n=top_n, generated=generated, sources=sources, notes=notes,
        )
    shares = platform_share(videos)
    platforms: dict[str, Totals] = {}
    for video in videos:
        platforms.setdefault(video.platform, Totals()).add(video)

    kpis = "".join([
        kpi_card("Tổng lượt xem", fmt_int(totals.views), f"{len(platforms)} nền tảng"),
        kpi_card("Tổng video", fmt_int(totals.clips), "trong chu kỳ"),
        kpi_card("TB lượt xem/video", fmt_avg(totals.avg), "toàn chu kỳ"),
        kpi_card("Tổng tương tác", fmt_int(totals.interactions),
                 f"{fmt_int(totals.likes)} like · {fmt_int(totals.comments)} bình luận"),
        kpi_card("Tỷ lệ tương tác", fmt_pct(totals.er, 2), f"{fmt_int(totals.shares)} chia sẻ"),
    ])

    platform_rows = []
    for platform in ("TikTok", "Facebook Reels", "YouTube Shorts"):
        item = platforms.get(platform)
        if not item or not item.clips:
            continue
        platform_rows.append([
            badge(platform),
            fmt_int(item.clips),
            fmt_int(item.views),
            fmt_int(item.likes),
            fmt_int(item.comments),
            fmt_int(item.shares),
            fmt_int(item.interactions),
            fmt_pct(item.er, 2),
        ])
    reach_note = (
        f'<p class="note">Reach Facebook Reels: {fmt_int(platforms["Facebook Reels"].reach)}. '
        "Reach chỉ có ở dữ liệu Facebook; các nền tảng khác dùng lượt xem.</p>"
        if "Facebook Reels" in platforms and platforms["Facebook Reels"].reach
        else ""
    )
    platform_block = (
        '<h2>Hiệu suất theo nền tảng</h2>'
        + table_html(
            ["Nền tảng", "Video", "Lượt xem", "Like", "Bình luận", "Chia sẻ", "Tương tác", "ER"],
            platform_rows,
        )
        + reach_note
        + '<div class="two-col"><div class="chart">'
        + svg_donut(shares)
        + "</div><div>"
        + legend_html(shares)
        + '<p class="note">Tỷ trọng tính trên tổng lượt xem của cả chu kỳ.</p>'
        + "</div></div>"
    )

    tops = standout_videos(videos, top_n)
    top_chart = svg_hbar([
        (video.display_title, video.views, f"{video.platform} · {video.posted:%d/%m/%Y}")
        for video in tops
    ])
    top_rows = []
    for index, video in enumerate(tops, start=1):
        er = (video.interactions / video.views * 100.0) if video.views else 0.0
        link = f'<a href="{esc(video.url)}">Xem</a>' if video.url else "—"
        top_rows.append([
            str(index), badge(video.platform), f"{video.posted:%d/%m/%Y}",
            esc(video.display_title), fmt_int(video.views), fmt_int(video.interactions),
            fmt_pct(er, 2), link,
        ])
    top_block = (
        '<div class="page-break"></div>'
        f'<h2>Top {len(tops)} video nổi bật</h2>'
        f'<div class="chart">{top_chart}</div>'
        + table_html(
            ["#", "Nền tảng", "Ngày đăng", "Nội dung", "Lượt xem", "Tương tác", "ER", "Link"],
            top_rows,
        )
    )

    detail_parts = ['<div class="page-break"></div>', "<h2>Chi tiết theo nền tảng</h2>"]
    for platform in ("TikTok", "Facebook Reels", "YouTube Shorts"):
        members = sorted(
            [video for video in videos if video.platform == platform],
            key=lambda video: video.posted,
            reverse=True,
        )
        if not members:
            continue
        rows = []
        for index, video in enumerate(members, start=1):
            link = f'<a href="{esc(video.url)}">Xem</a>' if video.url else "—"
            rows.append([
                str(index),
                f"{video.posted:%d/%m/%Y}",
                esc(video.display_title),
                fmt_int(video.views),
                fmt_int(video.likes),
                fmt_int(video.comments),
                fmt_int(video.shares),
                fmt_int(video.interactions),
                link,
            ])
        detail_parts.append(f"<h3>{esc(platform)} ({len(members)} video)</h3>")
        detail_parts.append(table_html(
            ["#", "Ngày đăng", "Nội dung", "Lượt xem", "Like", "Bình luận", "Chia sẻ", "Tương tác", "Link"],
            rows,
        ))
    detail_block = "".join(detail_parts)

    auto_notes = list(notes)
    missing_titles = sum(1 for video in videos if video.title_missing)
    if missing_titles:
        auto_notes.append(
            f"{missing_titles} video không có tiêu đề trong file xuất; báo cáo dùng nhãn "
            "“Video <nền tảng> ngày DD/MM/YYYY” thay vì tự đặt tiêu đề."
        )
    missing_links = sum(1 for video in videos if not video.url)
    if missing_links:
        auto_notes.append(
            f"{missing_links} video không có cột link trong file xuất; cột Link để trống "
            "thay vì tạo URL không kiểm chứng."
        )
    source_items = "".join(f"<li>{esc(item)}</li>" for item in sources)
    note_items = "".join(f"<li>{esc(item)}</li>" for item in auto_notes)
    data_block = (
        '<h2>Dữ liệu và phương pháp</h2>'
        '<div class="two-col"><div class="card"><div class="card-title">Nguồn dữ liệu</div>'
        f'<ul>{source_items or "<li>Chưa khai báo nguồn.</li>"}</ul></div>'
        '<div class="card"><div class="card-title">Ghi chú xử lý</div>'
        f'<ul>{note_items or "<li>Không có ghi chú bổ sung.</li>"}</ul></div></div>'
        '<p class="small">Số liệu lấy từ file xuất tại thời điểm lập báo cáo. '
        "Không có số liệu nào được nội suy hoặc điền thay.</p>"
    )

    body = (
        '<header class="cover">'
        '<div class="eyebrow">Báo cáo chi tiết hiệu suất nội dung</div>'
        f'<h1 class="title">{esc(brand)}</h1>'
        '<div class="subtitle">Hiệu suất video ngắn theo nền tảng</div>'
        f'<div class="meta"><strong>Chu kỳ:</strong> {esc(period.label)} &nbsp;·&nbsp; '
        f'<strong>Đơn vị thực hiện:</strong> {esc(agency)}<br>'
        f'<strong>Ngày lập:</strong> {esc(generated)}</div></header>'
        f'<div class="kpi-grid">{kpis}</div>'
        + platform_block
        + top_block
        + detail_block
        + data_block
        + footer_html(generated, sources)
    )
    return (
        '<!doctype html><html lang="vi"><head><meta charset="utf-8">'
        f'<title>Báo cáo chi tiết - {esc(brand)}</title><style>{CSS}</style></head>'
        f'<body>{body}</body></html>'
    )


# ---------------------------------------------------------------------------
# PDF
# ---------------------------------------------------------------------------

def find_browser(explicit: str | None = None) -> str:
    if explicit:
        path = Path(explicit)
        if path.exists():
            return str(path)
        raise ReportError(f"Không tìm thấy trình duyệt: {explicit}")
    candidates = [
        shutil.which("chrome"),
        shutil.which("google-chrome"),
        shutil.which("msedge"),
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    ]
    for candidate in candidates:
        if candidate and Path(candidate).exists():
            return candidate
    raise ReportError(
        "Không tìm thấy Chrome/Edge để xuất PDF. Dùng --chrome để chỉ đường dẫn, "
        "hoặc chỉ xuất HTML rồi in bằng trình duyệt."
    )


def _chrome_print(browser: str, html_file: Path, pdf_file: Path) -> subprocess.CompletedProcess:
    uri = html_file.as_uri()
    with tempfile.TemporaryDirectory(prefix="sr-pdf-") as profile:
        command = [
            browser,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--no-pdf-header-footer",
            f"--user-data-dir={profile}",
            f"--print-to-pdf={pdf_file.resolve()}",
            uri,
        ]
        return subprocess.run(command, capture_output=True, timeout=180)


def _inject_toc_pages(html_text: str, pdf_path: Path) -> str:
    """Chrome has no target-counter, so read the first render and write static page numbers."""
    try:
        import pymupdf as fitz  # type: ignore
    except Exception:
        try:
            import fitz  # type: ignore
        except Exception:
            return html_text
    try:
        document = fitz.open(str(pdf_path))
        page_texts = [page.get_text() for page in document]
        document.close()
    except Exception:
        return html_text
    if not page_texts:
        return html_text
    toc_pages = [index for index, text in enumerate(page_texts) if "Mục lục" in text]
    start = max(toc_pages) + 1 if toc_pages else 1
    pattern = re.compile(
        r'<span class="toc-page" data-target="([^"]*)" data-title="([^"]*)"></span>'
    )

    def replace(match: re.Match) -> str:
        target = match.group(1)
        title = html.unescape(match.group(2))
        for index in range(start, len(page_texts)):
            if title in page_texts[index]:
                return (
                    f'<span class="toc-page" data-target="{target}" '
                    f'data-title="{match.group(2)}">{index + 1}</span>'
                )
        return match.group(0)

    return pattern.sub(replace, html_text)


def render_pdf(html_path: str | Path, pdf_path: str | Path, chrome: str | None = None) -> Path:
    browser = find_browser(chrome)
    html_file = Path(html_path).resolve()
    pdf_file = Path(pdf_path)
    if pdf_file.suffix.lower() != ".pdf":
        raise ReportError("Đường dẫn PDF phải kết thúc bằng .pdf")
    pdf_file.parent.mkdir(parents=True, exist_ok=True)

    html_text = html_file.read_text(encoding="utf-8")
    if 'class="toc-page"' in html_text:
        with tempfile.TemporaryDirectory(prefix="sr-toc-") as probe_dir:
            probe = Path(probe_dir) / "probe.pdf"
            _chrome_print(browser, html_file, probe)
            updated = _inject_toc_pages(html_text, probe)
            if updated != html_text:
                html_file.write_text(updated, encoding="utf-8")

    completed = _chrome_print(browser, html_file, pdf_file)
    if not pdf_file.exists() or pdf_file.stat().st_size < 1000:
        detail = (completed.stderr or b"").decode("utf-8", "replace")[-800:]
        raise ReportError(f"Không tạo được PDF. Chrome/Edge trả về: {detail or completed.returncode}")
    return pdf_file
