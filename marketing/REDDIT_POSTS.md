# SampleBetter — Reddit Launch Posts

Post on different days, not the same day. Never cross-post the exact same text.
Best time to post: Tuesday–Thursday, 10am–1pm Central time.

---

## Post 1: r/edmproduction
**Title:** I built a free tool that detects the key and BPM of whatever's playing on your computer in real time

**Body:**
---
Hey everyone,

I've been producing for a while and kept getting annoyed having to figure out the key of tracks by ear before sampling. So I built something to solve it.

**SampleBetter** — it sits on top of your desktop, listens to your system audio, and tells you the key and BPM of whatever's playing. YouTube, Spotify, DAW playback, anything.

No file uploads. No dragging files into software. Just play the track and it tells you.

Works on Windows (WASAPI system audio capture) and macOS. Built with real audio analysis — harmonic extraction + chroma correlation, same technique the research papers use.

**Free version:** Key + BPM detection, 15 detections/day
**Pro ($29.99 one-time):** Unlimited + recording/export + waveform trimmer + mini floating overlay

Download at [getsamplebetter.com](https://getsamplebetter.com) — no account required.

Happy to answer questions about how the detection works if anyone's curious.

---

*Note: Keep tone casual, respond to every comment personally, especially technical questions about the detection algorithm — those get upvoted.*

---

## Post 2: r/WeAreTheMusicMakers
**Title:** Made a real-time key detector for Windows — free to try

**Body:**
---
Built a small desktop tool called **SampleBetter** — it captures your system audio and detects the musical key and BPM in real time.

The use case: you hear something you want to sample, you want to know the key immediately without stopping your workflow and dragging a file somewhere.

Technical side: uses librosa for harmonic analysis + chroma correlation against all 24 major/minor key profiles. Updates every ~2 seconds. Runs on Windows (WASAPI loopback) and macOS.

**What it does:**
- Real-time key detection (all 24 keys)
- Real-time BPM (20–300 range)
- Lock values to freeze display while you keep working
- Pro: record audio, trim waveform, export WAV
- Pro: mini floating overlay that pulses with the BPM

Free tier is genuinely useful (15 detections/day). Pro is $29.99 one-time.

[getsamplebetter.com](https://getsamplebetter.com)

Open to feedback — especially on detection accuracy, that's the part I care most about getting right.

---

## Post 3: r/FL_Studio
**Title:** Built a free real-time key/BPM detector that works alongside FL — no file import needed

**Body:**
---
Quick share — built a tool that sits on top of FL Studio and detects the key and BPM of whatever's playing.

The way it works on Windows: it captures your system audio output directly (WASAPI loopback), so it hears exactly what FL's playing without any plugins or routing.

Useful when you're previewing samples, referencing a track, or just need to know the key before you start a session.

**Pro tip:** Use the MINI button to collapse it to a tiny floating pill that shows key + BPM in the corner of your screen. It pulses in sync with the BPM. Stays out of the way while you produce.

Free at [getsamplebetter.com](https://getsamplebetter.com)

Screenshot in comments.

---
*Note: Actually post a screenshot in the comments. A screenshot of the app over FL Studio would perform well here.*

---

## Post 4: r/ableton
**Title:** Free desktop tool — detects key and BPM from your system audio in real time (works alongside Live)

**Body:**
---
Hey — made a free utility that detects the musical key and BPM of whatever's playing on your computer.

It listens to your system audio output, so it works with Ableton playback, streaming reference tracks, YouTube — anything. No plugins, no file import, no Ableton integration needed.

I use it to quickly check what key a reference track is in before starting a session, and to confirm BPM when I'm sampling something from YouTube.

Windows + macOS. Free to try at [getsamplebetter.com](https://getsamplebetter.com)

---

## Post 5: r/DJs
**Title:** Made a Windows key detector for DJs — like Mixed In Key Live but it actually runs on Windows

**Body:**
---
Hey — Mixed In Key Live (the real-time version) still doesn't run on Windows, which is frustrating if that's your main setup.

I built an alternative: **SampleBetter** — real-time key and BPM detection that captures your system audio directly on Windows using WASAPI. Works with any DJ software, any streaming source, anything playing through your speakers.

It's not a replacement for Mixed In Key's full library tool, but if you just need to know the key and BPM of whatever's currently playing, it handles that cleanly.

Free tier: 15 detections/day (enough to try it out)
Pro ($29.99): Unlimited + recording + mini overlay

[getsamplebetter.com](https://getsamplebetter.com)

---

## General Rules for All Posts

- **Never mention it's $29.99 in the title** — "free tool" in the title gets more clicks
- **Respond to every comment** within the first 2 hours — Reddit rewards engagement with more visibility
- **Don't post all on the same day** — space them 2–3 days apart
- **If mods remove it** — some subreddits ban product links; try reposting as a "Show HN"-style post or ask mods first
- **Add a screenshot or GIF** — posts with images/GIFs get significantly more engagement on Reddit
