#!/usr/bin/env bash
#
# szmeetup — manage Kiremico's SZMeetups listings from the terminal.
#
#   ./scripts/szmeetup.sh whoami
#   ./scripts/szmeetup.sh events
#   ./scripts/szmeetup.sh create-event @events/2026-11-19.json
#   ./scripts/szmeetup.sh poster <event-slug> assets/posters/11.19.png
#
# Reads the host key from .env (SZMEETUPS_HOST_KEY=szmh_...).
# Full notes and gotchas: docs/szmeetups.md
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ENV_FILE="$ROOT/.env"
API="https://szmeetups.com/api/host/v1"
MAX_IMAGE_BYTES=25000000
KEY=""

die()  { printf '\033[31merror\033[0m %s\n' "$*" >&2; exit 1; }
note() { printf '\033[2m%s\033[0m\n' "$*" >&2; }

load_key() {
  [[ -f "$ENV_FILE" ]] || die "missing $ENV_FILE — add SZMEETUPS_HOST_KEY=szmh_..."
  local key
  key="$(grep -E '^SZMEETUPS_HOST_KEY=' "$ENV_FILE" | head -1 | cut -d= -f2- | tr -d '\r\n' || true)"
  # Backwards compatible with an .env that holds nothing but the raw key.
  [[ -n "$key" ]] || key="$(tr -d '\r\n' <"$ENV_FILE")"
  [[ "$key" == szmh_* ]] || die "host key in $ENV_FILE should start with szmh_"
  KEY="$key"
}

# Unwrap {"ok":true,"data":...} and pretty-print; exit non-zero on {"ok":false}.
# Reads the response on stdin, so the program cannot come from a heredoc.
PRETTY_CODE="$(cat <<'PY'
import json, sys
raw = sys.stdin.read().strip()
if not raw:
    raise SystemExit(0)
try:
    d = json.loads(raw)
except Exception:
    print(raw)
    raise SystemExit(0)
if isinstance(d, dict) and d.get("ok") is False:
    print(json.dumps(d.get("error", d), indent=2, ensure_ascii=False))
    raise SystemExit(1)
if isinstance(d, dict) and "data" in d:
    d = d["data"]
print(json.dumps(d, indent=2, ensure_ascii=False))
PY
)"

pretty() {
  python3 -c "$PRETTY_CODE"
}

# api <tool> <json body>
api() {
  local tool="$1" body="${2:-}" resp http
  [[ -n "$body" ]] || body='{}'
  resp="$(curl -sS -X POST "$API/actions/$tool" \
    -H "Authorization: Bearer $KEY" \
    -H 'Content-Type: application/json' \
    -d "$body" -w $'\n%{http_code}')" || die "$tool: request failed"
  http="${resp##*$'\n'}"
  resp="${resp%$'\n'*}"
  if [[ "$http" != 2* ]]; then
    note "HTTP $http"
    printf '%s' "$resp" | pretty >&2 || true
    exit 1
  fi
  printf '%s' "$resp" | pretty
}

# Load JSON from inline text or @path/to/file.json into $BODY.
load_payload() {
  local arg="$1"
  if [[ "$arg" == @* ]]; then
    local f="${arg#@}"
    [[ -f "$f" ]] || die "no such file: $f"
    python3 -c 'import json,sys; json.load(open(sys.argv[1]))' "$f" \
      || die "invalid JSON in $f"
    BODY="$(cat "$f")"
  else
    python3 -c 'import json,sys; json.loads(sys.argv[1])' "$arg" 2>/dev/null \
      || die "argument is not valid JSON"
    BODY="$arg"
  fi
}

