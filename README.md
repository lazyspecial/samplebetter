# SampleBetter

**Real-time musical key & BPM detector for Windows and macOS.**

SampleBetter listens to your system audio and instantly displays the key and tempo of whatever is playing — no uploads, no plugins, no guesswork. Built for music producers, DJs, and anyone who needs to know what key a track is in.

---

## Features

- **Real-time key detection** — all 24 major and minor keys via harmonic analysis
- **Real-time BPM detection** — 20–300 BPM range, updates every 2 seconds
- **Lock values** — click any card to freeze the display while detection keeps running
- **Record & trim** *(Pro)* — capture audio, preview the waveform, drag trim handles, export as WAV
- **Mini-bar overlay** *(Pro)* — tiny floating pill with beat-synced glow, works alongside any DAW
- **WASAPI loopback** — captures exactly what your speakers play on Windows, no mic bleed
- **100% local** — audio never leaves your computer

## Download

→ **[getsamplebetter.com](https://getsamplebetter.com)** — Free to try, Pro at $29.99 (one-time)

## System Requirements

| Platform | Minimum |
|----------|---------|
| Windows  | Windows 10 64-bit (WASAPI required for system audio) |
| macOS    | macOS 11 Big Sur or later |
| RAM      | 4 GB |
| Disk     | 200 MB |

## Free vs Pro

| Feature | Free | Pro |
|---------|------|-----|
| Key detection | ✓ | ✓ |
| BPM detection | ✓ | ✓ |
| Daily detections | 15/day | Unlimited |
| Recording & WAV export | — | ✓ |
| Waveform trimmer | — | ✓ |
| Mini-bar overlay | — | ✓ |
| Price | Free | $29.99 one-time |

## Activating Pro

1. Purchase at [getsamplebetter.com](https://getsamplebetter.com)
2. Open SampleBetter
3. Click the **FREE** badge in the top-right corner
4. Enter your Gumroad license key and click **Activate**

Your key works on up to 2 computers.

## How It Works

1. Click **LISTEN** — SampleBetter captures your system audio output
2. The key and BPM cards update every ~2 seconds as audio is analyzed
3. Click any card to **lock** its value (useful when mixing or referencing)
4. Click **MINI** to collapse to the floating mini-bar overlay
5. *(Pro)* Click **RECORD**, stop when done, trim the waveform, then **SAVE**

## Data & Privacy

SampleBetter processes all audio locally. No audio data is transmitted anywhere. The only network calls are:
- License key validation via Gumroad (on activation and every 7 days in background)
- Version check at launch (fetches a plain text version number — no personal data)

See [legal/PRIVACY_POLICY.md](legal/PRIVACY_POLICY.md) for the full policy.

## Support

Email: **getsamplebetter@gmail.com**
Response time: within 48 hours on business days.

## For Developers

**Tech stack:** Python 3.11+, PySide6 (LGPL), librosa, numpy, scipy, soundfile, sounddevice, pyaudiowpatch

**Run from source:**
```bash
pip install -r src/requirements_qt.txt
python src/lofi_detector_qt.py
```

**Build Windows installer:**
```bash
cd installer
build_installer.bat   # requires PyInstaller + Inno Setup 6
```

**Build macOS DMG:**
```bash
cd installer
chmod +x build_mac.sh && ./build_mac.sh   # requires PyInstaller + create-dmg
```

Third-party license attributions: [THIRD_PARTY_LICENSES.txt](THIRD_PARTY_LICENSES.txt)

---

© 2026 SampleBetter. All rights reserved. See [LICENSE](LICENSE) for details.
