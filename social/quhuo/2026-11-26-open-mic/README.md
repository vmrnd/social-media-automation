# Kiremico open mics — post package

Self-contained: the copy, an HTML article, and the pictures themselves.

Evergreen on purpose — **no venue, no date, no poster**. The post says Kiremico runs multiple
open mics every week in Shenzhen, and points to WeChat for this week's date and address.

## Files

| File | What it is |
|---|---|
| `post.md` | English + 中文 copy (title, body, hashtags) |
| `post.html` | the same article, styled — open it in a browser |
| `post-wechat.html` | 公众号 version — inline styles only, no `<style>`/classes |
| `images/` | full-size copies, numbered in upload order |
| `images/web/` | 1600px versions, used by the HTML files (3 MB total instead of ~102 MB) |

## Upload order

1. `01-kiremico1.jpg` — guitar + drums · **also the cover**
2. `02-kiremico2.jpg` — in the bar
3. `03-kiremico3.jpg` — mid-song
4. `04-kiremico4.jpg` — under the lights
5. `05-kiremico5.jpg` — four-piece
6. `06-kiremico6.jpg` — the green stage
7. `07-kiremico7.jpg` — Halloween night
8. `08-kiremico8.jpg` — after the set

## WeChat 公众号

Use `post-wechat.html`:

1. Open it in a browser.
2. Select all (Cmd/Ctrl+A) and copy.
3. Paste into the mp.weixin.qq.com editor — the images come with the text. If one doesn't,
   upload it from `images/` at that spot.
4. Cover: `01-kiremico1.jpg` (big cover 2.35:1, thumbnail 1:1).
5. Title goes in WeChat's own field (≤64 chars): **深圳每周都有多场开放麦 🎸** or
   **Open mics every week in Shenzhen 🎸**.

Why a separate file: 公众号 keeps only a whitelist of **inline** styles — it strips `<style>`
blocks, classes, scripts and external CSS. `post-wechat.html` has every style inlined, stacks
the photos full-width (no CSS grid), and keeps socials as plain text because external links
aren't clickable unless the domain is whitelisted.

## Blog

`post.html` works as-is: it references `images/web/…` relatively, so either open it locally or
drop the whole folder on a server. Everything is inline — no external CSS or fonts.

## 取伙

Use `post.md`; attach the same images in the same order, starting with `01-kiremico1.jpg`.
If it asks for a category: 音乐 / 演出. City 深圳. Leave district off — the venue is
intentionally vague.
