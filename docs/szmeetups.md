# SZMeetups — host API notes

Practical reference for the parts we actually use. Everything here was verified against the
live API; when in doubt, `./scripts/szmeetup.sh tools` lists every action. For every event
field and enum, see [`event-fields.md`](event-fields.md).

## Auth

- Host key from Zack, starts with `szmh_`. Send it as `Authorization: Bearer szmh_…`.
- REST base: `https://szmeetups.com/api/host/v1`
  - actions: `POST /actions/<tool>` with a JSON body
  - images: `POST /images` (multipart)
  - spec: `GET /openapi.json`
- MCP endpoint: `https://szmeetups.com/api/mcp` (streamable HTTP, JSON-RPC). OAuth metadata:
  `/.well-known/oauth-protected-resource/api/mcp` — scope `host`, PKCE, public client.
  No `Authorization` header → the client runs the OAuth flow and the host pastes their key.

Every REST response is `{"ok":true,"data":…}` or `{"ok":false,"error":{"code","message","hint"}}`.

## Ownership

The key owns one organizer (Kiremico), two venues (No Vacancy Bar, Exit Babylon), and the
listings under them. Anything else returns `403 not_yours` — including
`tigers-den-open-mic-mondays`, which is on a different key. A listing can only be moved to
your key by Zack.

`whoami` is the cheap check for what a key controls.

## Data model

Organizer → owns listings. Venue → referenced by slug on a listing. Listings are one-offs or
recurring series.

- Times are Shenzhen local, `"2026-11-19 20:30"`. Dates alone are `YYYY-MM-DD`.
- One listing per series. Weekly recurrence: `{"kind":"weekly","days":[4],"time":"20:00"}`,
  days are `0` = Sunday. Monthly: `{"kind":"monthly","nth":2,"day":3,"time":"20:00"}`.
- `sessions` are extra nights of a **one-off** run; recurring series use `recurrence`.
- Regular nights must be re-confirmed every 3 months (`confirm_series`) or their dates stop
  showing. `confirmedThrough` on the listing tells you when.

### Series controls

| Need | Tool |
|---|---|
| Cancel or move one night | `change_date` (`action`: cancel / move / restore) |
| Take a break with an end date | `pause_series` (`until` optional) |
| Come back | `resume_series` |
| Finish for good | `end_series` (`lastDate`; drops off the site after) |

`change_date` moves date/time only — there is no per-night venue override. If a series moves
venue for one week, publish that night as its own one-off and cancel the series date with a
note pointing at it.

## Images

- Max **25 MB** per file. `sips -Z 2400` is the quick fix for phone photos.
- Roles: event → `poster` / `cover`; organizer → `gallery` / `host_photo` (no `cover`);
  venue → `cover` / `gallery`. A new poster or cover replaces the previous one; gallery adds.
- `upload-link` gives a private 1-hour page for uploading from a phone.
- The site does **not** crop or redact QR codes — whatever is in the file is what appears.
  If a QR is hidden, it was baked into the uploaded image.

## Field gotchas

- `show.bill` is **required** whenever `show` is present (`[{ "name": …, "role": "Host" }]`).
  `sale.status` is required too (`free`, `onsale`, `soldout`, `door`, …).
- `priceText` is free text ("Free (min. 1 drink/food)"); `isFree` is the boolean used for filters.
- `join.methods` is ordered — the first is the main way in. `wechat_contact` takes `wechatId`.
- Bilingual text can be a plain string or `{ "en": …, "zh": … }` for `title`, `blurb`, `body`,
  `bio`, `blurb` on venues.
- `update_*` sends only the fields you include. Exception: `profile` on an organizer is
  replaced **whole** — read it with `get_organizer` first.
- Duplicate guard: `create_event` returns `duplicate_suspected` with candidates. Update the
  existing listing, or resend with `"confirmNew": true` if it really is new.

## Discovery surfaces

- `/shows` — everything of type `show`; "Weekly club nights & residencies" lists only
  **active recurring listings with a fixed venue**. Paused series and one-offs don't appear.
- `/shows/open-mic` — category `Open Mic`.
- `/organizers/<slug>` — all upcoming listings for that organizer.
- `tags` point at curated interest pages (`/padel`, `/latin-dance`, `/pub-quiz`, …). Slugs that
  don't exist (e.g. `/live-music`) don't produce a page, so they're dead weight.

## Kiremico current state

- Key owner: `Frederico`; organizer `federico-and-tango` (display name **Kiremico**).
- Weekly Thursday series at No Vacancy: **paused** indefinitely, `confirmedThrough` 2027-02-02.
- One-offs: `kiremico-open-mic-exit-babylon` (12 Nov, 19:00),
  `kiremico-open-mic-renaissance-apark` (13 Nov, 20:00).
- Venues on the key: `no-vacancy-bar`, `exit-babylon`.
- Preferred copy: "Every week we host multiple open mics at indie venues across the city";
  WeChat `federll`; free entry with a minimum one drink/food.
