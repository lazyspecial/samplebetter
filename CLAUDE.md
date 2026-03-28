# SampleBetter — Project Context

> **Global Brain:** `/.claude/CLAUDE.md` is the source of truth for voice, style, and working preferences. This file covers project-specific context only.

---

use CLI when you can

use plugins or suggest the best plugin for the job if not installed ask to make one

when creating any content or designs, reference the brand guidelines at assets/SampleBetter_Brand_Guidelines.html

after every thumbs up or explicit positive confirmation on a completed task, update this CLAUDE.md file:
- add or reinforce instructions that reflect what worked well in that task
- remove or revise instructions that led to poor results
- keep the file concise and actionable
- this creates a continuous improvement loop where good patterns are locked in and bad ones are dropped
- business entity and legal guidance is welcomed and appreciated — provide specific state-level details when known (user is in Wisconsin)

the UI framework is PySide6 (LGPL, commercial-safe) — do NOT suggest tkinter or PyQt6; the active file is src/lofi_detector_qt.py
- PySide6 uses Signal (not pyqtSignal) from PySide6.QtCore
- migrated from PyQt6 to PySide6 for GPL-free commercial distribution
- when migrating frameworks: update imports, signals, requirements, build scripts, and CLAUDE.md in one pass; verify with ast.parse(); grep for leftover references

for PySide6 BrandButton:
- NEVER use QGraphicsDropShadowEffect on buttons in a WA_TranslucentBackground window — it bleeds outside the rounded window onto the desktop on Windows, creating visible shadow artifacts
- use CSS-only hover/active states instead: brighter border color + background shift conveys interactivity without any rendering outside widget bounds
- primary button hover: border 2px solid #80FFE8, background #26D9BB; active: TEAL_BG background + TEAL border
- button labels are plain text only — no emoji prefixes (they render as colored emoji on Windows)
- QSS border-radius:5px on all buttons gives proper rounded corners
- always verify Python syntax with ast.parse() after edits

for DisplayCard:
- idle values show "--" in TEXT3 color; on real detection flip to teal with set_value_color(TEAL)
- API: set_value(note), set_subtitle(mode), set_value_color(color) — KEY shows note name ("F#") + subtitle ("minor"); BPM shows integer + subtitle ("beats/min")
- value label font: Space Grotesk 26pt bold — NOT JetBrains Mono (renders poorly at large sizes on Windows)
- setMinimumHeight(90) on DisplayCard prevents Qt from squeezing it until text clips
- layout margins: (12, 6, 12, 6) with spacing=0 to give value label full room

