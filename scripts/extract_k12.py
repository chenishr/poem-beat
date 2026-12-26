#!/usr/bin/env python3
"""Extract and clean K12 curriculum poetry from xuegushi/gushi_k12.

Generates:
  - data/k12_poems.json  (standard JSON array, compatible with player JSON import)
  - data/k12_poems.js    (window.K12_POEMS script, works directly over file:// without CORS)
"""

from __future__ import annotations

import argparse
import html
import json
import re
from pathlib import Path

# Works mistakenly labeled as '诗' or '词' in gushi_k12 that are actually classical prose
PROSE_MISLABELED = {
    "答司马谏议书",
    "子路、曾皙、冉有、公西华侍坐",
    "烛之武退秦师",
    "庖丁解牛",
    "大学之道",
    "人皆有不忍人之心",
    "老子四章",
    "五石之瓠",
    "苏武传(节选)",
    "五代史伶官传序",
    "兰亭集序",
}

# Classic narrative poems labeled as '文言文' in gushi_k12 that belong in K12 poetry
POEM_MISLABELED = {
    "木兰诗",
    "琵琶行",
    "孔雀东南飞",
}

DYNASTY_MAP = {
    "唐代": "唐",
    "宋代": "宋",
    "汉代": "汉",
    "清代": "清",
    "明代": "明",
    "元代": "元",
}

GRADE_CN = {
    1: "一年级",
    2: "二年级",
    3: "三年级",
    4: "四年级",
    5: "五年级",
    6: "六年级",
    7: "七年级",
    8: "八年级",
    9: "九年级",
}

HIGHSCHOOL_TERM_LABELS = {
    (10, 1): "高中必修（上册）",
    (10, 2): "高中必修（下册）",
    (11, 1): "高中选修（上册）",
    (11, 2): "高中选修（中册）",
    (12, 1): "高中选修（下册）",
    (12, 2): "高中选修（下册）",
}

# Editorial / variant note lines to drop completely
NOTE_LINE_PATTERNS = [
    re.compile(r"^版本[一二三四五六七八九十\d]+[：:]?$"),
    re.compile(r"^[（(]\s*版本[一二三四五六七八九十\d]+\s*[）)]$"),
    re.compile(r"^[（(][^）)]*(一作|通[：:]|同[：:]|亦作)[^）)]*[）)]?$"),
    re.compile(r"^[^（(]*(一作|通[：:]|同[：:])[^（(]*[）)]$"),
]

# Inline variant annotations at end of a line, e.g. '”(遥看 一作：遥望)'
INLINE_NOTE_RE = re.compile(r"[（(][^（）()]*?(?:一作|通[：:]|同[：:]|版本)[^（）()]*?[）)]")
QUOTE_ONLY_RE = re.compile(r'^[“”‘’"\'\s]+$')
# Keep closing quotes attached to the preceding punctuation when splitting
SENTENCE_SPLIT_RE = re.compile(r"([^。！？；]+[。！？；]+[”’」』]*)")
CLAUSE_SPLIT_RE = re.compile(r"([^，、：—]+[，、：—]+[”’」』]*)")


def clean_title(raw_title: str) -> str:
    title = html.unescape(raw_title).strip()
    if " / " in title:
        title = title.split(" / ", 1)[0].strip()
    return title


def clean_dynasty(raw_dynasty: str) -> str:
    d = (raw_dynasty or "佚名").strip()
    return DYNASTY_MAP.get(d, d)


def get_category(grade: int) -> str:
    if 1 <= grade <= 6:
        return "小学"
    if 7 <= grade <= 9:
        return "初中"
    if 10 <= grade <= 12:
        return "高中"
    return "课外诗单"


