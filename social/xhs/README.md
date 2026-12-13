# Xiaohongshu (小红书) drafts

Drafts only — nothing is uploaded. Each file holds an **English block** (Instagram or an
English cross-post) and a **Chinese block** (for XHS).

```
posts/       generated drafts, one per event (promo) and one per event (recap)
templates/   promo.md · recap.md — the same copy, to fill in by hand
```

## Two ways to get a draft

**Script (recommended).** The script does **not** read the templates. It builds the post from
the event payload in `events/` — that JSON plus a few flags *is* where the variables live.

```sh
cp events/_template.json events/2026-11-19-no-vacancy.json   # fill in venue, startsAt, copy
./scripts/xhs-post.py events/2026-11-19-no-vacancy.json --title "周四开放麦｜…"
```

**By hand.** Copy `templates/promo.md` (or `recap.md`) into `posts/` and replace every `<…>`
yourself. No script involved.

## Where each placeholder comes from

| In the draft | Source |
|---|---|
| `<Weekday>`, `<周几>` | `startsAt` |
| `<Weekday DD Mon>`, `<M.D>`, `<HH:MM>` | `startsAt` |
| `<Venue>`, `<场地>` | the `venue` slug, looked up on the site — `--venue-name` / `--venue-name-en` to override |
| `<District>`, `<区域>` | the venue's district — `--district` / `--district-en` |
| `<address>`, `<地址>` | the venue record — `--address` / `--address-en` |
| price line | `isFree` + `priceText` (+ `join.pay`) |
| `federll` | `join.methods[].wechatId` |
| title | `--title` (Chinese), `--title-en` (English) |
| poster path | `social/xhs/posters/M.D.png`, then `assets/posters/M.D.png` — `--poster` |

So in practice: fill `events/<date>-<venue>.json`, pass `--title`, run the script.

## Generate a promo (before the night)

```sh
./scripts/xhs-post.py events/2026-11-12-exit-babylon.json \
  --title "周四开放麦｜蛇口出空间🎸"
```

## Generate a recap (after the night)

```sh
./scripts/xhs-post.py events/2026-11-12-exit-babylon.json --kind recap \
  --highlights "六组音乐人，最后全场一起合唱" \
  --highlights-en "Six acts, ending with the whole room singing" \
  --photos "见下一条 / see the next post" \
  --next "11.19 周四 20:00 · No Vacancy Bar" \
  --next-en "Thu 19 Nov, 20:00 · No Vacancy Bar"
```

Anything left out stays as a visible `<placeholder>` in the draft.

## File format

```
<!-- metadata: which images to attach, location tag, title length, notes -->

## English
### Title
### Body

---

## 中文
### 标题   (XHS caps titles at 20 chars)
### 正文   (hook, venue, address, time, price, format, community, WeChat, hashtags)
```

The HTML comment is for you — copy from the `### Title` / `### 标题` line down.

## Hashtags

- **On XHS, use the Chinese set.** They're real topic tags there; English ones are mostly
  treated as plain words and get little reach.
- **On Instagram, use the English set.** The Chinese tags do nothing there.
- Keep both in the file so you don't have to retype them; post only the set that matches
  the platform.

## Overrides

| Flag | Why |
|---|---|
| `--venue-name` / `--venue-name-en` | the site's venue name is thin or mixed-language |
| `--district` / `--district-en` | e.g. `梅林` instead of the site's `Futian` |
| `--address` / `--address-en` | when the venue record's address is wrong or incomplete |
| `--metro` / `--metro-en` | nearest station, if you know it |
| `--title` / `--title-en` | required for a good Chinese title |
| `--poster` | defaults to `social/xhs/posters/M.D.png`, then `assets/posters/M.D.png` |
| `--hook` / `--hook-en` | change the opening line |
| `--out` | write somewhere else (default `social/xhs/posts`) |

## Rules that matter on XHS

- **Chinese title ≤ 20 characters** (the script warns).
- Body ≤ 1000 characters — these run about 300–400.
- External links aren't clickable: sign-up stays on WeChat `federll`.
- Promo: poster as image 1, then 2–5 shots from `assets/photos/`.
- Recap: photos from the night as images 1–9; poster last.
- Add the venue as the location tag.

## Posting checklist

- [ ] Title under 20 chars (Chinese)
- [ ] Body copied without the HTML comment
- [ ] Correct images attached, in order
- [ ] Location tag = venue
- [ ] Date and time match the poster
- [ ] WeChat `federll` present
