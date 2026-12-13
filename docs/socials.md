# Kiremico — socials & links

Single source of truth for Kiremico's channels. Update here first, then push to the places
that duplicate them (SZMeetups organizer contact, posters, link-in-bio).

| Channel | Handle / ID | Link |
|---|---|---|
| WeChat | `federll` | Search the ID in WeChat, or scan the QR in `assets/qr/qr-code.jpg` |
| Xiaohongshu 小红书 | — | https://xhslink.cn/m/HMONxZwd1y |
| Blog | `kiremico.com` | https://kiremico.com |
| Instagram | `kiremico` | https://instagram.com/kiremico |
| YouTube | `kiremico` | https://youtube.com/@kiremico |

## Where each one is used

- **WeChat `federll`** is the sign-up channel everywhere: SZMeetups `join.methods` uses
  `wechat_contact` with `wechatId: "federll"`, and it appears on every poster.
- **Xiaohongshu** is the `xiaohongshu` join method on SZMeetups (takes the profile URL) and the
  RED QR on posters.
- **Blog / Instagram / YouTube** are for the organizer profile and post captions. SZMeetups
  accepts free-form `contact` keys, so `website`, `instagram` and `youtube` can be added to
  `update_organizer` when we want them on the page.

## Consistency checklist

- [ ] SZMeetups organizer contact: `wechat`, `website`, `instagram`, `youtube`
- [ ] New posters: WeChat QR + `federll` in the footer
- [ ] Listing `join`: `wechat_contact` first, `walk_in` second
- [ ] Bio / captions: "Every week we host multiple open mics at indie venues across the city"