def get_grade_tag(grade: int, term: object, collection_label: str | None = None) -> str:
    if collection_label:
        return collection_label
    t = term if isinstance(term, int) and term in (1, 2) else None
    if grade >= 10:
        if t and (grade, t) in HIGHSCHOOL_TERM_LABELS:
            return HIGHSCHOOL_TERM_LABELS[(grade, t)]
        return f"高{['一', '二', '三'][min(grade - 10, 2)]}"
    base = GRADE_CN.get(grade, "")
    if not base:
        return "课外选篇"
    if t == 1:
        return f"{base}上"
    if t == 2:
        return f"{base}下"
    return base


def count_hanzi(text: str) -> int:
    return sum(1 for ch in text if "\u4e00" <= ch <= "\u9fff")


def split_long_line(line: str, max_chars: int = 14) -> list[str]:
    """Split overly long combined lines along Chinese punctuation for big-screen rhythm."""
    if len(line) <= max_chars:
        return [line]

    # Step 1: Split by sentence-ending punctuation (。！？；)
    parts: list[str] = []
    pos = 0
    for m in SENTENCE_SPLIT_RE.finditer(line):
        if m.start() > pos:
            tail = line[pos : m.start()].strip()
            if tail:
                parts.append(tail)
        seg = m.group(0).strip()
        if seg:
            parts.append(seg)
        pos = m.end()
    if pos < len(line):
        rest = line[pos:].strip()
        if rest:
            parts.append(rest)

    if not parts:
        parts = [line]

    # Step 2: For any chunk still longer than max_chars, split by comma/pause punctuation
    final_parts: list[str] = []
    for part in parts:
        if len(part) <= max_chars:
            final_parts.append(part)
            continue

        clauses: list[str] = []
        cpos = 0
        for m in CLAUSE_SPLIT_RE.finditer(part):
            if m.start() > cpos:
                pre = part[cpos : m.start()].strip()
                if pre:
                    clauses.append(pre)
            seg = m.group(0).strip()
            if seg:
                clauses.append(seg)
            cpos = m.end()
        if cpos < len(part):
            rest = part[cpos:].strip()
            if rest:
                clauses.append(rest)

        if len(clauses) <= 1:
            final_parts.append(part)
            continue

        # Greedily merge very short adjacent clauses (e.g. '山一程，' + '水一程，') up to 11 chars
        buf = ""
        for cl in clauses:
            if not buf:
                buf = cl
            elif len(buf) + len(cl) <= 11:
                buf += cl
            else:
                final_parts.append(buf)
                buf = cl
        if buf:
            final_parts.append(buf)

    return [p for p in final_parts if p and not QUOTE_ONLY_RE.match(p)]


def clean_lines(raw_lines: list[str], title: str) -> list[str]:
    cleaned: list[str] = []

    # Special case: 石灰吟 contains both 版本一 and 版本二; keep standard textbook 版本一 only
    if title == "石灰吟":
        in_v2 = False
        for raw in raw_lines:
            s = html.unescape(raw).strip()
            if s.startswith("版本二"):
                in_v2 = True
                continue
            if in_v2 or s.startswith("版本一"):
                continue
            if s:
                cleaned.append(s)
        return cleaned

    for raw in raw_lines:
        s = html.unescape(raw).strip()
        if not s:
            continue

        # Drop standalone editorial/variant notes
        if any(pat.match(s) for pat in NOTE_LINE_PATTERNS):
            continue

        # Strip inline variant annotations like '(遥看 一作：遥望)'
        s = INLINE_NOTE_RE.sub("", s).strip()

        # Attach stray closing quote to previous line instead of emitting an empty quote line
        if QUOTE_ONLY_RE.match(s):
            if cleaned and s in ("”", "’", '"', "'"):
                cleaned[-1] += s
            continue

        # Fix known stray closing parenthesis in 琵琶行: '初为《霓裳》后《六幺》）。'
        if "）" in s and "（" not in s:
            s = s.replace("）", "")
        if ")" in s and "(" not in s:
            s = s.replace(")", "")

        # Normalize extraneous spaces around Chinese punctuation
        s = re.sub(r"\s+([，。！？；：、])", r"\1", s)
        s = re.sub(r"([，。！？；：、])\s+", r"\1", s)
        s = s.strip()

        if not s:
            continue

        # Attach stray closing quote to previous line instead of emitting an empty quote line
        if QUOTE_ONLY_RE.match(s):
            if cleaned and s in ("”", "’", '"', "'"):
                cleaned[-1] += s
            continue

        cleaned.extend(split_long_line(s))

    return cleaned


