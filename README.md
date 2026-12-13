# Kiremico — social media & listings automation

Everything for getting Kiremico's nights online: the source posters and photos, a CLI for
SZMeetups, and room for the other channels as they come.

```
assets/posters/    finished posters, named by date (11.12.png)
assets/photos/     performance photos for galleries and social posts
assets/qr/         WeChat / sign-up QR codes
events/            JSON payloads for creating and updating SZMeetups listings
                   _template.json (one-off) · _series.json (weekly)
scripts/           szmeetup.sh (listings) · xhs-post.py (小红书 drafts)
social/xhs/posts/  ready-to-post Xiaohongshu drafts (promo + recap), one per event
social/xhs/templates/  promo.md · recap.md (hand-fill versions)
social/nowshenzhen/  submission drafts for NowShenzhen (EN + 中文)
social/quhuo/2026-11-26-open-mic/  post package — post.md, post.html, images/
docs/              per-platform notes and gotchas
                   socials.md — every Kiremico channel in one place
.env               SZMEETUPS_HOST_KEY (gitignored)
```

Large media is **not** committed — raw camera photos (`assets/photos/`), full-resolution
posters, and full-size post images are gitignored so the repo stays lean. Only the text,
scripts, events, QR codes, and the 1600px `images/web/` versions are tracked. A fresh clone
starts without media; drop the originals in locally as needed.

## Setup

```sh
cp .env.example .env      # then paste the szmh_… key
chmod +x scripts/szmeetup.sh
./scripts/szmeetup.sh whoami
```

`whoami` prints the organizer and venues the key can edit. If it fails, the key is wrong or
has been switched off.

## SZMeetups CLI

```sh
./scripts/szmeetup.sh help
```

| Task | Command |
|---|---|
| Who am I | `whoami` |
| My listings | `events` · `events --past` |
| One listing | `event <slug>` |
| Search venues | `venues <query>` |
| Publish a listing | `create-event @events/2026-11-19.json` |
| Change a listing | `update-event @events/2026-11-19.json` |
| Set the poster | `poster <event-slug> assets/posters/11.19.png` |
| Add gallery photos | `image organizer federico-and-tango gallery assets/photos/kiremico9.jpg "alt text"` |
| Cancel one night | `cancel-date <slug> 2026-12-24 "Christmas break"` |
| Pause a series | `pause <slug> "Back in spring"` |
| Resume a series | `resume <slug>` |
| Re-confirm a series | `confirm <slug>` |
| Finish a series | `end <slug> 2027-01-28 "Final night"` |
| Any tool, raw | `call <tool> <json>` |

Most write commands take either inline JSON or `@path/to/file.json`.

## Workflow: a new night

1. Put the poster in `assets/posters/` (e.g. `11.19.png`).
2. Check the venue exists: `./scripts/szmeetup.sh venues "Venue Name"`.
   Use the returned `slug` — don't create a duplicate venue.
3. `cp events/_template.json events/2026-11-19.json` and fill it in — or `cp events/_series.json …`
   for a weekly residency. Every field is explained in [`docs/event-fields.md`](docs/event-fields.md).
4. `./scripts/szmeetup.sh create-event @events/2026-11-19.json`.
5. `./scripts/szmeetup.sh poster <slug> assets/posters/11.19.png "Poster alt text"`.
6. Open the returned `url` and check it.

Sign-up is always WeChat `federll`; entry is free with a minimum one drink/food.

## Workflow: an XHS post

Each draft is **bilingual** — an English block (Instagram or cross-post) and a Chinese block
for XHS.

1. Make sure the night's payload is in `events/` (the same JSON used to publish it).
2. Promo, before the night:

   ```sh
   ./scripts/xhs-post.py events/2026-11-12-exit-babylon.json --title "周四开放麦｜蛇口出空间🎸"
   ```

3. Recap, after the night:

   ```sh
   ./scripts/xhs-post.py events/2026-11-12-exit-babylon.json --kind recap \
     --highlights "…" --photos "…" --next "11.19 周四 20:00 · No Vacancy Bar"
   ```

4. Open `social/xhs/posts/<file>.md` — title, body, hashtags, and which images to attach.
5. Post it in the app: images in the order listed, venue as the location tag.

Details, overrides and the manual template: [`social/xhs/README.md`](social/xhs/README.md).

## Working with images

The API caps uploads at **25 MB**. Phone photos are usually bigger — downscale first:

```sh
sips -Z 2400 assets/photos/kiremico9.jpg --out /tmp/kiremico9.jpg
./scripts/szmeetup.sh image organizer federico-and-tango gallery /tmp/kiremico9.jpg "alt text"
```

Roles differ per page: events take `poster` or `cover`; organizer pages take `gallery` or
`host_photo` (no cover); venues take `cover` or `gallery`.

## Notes

- The Thursday No Vacancy series is **paused**, not deleted — `event open-stage-open-mic-at-no-vacancy`
  and `resume` if it comes back.
- The Tiger's Den Monday open mic is **not on this key**, so nothing here can edit it.
- Details, field rules and traps: [`docs/szmeetups.md`](docs/szmeetups.md).
- Every event field, enum and constraint: [`docs/event-fields.md`](docs/event-fields.md).
- Channels and handles: [`docs/socials.md`](docs/socials.md).