# upload <on> <slug> <role> <file> [alt]
upload() {
  local on="$1" slug="$2" role="$3" file="$4" alt="${5:-}" resp http size
  [[ -f "$file" ]] || die "no such file: $file"
  size="$(wc -c <"$file" | tr -d ' ')"
  if ((size > MAX_IMAGE_BYTES)); then
    die "$(basename "$file") is $((size / 1000000)) MB — the API caps images at 25 MB.
  Downscale first:  sips -Z 2400 \"$file\" --out /tmp/$(basename "$file")"
  fi
  resp="$(curl -sS -X POST "$API/images" \
    -H "Authorization: Bearer $KEY" \
    -F "on=$on" -F "slug=$slug" -F "role=$role" -F "alt=$alt" \
    -F "file=@$file" -w $'\n%{http_code}')" || die "upload failed"
  http="${resp##*$'\n'}"
  resp="${resp%$'\n'*}"
  if [[ "$http" != 2* ]]; then
    note "HTTP $http"
    printf '%s' "$resp" | pretty >&2 || true
    exit 1
  fi
  printf '%s' "$resp" | pretty
}

usage() {
  cat <<'EOF'
szmeetup — Kiremico's SZMeetups host CLI

Read
  whoami                          who the key belongs to (organizers, venues)
  events [--past]                 your listings (add --past to include finished one-offs)
  event <slug>                    everything on one listing, incl. next dates and images
  venues <query>                  search venues on the site
  organizers <query>              search organizers on the site

Write
  create-event <json|@file>       publish a listing
  update-event <json|@file>       change fields (send only what changes)
  create-venue <json|@file>       add a venue
  update-venue <json|@file>       change a venue on your key
  create-organizer <json|@file>   add an organizer page
  update-organizer <json|@file>   change an organizer page

Series controls
  cancel-date <slug> <YYYY-MM-DD> [note]      cancel one night of a series
  pause <slug> [note] [--until YYYY-MM-DD]    take a series off (indefinite by default)
  resume <slug>                               bring a paused series back
  confirm <slug>                              re-confirm a series for the next 3 months
  end <slug> <YYYY-MM-DD> [note]              finish a series (drops off after last date)

Images
  poster <event-slug> <file> [alt]            set an event's poster
  image <event|organizer|venue> <slug> <role> <file> [alt]
                                              role: poster | cover | gallery | host_photo
  remove-image <on> <slug> <image-id>         delete an image
  upload-link <on> <slug> [role]              private 1-hour upload page for phone photos

Advanced
  call <tool> <json|@file>        raw escape hatch (any tool name)
  tools                           list every tool the host API exposes

Examples
  ./scripts/szmeetup.sh events
  ./scripts/szmeetup.sh create-event @events/2026-11-19.json
  ./scripts/szmeetup.sh poster kiremico-open-mic-exit-babylon assets/posters/11.12.png
  ./scripts/szmeetup.sh cancel-date open-stage-open-mic-at-no-vacancy 2026-11-12 "At Exit Babylon instead"
EOF
}

cmd="${1:-}"
case "$cmd" in
  "" | help | -h | --help) usage; exit 0 ;;
  tools)
    load_key
    python3 - "$(curl -sS "$API/openapi.json")" <<'PY'
import json, sys
spec = json.loads(sys.argv[1])
for path in sorted(spec.get("paths", {})):
    if "/actions/" in path:
        print(path.rsplit("/", 1)[-1])
PY
    exit 0
    ;;
esac
load_key
shift