def extract(source_dir: Path, out_dir: Path) -> list[dict]:
    poems_path = source_dir / "src" / "data" / "poems.json"
    hs_path = source_dir / "src" / "data" / "poems_highschool.json"

    raw_poems = json.loads(poems_path.read_text("utf-8"))
    hs_label_map: dict[str, str] = {}
    if hs_path.exists():
        for item in json.loads(hs_path.read_text("utf-8")):
            if item.get("title") and item.get("collection_label"):
                hs_label_map[item["title"]] = item["collection_label"]

    extracted: list[dict] = []
    seen_keys: set[tuple[str, str]] = set()

    for idx, p in enumerate(raw_poems):
        grade = p.get("grade")
        if not isinstance(grade, int) or grade <= 0:
            continue

        raw_title = p.get("title", "")
        if raw_title in PROSE_MISLABELED:
            continue

        ptype = p.get("type", "")
        if ptype not in ("诗", "词") and raw_title not in POEM_MISLABELED:
            continue

        title = clean_title(raw_title)
        author = (p.get("author") or "佚名").strip()
        dynasty = clean_dynasty(p.get("dynasty") or "佚名")

        dedup_key = (title, author)
        if dedup_key in seen_keys:
            continue
        seen_keys.add(dedup_key)

        lines = clean_lines(p.get("content") or [], title)
        if not lines:
            continue

        term_raw = p.get("term")
        term = term_raw if isinstance(term_raw, int) and term_raw in (1, 2) else 0
        collection_label = hs_label_map.get(raw_title) or hs_label_map.get(title)
        tag = get_grade_tag(grade, term if term else None, collection_label)
        poem_type = "诗" if raw_title in POEM_MISLABELED else ptype

        extracted.append(
            {
                "id": f"k12_g{grade:02d}_{idx:04d}",
                "title": title,
                "dynasty": dynasty,
                "author": author,
                "category": get_category(grade),
                "grade": grade,
                "term": term,
                "tag": tag,
                "type": poem_type,
                "lines": lines,
            }
        )

    # Sort by grade ascending, then term (1, 2, then unspecified=9), preserving original order inside bucket
    extracted.sort(key=lambda item: (item["grade"], item["term"] if item["term"] in (1, 2) else 9))

    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / "k12_poems.json"
    js_path = out_dir / "k12_poems.js"

    json_text = json.dumps(extracted, ensure_ascii=False, indent=2)
    json_path.write_text(json_text + "\n", encoding="utf-8")

    js_compact = json.dumps(extracted, ensure_ascii=False, separators=(",", ":"))
    js_content = (
        "// Auto-generated from xuegushi/gushi_k12 (K12 curriculum poetry)\n"
        "// Do not edit manually; regenerate with scripts/extract_k12.py\n"
        f"window.K12_POEMS = {js_compact};\n"
    )
    js_path.write_text(js_content, encoding="utf-8")

    return extracted


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract K12 poetry from gushi_k12")
    parser.add_argument(
        "--source",
        type=Path,
        default=Path("/Users/chenishr/www/gushi_k12-main"),
        help="Path to gushi_k12 repository root",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "data",
        help="Output directory for generated k12_poems.json and k12_poems.js",
    )
    args = parser.parse_args()

    poems = extract(args.source, args.out)
    by_cat: dict[str, int] = {}
    for p in poems:
        by_cat[p["category"]] = by_cat.get(p["category"], 0) + 1
    print(f"Extracted {len(poems)} K12 poems -> {args.out}")
    for cat in ("小学", "初中", "高中"):
        print(f"  {cat}: {by_cat.get(cat, 0)}")


if __name__ == "__main__":
    main()
