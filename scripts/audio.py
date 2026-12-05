#!/usr/bin/env python3
"""
Connected Background Audio Engine for Asmbly Reels.

Produces calm, warm, copyright-free studio background music (or loads a curated
track from brand/audio/) and mixes it at EXACTLY 50% volume (default 0.50) so
music sits tastefully behind visuals without ever feeling loud.

Zero external Python dependencies (uses stdlib math/struct/wave + ffmpeg).
"""

from __future__ import annotations

import argparse
import math
import random
import struct
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
AUDIO_LIBRARY_DIR = PROJECT_ROOT / "brand" / "audio"

# Warm, calm editorial chord progressions (Hz) — Rhodes / felt-piano voicings
PROGRESSIONS = {
    "calm_rhodes": [
        # Fmaj9 -> Em7 -> Dm9 -> Cmaj9
        [174.61, 220.00, 261.63, 329.63, 392.00],
        [164.81, 196.00, 246.94, 293.66, 392.00],
        [146.83, 174.61, 220.00, 261.63, 329.63],
        [130.81, 164.81, 196.00, 246.94, 293.66],
    ],
    "bright_studio": [
        # Dmaj9 -> Bm7 -> Gmaj9 -> A6add9
        [146.83, 185.00, 220.00, 277.18, 329.63],
        [123.47, 146.83, 185.00, 220.00, 293.66],
        [196.00, 246.94, 293.66, 369.99, 440.00],
        [110.00, 164.81, 220.00, 277.18, 329.63],
    ],
}


