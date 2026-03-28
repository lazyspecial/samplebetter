# SampleBetter — Beta Testing Plan

## Goal

Get 5–10 real users testing on their own machines before public launch. Catch crashes, UX confusion, and audio device edge cases that can't be found in solo testing.

---

## Phase 1: Internal Testing (You — 1 week)

Do this before inviting anyone else.

**Checklist:**
- [ ] Fresh Windows 10 install (VM or second machine) — not your dev machine
- [ ] Fresh macOS install (if you have access)
- [ ] Run the installer from `SampleBetter_Setup_2.0.0.exe` — never run from source
- [ ] Test with no audio playing (silent) — should show "--" not crash
- [ ] Test with music from Spotify, YouTube, and a DAW
- [ ] Test LISTEN → RECORD → trim → SAVE full flow (Pro)
- [ ] Test Free tier: use 15 detections, verify limit dialog appears
- [ ] Test license activation with a real Gumroad key
- [ ] Test with Bluetooth headphones as default output (common edge case)
- [ ] Test minimizing, restoring, mini-bar toggle
- [ ] Test closing mid-recording — should not crash
- [ ] Verify log file appears at `%APPDATA%\SampleBetter\samplebetter.log`

---

## Phase 2: Closed Beta (5–10 testers — 1–2 weeks)

**Who to recruit:**
- Friends who produce music or DJ
- Reddit communities: r/edmproduction, r/WeAreTheMusicMakers, r/ableton
- Discord servers: music production Discord servers (post in #tools or #resources)

**How to give them access:**
- Share the installer directly (Google Drive or Dropbox link)
- Give each tester a free Pro license key from Gumroad (create a 100% discount code)
- Ask them NOT to share the link publicly

**Beta invite message (copy/paste):**

> Hey! I'm launching a music tool called SampleBetter — it detects the key and BPM of whatever's playing on your computer in real time. Looking for beta testers before the public launch. No cost, you keep Pro access free. Takes ~5 minutes to test. Interested?

---

## Feedback Collection

**Feedback form (Google Form — free):**

Create a form with these questions:
1. What OS and version are you on? (Windows 10 / Windows 11 / macOS)
2. Did the app install without issues? (Yes / No / Had to troubleshoot)
3. Did key detection work on music you tested? (Yes / Mostly / Rarely / No)
4. Did BPM detection work? (Yes / Mostly / Rarely / No)
5. Did you hit any crashes or errors? (describe if yes)
6. Was anything confusing about the UI?
7. Would you pay $29.99 for Pro? (Yes / Maybe / No — why not?)
8. What's the #1 thing you'd improve?

**Response target:** At least 5 completed forms before launch.

---

## Known Risks to Validate

| Risk | Test case | Pass criteria |
|------|-----------|---------------|
| WASAPI not available (virtual machine) | Run in VM | Falls back to mic input gracefully, doesn't crash |
| Multiple audio output devices | Switch default output mid-session | App recovers or shows clear error |
| Very quiet audio | Music at 5% volume | Should still attempt detection, not crash |
| Long recording (>5 min) | Record 6 minutes | No memory crash, waveform still renders |
| Slow machine (4GB RAM) | Test on budget laptop | Startup under 10 seconds, UI stays responsive |
| macOS Gatekeeper | Fresh macOS install | Clear instructions for allowing unsigned app |
| License key with extra spaces | Paste key with leading space | Should trim and activate correctly |

---

## Bug Severity Tiers

**P0 — Fix before launch:**
- App crashes on startup
- Key detection never works
- Installer fails
- License activation crashes

**P1 — Fix in first patch (within 1 week of launch):**
- Detection gives wrong results consistently
- Recording produces corrupted audio
- Crash on specific OS/hardware combo

**P2 — Fix in next update:**
- Minor UI glitches
- Edge case behavior on unusual audio devices
- Performance on very slow machines

---

## Exit Criteria (Ready to Launch)

- [ ] Zero P0 bugs found by testers
- [ ] At least 3 testers confirm key detection works on their machine
- [ ] Installer works on a machine that has never had SampleBetter installed
- [ ] At least one successful license activation from a real Gumroad purchase
- [ ] macOS DMG opens and runs (even if Gatekeeper warning — document workaround)
