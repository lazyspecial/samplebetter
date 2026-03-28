# SampleBetter — Pre-Launch QA Checklist

Run through every item on a **clean machine** (not your dev environment) before going live.

---

## Installation

- [ ] Windows installer runs without UAC prompt (PrivilegesRequired=lowest)
- [ ] Install completes successfully — no error dialogs
- [ ] Shortcut appears in Start menu under "SampleBetter"
- [ ] Optional desktop shortcut created (if selected)
- [ ] App launches from shortcut without error
- [ ] App icon displays correctly in taskbar
- [ ] Uninstaller removes app cleanly (test via Add/Remove Programs)

---

## Audio Engine

- [ ] LISTEN button starts detection on first click
- [ ] Status bar updates to show device name (e.g. "LISTENING  [Speakers (WASAPI)]")
- [ ] VU meter responds to audio level in real time
- [ ] Waveform bars animate when listening
- [ ] Key card updates from "--" to a key name within ~3 seconds of music playing
- [ ] BPM card updates from "--" to a number
- [ ] Detection stops and "--" returns after clicking STOP
- [ ] No crash when clicking LISTEN repeatedly (start/stop stress test)
- [ ] App handles "no audio device found" gracefully — shows error dialog, doesn't crash

---

## Display Cards

- [ ] KEY shows "--" in gray on idle, turns teal on detection
- [ ] BPM shows "--" in gray on idle, turns teal on detection
- [ ] Clicking KEY card locks it (border turns teal, "LOCK" label appears)
- [ ] Clicking BPM card locks it — border pulses stop, value freezes
- [ ] Locked values don't update even when audio changes
- [ ] Unlock works by clicking again

---

## Freemium (Free Tier)

- [ ] App launches showing "FREE X/15" badge in title bar
- [ ] Badge count decrements with each valid detection
- [ ] At 0 remaining, engine stops and upgrade dialog appears
- [ ] Upgrade dialog has "Activate Pro" and "Maybe later" buttons
- [ ] "Maybe later" dismisses dialog, app stays in free mode
- [ ] Counter resets to 15 after midnight (or test by editing usage.json date)

---

## License Activation (Pro)

- [ ] Clicking FREE badge opens activation dialog
- [ ] Invalid key shows red error message — no crash
- [ ] Valid Gumroad key activates successfully — status turns green
- [ ] After activation, badge changes from "FREE" to "PRO" (teal)
- [ ] Recording button becomes visible after activation
- [ ] Mini-bar button becomes visible after activation
- [ ] Activation persists after closing and reopening the app
- [ ] license.json created in %APPDATA%\SampleBetter\

---

## Recording & Trimmer (Pro)

- [ ] RECORD button only appears after Pro activation
- [ ] Clicking RECORD before LISTEN shows warning, doesn't start recording
- [ ] LISTEN → RECORD starts recording (LED blinks red)
- [ ] Stopping recording reveals waveform trimmer panel below
- [ ] Waveform renders correctly (not blank, not invisible)
- [ ] Dragging left handle adjusts trim start
- [ ] Dragging right handle adjusts trim end
- [ ] PLAY button plays the trimmed region
- [ ] LOOP button loops the trimmed region
- [ ] STOP in play mode stops playback
- [ ] DISCARD closes trimmer without saving
- [ ] SAVE opens file dialog with auto-suggested filename (key_bpm_name.wav)
- [ ] Saved WAV file is valid audio (opens in any audio player)
- [ ] Window expands by correct height when trimmer shows (no clipping)
- [ ] Window returns to original height when trimmer hides

---

## Mini-Bar (Pro)

- [ ] MINI button only appears after Pro activation
- [ ] Clicking MINI hides main window, shows floating pill
- [ ] Pill shows current key and BPM values
- [ ] Pill glow pulses with BPM when listening
- [ ] Double-clicking pill restores main window
- [ ] Pill is draggable to any position
- [ ] Pill stays always-on-top over other windows

---

## Auto-Update

- [ ] No update popup on launch (update check is silent)
- [ ] If a newer version is available, status bar shows teal update notice
- [ ] Clicking the update notice opens browser to changelog URL

---

## Logging

- [ ] samplebetter.log created in %APPDATA%\SampleBetter\ on first launch
- [ ] Log contains startup entry with license tier
- [ ] Log contains detection entries when music plays
- [ ] Log does not contain any audio data or personal info

---

## Crash & Edge Cases

- [ ] Close app while LISTENING — no crash, audio stream stops cleanly
- [ ] Close app while RECORDING — no crash, partial recording handled
- [ ] Plug/unplug headphones while listening — no crash (may show device error)
- [ ] Launch two instances simultaneously — second instance should open or warn
- [ ] Run on machine with no internet — activation shows network error, app still works in Free mode
- [ ] Very long window drag during recording — no freeze

---

## macOS Specific

- [ ] DMG mounts correctly
- [ ] Drag to Applications works
- [ ] App launches (Gatekeeper may block — right-click Open to bypass for unsigned build)
- [ ] Audio capture works via system audio / microphone fallback
- [ ] Mini-bar displays correctly on Retina display

---

## Sign-Off

All P0 items above must pass before launch.

| Tester | Platform | Date | Result |
|--------|----------|------|--------|
| | Windows 10 | | |
| | Windows 11 | | |
| | macOS | | |
