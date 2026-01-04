# !/usr/bin/env python3
import argparse
import os
import subprocess
import sys
import tempfile


def build_ffmpeg_command(
        input_file, output_file, start, end, loop, speed_label, mirror, annotate
):
    filters = []

    # Trim section if start/end are given
    trim_v = f"[0:v]trim=start={start}:end={end},setpts=PTS-STARTPTS[v0];" if start is not None and end is not None else "[0:v]null[v0];"
    trim_a = f"[0:a]atrim=start={start}:end={end},asetpts=PTS-STARTPTS[a0];" if start is not None and end is not None else "[0:a]anull[a0];"
    filters.append(trim_v + trim_a)

    # Loop if requested
    if loop > 1:
        filters.append(f"[v0]loop={loop}:1,setpts=PTS-STARTPTS[vtmp];")
        a_concat_inputs = "".join([f"[a0]" for _ in range(loop)])
        filters.append(f"{a_concat_inputs}concat=n={loop}:v=0:a=1[a_tmp];")
        v_in = "[vtmp]"
        a_in = "[a_tmp]"
    else:
        v_in = "[v0]"
        a_in = "[a0]"

    # Apply speed adjustment
    speed_map = {
        "third": 3.0,
        "half": 2.0,
        "twothirds": 1.5,
        "full": 1.0,
        "1.1x": 1 / 1.1,
    }
    speed = speed_map.get(speed_label.lower(), 1.0)

    filters.append(f"{v_in}setpts={speed}*PTS[v1];")

    # Handle atempo safely
    atempo_chain = []
    atempo_target = 1.0 / speed
    while atempo_target < 0.5:
        atempo_chain.append("atempo=0.5")
        atempo_target /= 0.5
    while atempo_target > 2.0:
        atempo_chain.append("atempo=2.0")
        atempo_target /= 2.0
    atempo_chain.append(f"atempo={atempo_target:.4f}")
    filters.append(f"{a_in}{','.join(atempo_chain)}[a1];")

    v_final = "[v1]"
    a_final = "[a1]"

    # Mirror if requested
    if mirror:
        filters.append(f"{v_final}hflip[v2];")
        v_final = "[v2]"

    # Annotate if requested
    if annotate:
        basename = os.path.splitext(os.path.basename(input_file))[0]
        label = speed_label.upper()
        if mirror:
            label += " (MIRROR)"
        text = f"{basename}–{label}"
        safe_text = text.replace(":", "\\:").replace("'", "\\'")
        filters.append(
            f"{v_final}drawtext=text='{safe_text}':fontcolor=white@0.8:fontsize=36:box=1:boxcolor=black@0.4:boxborderw=5:x=10:y=20[vout];"
        )
        v_final = "[vout]"

    filter_complex = "".join(filters)

    ffmpeg_cmd = [
        "ffmpeg",
        "-y",
        "-nostdin",
        "-i",
        input_file,
        "-filter_complex",
        filter_complex,
        "-map",
        v_final,
        "-map",
        a_final,
        output_file,
        "-reset_timestamps",
        "1"
    ]

    return ffmpeg_cmd


def main():
    parser = argparse.ArgumentParser(
        description="Trim, loop, mirror, slow down, and optionally annotate dance practice videos."
    )
    parser.add_argument("input", help="Input video file")
    parser.add_argument("speed", help="Speed label: third, half, twothirds, full, 1.1x")
    parser.add_argument("output", help="Output video file")
    parser.add_argument("--loop-start", type=float, help="Loop start time in seconds")
    parser.add_argument("--loop-end", type=float, help="Loop end time in seconds")
    parser.add_argument("--loop-count", type=int, default=1, help="Number of loop repetitions")
    parser.add_argument("--mirror", action="store_true", help="Mirror the video horizontally")
    parser.add_argument("--annotate", action="store_true", help="Add filename and speed overlay")
    parser.add_argument("--cleanup", action="store_true", help="Remove temp files after processing")

    args = parser.parse_args()

    ffmpeg_cmd = build_ffmpeg_command(
        args.input,
        args.output,
        args.loop_start,
        args.loop_end,
        args.loop_count,
        args.speed,
        args.mirror,
        args.annotate,
    )

    print("▶️ Running:", " ".join(ffmpeg_cmd))
    subprocess.run(ffmpeg_cmd, check=False)

    # Cleanup temp files
    if args.cleanup:
        tmp_dir = tempfile.gettempdir()
        for f in os.listdir(tmp_dir):
            if f.startswith("tmp_ffmpeg"):
                try:
                    os.remove(os.path.join(tmp_dir, f))
                except Exception:
                    pass


if __name__ == "__main__":
    main()