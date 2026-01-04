#!/data/data/com.termux/files/usr/bin/bash
# dance_orchestration.sh
# Automates dance video trimming, looping, and multi-speed generation

set -e

if [ $# -lt 3 ]; then
    echo "Usage: $0 <input_video> <start_seconds> <end_seconds> [loop_count]"
    echo "Example: ./dance_orchestration.sh bwood1/bwood1.mp4 35 95 3"
    exit 1
fi

INPUT="$1"
START="$2"
END="$3"
LOOP_COUNT="${4:-1}"

# Extract base directory and filename safely
DIRNAME=$(dirname "$INPUT")
BASENAME=$(basename "$INPUT")
NAME="${BASENAME%.*}"

# Define output folder (same as input directory)
OUTDIR="$DIRNAME"

# Speeds to generate
declare -A SPEEDS=(
    ["third"]="third"
    ["half"]="half"
    ["twothirds"]="twothirds"
    ["full"]="full"
)

# Generate all versions
for SPEED in "${!SPEEDS[@]}"; do
    OUTFILE="$OUTDIR/${NAME}_${START}-${END}x${LOOP_COUNT}_${SPEED}.mp4"
    echo "🎬 Generating $SPEED speed version -> $OUTFILE"
    python3 dance_prep.py "$INPUT" "$SPEED" "$OUTFILE" \
        --loop-start "$START" --loop-end "$END" --loop-count "$LOOP_COUNT" \
        --annotate --cleanup
done

echo "✅ All versions generated in $OUTDIR"