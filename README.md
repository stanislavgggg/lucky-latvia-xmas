# Lucky Latvia – Christmas pre-landing

Meta ad → this page → Telegram group "Lucky Latvia". Single vanilla `index.html` + dependency-free `server.js`
(`/health`, `/assets/*`, everything else → index.html).

Flow: intro (Sniegmeitiņa) → chat (18+ confirm, casino/sport, wish) → pick 1 of 3 gift boxes → reveal
(real group offers teaser, features, CTA → Telegram). Sticky CTA appears after the first answer.

## Edit (top of the `<script>` in index.html → `CONFIG`)
- `TELEGRAM_URL` – group invite link
- `PIXEL_ID` – Meta Pixel ID; empty = nothing loaded; `Lead` fires on CTA click
- `AGE_GATE` – 18+ question as first chat step
- `character.name / image / avatar` – swap art by replacing `assets/character.webp` + `assets/character-avatar.webp`
  (`tools/make-assets.py` rebuilds them from `tools/snegurochka-src.png`)
- `t.*` – all Latvian copy, offers (`t.offers`) and feature list (`t.feats`)

## dataLayer events
`view`, `start`, `age_confirm`, `step_answer` (interest/wish), `gift_view`, `gift_pick`, `gift_open`, `cta_click` (position main|sticky).

## QA
`PORT=4180 node server.js` then `python3 qa.py` (Playwright, screenshots → docs/shots/).
