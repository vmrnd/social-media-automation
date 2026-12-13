# Event fields — complete reference

Everything `create_event` / `update_event` accept, with enums and constraints. Templates:
[`events/_template.json`](../events/_template.json) (one-off) and
[`events/_series.json`](../events/_series.json) (weekly recurrences).

JSON has no comments, so this file is the documentation. Anywhere the templates show
`<…>`, replace it before submitting. Fields marked **omit** are intentionally left out of the
templates; add them only when they apply.

## Top level

| Field | Type | Required | Notes |
|---|---|---|---|
| `type` | `show` \| `meetup` \| `around` \| `conference` | **yes** | Drives which sections the listing appears in |
| `category` | string | **yes** | Free text, e.g. `Open Mic`, `Techno`, `Language Exchange` |
| `title` | string \| `{en, zh}` | **yes** | |
| `startsAt` | `YYYY-MM-DD HH:MM` | **yes** | Shenzhen local; first date of a series |
| `endsAt` | date/time | omit | Last day of a multi-day run. ≥ 7 days = a "long run", one listing |
| `blurb` | string \| `{en, zh}` | no | One line shown on cards |
| `body` | markdown \| `{en, zh}` | no | Full description |
| `venue` | slug \| `null` | no | `null` = place varies / address sent on sign-up |
| `recurrence` | object | omit (series only) | See below. One listing for the whole series, never one per week |
| `sessions` | array | omit | Extra nights of a **one-off** run; recurring series use `recurrence` |
| `timeTba` | boolean | no | Keep `startsAt`'s date, pages show "Time TBA" until you set the real time |
| `posterFromCover` | boolean | no | Use the current cover as the full-size poster (a real poster wins) |
| `priceText` | string | no | Free text: `Free`, `¥80`, `¥50 incl. drink` |
| `isFree` | boolean | no | Filtering flag; keep in sync with `priceText` |
| `ticketUrl` | uri | omit | External ticket link |
| `join` | object | no | See below — the most useful field for newcomers |
| `langs` | string array | no | e.g. `["English", "Chinese"]` |
| `show` | object | no | Required sub-fields if present — see below |
| `hostSays` | string | no | Short paragraph attributed to the host |
| `faq` | array of `[question, answer]` pairs | no | Listing-level FAQ (distinct from `show.faq`) |
| `tags` | string array | omit | Curated interest slugs only: `/padel`, `/latin-dance`, `/pub-quiz`, … An invented slug (e.g. `live-music`) makes no page |
| `organizer` | slug | no | Defaults to the key's organizer |
| `confirmNew` | boolean | no | Only `true` after you've checked a `duplicate_suspected` response |

Fields only on `update_event`: `slug` (**required**), `status` (`cancelled` kills the whole
event/series — use `change_date` for one night), `organizer` (move it to another of your
organizers).

## `recurrence`

Weekly:

```json
{ "kind": "weekly", "days": [4], "time": "20:00", "until": "YYYY-MM-DD", "every": 1 }
```

- `days`: `0` = Sunday … `6` = Saturday, one or more.
- `every`: 2 = fortnightly, max 4. Counted from `startsAt`.
- `until`: optional last date.

Monthly:

```json
{ "kind": "monthly", "nth": 2, "day": 3, "time": "20:00", "until": "YYYY-MM-DD" }
```

- `nth`: 1–5 = first–fifth weekday of the month; `-1` = last; `-2` = second-last.

Regular nights need re-confirming every 3 months (`confirm_series`) or their dates stop
showing. Check `confirmedThrough` on the listing.

## `sessions`

```json
[{ "startsAt": "2026-12-05 20:00", "endsAt": "2026-12-05 23:00" }]
```

Extra nights of a one-off run. The first night is `startsAt` on the event itself.

## `join`

```json
{
  "methods": [
    { "how": "wechat_contact", "wechatId": "federll", "note": "Add the host to sign up" },
    { "how": "walk_in", "note": "No ticket needed" }
  ],
  "bookAhead": false,
  "pay": "Free entry — minimum one drink or food",
  "note": "Sign-up opens at 20:00"
}
```

`methods` is **1–4** items, ordered — the first is the main way in. Every method requires
`how`; optional: `platform`, `url`, `wechatId`, `note`.

| `how` | Meaning | Useful extras |
|---|---|---|
| `walk_in` | Just turn up | `note` |
| `wechat_contact` | Add the host on WeChat | `wechatId` |
| `wechat_group` | Join a WeChat group (attach the QR as an image) | `url` |
| `xiaohongshu` | DM the host on RED | `url` = profile |
| `ticket` | Buy a ticket | `url`, `platform` |
| `register` | Sign-up form | `url`, `platform` |
| `mini_program` | WeChat mini-program | `platform`, `url` |
| `rsvp` | RSVP on SZMeetups (saves it + reminders) | — |

Join-level: `bookAhead` (sells out / limited spots), `pay` (how to pay), `note`.

## `show`

Required whenever `show` is present: `format`, `bill`, `sale`.

| Field | Type | Notes |
|---|---|---|
| `format` | `arena` \| `livehouse` \| `club` \| `bar` \| `theatre` | Drives the page layout |
| `bill` | array, min 1 | `{name, role, performer?, set?, until?}`; `role` ∈ `Headliner`, `Special guest`, `Support`, `b2b`, `Opening`, `Resident`, `Host`, `Comics` |
| `sale` | object | `status` **required**: `onsale` \| `low` \| `soldout` \| `presale` \| `tba` \| `door` \| `free`; optional `platform` (`Damai`, `Maoyan`, `Showstart`, `RA`, `WeChat`, `Door`), `opensAt`, `realName`, `limit` |
| `zh` | string | Chinese title as on the poster |
| `tour` | string | Tour name |
| `doors` | `HH:MM` | |
| `curfew` | `HH:MM` | omit unless stated |
| `age` | string | Only if the source states it: `18+`, `All ages` |
| `seating` | `Standing` \| `Seated` \| `Standing & seated` | Default `Standing` |
| `tiers` | array | `{zone, price, status?, zh?, note?}`; `status` ∈ `available` \| `low` \| `soldout` |
| `soldOutNights` | `YYYY-MM-DD[]` | For multi-night runs |
| `policy` | `[label, text][]` | e.g. `[["ID", "Passport scanned at entry"]]` |
| `take` | string | "Why go", in the guide's words |
| `faq` | `[question, answer][]` | Show-specific FAQ |

## Images

After the listing exists, attach images with `POST /api/host/v1/images` (multipart) or
`./scripts/szmeetup.sh poster|image`.

| Target | Roles |
|---|---|
| event | `poster`, `cover` |
| organizer | `gallery`, `host_photo` — **no `cover`** |
| venue | `cover`, `gallery` |

Max 25 MB per file. A new poster/cover replaces the old one; `gallery` adds.

## What the templates deliberately leave out

- `endsAt`, `sessions` — only for multi-day or multi-night one-offs.
- `recurrence` — use `_series.json`.
- `ticketUrl`, `show.sale.platform/opensAt/realName/limit`, `show.tiers` — only when ticketing.
- `show.age`, `show.curfew`, `show.tour` — only when the source states them.
- `tags` — empty on purpose: Kiremico's categories don't map to an existing interest page.
