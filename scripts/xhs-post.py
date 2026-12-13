#!/usr/bin/env python3
"""Render bilingual Xiaohongshu (小红书) drafts from an SZMeetups event payload.

Promo (before the night):
    ./scripts/xhs-post.py events/2026-11-12-exit-babylon.json \
        --title "周四开放麦｜蛇口出空间🎸"

Recap (after the night):
    ./scripts/xhs-post.py events/2026-11-12-exit-babylon.json --kind recap \
        --next "11.19 周四 20:00 · No Vacancy Bar"

Writes social/xhs/posts/<YYYY-MM-DD>-<venue>.md (promo) or …-recap.md. Each file holds a
Chinese block and an English block. Nothing is uploaded — posting stays manual.

Venue name/address/district come from the host API when a key is present; override with
--venue-name / --venue-name-en / --address / --address-en / --district / --district-en.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
API = "https://szmeetups.com/api/host/v1"
WEEKDAY_ZH = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
WEEKDAY_EN = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
WEEKDAY_EN_FULL = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
DISTRICT_ZH = {
    "Futian": "福田",
    "Nanshan": "南山",
    "Shekou": "蛇口",
    "Luohu": "罗湖",
    "Bao'an": "宝安",
    "Longgang": "龙岗",
    "Longhua": "龙华",
    "OCT": "华侨城",
}
TITLE_MAX = 20  # XHS caps titles at 20 characters
CJK = re.compile(r"[\u3400-\u9fff]")


def host_key() -> str | None:
    env = ROOT / ".env"
    if not env.exists():
        return None
    for line in env.read_text().splitlines():
        if line.startswith("SZMEETUPS_HOST_KEY="):
            return line.split("=", 1)[1].strip()
    return env.read_text().strip() or None


def get_venue(slug: str, key: str | None) -> dict:
    if not key or not slug:
        return {}
    req = urllib.request.Request(
        f"{API}/actions/get_venue",
        data=json.dumps({"slug": slug}).encode(),
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.load(resp).get("data", {})
        return data.get("venue", data) or {}
    except (urllib.error.URLError, TimeoutError, ValueError) as exc:
        print(f"warning: could not look up venue '{slug}': {exc}", file=sys.stderr)
        return {}


def strip_cjk(text: str) -> str:
    return re.sub(r"\s{2,}", " ", CJK.sub(" ", text or "")).strip(" -·—")


def context(event: dict, args: argparse.Namespace, venue: dict) -> dict:
    start = datetime.strptime(event["startsAt"], "%Y-%m-%d %H:%M")
    pay = (event.get("join") or {}).get("pay", "")
    wechat = "federll"
    for method in (event.get("join") or {}).get("methods", []):
        if method.get("wechatId"):
            wechat = method["wechatId"]

    if event.get("isFree"):
        free = "minimum" in pay.lower()
        price_zh = "免费入场（最低消费一杯饮品/一份小食）" if free else "免费入场"
        price_en = "Free entry — minimum one drink or food" if free else "Free entry"
    else:
        price_zh = price_en = event.get("priceText") or ""

    district_raw = venue.get("district", "")
    return {
        "start": start,
        "date_zh": f"{start.month}.{start.day}",
        "weekday_zh": WEEKDAY_ZH[start.weekday()],
        "weekday_en": WEEKDAY_EN[start.weekday()],
        "date_en": f"{WEEKDAY_EN[start.weekday()]} {start.day} {start:%b}",
        "time": f"{start:%H:%M}",
        "venue_zh": args.venue_name or venue.get("name") or event.get("venue") or "venue",
        "venue_en": args.venue_name_en or strip_cjk(venue.get("name") or "") or event.get("venue") or "venue",
        "district_zh": args.district or DISTRICT_ZH.get(district_raw, ""),
        "district_en": args.district_en or district_raw,
        "address_zh": args.address or venue.get("addressZh") or "",
        "address_en": args.address_en or venue.get("addressEn") or "",
        "metro_zh": args.metro or "",
        "metro_en": args.metro_en or "",
        "price_zh": price_zh,
        "price_en": price_en,
        "wechat": wechat,
    }


def promo_zh(event: dict, c: dict, args: argparse.Namespace) -> str:
    hook = args.hook or f"深圳的音乐人，{c['weekday_zh']}来玩音乐 🎶"
    lines = [hook, ""]
    lines.append(f"📍 {c['venue_zh']}" + (f"（{c['district_zh']}）" if c["district_zh"] else ""))
    if c["address_zh"]:
        lines.append(c["address_zh"])
    if c["metro_zh"]:
        lines.append(f"🚇 {c['metro_zh']}")
    lines += [
        "",
        f"⏰ {c['date_zh']} {c['weekday_zh']} {c['time']} 开始",
        f"💰 {c['price_zh']}",
        "🎸 乐器全都有，空手来就能上台",
        "📸 专业摄影师拍照，留下你的现场照片",
        "🎤 新手老手都欢迎",
        "",
        "Kiremico 是深圳的音乐社群，每周在多个独立音乐场地办开放麦。",
        "来玩音乐，也来交朋友。",
        "",
        f"📩 报名 / 问路加微信：{c['wechat']}",
    ]
    tags = ["深圳", "开放麦", "音乐现场", "深圳周末去哪儿", "原创音乐", "Kiremico"]
    if c["district_zh"]:
        tags.insert(3, c["district_zh"])
    lines += ["", " ".join(f"#{t}" for t in tags)]
    return "\n".join(lines)


def promo_en(event: dict, c: dict, args: argparse.Namespace) -> str:
    hook = args.hook_en or f"Shenzhen musicians — {WEEKDAY_EN_FULL[c['start'].weekday()]}, come play 🎶"
    lines = [hook, ""]
    lines.append(f"📍 {c['venue_en']}" + (f" ({c['district_en']})" if c["district_en"] else ""))
    if c["address_en"]:
        lines.append(c["address_en"])
    if c["metro_en"]:
        lines.append(f"🚇 {c['metro_en']}")
    lines += [
        "",
        f"⏰ {c['date_en']}, {c['time']}",
        f"💰 {c['price_en']}",
        "🎸 All instruments provided — show up empty-handed",
        "📸 Professional photos taken — you leave with shots of your set",
        "🎤 All levels welcome",
        "",
        "Kiremico is a music community in Shenzhen — open mics at indie venues every week.",
        "Come for the music, stay for the community.",
        "",
        f"📩 Sign up on WeChat: {c['wechat']}",
    ]
    tags = ["Shenzhen", "OpenMic", "LiveMusic", "ShenzhenEvents", "OriginalMusic", "Kiremico"]
    if c["district_en"]:
        tags.insert(3, c["district_en"].replace(" ", ""))
    lines += ["", " ".join(f"#{t}" for t in tags)]
    return "\n".join(lines)


def recap_zh(event: dict, c: dict, args: argparse.Namespace) -> str:
    highlight = args.highlights or "<写一句今晚的亮点：谁上台了、什么最炸>"
    photos = args.photos or "<照片链接，或写「见下一条」>"
    nxt = args.next or "<下一场：日期 时间 · 场地>"
    lines = [
        f"{c['date_zh']} {c['weekday_zh']}的开放麦结束了，谢谢来玩、来听、来帮忙的每一个人。",
        "",
        highlight,
        "",
        "🎸 <今晚几位音乐人上台>",
        f"📸 现场照片：{photos}",
        "",
        "下次见：",
        f"⏰ {nxt}",
        "",
        f"📩 报名 / 进群加微信：{c['wechat']}",
    ]
    tags = ["深圳", "开放麦", "音乐现场", "深圳周末去哪儿", "原创音乐", "Kiremico"]
    if c["district_zh"]:
        tags.insert(3, c["district_zh"])
    lines += ["", " ".join(f"#{t}" for t in tags)]
    return "\n".join(lines)


def recap_en(event: dict, c: dict, args: argparse.Namespace) -> str:
    highlight = args.highlights_en or "<one line on tonight: who played, what stood out>"
    photos = args.photos or "<photo link, or 'see the next post'>"
    nxt = args.next_en or "<next one: date, time · venue>"
    lines = [
        f"That's a wrap on {c['date_en']} — thank you to everyone who played, listened and helped out.",
        "",
        highlight,
        "",
        "🎸 <how many musicians played>",
        f"📸 Photos: {photos}",
        "",
        "Next one:",
        f"⏰ {nxt}",
        "",
        f"📩 Sign up on WeChat: {c['wechat']}",
    ]
    tags = ["Shenzhen", "OpenMic", "LiveMusic", "ShenzhenEvents", "OriginalMusic", "Kiremico"]
    if c["district_en"]:
        tags.insert(3, c["district_en"].replace(" ", ""))
    lines += ["", " ".join(f"#{t}" for t in tags)]
    return "\n".join(lines)


def render(event: dict, c: dict, args: argparse.Namespace) -> str:
    if args.kind == "recap":
        title_zh = args.title or f"{c['date_zh']} 开放麦回顾｜谢谢大家🎶"
        title_en = args.title_en or f"{c['date_en']} open mic recap 🎶"
        body_zh, body_en = recap_zh(event, c, args), recap_en(event, c, args)
    else:
        zh = event.get("title", {})
        title_zh = args.title or ((zh.get("zh") if isinstance(zh, dict) else zh) or c["venue_zh"])
        en = event.get("title", {})
        title_en = args.title_en or ((en.get("en") if isinstance(en, dict) else en) or c["venue_en"])
        body_zh, body_en = promo_zh(event, c, args), promo_en(event, c, args)

    if args.poster:
        poster = args.poster
    elif args.kind == "recap":
        poster = "<tonight's photos from assets/photos/>"
    else:
        stamp = f"{c['start'].month}.{c['start'].day}"
        for candidate in (f"social/xhs/posters/{stamp}.png", f"assets/posters/{stamp}.png"):
            if (ROOT / candidate).exists():
                poster = candidate
                break
        else:
            poster = "<poster: add it to social/xhs/posters/ and update this line>"

    image_note = (
        "- photos from the night as images 1–9; the poster can go last"
        if args.kind == "recap"
        else "- poster as image 1; extra shots from assets/photos/ can follow"
    )
    header = [
        "<!--",
        f"XHS draft · {args.kind} · generated by scripts/xhs-post.py",
        f"attach: {poster}",
        f"location tag: {c['venue_zh']}",
        f"title zh ({len(title_zh)}/{TITLE_MAX} chars): {title_zh}",
        "notes:",
        image_note,
        "- English block first (Instagram / cross-post); 中文 block is for XHS (titles cap at 20 chars)",
        "- hashtags: use the Chinese set on XHS, the English set on Instagram",
        "- XHS hides external links — keep sign-up on WeChat",
        "-->",
    ]

    if args.kind == "promo" and len(title_zh) > TITLE_MAX:
        print(f"warning: Chinese title is {len(title_zh)} chars, XHS allows {TITLE_MAX}", file=sys.stderr)

    return (
        "\n".join(header)
        + "\n\n## English\n\n### Title\n" + title_en
        + "\n\n### Body\n" + body_en
        + "\n\n---\n\n## 中文\n\n### 标题\n" + title_zh
        + "\n\n### 正文\n" + body_zh
        + "\n"
    )


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("event", help="event payload JSON, e.g. events/2026-11-12-exit-babylon.json")
    ap.add_argument("--kind", choices=["promo", "recap"], default="promo")
    ap.add_argument("--title", help=f"Chinese title (XHS caps at {TITLE_MAX} chars)")
    ap.add_argument("--title-en", help="English title")
    ap.add_argument("--poster", help="poster path (default assets/posters/M.D.png)")
    ap.add_argument("--venue-name", help="venue name, Chinese block")
    ap.add_argument("--venue-name-en", help="venue name, English block")
    ap.add_argument("--district", help="district for the Chinese block")
    ap.add_argument("--district-en", help="district for the English block")
    ap.add_argument("--address", help="address, Chinese block")
    ap.add_argument("--address-en", help="address, English block")
    ap.add_argument("--metro", help="metro line, Chinese block")
    ap.add_argument("--metro-en", help="metro line, English block")
    ap.add_argument("--hook", help="custom Chinese opening line")
    ap.add_argument("--hook-en", help="custom English opening line")
    ap.add_argument("--highlights", help="recap: Chinese highlight line")
    ap.add_argument("--highlights-en", help="recap: English highlight line")
    ap.add_argument("--photos", help="recap: photo link/line")
    ap.add_argument("--next", help="recap: next date, Chinese")
    ap.add_argument("--next-en", help="recap: next date, English")
    ap.add_argument("--out", default="social/xhs/posts", help="output folder")
    args = ap.parse_args()

    event = json.loads((ROOT / args.event).read_text())
    venue = get_venue(event.get("venue"), host_key())
    c = context(event, args, venue)
    text = render(event, c, args)

    out_dir = ROOT / args.out
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = Path(args.event).stem
    if c["start"].strftime("%Y-%m-%d") not in stem:
        stem = f"{c['start']:%Y-%m-%d}-{event.get('venue') or 'event'}"
    suffix = "-recap" if args.kind == "recap" else ""
    out = out_dir / f"{stem}{suffix}.md"
    out.write_text(text)
    try:
        print(out.relative_to(ROOT))
    except ValueError:
        print(out)


if __name__ == "__main__":
    main()
