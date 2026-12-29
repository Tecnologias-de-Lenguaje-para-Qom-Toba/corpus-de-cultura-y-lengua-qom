"""Optional helper to convert raw or mixed-format audio files to 16 kHz / 16-bit / mono PCM WAV.

Supports ffmpeg (Linux/macOS/Windows) or macOS afconvert as a fallback, and
normalizes WAVE_FORMAT_EXTENSIBLE (0xFFFE) headers to standard PCM (0x0001)
so Python's built-in `wave` module can always read the output.
"""

from __future__ import annotations

import argparse
import shutil
import struct
import subprocess
import sys
import wave
from pathlib import Path

SUPPORTED_EXTENSIONS = frozenset({".wav", ".flac", ".mp3", ".opus", ".m4a", ".mp4", ".ogg", ".aac"})


def ensure_standard_pcm_wav(path: Path, sample_rate: int = 16000, channels: int = 1, sampwidth: int = 2) -> None:
    """Rewrite WAVE_FORMAT_EXTENSIBLE (0xFFFE) headers as standard PCM (0x0001) if needed."""
    try:
        with wave.open(str(path), "rb"):
            return
    except wave.Error:
        pass

    data = path.read_bytes()
    if len(data) < 44 or data[:4] != b"RIFF" or data[8:12] != b"WAVE":
        raise ValueError(f"Not a valid WAV container: {path}")

    pos = 12
    pcm_frames: bytes | None = None
    while pos + 8 <= len(data):
        chunk_id = data[pos : pos + 4]
        chunk_size = struct.unpack_from("<I", data, pos + 4)[0]
        if chunk_id == b"data":
            pcm_frames = data[pos + 8 : pos + 8 + chunk_size]
            break
        pos += 8 + chunk_size + (chunk_size % 2)

    if pcm_frames is None:
        raise ValueError(f"Missing data chunk in WAV: {path}")

    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(channels)
        wf.setsampwidth(sampwidth)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm_frames)


def detect_converter() -> str | None:
    """Return 'ffmpeg' or 'afconvert' if available on PATH, else None."""
    if shutil.which("ffmpeg"):
        return "ffmpeg"
    if sys.platform == "darwin" and shutil.which("afconvert"):
        return "afconvert"
    return None


def convert_file_to_16k(src: Path, dst: Path, converter: str | None = None, overwrite: bool = False) -> Path:
    """Convert a single audio file to 16 kHz / 16-bit / mono standard PCM WAV."""
    if dst.exists() and not overwrite:
        return dst

    backend = converter or detect_converter()
    if backend is None:
        raise RuntimeError("Neither ffmpeg nor macOS afconvert was found on PATH.")

    dst.parent.mkdir(parents=True, exist_ok=True)
    if backend == "ffmpeg":
        cmd = [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(src),
            "-ac", "1", "-ar", "16000", "-sample_fmt", "s16",
            "-f", "wav", str(dst),
        ]
    elif backend == "afconvert":
        cmd = [
            "afconvert", "-f", "WAVE", "-d", "LEI16@16000", "-c", "1",
            str(src), str(dst),
        ]
    else:
        raise ValueError(f"Unsupported converter backend: {backend}")

    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"{backend} failed on {src}: {proc.stderr.strip()}")

    ensure_standard_pcm_wav(dst)
    return dst


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Convert raw or mixed-format audio files to 16 kHz / 16-bit / mono PCM WAV."
    )
    parser.add_argument("--input-dir", type=Path, required=True, help="Directory with source audio files.")
    parser.add_argument("--output-dir", type=Path, required=True, help="Output directory for 16 kHz WAVs.")
    parser.add_argument("--overwrite", action="store_true", help="Overwrite existing output WAVs.")
    parser.add_argument("--dry-run", action="store_true", help="List planned conversions without writing files.")
    args = parser.parse_args(argv)

    if not args.input_dir.is_dir():
        print(f"ERROR: Input directory not found: {args.input_dir}", file=sys.stderr)
        return 1

    files = sorted(p for p in args.input_dir.rglob("*") if p.is_file() and p.suffix.lower() in SUPPORTED_EXTENSIONS)
    if not files:
        print(f"No supported audio files found under {args.input_dir}")
        return 0

    converter = None if args.dry_run else detect_converter()
    if not args.dry_run and converter is None:
        print("ERROR: Neither ffmpeg nor macOS afconvert found on PATH.", file=sys.stderr)
        return 1

    converted = 0
    for src in files:
        rel = src.relative_to(args.input_dir).with_suffix(".wav")
        dst = args.output_dir / rel
        if args.dry_run:
            print(f"[dry-run] {src} -> {dst}")
        else:
            convert_file_to_16k(src, dst, converter=converter, overwrite=args.overwrite)
        converted += 1

    print(f"{'Planned' if args.dry_run else 'Converted'} {converted} audio file(s) -> {args.output_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
