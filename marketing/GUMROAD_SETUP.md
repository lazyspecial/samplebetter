# SampleBetter — Gumroad Product Setup Guide

## Step-by-Step: Create Your Gumroad Product

### 1. Create a Gumroad account
Go to https://gumroad.com and sign up. Connect your bank account or PayPal for payouts.

### 2. Create a new product
- Click **New Product** → **Digital product**
- Name: `SampleBetter Pro`
- Price: `$29.99`
- Check **"This is a software license"** — this enables automatic key generation

### 3. Upload the product file
- Upload `installer/Output/SampleBetter_Setup_2.0.0.exe` (Windows)
- Upload `installer/Output/SampleBetter_2.0.0.dmg` (macOS)
- You can attach both files to the same product

### 4. Set your product permalink
- In product settings, set the permalink to: `samplebetter`
- Your product URL: **https://samplebetter.gumroad.com/l/samplebetter**
- `GUMROAD_PERMALINK = "samplebetter"` is already set in `lofi_detector_qt.py` — no change needed

### 5. Write the product description (copy below)

---

**Product Description (paste into Gumroad):**

> **Know the key and BPM of any track in real time.**
>
> SampleBetter listens to your system audio and instantly detects the musical key and tempo — no uploads, no plugins, no guessing.
>
> **What you get:**
> - Real-time key detection (all 24 major & minor keys)
> - Real-time BPM detection (20–300 BPM range)
> - Unlimited detections (Free tier is limited to 15/day)
> - Audio recording with waveform trimmer & WAV export
> - Mini-bar floating overlay — tiny pill that shows key/BPM without covering your DAW
> - Always-on-top overlay — works alongside any DAW, browser, or app
> - 100% local — your audio never leaves your computer
>
> **Works with:** Ableton, FL Studio, Logic Pro, Pro Tools, Reaper, and any app that plays audio.
>
> **System requirements:**
> Windows 10+ (64-bit) or macOS 11+ (Big Sur or later)
>
> **License:** 1 purchase = up to 2 computers. 30-day full refund guarantee.

---

### 6. Product thumbnail
- Use `assets/samplebetter_logo_wide.png` (1200×300) as the product cover image
- Gumroad recommends 1280×720 for the main thumbnail — you can crop/pad the wide logo

### 7. Configure license keys
- In product settings → **License keys** → Enable license keys
- Set max uses per key: **2** (matches the 2-device EULA)

### 8. Confirmation email
Add this to the purchase confirmation email:

> Thanks for buying SampleBetter Pro!
>
> Your license key is included below. To activate:
> 1. Download and install SampleBetter
> 2. Click the **FREE** badge in the top-right of the app
> 3. Enter your license key and click Activate
>
> You can use your key on up to 2 computers.
> Questions? Reply to this email or contact getsamplebetter@gmail.com

### 9. After publishing
- Product URL: **https://samplebetter.gumroad.com/l/samplebetter** — already set everywhere in code and marketing files
- Upload `marketing/index.html` to your website (GitHub Pages, Netlify, or any host)
- Host a plain text file at `https://getsamplebetter.com/latest_version.txt` containing just: `2.0.0`
  (update this file each time you release a new version to trigger the in-app update banner)

### Plugin Boutique Submission (when ready)
Plugin Boutique is the largest music software marketplace. Requirements:
- Working Windows + macOS installer
- Product screenshots (at least 3)
- Demo video (60–120 seconds showing key features)
- Minimum $9.99 price point
- Submit at: https://www.pluginboutique.com/developers
- They take ~30% commission but provide massive reach in the music production community