def synthesize_editorial_bed(
    duration_sec: float,
    out_wav: Path,
    style: str = "calm_rhodes",
    sample_rate: int = 44100,
    seed: int = 42,
) -> Path:
    """Generate a warm, soft Rhodes-style ambient music bed with subtle pulse."""
    chords = PROGRESSIONS.get(style, PROGRESSIONS["calm_rhodes"])
    rng = random.Random(seed)
    n_samples = int(duration_sec * sample_rate)
    bar_sec = 3.0  # 1 chord every 3 seconds (~80 BPM feel)
    beat_sec = 0.75

    # Pre-build sample buffer
    samples = [0.0] * n_samples
    two_pi = 2.0 * math.pi

    for i in range(n_samples):
        t = i / sample_rate
        bar_idx = int(t // bar_sec) % len(chords)
        bar_t = t % bar_sec
        chord = chords[bar_idx]

        # Gentle electric-piano attack + warm exponential decay per chord
        attack = min(1.0, bar_t / 0.09)
        decay = math.exp(-bar_t * 0.52)
        env = attack * (0.28 + 0.72 * decay)

        # Subtle stereo-like tremolo LFO
        trem = 0.90 + 0.10 * math.sin(two_pi * 2.2 * t)

        val = 0.0
        for idx, freq in enumerate(chord):
            # Soft Rhodes timbre: fundamental + warm 2nd + whisper of 3rd harmonic
            w = 1.0 if idx < 3 else 0.72
            s1 = math.sin(two_pi * freq * t)
            s2 = 0.22 * math.sin(two_pi * freq * 2.0 * t) * math.exp(-bar_t * 1.4)
            s3 = 0.06 * math.sin(two_pi * freq * 3.0 * t) * math.exp(-bar_t * 3.2)
            val += w * (s1 + s2 + s3)

        # Sub-bass anchor (octave below root)
        root_sub = chord[0] * 0.5
        bass_env = min(1.0, bar_t / 0.06) * math.exp(-bar_t * 0.75)
        bass = 0.34 * math.sin(two_pi * root_sub * t) * bass_env

        # Soft muted lo-fi pulse on every beat (very gentle warm thump)
        beat_t = t % beat_sec
        kick_env = math.exp(-beat_t * 24.0) if beat_t < 0.14 else 0.0
        kick_freq = 56.0 + 48.0 * math.exp(-beat_t * 38.0)
        kick = 0.20 * math.sin(two_pi * kick_freq * beat_t) * kick_env

        # Subtle warm analog room air
        air = (rng.random() * 2.0 - 1.0) * 0.0028

        # Overall smooth fade-in (0.6s) and fade-out (1.6s)
        fade_in = min(1.0, t / 0.6)
        fade_out = min(1.0, max(0.0, (duration_sec - t) / 1.6))

        mix = ((val * 0.15 * env * trem) + bass + kick + air) * fade_in * fade_out
        samples[i] = max(-0.95, min(0.95, mix))

    out_wav.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        frames = bytearray()
        # Subtle Haas micro-widening between L and R
        delay = int(0.009 * sample_rate)
        for i in range(n_samples):
            l_val = samples[i]
            r_val = samples[i - delay] if i >= delay else samples[i]
            frames.extend(struct.pack("<hh", int(l_val * 32767), int(r_val * 32767)))
        wf.writeframes(bytes(frames))

    return out_wav


def find_library_track(seed_key: str = "") -> Path | None:
    if not AUDIO_LIBRARY_DIR.exists():
        return None
    tracks = sorted(
        p for p in AUDIO_LIBRARY_DIR.iterdir()
        if p.is_file() and p.suffix.lower() in (".mp3", ".wav", ".m4a", ".aac", ".ogg")
    )
    if not tracks:
        return None
    idx = sum(ord(ch) for ch in seed_key) % len(tracks) if seed_key else 0
    return tracks[idx]


def build_background_audio(
    duration_sec: float,
    out_m4a: Path,
    music_volume: float = 0.50,
    track_path: Path | None = None,
    style: str = "calm_rhodes",
    seed_key: str = "",
) -> dict:
    """
    Create final polished AAC background audio at exact `music_volume` (default 0.50 = 50%).
    Uses real Lo-Fi tracks from `brand/audio/` when present (rotating cleanly across tracks),
    falling back to synthesized Rhodes bed only if `brand/audio/` is empty.
    """
    music_volume = max(0.05, min(1.0, float(music_volume)))
    source_used = "synthesized:" + style
    is_real_track = False

    with tempfile.TemporaryDirectory() as td:
        tmp_dir = Path(td)
        if track_path and track_path.exists():
            src_audio = track_path
            source_used = str(track_path)
            is_real_track = True
        else:
            lib_track = find_library_track(seed_key=seed_key)
            if lib_track:
                src_audio = lib_track
                source_used = str(lib_track)
                is_real_track = True
            else:
                src_audio = synthesize_editorial_bed(duration_sec, tmp_dir / "bed.wav", style=style)

        fade_out_start = max(0.2, duration_sec - 1.5)
        if is_real_track:
            # Preserve real Pixabay Lo-Fi mastering: normalize to -16 LUFS, clean fades, exact 50% volume
            af = (
                f"atrim=0:{duration_sec:.3f},"
                f"asetpts=PTS-STARTPTS,"
                f"loudnorm=I=-16:TP=-2:LRA=11,"
                f"afade=t=in:st=0:d=0.6,"
                f"afade=t=out:st={fade_out_start:.3f}:d=1.5,"
                f"volume={music_volume:.3f}"
            )
        else:
            af = (
                f"atrim=0:{duration_sec:.3f},"
                f"asetpts=PTS-STARTPTS,"
                f"lowpass=f=4800,"
                f"aecho=0.8:0.88:42:0.22,"
                f"loudnorm=I=-16:TP=-2:LRA=11,"
                f"afade=t=in:st=0:d=0.6,"
                f"afade=t=out:st={fade_out_start:.3f}:d=1.5,"
                f"volume={music_volume:.3f}"
            )

        out_m4a.parent.mkdir(parents=True, exist_ok=True)
        cmd = [
            "ffmpeg",
            "-y",
            "-stream_loop",
            "-1",
            "-i",
            str(src_audio),
            "-t",
            f"{duration_sec:.3f}",
            "-af",
            af,
            "-ar",
            "48000",
            "-ac",
            "2",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            str(out_m4a),
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if proc.returncode != 0:
            raise RuntimeError(f"ffmpeg audio build failed: {proc.stderr[-600:]}")

    return {
        "audio_path": str(out_m4a),
        "duration_sec": duration_sec,
        "music_volume": music_volume,
        "music_volume_pct": int(round(music_volume * 100)),
        "source": source_used,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Build 50%-volume background audio track for Asmbly Reels.")
    parser.add_argument("--duration", type=float, default=12.0, help="Duration in seconds")
    parser.add_argument("--out", type=Path, required=True, help="Output .m4a path")
    parser.add_argument("--music-volume", type=float, default=0.50, help="Music volume 0.0-1.0 (default: 0.50 = 50%%)")
    parser.add_argument("--track", type=Path, default=None, help="Optional custom audio file")
    parser.add_argument("--style", choices=list(PROGRESSIONS.keys()), default="calm_rhodes")
    args = parser.parse_args()

    res = build_background_audio(
        duration_sec=args.duration,
        out_m4a=args.out,
        music_volume=args.music_volume,
        track_path=args.track,
        style=args.style,
    )
    import json
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
