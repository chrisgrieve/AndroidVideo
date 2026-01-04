# Dance Video Practice Toolkit 🎥🩰

A small collection of Python and shell tools built around **FFmpeg** to help with
dance (and music) practice by:

- Trimming specific sections of videos
- Looping difficult passages
- Slowing videos down (with pitch-correct audio)
- Optionally mirroring videos
- Batch-producing multiple speed versions for practice
- Concatenating multiple trimmed clips into a single video

Developed and tested primarily on **Android (Termux + Pydroid3)**, but works equally
well on Linux and macOS with FFmpeg installed.

---

## Why this exists

This toolkit was built to support real-world dance practice:
- Learn complex choreography by slowing and looping short sections
- Avoid constantly scrubbing timelines by hand
- Quickly generate ⅓, ½, ⅔ and full-speed reference videos
- Make practice videos self-documenting with on-screen labels
- Prepare efficiently for live performances

It has been used successfully for Bollywood, commercial jazz, and music practice.

---

## Requirements

- **FFmpeg** (compiled with `libx264`, `aac`, `atempo`, `drawtext`)
- **Python 3**
- Optional (Android):
  - **Termux**
  - **Pydroid3**
  - Run once:  
    ```bash
    termux-setup-storage
    ```

---

## Files in this repository

dance_prep.py # Core video processing script
dance_orchestration.sh # Batch generator for multiple speed outputs
mpeg_concat.py # Concatenate multiple trimmed clips
README.md # This file

yaml
Copy code

---

## `dance_prep.py`

### What it does

A single, flexible script to:

- Trim a section of a video
- Loop that section N times
- Slow down or speed up playback
- Preserve audio pitch correctly
- Optionally mirror the video
- Optionally annotate the video with filename + speed
- Output a clean MP4

### Supported speeds

| Label       | Effect        |
|------------|---------------|
| `third`     | 0.33× speed   |
| `half`      | 0.5× speed    |
| `twothirds` | 0.66× speed   |
| `full`      | 1.0× speed    |
| `1.1x`      | 1.1× speed    |

---

### Basic usage

```bash
python dance_prep.py input.mp4 half output_half.mp4


bash dance_orchestration.sh bwood_final/bwood_final.mp4 0 225 1

python mpeg_concat.py bwood_final/bwood_final.mp4 bwood/bwood1.mp4 50 111 bwood/bwood2.mp4 35 86 bwood/bwood2_1.mp4 18 80 bwood/bwood2_2.mp4 34 85

Trim + loop + annotate
bash
Copy code
python dance_prep.py \
  --loop-start 35 \
  --loop-end 95 \
  --loop-count 3 \
  --annotate \
  input.mp4 half output_half_looped.mp4
Mirror + annotate
bash
Copy code
python dance_prep.py \
  --mirror \
  --annotate \
  input.mp4 half output_half_mirror.mp4
Annotation overlay
When --annotate is used, the video displays:

php-template
Copy code
<filename> – <SPEED> [(MIRROR)]
Top-left corner

White text, semi-transparent

Black translucent background

Sized for 1080p Samsung A52 recordings

dance_orchestration.sh
What it does
Automates the creation of multiple speed versions from one clip.

Given:

An input video

A start time

An end time

A loop count

It produces:

third

half

twothirds

full

All outputs are:

Trimmed

Looped

Annotated

Saved alongside the input file

Safe for input paths like bwood1/bwood1.mp4

Usage
bash
Copy code
chmod +x dance_orchestration.sh
./dance_orchestration.sh input.mp4 35 95 3
Example output
Copy code
input_35-95x3_third.mp4
input_35-95x3_half.mp4
input_35-95x3_twothirds.mp4
input_35-95x3_full.mp4
mpeg_concat.py
What it does
Concatenates multiple trimmed clips into a single clean output video.

Each clip can come from a different file

Each clip can have its own start/end times

Video resolutions are normalized automatically

Audio and video transitions are clean

Timestamps are reset correctly

Designed to be used before slow-down processing.

Usage
bash
Copy code
python mpeg_concat.py output.mp4 \
  file1.mp4 50 111 \
  file2.mp4 35 86 \
  file3.mp4 18 80
Recommended workflow
Concatenate multiple source clips if needed
(mpeg_concat.py)

Generate practice speeds
(dance_orchestration.sh)

Optional VR / headset playback (Quest, etc.)

Practice confidently 😄

Notes & lessons learned
Audio looping is safer via concat than aloop on mobile FFmpeg builds

Timestamp resets are best handled in the filter graph, not output flags

Always normalize resolution before concatenation

Slowing video after concatenation avoids freeze issues

Annotation is incredibly useful when juggling many practice clips

License
MIT — use freely, modify, share, and adapt.

Acknowledgements
Built through practical experimentation, iteration, and real dance practice.
The final result directly supported live performance preparation.

If you’re reading this: yes, it really did help 🙂

yaml
Copy code

---

If you want, next I can:
- Split this into **docs + examples**
- Add a **CHANGELOG**
- Or help you decide what commit history to keep vs squash before publishing

And congratulations again — *extremely well prepared* is exactly the outcome this kind of tooling is for 💃🕺










