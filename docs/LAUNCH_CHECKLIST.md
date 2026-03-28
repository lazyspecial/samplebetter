# SampleBetter — Launch Checklist

Work through this top to bottom. Each section has a checkbox. Don't go live until Phase 1–4 are complete.

---

## Phase 1: Code & Build (Complete before anything else)

- [x] `GUMROAD_PERMALINK = "samplebetter"` confirmed — https://samplebetter.gumroad.com/l/samplebetter
- [x] `UPDATE_CHECK_URL` set to `https://getsamplebetter.com/latest_version.txt`
- [ ] Update `APP_VERSION = "2.0.0"` — confirm this is the version you're shipping
- [ ] Run `ast.parse()` on `lofi_detector_qt.py` — confirm Syntax OK
- [ ] Run `build_installer.bat` on Windows — confirm `SampleBetter_Setup_2.0.0.exe` builds successfully
- [ ] Run `build_mac.sh` on macOS — confirm `SampleBetter_2.0.0.dmg` builds successfully
- [ ] Complete entire QA_CHECKLIST.md on a clean Windows machine
- [ ] Complete macOS section of QA_CHECKLIST.md on a clean Mac
- [ ] All beta testers have responded — zero P0 bugs open

---

## Phase 2: Gumroad Setup

- [ ] Gumroad account created and bank account connected
- [ ] Product created: "SampleBetter Pro" at $29.99
- [ ] "This is a software license" enabled on the product
- [ ] License key max uses set to **2**
- [ ] Windows installer EXE uploaded as product file
- [ ] macOS DMG uploaded as product file
- [ ] Product description pasted from `marketing/GUMROAD_SETUP.md`
- [ ] Product thumbnail uploaded (`samplebetter_logo_wide.png`)
- [ ] Purchase confirmation email customized (see `marketing/GUMROAD_SETUP.md`)
- [ ] Test purchase completed with your own card — verify:
  - [ ] Payment goes through
  - [ ] License key received in confirmation email
  - [ ] License key activates successfully in the app
  - [ ] Files download correctly
- [ ] Refund test purchase after confirming everything works

---

## Phase 3: Website & Domain

- [ ] Domain purchased (e.g. `getsamplebetter.com`) — Namecheap or Cloudflare (~$10-15/yr)
- [ ] Hosting set up — options:
  - **GitHub Pages (free):** Push `marketing/index.html` to a GitHub repo, enable Pages
  - **Netlify (free):** Drag `marketing/` folder to netlify.com/drop
  - **Cloudflare Pages (free):** Connect GitHub repo
- [ ] `marketing/index.html` deployed and accessible at your domain
- [ ] All Gumroad links in `index.html` updated to your real product URL
- [ ] Legal pages accessible (EULA, Privacy Policy, Terms) — can be raw GitHub links initially
- [ ] `latest_version.txt` hosted at `https://yourdomain.com/latest_version.txt` containing: `2.0.0`
- [ ] Test update check: temporarily change version to `1.9.0` locally, launch app, verify teal banner appears
- [ ] SSL/HTTPS working on domain (automatic with GitHub Pages, Netlify, Cloudflare)

---

## Phase 4: Soft Launch

Do this before any public announcement. Share only with trusted people to catch any last-minute issues.

- [ ] Share link with 3–5 people you trust (not beta testers)
- [ ] Confirm purchase → activation flow works end-to-end on a real machine you didn't set up
- [ ] Confirm Gumroad payouts are routing to your bank account correctly
- [ ] Set up a support email alias if needed (or just use `getsamplebetter@gmail.com`)

---

## Phase 5: Public Launch

- [ ] **Reddit posts** — target these subreddits (post on different days, don't spam):
  - r/edmproduction — "I built a free real-time key detector for producers"
  - r/WeAreTheMusicMakers — same post
  - r/ableton, r/FL_Studio — DAW-specific communities
  - Post format: lead with what problem it solves, include a GIF/screenshot, mention it's free to try
- [ ] **Product Hunt** — submit at https://www.producthunt.com/posts/new
  - Best days: Tuesday, Wednesday, or Thursday
  - Tagline: "Know the key and BPM of any track in real time"
  - Ask friends/beta testers to upvote on launch day
- [ ] **Plugin Boutique** — submit at https://www.pluginboutique.com/developers
  - Requires: working installers + 3 screenshots + 60–120s demo video
  - Plan this 2–4 weeks after initial launch once you have screenshots/video
- [ ] **Social media** — wherever you have followers: Twitter/X, Instagram, TikTok
  - Short demo video performs best (show it detecting a real song)

---

## Phase 6: Post-Launch (Week 1)

- [ ] Monitor support email daily
- [ ] Check `samplebetter.log` reports from any testers who share them
- [ ] Fix any P0/P1 bugs and push a patch release (bump version to `2.0.1`, update `latest_version.txt`)
- [ ] Respond to every Reddit comment and Product Hunt comment personally
- [ ] Note common questions → add to FAQ on the landing page

---

## You're Live. Checklist Complete.

**Reminder:** The Wisconsin LLC can be filed at wdfi.org ($130) and EIN from irs.gov (free) at any time — ideally before your first sale so income goes into a business account.

Good luck — you built something real.