case "$cmd" in
  whoami)       api whoami '{}' ;;
  events)
    if [[ "${1:-}" == "--past" ]]; then api list_my_events '{"includePast":true}'
    else api list_my_events '{}'; fi
    ;;
  event)
    [[ $# -eq 1 ]] || die "usage: szmeetup event <slug>"
    api get_event "{\"slug\":\"$1\"}"
    ;;
  venues)
    [[ $# -eq 1 ]] || die "usage: szmeetup venues <query>"
    api find_venues "$(python3 -c 'import json,sys;print(json.dumps({"query":sys.argv[1]}))' "$1")"
    ;;
  organizers)
    [[ $# -eq 1 ]] || die "usage: szmeetup organizers <query>"
    api find_organizers "$(python3 -c 'import json,sys;print(json.dumps({"query":sys.argv[1]}))' "$1")"
    ;;
  create-event)     [[ $# -eq 1 ]] || die "usage: szmeetup create-event <json|@file>";     load_payload "$1"; api create_event "$BODY" ;;
  update-event)     [[ $# -eq 1 ]] || die "usage: szmeetup update-event <json|@file>";     load_payload "$1"; api update_event "$BODY" ;;
  create-venue)     [[ $# -eq 1 ]] || die "usage: szmeetup create-venue <json|@file>";     load_payload "$1"; api create_venue "$BODY" ;;
  update-venue)     [[ $# -eq 1 ]] || die "usage: szmeetup update-venue <json|@file>";     load_payload "$1"; api update_venue "$BODY" ;;
  create-organizer) [[ $# -eq 1 ]] || die "usage: szmeetup create-organizer <json|@file>"; load_payload "$1"; api create_organizer "$BODY" ;;
  update-organizer) [[ $# -eq 1 ]] || die "usage: szmeetup update-organizer <json|@file>"; load_payload "$1"; api update_organizer "$BODY" ;;

  cancel-date)
    [[ $# -ge 2 ]] || die "usage: szmeetup cancel-date <slug> <YYYY-MM-DD> [note]"
    api change_date "$(python3 - "$1" "$2" "${3:-}" <<'PY'
import json, sys
slug, date, note = sys.argv[1], sys.argv[2], sys.argv[3]
d = {"slug": slug, "date": date, "action": "cancel"}
if note:
    d["note"] = note
print(json.dumps(d))
PY
)"
    ;;
  pause)
    [[ $# -ge 1 ]] || die "usage: szmeetup pause <slug> [note] [--until YYYY-MM-DD]"
    slug="$1"; shift
    until=""; note_text=""
    while [[ $# -gt 0 ]]; do
      case "$1" in
        --until) until="${2:?--until needs a date}"; shift 2 ;;
        *) note_text="$1"; shift ;;
      esac
    done
    api pause_series "$(python3 - "$slug" "$note_text" "$until" <<'PY'
import json, sys
slug, note, until = sys.argv[1], sys.argv[2], sys.argv[3]
d = {"slug": slug}
if note:  d["note"] = note
if until: d["until"] = until
print(json.dumps(d))
PY
)"
    ;;
  resume)
    [[ $# -eq 1 ]] || die "usage: szmeetup resume <slug>"
    api resume_series "{\"slug\":\"$1\"}"
    ;;
  confirm)
    [[ $# -eq 1 ]] || die "usage: szmeetup confirm <slug>"
    api confirm_series "{\"slug\":\"$1\"}"
    ;;
  end)
    [[ $# -ge 2 ]] || die "usage: szmeetup end <slug> <YYYY-MM-DD> [note]"
    api end_series "$(python3 - "$1" "$2" "${3:-}" <<'PY'
import json, sys
slug, last, note = sys.argv[1], sys.argv[2], sys.argv[3]
d = {"slug": slug, "lastDate": last}
if note:
    d["note"] = note
print(json.dumps(d))
PY
)"
    ;;

  poster)
    [[ $# -ge 2 ]] || die "usage: szmeetup poster <event-slug> <file> [alt]"
    upload event "$1" poster "$2" "${3:-}"
    ;;
  image)
    [[ $# -ge 4 ]] || die "usage: szmeetup image <on> <slug> <role> <file> [alt]"
    upload "$1" "$2" "$3" "$4" "${5:-}"
    ;;
  remove-image)
    [[ $# -eq 3 ]] || die "usage: szmeetup remove-image <on> <slug> <image-id>"
    api remove_image "$(python3 -c 'import json,sys;print(json.dumps({"on":sys.argv[1],"slug":sys.argv[2],"imageId":sys.argv[3]}))' "$1" "$2" "$3")"
    ;;
  upload-link)
    [[ $# -ge 2 ]] || die "usage: szmeetup upload-link <on> <slug> [role]"
    api get_upload_link "$(python3 -c 'import json,sys
d={"on":sys.argv[1],"slug":sys.argv[2]}
if len(sys.argv)>3 and sys.argv[3]: d["role"]=sys.argv[3]
print(json.dumps(d))' "$1" "$2" "${3:-}")"
    ;;

  call)
    [[ $# -ge 1 ]] || die "usage: szmeetup call <tool> [json|@file]"
    if [[ $# -ge 2 ]]; then load_payload "$2"; else BODY='{}'; fi
    api "$1" "$BODY"
    ;;

  *) die "unknown command: $cmd (try: szmeetup help)" ;;
esac
