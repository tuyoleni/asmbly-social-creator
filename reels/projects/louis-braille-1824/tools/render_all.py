import os
import sys
import subprocess
import math

PROJ = "/home/antigravity/asmbly-social-creator/reels/projects/louis-braille-1824"
CHUNK_DIR = os.path.join(PROJ, "out", "chunks")
os.makedirs(CHUNK_DIR, exist_ok=True)

TOTAL_F15 = 947  # 0..946 matching Root.tsx Math.round(63.15 * 15)
CHUNK_SIZE = 90
MAX_CHUNKS = int(sys.argv[1]) if len(sys.argv) > 1 else 2

BUNDLE = os.path.join(PROJ, "out", "bundle")
if not os.path.exists(os.path.join(BUNDLE, "index.html")):
    print("Bundling once...", flush=True)
    subprocess.run(["npx", "remotion", "bundle", "src/index.ts", f"--out-dir={BUNDLE}"], cwd=PROJ, check=True)

chunk_files = []
rendered_now = 0
all_done = True

for start in range(0, TOTAL_F15, CHUNK_SIZE):
    end = min(TOTAL_F15 - 1, start + CHUNK_SIZE - 1)
    out_mp4 = os.path.join(CHUNK_DIR, f"chunk_{start:04d}_{end:04d}.mp4")
    tmp_mp4 = os.path.join(CHUNK_DIR, f"chunk_{start:04d}_{end:04d}.tmp.mp4")
    chunk_files.append(out_mp4)
    if os.path.exists(out_mp4) and os.path.getsize(out_mp4) > 100_000:
        print(f"OK existing {os.path.basename(out_mp4)}", flush=True)
        continue
    if rendered_now >= MAX_CHUNKS:
        all_done = False
        continue
    print(f"=== Rendering Film15 frames {start}-{end} / {TOTAL_F15 - 1} ===", flush=True)
    subprocess.run([
        "npx", "remotion", "render", BUNDLE, "Film15", tmp_mp4,
        f"--frames={start}-{end}",
        "--gl=swangle",
        "--crf=15",
        "--concurrency=2",
        "--image-format=jpeg",
        "--jpeg-quality=95",
        '--props={"noAudio":true}',
    ], cwd=PROJ, check=True)
    os.replace(tmp_mp4, out_mp4)
    rendered_now += 1

if not all_done:
    done_cnt = sum(1 for cf in chunk_files if os.path.exists(cf) and os.path.getsize(cf) > 100_000)
    print(f"BATCH DONE: {done_cnt}/{len(chunk_files)} chunks complete.", flush=True)
    sys.exit(0)

clist = os.path.join(CHUNK_DIR, "concat.txt")
with open(clist, "w") as f:
    for cf in chunk_files:
        f.write(f"file '{cf}'\n")

raw_15 = os.path.join(PROJ, "out", "video_15fps.mp4")
subprocess.run([
    "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", clist,
    "-c", "copy", raw_15
], check=True)

final_mp4 = os.path.join(PROJ, "out", "Louis_Braille_1824_World_Braille_Day_v2.mp4")
mix_wav = os.path.join(PROJ, "public", "mix.wav")

subprocess.run([
    "ffmpeg", "-y", "-i", raw_15, "-i", mix_wav,
    "-map", "0:v:0", "-map", "1:a:0",
    "-vf", "fps=30",
    "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
    "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
    "-movflags", "+faststart", "-shortest",
    final_mp4
], check=True)

print("SUCCESS! Final MP4:", final_mp4, flush=True)
