#!/usr/bin/env python3
import sys
import subprocess
import json

USAGE = "\nUsage:\n  python mpeg_concat.py output.mp4 file1 start1 end1 [file2 start2 end2] ...\n"


def chunk_args(lst):
    for i in range(0, len(lst), 3):
        yield lst[i:i+3]


def probe_resolution(filename):
    """Return (width, height) of the video stream."""
    cmd = [
        "ffprobe", "-v", "error",
        "-select_streams", "v:0",
        "-show_entries", "stream=width,height",
        "-of", "json", filename
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    data = json.loads(result.stdout)
    stream = data["streams"][0]
    return stream["width"], stream["height"]


def choose_target_resolution(files):
    """Return max width and height across all input video files."""
    max_w, max_h = 0, 0
    for f in files:
        w, h = probe_resolution(f)
        max_w = max(max_w, w)
        max_h = max(max_h, h)
    return max_w, max_h


def build_filter(segments, target_w, target_h):
    """Construct ffmpeg filter_complex string and mapping labels."""
    parts = []
    for i, (fname, start, end) in enumerate(segments):
        parts.append(
            f"[{i}:v]trim=start={start}:end={end},setpts=PTS-STARTPTS,"
            f"scale={target_w}:{target_h},setsar=1[v{i}];"
        )
        parts.append(
            f"[{i}:a]atrim=start={start}:end={end},asetpts=PTS-STARTPTS,"
            f"aresample=async=1[a{i}];"
        )

    concat_blocks = "".join(f"[v{i}][a{i}]" for i in range(len(segments)))
    parts.append(f"{concat_blocks}concat=n={len(segments)}:v=1:a=1[v][a]")
    return "".join(parts)


def run_concat(output_file, segments):
    """Execute ffmpeg concat pipeline."""
    input_files = [s[0] for s in segments]
    target_w, target_h = choose_target_resolution(input_files)

    filter_complex = build_filter(segments, target_w, target_h)
    inputs = [arg for s in input_files for arg in ("-i", s)]

    cmd = [
        "ffmpeg", "-y", "-nostdin",
        *inputs,
        "-filter_complex", filter_complex,
        "-map", "[v]", "-map", "[a]",
        "-c:v", "libx264", "-preset", "medium", "-crf", "20",
        "-c:a", "aac", "-b:a", "160k",
        output_file
    ]

    print("\n▶️ Running:")
    print(" ".join(cmd), "\n")
    subprocess.run(cmd, check=True)
    print(f"✅ Done! Output saved as: {output_file}\n")


def main():
    if len(sys.argv) < 5 or (len(sys.argv) - 2) % 3 != 0:
        print(USAGE)
        return

    output_file = sys.argv[1]
    args = sys.argv[2:]
    segments = list(chunk_args(args))
    run_concat(output_file, segments)


if __name__ == "__main__":
    main()