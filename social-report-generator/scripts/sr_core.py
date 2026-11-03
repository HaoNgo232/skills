#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Core parsing, normalisation and aggregation for social-report-generator.

Design rules:
- Never invent a title, date, ID or metric. Missing data stays missing and is
  reported as missing.
- Filter by both bounds of the requested period.
- Read CSV columns by header name first, positional fallback second.
- Work from any current working directory; all paths come from arguments.
"""
from __future__ import annotations

import csv
import json
import re
import shutil
import subprocess
import sys
import unicodedata
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any, Iterable, Sequence


class ReportError(Exception):
    """A user-facing input or rendering error."""


# ---------------------------------------------------------------------------
# Small utilities
# ---------------------------------------------------------------------------

def fold(value: Any) -> str:
    """Lower-case, accent-free, whitespace-collapsed text for header matching."""
    text = unicodedata.normalize("NFKD", str(value or ""))
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = text.replace("đ", "d").replace("Đ", "D")
    return re.sub(r"\s+", " ", text).strip().lower()


def fmt_int(value: int | float | None) -> str:
    if value is None:
        return "—"
    return f"{int(round(value)):,}".replace(",", ".")


def fmt_pct(value: float | None, digits: int = 1) -> str:
    if value is None:
        return "—"
    return f"{value:.{digits}f}".replace(".", ",") + "%"


def fmt_avg(value: float | None) -> str:
    if value is None:
        return "—"
    return f"{value:,.0f}".replace(",", ".")


def parse_int(value: Any) -> int:
    """Parse a count that may use '.' or ',' as thousands separators."""
    raw = str(value or "").strip()
    if not raw:
        return 0
    raw = raw.replace("\u00a0", " ").replace(" ", "")
    raw = re.sub(r"[^\d,.\-]", "", raw)
    if not raw or raw in {"-", ".", ","}:
        return 0
    if "," in raw and "." in raw:
        if raw.rfind(",") > raw.rfind("."):
            raw = raw.replace(".", "").replace(",", ".")
        else:
            raw = raw.replace(",", "")
    elif "," in raw:
        raw = raw.replace(",", "")
    elif "." in raw:
        if re.fullmatch(r"\d{1,3}(?:\.\d{3})+", raw):
            raw = raw.replace(".", "")
    try:
        return int(round(float(raw)))
    except ValueError:
        return 0


VN_MONTHS = {
    "mot": 1, "1": 1,
    "hai": 2, "2": 2,
    "ba": 3, "3": 3,
    "bon": 4, "tu": 4, "4": 4,
    "nam": 5, "5": 5,
    "sau": 6, "6": 6,
    "bay": 7, "7": 7,
    "tam": 8, "8": 8,
    "chin": 9, "9": 9,
    "muoi": 10, "10": 10,
    "muoi mot": 11, "11": 11,
    "muoi hai": 12, "12": 12,
}


def parse_month_token(token: str) -> int:
    text = fold(token).strip()
    for key in sorted(VN_MONTHS, key=len, reverse=True):
        if text == key or text.startswith(key + " "):
            return VN_MONTHS[key]
    raise ReportError(f"Không nhận diện được tháng: {token!r}")


def last_day_of_month(year: int, month: int) -> date:
    if month == 12:
        return date(year, 12, 31)
    return date(year, month + 1, 1) - timedelta(days=1)


def resolve_year(day: int, month: int, period: "Period | None", default_year: int) -> date:
    years = {default_year}
    if period:
        years.update({period.start.year, period.end.year, period.start.year - 1, period.end.year + 1})
    candidates = []
    for year in sorted(years):
        try:
            candidates.append(date(year, month, day))
        except ValueError:
            continue
    if not candidates:
        raise ReportError(f"Ngày không hợp lệ: {day:02d}/{month:02d}")
    if period:
        inside = [d for d in candidates if period.start <= d <= period.end]
        if inside:
            return inside[0]
        midpoint = period.start + (period.end - period.start) / 2
        return min(candidates, key=lambda d: abs((d - midpoint).days))
    return candidates[0]


def parse_date_flexible(
    value: Any,
    *,
    period: "Period | None" = None,
    default_year: int | None = None,
    order: str = "auto",
) -> date:
    """Parse the date shapes found in TikTok, Meta and YouTube exports.

    order:
      dmy / mdy - force a numeric order for DD/MM or MM/DD
      auto      - infer from >12 components, otherwise assume MM/DD for Meta
    """
    raw = str(value or "").strip()
    if not raw:
        raise ReportError("Ngày rỗng")
    folded = fold(raw)

    digits = re.sub(r"\D", "", raw)
    if re.fullmatch(r"\d{8}", raw) and re.fullmatch(r"(19|20)\d{6}", digits):
        year, month, day = int(digits[:4]), int(digits[4:6]), int(digits[6:8])
        try:
            return date(year, month, day)
        except ValueError:
            pass

    m = re.match(r"(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})", raw)
    if m:
        return date(int(m.group(1)), int(m.group(2)), int(m.group(3)))

    m = re.search(r"(\d{1,2})\s*(?:thang|thg|th)\s*([a-z0-9]+(?:\s+[a-z0-9]+)?)", folded)
    if m:
        day = int(m.group(1))
        month = parse_month_token(m.group(2))
        year = default_year or (period.start.year if period else date.today().year)
        return resolve_year(day, month, period, year)

    numeric = raw.split()[0] if raw.split() else raw
    m = re.fullmatch(r"(\d{1,2})[/.-](\d{1,2})(?:[/.-](\d{2,4}))?", numeric)
    if m:
        a, b = int(m.group(1)), int(m.group(2))
        if order == "dmy":
            day, month = a, b
        elif order == "mdy":
            month, day = a, b
        else:
            if a > 12:
                day, month = a, b
            elif b > 12:
                month, day = a, b
            else:
                month, day = a, b
        year_raw = m.group(3)
        year = int(year_raw) if year_raw else (default_year or (period.start.year if period else date.today().year))
        if year < 100:
            year += 2000
        return date(year, month, day)

    raise ReportError(f"Không nhận diện được ngày: {raw!r}")


@dataclass(frozen=True)
class Period:
    start: date
    end: date

    def __post_init__(self) -> None:
        if self.end < self.start:
            raise ReportError(f"Chu kỳ không hợp lệ: {self.start} > {self.end}")

    @property
    def label(self) -> str:
        return f"{self.start:%d/%m/%Y} - {self.end:%d/%m/%Y}"

    def contains(self, value: date) -> bool:
        return self.start <= value <= self.end


def parse_period(value: str) -> Period:
    text = str(value or "").strip()
    parts = re.split(r"\s*(?:-|–|—|đến|den|to)\s*", text, maxsplit=1, flags=re.IGNORECASE)
    if len(parts) != 2 or not parts[0] or not parts[1]:
        raise ReportError("Chu kỳ phải có dạng '01/06/2026 - 30/10/2026'")
    return Period(
        parse_date_flexible(parts[0], order="dmy"),
        parse_date_flexible(parts[1], order="dmy"),
    )


# ---------------------------------------------------------------------------
# CSV helpers
# ---------------------------------------------------------------------------

def read_csv_rows(path: str | Path) -> list[list[str]]:
    file_path = Path(path)
    if not file_path.exists():
        raise ReportError(f"Không tìm thấy file: {file_path}")
    last_error: Exception | None = None
    for encoding in ("utf-8-sig", "utf-8", "cp1252"):
        try:
            with file_path.open("r", encoding=encoding, newline="") as handle:
                rows = [row for row in csv.reader(handle) if any(str(cell).strip() for cell in row)]
            if rows:
                return rows
        except UnicodeDecodeError as exc:
            last_error = exc
            continue
    raise ReportError(f"Không đọc được CSV {file_path}: {last_error}")


def find_header(rows: list[list[str]], needles: Sequence[str]) -> tuple[int, list[str]]:
    for index, row in enumerate(rows[:20]):
        cells = [fold(cell) for cell in row]
        if all(any(needle in cell for cell in cells) for needle in needles):
            return index, row
    raise ReportError(
        "Không tìm thấy dòng tiêu đề cần thiết. "
        f"Cần chứa: {', '.join(needles)}. File có thể là định dạng export khác."
    )


def col_index(headers: Sequence[str], candidates: Sequence[str], fallback: int | None = None) -> int | None:
    folded = [fold(header) for header in headers]
    for candidate in candidates:
        wanted = fold(candidate)
        for index, header in enumerate(folded):
            if header == wanted:
                return index
    for candidate in candidates:
        wanted = fold(candidate)
        if not wanted:
            continue
        for index, header in enumerate(folded):
            if wanted in header:
                return index
    return fallback


def cell(row: Sequence[str], index: int | None, default: str = "") -> str:
    if index is None or index < 0 or index >= len(row):
        return default
    value = row[index]
    return str(value).strip() if value is not None else default


def detect_fb_date_order(values: Iterable[str]) -> str:
    first_over_12 = 0
    second_over_12 = 0
    for value in values:
        match = re.match(r"\s*(\d{1,2})/(\d{1,2})/", str(value))
        if not match:
            continue
        first, second = int(match.group(1)), int(match.group(2))
        if first > 12:
            first_over_12 += 1
        if second > 12:
            second_over_12 += 1
    if first_over_12 and second_over_12:
        raise ReportError(
            "Ngày Facebook có cả thành phần >12 ở vị trí đầu và vị trí thứ hai; "
            "không xác định được MM/DD hay DD/MM. Hãy kiểm tra file export."
        )
    if first_over_12:
        return "dmy"
    if second_over_12:
        return "mdy"
    return "mdy"


def extract_video_id(url: str) -> str:
    if not url:
        return ""
    for pattern in (r"/video/(\d+)", r"/photo/(\d+)", r"/reel/(\d+)", r"/shorts/([\w-]+)"):
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return url.rstrip("/").split("/")[-1][:80]


# ---------------------------------------------------------------------------
# Data model
# ---------------------------------------------------------------------------

@dataclass
class Video:
    platform: str
    video_id: str
    title: str
    url: str
    posted: date
    views: int
    likes: int
    comments: int
    shares: int
    reach: int = 0
    title_missing: bool = False
    row: int = 0

    @property
    def interactions(self) -> int:
        return self.likes + self.comments + self.shares

    @property
    def display_title(self) -> str:
        if self.title.strip():
            return self.title.strip()
        return f"Video {self.platform} ngày {self.posted:%d/%m/%Y}"


@dataclass
class Totals:
    clips: int = 0
    views: int = 0
    likes: int = 0
    comments: int = 0
    shares: int = 0
    reach: int = 0

    @property
    def interactions(self) -> int:
        return self.likes + self.comments + self.shares

    @property
    def er(self) -> float:
        return (self.interactions / self.views * 100.0) if self.views else 0.0

    @property
    def avg(self) -> float:
        return (self.views / self.clips) if self.clips else 0.0

    def add(self, video: Video) -> None:
        self.clips += 1
        self.views += video.views
        self.likes += video.likes
        self.comments += video.comments
        self.shares += video.shares
        self.reach += video.reach

    @classmethod
    def from_videos(cls, videos: Iterable[Video]) -> "Totals":
        result = cls()
        for video in videos:
            result.add(video)
        return result


# ---------------------------------------------------------------------------
# Platform parsers
# ---------------------------------------------------------------------------

def parse_tiktok(path: str, period: Period) -> list[Video]:
    rows = read_csv_rows(path)
    header_index, headers = find_header(rows, ["video link", "total views"])
    title_i = col_index(headers, ["video title", "tieu de"], 1)
    url_i = col_index(headers, ["video link", "link video", "link"], 2)
    date_i = col_index(headers, ["post time", "time", "ngay dang"], 3)
    likes_i = col_index(headers, ["total likes", "luot thich"], 4)
    comments_i = col_index(headers, ["total comments", "binh luan"], 5)
    shares_i = col_index(headers, ["total shares", "chia se"], 6)
    views_i = col_index(headers, ["total views", "luot xem"], 7)

    videos: list[Video] = []
    for row_number, row in enumerate(rows[header_index + 1:], start=header_index + 2):
        url = cell(row, url_i)
        title = cell(row, title_i)
        if not url and not title:
            continue
        posted = parse_date_flexible(
            cell(row, date_i),
            period=period,
            default_year=period.start.year,
            order="dmy",
        )
        videos.append(
            Video(
                platform="TikTok",
                video_id=extract_video_id(url) or f"tiktok-{row_number}",
                title=title,
                url=url,
                posted=posted,
                views=parse_int(cell(row, views_i)),
                likes=parse_int(cell(row, likes_i)),
                comments=parse_int(cell(row, comments_i)),
                shares=parse_int(cell(row, shares_i)),
                title_missing=not bool(title.strip()),
                row=row_number,
            )
        )
    return videos


def parse_facebook(path: str, period: Period) -> list[Video]:
    rows = read_csv_rows(path)
    header_index, headers = find_header(rows, ["thoi gian dang", "luot xem video"])
    title_i = col_index(headers, ["tieu de"], 4)
    date_i = col_index(headers, ["thoi gian dang", "ngay dang"], 6)
    views_i = col_index(headers, ["luot xem video trong toi thieu 3 giay", "luot xem video"], 11)
    reach_i = col_index(headers, ["so nguoi tiep can"], 10)
    likes_i = col_index(headers, ["cam xuc"], 15)
    comments_i = col_index(headers, ["binh luan"], 16)
    shares_i = col_index(headers, ["luot chia se"], 17)
    id_i = col_index(headers, ["id tai san video", "id video chung"], 0)
    url_i = col_index(headers, ["permalink", "lien ket", "link", "url"], None)

    data_rows = rows[header_index + 1:]
    order = detect_fb_date_order(cell(row, date_i) for row in data_rows if cell(row, date_i))

    videos: list[Video] = []
    for row_number, row in enumerate(data_rows, start=header_index + 2):
        raw_date = cell(row, date_i)
        if not raw_date:
            continue
        posted = parse_date_flexible(
            raw_date,
            period=period,
            default_year=period.start.year,
            order=order,
        )
        video_id = cell(row, id_i) or f"facebook-{row_number}"
        url = cell(row, url_i) if url_i is not None else ""
        title = cell(row, title_i)
        videos.append(
            Video(
                platform="Facebook Reels",
                video_id=video_id,
                title=title,
                url=url,
                posted=posted,
                views=parse_int(cell(row, views_i)),
                likes=parse_int(cell(row, likes_i)),
                comments=parse_int(cell(row, comments_i)),
                shares=parse_int(cell(row, shares_i)),
                reach=parse_int(cell(row, reach_i)),
                title_missing=not bool(title.strip()),
                row=row_number,
            )
        )
    return videos


def load_json(path: str | Path) -> Any:
    file_path = Path(path)
    if not file_path.exists():
        raise ReportError(f"Không tìm thấy file: {file_path}")
    for encoding in ("utf-8-sig", "utf-8", "cp1252"):
        try:
            with file_path.open("r", encoding=encoding) as handle:
                return json.load(handle)
        except UnicodeDecodeError:
            continue
        except json.JSONDecodeError as exc:
            raise ReportError(f"JSON không hợp lệ trong {file_path}: {exc}") from exc
    raise ReportError(f"Không đọc được JSON {file_path}")


def fetch_youtube(url: str) -> Any:
    executable = shutil.which("yt-dlp")
    if not executable:
        raise ReportError(
            "Không tìm thấy yt-dlp. Cài bằng 'pip install yt-dlp', "
            "hoặc xuất metadata JSON bằng yt-dlp rồi truyền đường dẫn file."
        )
    command = [
        executable,
        "--dump-single-json",
        "--no-warnings",
        "--playlist-end",
        "500",
        url,
    ]
    try:
        completed = subprocess.run(
            command,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
    except OSError as exc:
        raise ReportError(f"Không chạy được yt-dlp: {exc}") from exc
    if completed.returncode != 0:
        detail = (completed.stderr or "").strip()[:500]
        raise ReportError(f"yt-dlp thất bại (exit {completed.returncode}): {detail}")
    try:
        return json.loads(completed.stdout)
    except json.JSONDecodeError as exc:
        raise ReportError(f"yt-dlp trả về JSON không hợp lệ: {exc}") from exc


def parse_youtube(source: str, period: Period) -> list[Video]:
    data = fetch_youtube(source) if str(source).startswith(("http://", "https://")) else load_json(source)
    if isinstance(data, dict):
        entries = data.get("entries")
    else:
        entries = data
    if not isinstance(entries, list):
        raise ReportError("JSON YouTube phải có danh sách 'entries' hoặc là một mảng video.")

    videos: list[Video] = []
    for row_number, entry in enumerate(entries, start=1):
        if not isinstance(entry, dict):
            continue
        raw_date = entry.get("upload_date") or entry.get("release_date")
        if raw_date:
            posted = parse_date_flexible(
                raw_date,
                period=period,
                default_year=period.start.year,
                order="auto",
            )
        elif entry.get("timestamp"):
            posted = datetime.utcfromtimestamp(int(entry["timestamp"])).date()
        else:
            continue
        video_id = str(entry.get("id") or extract_video_id(str(entry.get("webpage_url") or "")))
        url = str(entry.get("webpage_url") or entry.get("url") or "")
        title = str(entry.get("title") or "")
        videos.append(
            Video(
                platform="YouTube Shorts",
                video_id=video_id or f"youtube-{row_number}",
                title=title,
                url=url,
                posted=posted,
                views=parse_int(entry.get("view_count")),
                likes=parse_int(entry.get("like_count")),
                comments=parse_int(entry.get("comment_count")),
                shares=0,
                title_missing=not bool(title.strip()),
                row=row_number,
            )
        )
    return videos


# ---------------------------------------------------------------------------
# Loading, period filtering, grouping
# ---------------------------------------------------------------------------

@dataclass
class LoadResult:
    videos: list[Video]
    excluded_before: list[Video]
    excluded_after: list[Video]
    duplicates: list[Video]
    fb_date_order: str | None = None


def load_videos(
    *,
    tiktok: str,
    facebook: str,
    youtube: str,
    period: Period,
) -> LoadResult:
    raw = []
    if tiktok:
        raw.extend(parse_tiktok(tiktok, period))
    if facebook:
        raw.extend(parse_facebook(facebook, period))
    if youtube:
        raw.extend(parse_youtube(youtube, period))
    if not (tiktok or facebook or youtube):
        raise ReportError("Cần ít nhất một nguồn dữ liệu: --tiktok, --facebook hoặc --youtube.")

    before = [video for video in raw if video.posted < period.start]
    after = [video for video in raw if video.posted > period.end]
    in_period = [video for video in raw if period.contains(video.posted)]

    seen: set[tuple[str, str]] = set()
    unique: list[Video] = []
    duplicates: list[Video] = []
    for video in in_period:
        key = (video.platform, video.video_id)
        if key in seen:
            duplicates.append(video)
            continue
        seen.add(key)
        unique.append(video)

    unique.sort(key=lambda video: (video.posted, video.platform, video.title))
    return LoadResult(unique, before, after, duplicates)


@dataclass(frozen=True)
class Group:
    label: str
    start: date
    end: date

    @property
    def label_full(self) -> str:
        return f"{self.label} ({self.start:%d/%m} - {self.end:%d/%m})"


def default_groups(period: Period) -> list[Group]:
    groups: list[Group] = []
    cursor = date(period.start.year, period.start.month, 1)
    while cursor <= period.end:
        month_end = last_day_of_month(cursor.year, cursor.month)
        start = max(cursor, period.start)
        end = min(month_end, period.end)
        label = f"T{cursor.month}" if period.start.year == period.end.year else f"T{cursor.month}/{cursor.year}"
        groups.append(Group(label, start, end))
        cursor = month_end + timedelta(days=1)
    return groups


def parse_groups(spec: str | list[dict] | None, period: Period) -> list[Group]:
    if spec is None or spec == "":
        return default_groups(period)
    if isinstance(spec, list):
        groups = []
        for item in spec:
            if not isinstance(item, dict):
                raise ReportError("Mỗi nhóm phải là object có label/start/end.")
            label = str(item.get("label") or "").strip()
            start = parse_date_flexible(item.get("start"), order="dmy")
            end = parse_date_flexible(item.get("end"), order="dmy")
            groups.append(Group(label or f"{start:%d/%m}-{end:%d/%m}", start, end))
        return _validate_groups(_clamp_groups(groups, period))

    groups = []
    for token in str(spec).split(","):
        token = token.strip()
        if not token:
            continue
        month_range = re.fullmatch(r"(\d{1,2})\s*-\s*(\d{1,2})", token)
        if month_range:
            month_a, month_b = int(month_range.group(1)), int(month_range.group(2))
            if not (1 <= month_a <= 12 and 1 <= month_b <= 12):
                raise ReportError(f"Tháng không hợp lệ trong nhóm: {token!r}")
            start_year = period.start.year
            start = date(start_year, month_a, 1)
            end_year = start_year + (1 if month_b < month_a else 0)
            end = last_day_of_month(end_year, month_b)
            label = f"T{month_a}-T{month_b}"
            groups.append(Group(label, start, end))
            continue
        single = re.fullmatch(r"(\d{1,2})", token)
        if single:
            month = int(single.group(1))
            if not 1 <= month <= 12:
                raise ReportError(f"Tháng không hợp lệ trong nhóm: {token!r}")
            start_year = period.start.year
            start = date(start_year, month, 1)
            end = last_day_of_month(start_year, month)
            groups.append(Group(f"T{month}", start, end))
            continue
        raise ReportError(
            f"Không hiểu nhóm {token!r}. Dùng '6-7,8,9,10' hoặc khai báo "
            "danh sách {label,start,end} trong config."
        )
    return _validate_groups(_clamp_groups(groups, period))


def _clamp_groups(groups: list[Group], period: Period) -> list[Group]:
    """Không để nhãn kỳ vượt ra ngoài chu kỳ báo cáo."""
    clamped = []
    for group in groups:
        start = max(group.start, period.start) if group.start < period.start <= group.end else group.start
        end = min(group.end, period.end) if group.start <= period.end < group.end else group.end
        clamped.append(Group(group.label, start, end))
    return clamped


def _validate_groups(groups: list[Group]) -> list[Group]:
    if not groups:
        raise ReportError("Danh sách nhóm rỗng.")
    ordered = sorted(groups, key=lambda group: group.start)
    previous_end: date | None = None
    for group in ordered:
        if group.end < group.start:
            raise ReportError(f"Nhóm {group.label} có ngày kết thúc trước ngày bắt đầu.")
        if previous_end is not None and group.start <= previous_end:
            raise ReportError(f"Nhóm {group.label} chồng lấn với nhóm trước.")
        previous_end = group.end
    return ordered


def group_videos(videos: Iterable[Video], groups: list[Group]) -> tuple[list[tuple[Group, list[Video]]], list[Video]]:
    grouped: list[tuple[Group, list[Video]]] = []
    assigned: set[int] = set()
    for group in groups:
        members = [video for video in videos if group.start <= video.posted <= group.end]
        assigned.update(id(video) for video in members)
        grouped.append((group, members))
    unassigned = [video for video in videos if id(video) not in assigned]
    return grouped, unassigned


def platform_totals(videos: Iterable[Video]) -> dict[str, Totals]:
    result: dict[str, Totals] = {}
    for video in videos:
        result.setdefault(video.platform, Totals()).add(video)
    return result


# ---------------------------------------------------------------------------
# Follower snapshots
# ---------------------------------------------------------------------------

@dataclass
class FollowerSnapshot:
    platform: str
    date: date
    followers: int


def canon_platform(value: str) -> str:
    text = fold(value)
    if "facebook" in text or text in {"fb", "meta"}:
        return "Facebook"
    if "tiktok" in text or text in {"tt", "tik tok"}:
        return "TikTok"
    if "youtube" in text or text in {"yt", "shorts"}:
        return "YouTube"
    return str(value).strip() or "Khác"


def load_followers(path: str | None) -> list[FollowerSnapshot]:
    if not path:
        return []
    if str(path).lower().endswith(".json"):
        data = load_json(path)
        rows: list[dict] = []
        if isinstance(data, dict):
            if isinstance(data.get("snapshots"), list):
                rows = data["snapshots"]
            else:
                for platform, values in data.items():
                    if isinstance(values, list):
                        for item in values:
                            if isinstance(item, dict):
                                rows.append({**item, "platform": item.get("platform") or platform})
        elif isinstance(data, list):
            rows = [item for item in data if isinstance(item, dict)]
        else:
            raise ReportError("JSON follower phải là object hoặc mảng.")
    else:
        csv_rows = read_csv_rows(path)
        try:
            header_index, headers = find_header(csv_rows, ["followers"])
        except ReportError:
            header_index, headers = find_header(csv_rows, ["nguoi theo doi"])
        platform_i = col_index(headers, ["platform", "nen tang", "kenh"], 0)
        date_i = col_index(headers, ["date", "ngay"], 1)
        followers_i = col_index(headers, ["followers", "nguoi theo doi"], 2)
        rows = []
        for row in csv_rows[header_index + 1:]:
            platform = cell(row, platform_i)
            raw_date = cell(row, date_i)
            raw_followers = cell(row, followers_i)
            if not platform or not raw_date or not raw_followers:
                continue
            rows.append({"platform": platform, "date": raw_date, "followers": raw_followers})

    snapshots: list[FollowerSnapshot] = []
    for row in rows:
        platform = canon_platform(str(row.get("platform") or ""))
        raw_date = row.get("date") or row.get("ngay")
        raw_followers = row.get("followers", row.get("nguoi_theo_doi"))
        if raw_date is None or raw_followers is None:
            continue
        snapshots.append(
            FollowerSnapshot(
                platform=platform,
                date=parse_date_flexible(raw_date, order="dmy"),
                followers=parse_int(raw_followers),
            )
        )
    snapshots.sort(key=lambda snapshot: (snapshot.platform, snapshot.date))
    return snapshots


@dataclass
class FollowerSummary:
    rows: list[tuple[str, int | None, int | None]]
    gain: int | None
    total: int | None
    missing: list[str]
    partial: bool


def follower_summary(snapshots: Sequence[FollowerSnapshot], group: Group) -> FollowerSummary | None:
    if not snapshots:
        return None
    platforms = sorted({snapshot.platform for snapshot in snapshots})
    rows: list[tuple[str, int | None, int | None]] = []
    missing: list[str] = []
    gain_total = 0
    total_end = 0
    any_gain = False
    for platform in platforms:
        platform_snaps = [snapshot for snapshot in snapshots if snapshot.platform == platform]
        end_candidates = [snapshot for snapshot in platform_snaps if snapshot.date <= group.end]
        end = max(end_candidates, key=lambda snapshot: snapshot.date) if end_candidates else None
        start_candidates = [snapshot for snapshot in platform_snaps if snapshot.date <= group.start]
        start = max(start_candidates, key=lambda snapshot: snapshot.date) if start_candidates else None
        if end is None:
            missing.append(platform)
            rows.append((platform, None, None))
            continue
        total_end += end.followers
        if start is None:
            missing.append(platform)
            rows.append((platform, None, end.followers))
        else:
            gain = end.followers - start.followers
            gain_total += gain
            any_gain = True
            rows.append((platform, gain, end.followers))
    return FollowerSummary(
        rows=rows,
        gain=gain_total if any_gain else None,
        total=total_end if total_end else None,
        missing=missing,
        partial=bool(missing),
    )


# ---------------------------------------------------------------------------
# Milestones and standout content
# ---------------------------------------------------------------------------

@dataclass
class Milestone:
    title: str
    date: date | None
    detail: str
    source: str
    link: str | None = None


def derive_facebook_first_1000(videos: Sequence[Video]) -> Milestone | None:
    facebook = sorted(
        [video for video in videos if video.platform == "Facebook Reels"],
        key=lambda video: video.posted,
    )
    first = next((video for video in facebook if video.views >= 1000), None)
    if first is None:
        return None
    detail = (
        f"Video {first.video_id} đăng ngày {first.posted:%d/%m/%Y} hiện có "
        f"{fmt_int(first.views)} lượt xem lũy kế — video Facebook đầu tiên trong "
        "dữ liệu đạt từ 1.000 lượt xem. Ngày vượt 1.000 không có trong file xuất; "
        "mốc ngày là ngày đăng của video."
    )
    return Milestone("Video Facebook đầu tiên đạt 1.000 lượt xem", first.posted, detail, "derived")


def load_milestones(path: str | None, videos: Sequence[Video]) -> tuple[Milestone | None, Milestone]:
    facebook_milestone = derive_facebook_first_1000(videos)
    messaging = Milestone(
        title="Kích hoạt tính năng mở tin nhắn",
        date=None,
        detail=(
            "Chưa có dữ liệu ngày bật nút mở tin nhắn. "
            "Lấy ngày tại Meta Business Suite > Hộp thư, hoặc bổ sung vào file milestones."
        ),
        source="missing",
        link="https://business.facebook.com/latest/inbox",
    )
    if not path:
        return facebook_milestone, messaging
    data = load_json(path)
    if not isinstance(data, dict):
        raise ReportError("File milestones phải là JSON object.")

    fb = data.get("facebook_first_1000_views")
    if isinstance(fb, dict) and fb.get("date"):
        facebook_milestone = Milestone(
            title=str(fb.get("title") or "Mốc 1.000 lượt xem đầu tiên trên Facebook"),
            date=parse_date_flexible(fb["date"], order="dmy"),
            detail=str(fb.get("note") or "Mốc do người dùng cung cấp."),
            source="provided",
        )
    msg = data.get("messaging_enabled")
    if isinstance(msg, dict) and msg.get("date"):
        messaging = Milestone(
            title=str(msg.get("title") or "Kích hoạt tính năng mở tin nhắn"),
            date=parse_date_flexible(msg["date"], order="dmy"),
            detail=str(msg.get("note") or "Mốc do người dùng cung cấp."),
            source="provided",
        )
    return facebook_milestone, messaging


def standout_videos(videos: Sequence[Video], top_n: int = 8) -> list[Video]:
    return sorted(
        videos,
        key=lambda video: (-video.views, -video.interactions, video.posted),
    )[: max(1, top_n)]


def platform_share(videos: Sequence[Video]) -> list[tuple[str, int, float]]:
    totals = platform_totals(videos)
    total_views = sum(item.views for item in totals.values())
    result = []
    for platform in ("TikTok", "Facebook Reels", "YouTube Shorts"):
        item = totals.get(platform)
        if item and item.clips:
            share = (item.views / total_views * 100.0) if total_views else 0.0
            result.append((platform, item.views, share))
    return result


def top_days(videos: Sequence[Video], limit: int = 3) -> list[tuple[date, int, int]]:
    by_day: dict[date, list[int]] = defaultdict(lambda: [0, 0])
    for video in videos:
        by_day[video.posted][0] += 1
        by_day[video.posted][1] += video.views
    ranked = sorted(by_day.items(), key=lambda item: (-item[1][1], item[0]))
    return [(day, values[0], values[1]) for day, values in ranked[:limit]]


@dataclass
class GroupAnalysis:
    group: Group
    videos: list[Video]
    totals: Totals
    platforms: dict[str, Totals]
    followers: FollowerSummary | None
    delta_views_pct: float | None
    delta_followers_pct: float | None


def analyse_groups(
    grouped: Sequence[tuple[Group, list[Video]]],
    snapshots: Sequence[FollowerSnapshot],
) -> list[GroupAnalysis]:
    analyses: list[GroupAnalysis] = []
    previous_view_total: int | None = None
    previous_follower_total: int | None = None
    for group, videos in grouped:
        totals = Totals.from_videos(videos)
        followers = follower_summary(snapshots, group)
        delta_views = None
        if previous_view_total:
            delta_views = (totals.views - previous_view_total) / previous_view_total * 100.0
        delta_followers = None
        if followers and followers.total is not None and previous_follower_total:
            delta_followers = (followers.total - previous_follower_total) / previous_follower_total * 100.0
        analyses.append(
            GroupAnalysis(
                group=group,
                videos=list(videos),
                totals=totals,
                platforms=platform_totals(videos),
                followers=followers,
                delta_views_pct=delta_views,
                delta_followers_pct=delta_followers,
            )
        )
        previous_view_total = totals.views
        if followers and followers.total is not None:
            previous_follower_total = followers.total
    return analyses
