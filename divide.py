import subprocess
import sys
from pathlib import Path
import json

# ================== CONFIGURE THIS ==================
FFMPEG_PATH = r"C:\ffmpeg\bin\ffmpeg.exe"
FFPROBE_PATH = r"C:\ffmpeg\bin\ffprobe.exe"
# ====================================================

def get_video_duration(video_path: str) -> float:
    cmd = [
        FFPROBE_PATH, '-v', 'quiet', '-print_format', 'json',
        '-show_format', video_path
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise Exception(f"ffprobe failed: {result.stderr}")
    data = json.loads(result.stdout)
    return float(data['format']['duration'])

def parse_timestamp(ts: str) -> float:
    """Accepts seconds (90.5) or HH:MM:SS / MM:SS format"""
    ts = ts.strip()
    parts = ts.split(":")
    if len(parts) == 1:
        return float(parts[0])
    elif len(parts) == 2:
        return int(parts[0]) * 60 + float(parts[1])
    elif len(parts) == 3:
        return int(parts[0]) * 3600 + int(parts[1]) * 60 + float(parts[2])
    else:
        raise ValueError(f"Invalid timestamp format: '{ts}'")

def split_video(input_path: str, num_parts: int = None, cut_points: list = None, output_dir: str = "split_parts"):
    input_path = Path(input_path)
    output_dir = Path(output_dir)
    output_dir.mkdir(exist_ok=True)

    if not input_path.exists():
        print(f"❌ Error: Video '{input_path}' not found!")
        return

    try:
        total_duration = get_video_duration(str(input_path))
    except Exception as e:
        print(f"❌ Error: {e}")
        return

    # --- Determine cut points ---
    if cut_points is not None:
        # Convert timestamps to seconds and validate
        cut_seconds = []
        for ts in cut_points:
            t = parse_timestamp(str(ts))
            if not (0 < t < total_duration):
                print(f"❌ Cut point '{ts}' ({t}s) is out of range (video is {total_duration:.2f}s)")
                return
            cut_seconds.append(t)
        cut_seconds = sorted(set(cut_seconds))
        num_parts = len(cut_seconds) + 1
    elif num_parts is not None:
        part_duration = total_duration / num_parts
        cut_seconds = [round(i * part_duration, 6) for i in range(1, num_parts)]
    else:
        print("❌ Provide either num_parts or cut_points.")
        return

    print(f"📹 Video duration: {total_duration:.2f}s")
    print(f"✂️  Cut points (seconds): {[round(t, 2) for t in cut_seconds]}")
    print(f"🔪 Splitting into {num_parts} parts\n")

    segment_times = ",".join(str(t) for t in cut_seconds)
    output_pattern = str(output_dir / f"{input_path.stem}_part%02d.mp4")

    cmd = [
        FFMPEG_PATH, '-y',
        '-i', str(input_path),
        '-c', 'copy',
        '-f', 'segment',
        '-segment_times', segment_times,
        '-reset_timestamps', '1',
        '-map', '0',
        output_pattern
    ]

    print("⏳ Splitting video...")
    result = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)

    if result.returncode != 0:
        print(f"❌ FFmpeg error:\n{result.stderr}")
        return

    print(f"✅ Done! All parts saved in: **{output_dir}**")


if __name__ == "__main__":
    args = sys.argv[1:]

    if len(args) < 2:
        print("Usage:")
        print("  Equal parts:   python divide.py video.mp4 4")
        print("  Custom cuts:   python divide.py video.mp4 --cuts 00:30 01:45 03:00")
        sys.exit(1)

    video_file = args[0]

    if args[1] == "--cuts":
        # Custom cut points
        if len(args) < 3:
            print("❌ Provide at least one cut point after --cuts")
            sys.exit(1)
        cuts = args[2:]
        split_video(video_file, cut_points=cuts)
    else:
        # Equal parts
        split_video(video_file, num_parts=int(args[1]))