for main window layout (compact vertical):
- window is frameless + WA_TranslucentBackground; paintEvent draws rounded BG rect (CORNER_R=12) — do NOT use WA_StyledBackground with this
- title bar and body widgets must use background:transparent so rounded corners show through
- no macOS traffic light dots — Windows app; title bar has wordmark + tier badge + minimize + close only
- window sizes: WIN_W=310, WIN_H_FREE=345, WIN_H_PRO=450, WIN_H_TRIM=130 (added when trim panel open)
- WaveformWidget: BARS=38, height=48px, centered/symmetric bars growing from cy=h//2, opacity tapers toward edges
- WaveformWidget bar width uses float division (not //): bw = (w - (n-1)*gap) / n — integer division leaves a gap at the right edge
- WaveformWidget reacts to real audio: per-bar _bar_lvl[] with fast attack (jump on level > current) + gradual decay per tick (0.78 active, 0.85 idle); _bar_sens[] gives each bar a fixed sensitivity so they move differently
- main button is self.listen_btn ("DETECT KEY + BPM" / "STOP DETECTING") — full width primary; no separate LISTEN button
- layout order: cards → ÷2 half-tempo toggle → waveform → VU meter → detect button → tip label
- preview the app without building: cd src && python lofi_detector_qt.py
- preview_app.bat in project root double-clicks to launch preview
- reset_daily_limit.bat deletes %APPDATA%\SampleBetter\usage.json — resets both cooldown AND lifetime session count

for detection accuracy:
- ANALYSIS_SECS=20 (not 8) — larger rolling buffer dramatically improves key + BPM accuracy
- detect_key: harmonic separation margin=8; blend chroma_cqt (60%) + chroma_cens (40%); use np.median over frames (not mean) — robust to transient spikes
- detect_bpm: percussive separation margin=4 first; two methods (beat_track + onset autocorrelation); cross-validate — if within 5% average them; otherwise resolve half/double by picking candidate closest to 85 BPM sweet spot in 60-160 range
- _on_analysis voting: keep deque(maxlen=7) for both key and BPM; key shows Counter.most_common(1); BPM shows np.median — prevents single bad pass from jumping the display
- clear _key_history and _bpm_history on every new Detect press so stale votes from previous song don't bleed in
- ÷2 half-tempo toggle: _halve_mode bool; when True every incoming voted_bpm is displayed at /2; _bpm_float always stores raw value for beat-pulse animation; button styled teal when active

for installer / build pipeline:
- Windows: use Inno Setup 6 (free) with --onedir PyInstaller output; PrivilegesRequired=lowest avoids UAC
- final installer to upload to Gumroad: installer/Output/SampleBetter_Setup_2.0.0.exe
- macOS: PyInstaller --onedir → .app → create-dmg for .dmg; code signing is optional at launch, add later
- auto-update: host a plain latest_version.txt at your domain; UpdateChecker polls it 3s after launch, shows teal banner in status bar — never a popup
- ship unsigned first, add code signing certificate (~$100-300/yr) once revenue covers it

for licensing / freemium system:
- FREE_TOTAL_LIMIT=15 lifetime sessions; FREE_WINDOW_HOURS=8 per session window
- UsageLimiter stores detected_at (timestamp) + total_used (lifetime count) in usage.json
- can_detect: total_used < 15 AND (window expired OR never used)
- record_detection() is a no-op if called within the 8-hour window (Stop + re-Detect in same window = free)
- tier badge counts down: "FREE 14", "FREE 13 (6h)" when in cooldown, "FREE 0" when exhausted
- upgrade prompt shows exact hours remaining or "all 15 used" message
- detection is counted in _toggle_listen when starting, NOT in _on_analysis
- _set_status_temp(msg, color, duration_ms) protects status bar from _animate overwrites
- _status_override_until = time.time() + 86400 for update banner; shorter for transient messages
- Pro gates: _pro_section widget (RECORD + MINI-BAR + SAVE) — setVisible(is_pro); window resizes WIN_H_FREE↔WIN_H_PRO
- always replace print() with log.error() / log.warning() / log.info() / log.debug(); log rotates at 2MB

for WaveformTrimmer / recording preview:
- ALWAYS draw the background in paintEvent FIRST before any early returns
- normalize peaks to 0→1 in load() (divide by raw.max()); min bar height = 3px
- wrap load() in try/except — numpy vstack/reshape can fail silently
- when expanding window for trim panel, add 130px (not 116)
- use widget width for bin count: N = max(200, min(900, self.width() or 800))
- always show "No audio captured" empty state when peaks are empty

for MiniBar / animated glow:
- never use QGraphicsDropShadowEffect on a WA_TranslucentBackground widget — causes UpdateLayeredWindowIndirect crash on Windows
- paint glow as concentric pill strokes in paintEvent; add _PAD=10 transparent margin so strokes never clip
- smooth cosine pulse for BPM-synced glow: intensity = cos(phase * 2π) * 0.5 + 0.5
- slow sine breathe (1.2 Hz) when listening but BPM not yet detected
- timer at 33ms (30fps) gives smooth animation without excess CPU

for landing page / marketing:
- landing page lives at marketing/index.html — pure HTML/CSS, no dependencies, host on GitHub Pages or Netlify for free
- use exact brand tokens from brand guidelines (--teal:#00D4B1, --bg:#0C0C0C, Space Grotesk + JetBrains Mono via Google Fonts)
- Gumroad product setup guide at marketing/GUMROAD_SETUP.md — permalink must match GUMROAD_PERMALINK constant in code
- Gumroad only supports subdomains for custom domains (shop.getsamplebetter.com) — not bare root domain
- Plugin Boutique requires working installers + 3 screenshots + 60-120s demo video; submit after initial launch
- for marketing content deliverables: ALWAYS create both a .md file AND an interactive .html file with brand styling
- Gumroad cover image: 1600×900px PNG rendered via Playwright from HTML — lives at assets/gumroad_cover.png
- Gumroad profile icon: square PNG 400×400+ — lives at assets/logo_icon.png

for logo and icon work:
- always read the brand guidelines HTML first before generating anything
- Direction A is the primary mark: teal-500 (#00D4B1) plus sign + "SampleBetter" wordmark + "KEY · BPM DETECTOR" tagline
- value label and wordmark font is Space Grotesk (not JetBrains Mono) — cleaner at display sizes
- icon mark uses dark #0C0C0C background + teal plus, proportions: bar_len=55% of size, bar_thk=13.3%
- generate ICO files with all sizes: 16/24/32/48/64/128/256 using Python + Pillow
- logo files: assets/logo.svg (transparent bg), assets/logo_dark_bg.svg, assets/logo.png (1280×320), assets/logo_icon.png (512×512)
- app icon: src/samplebetter_icon.ico — rebuilt from logo_icon proportions
