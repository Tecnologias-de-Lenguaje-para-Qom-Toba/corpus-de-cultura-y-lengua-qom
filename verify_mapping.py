"""Verify audio-to-text mappings and print corpus duration breakdowns.

Checks:
  1. Required mapping JSONL and metadata TSV files exist under <root>/data/.
  2. Every `audio_path` resolves to an existing non-empty file on disk.
  3. Every `.wav` file has a readable PCM WAV header with > 0 frames.
  4. Every record has a non-empty Qom transcript (`qom_text`),
     unique `utterance_id`, and valid anonymized `speaker_code` (`M-XX` / `F-XX`).
  5. Prints exact per-corpus, quality_tier, speech_type, and speaker_code hours.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import struct
import sys
import wave
from collections import defaultdict
from pathlib import Path

ANON_SPEAKER_RE = re.compile(r"^[MF]-\d{2}$")


def load_jsonl(path: Path) -> list[dict]:
    """Load non-empty JSON lines from path."""
    records: list[dict] = []
    with path.open("r", encoding="utf-8") as fh:
        for line_no, raw in enumerate(fh, start=1):
            line = raw.strip()
            if not line:
                continue
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid JSON at {path}:{line_no}: {exc}") from exc
    return records


def load_tsv(path: Path) -> list[dict[str, str]]:
    """Load TSV rows as dicts."""
    with path.open("r", encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def _read_wav_duration_fallback(audio_file: Path) -> float:
    """Parse RIFF/WAVE fmt+data chunks directly when wave.open rejects 0xFFFE/float formats."""
    with audio_file.open("rb") as fh:
        header = fh.read(12)
        if len(header) < 12 or header[:4] != b"RIFF" or header[8:12] != b"WAVE":
            raise ValueError(f"Invalid WAV container: {audio_file}")
        sr = ch = block_align = 0
        data_bytes = 0
        while True:
            chunk_hdr = fh.read(8)
            if len(chunk_hdr) < 8:
                break
            cid = chunk_hdr[:4]
            csize = struct.unpack("<I", chunk_hdr[4:8])[0]
            if cid == b"fmt ":
                fmt = fh.read(csize)
                if len(fmt) < 16:
                    raise ValueError(f"Truncated fmt chunk in {audio_file}")
                _, ch, sr, _, block_align, _ = struct.unpack_from("<HHIIHH", fmt, 0)
                if csize % 2:
                    fh.seek(1, 1)
            elif cid == b"data":
                data_bytes = csize
                break
            else:
                fh.seek(csize + (csize % 2), 1)
    if sr <= 0 or ch <= 0 or block_align <= 0 or data_bytes <= 0:
        raise ValueError(f"Invalid WAV chunks in {audio_file}")
    frames = data_bytes / block_align
    return frames / sr


def _check_audio_file(audio_file: Path) -> float | None:
    """Validate audio file exists, is non-empty, and return WAV duration if .wav."""
    if not audio_file.is_file():
        raise FileNotFoundError(f"Missing audio file: {audio_file}")
    if audio_file.stat().st_size == 0:
        raise ValueError(f"Empty audio file (0 bytes): {audio_file}")
    if audio_file.suffix.lower() == ".wav":
        try:
            with wave.open(str(audio_file), "rb") as wf:
                sr = wf.getframerate()
                frames = wf.getnframes()
                ch = wf.getnchannels()
                if sr <= 0 or frames <= 0 or ch <= 0:
                    raise ValueError(f"Invalid WAV header ({sr} Hz, {ch} ch, {frames} frames): {audio_file}")
                return frames / sr
        except wave.Error:
            return _read_wav_duration_fallback(audio_file)
    return None


def verify_corpus(root: Path, corpus_name: str) -> dict:
    """Verify a single unpacked corpus (`corpus1_alta` or `corpus2_baja`) and summarize stats."""
    corpus_dir = root / "data" / corpus_name
    mapping_path = corpus_dir / "mapping.jsonl"
    metadata_path = corpus_dir / "metadata.tsv"

    if not mapping_path.is_file():
        raise FileNotFoundError(f"Missing mapping file: {mapping_path}")
    records = load_jsonl(mapping_path)
    if not records:
        raise ValueError(f"Empty mapping file: {mapping_path}")

    errors: list[str] = []
    if metadata_path.is_file():
        tsv_rows = load_tsv(metadata_path)
        if len(tsv_rows) != len(records):
            errors.append(
                f"{corpus_name}: metadata.tsv has {len(tsv_rows)} rows != {len(records)} records in mapping.jsonl"
            )
    else:
        errors.append(f"{corpus_name}: missing metadata.tsv at {metadata_path}")

    seen_ids: set[str] = set()
    by_tier: dict[str, list] = defaultdict(lambda: [0, 0.0])
    by_speech_type: dict[str, list] = defaultdict(lambda: [0, 0.0])
    by_speaker: dict[str, list] = defaultdict(lambda: [0, 0.0])
    total_sec = 0.0

    for idx, rec in enumerate(records, start=1):
        uid = rec.get("utterance_id") or f"<row {idx}>"
        if uid in seen_ids:
            errors.append(f"{corpus_name}: duplicate utterance_id {uid}")
        seen_ids.add(uid)

        spk = rec.get("speaker_code") or ""
        if not ANON_SPEAKER_RE.match(spk):
            errors.append(f"{corpus_name} ({uid}): invalid or non-anonymized speaker_code {spk!r}")

        qom_text = (rec.get("qom_text") or "").strip()
        if not qom_text:
            errors.append(f"{corpus_name} ({uid}): empty qom_text")

        rel_audio = rec.get("audio_path") or ""
        if not rel_audio:
            errors.append(f"{corpus_name} ({uid}): empty audio_path")
            continue

        audio_file = (root / rel_audio).resolve()
        try:
            wav_dur = _check_audio_file(audio_file)
        except Exception as exc:
            errors.append(f"{corpus_name} ({uid}): {exc}")
            continue

        dur = float(rec.get("duration_sec") or 0.0)
        if dur <= 0.0 and wav_dur is not None:
            dur = wav_dur
        if dur <= 0.0:
            errors.append(f"{corpus_name} ({uid}): non-positive duration_sec {dur}")
        if wav_dur is not None and abs(wav_dur - dur) > 0.25:
            errors.append(
                f"{corpus_name} ({uid}): WAV header duration ({wav_dur:.3f}s) differs from duration_sec ({dur:.3f}s)"
            )

        tier = rec.get("quality_tier") or "unknown"
        stype = rec.get("speech_type") or "unknown"
        total_sec += dur
        by_tier[tier][0] += 1
        by_tier[tier][1] += dur
        by_speech_type[stype][0] += 1
        by_speech_type[stype][1] += dur
        by_speaker[spk][0] += 1
        by_speaker[spk][1] += dur

    return {
        "corpus": corpus_name,
        "count": len(records),
        "duration_sec": round(total_sec, 3),
        "duration_hours": total_sec / 3600.0,
        "by_tier": dict(sorted(by_tier.items())),
        "by_speech_type": dict(sorted(by_speech_type.items())),
        "by_speaker": dict(sorted(by_speaker.items())),
        "errors": errors,
    }


def verify_all(root: Path) -> dict:
    """Verify both Corpus 1 (alta calidad) and Corpus 2 (baja calidad) under root."""
    root_res = root.resolve()
    c1 = verify_corpus(root_res, "corpus1_alta")
    c2 = verify_corpus(root_res, "corpus2_baja")

    speakers_tsv = root_res / "data" / "speakers.tsv"
    extra_errors: list[str] = []
    if not speakers_tsv.is_file():
        extra_errors.append(f"Missing speakers.tsv at {speakers_tsv}")
    else:
        spk_rows = load_tsv(speakers_tsv)
        for row in spk_rows:
            sc = row.get("speaker_code", "")
            if not ANON_SPEAKER_RE.match(sc):
                extra_errors.append(f"Invalid speaker_code in speakers.tsv: {sc!r}")

    all_errors = c1["errors"] + c2["errors"] + extra_errors
    total_count = c1["count"] + c2["count"]
    total_sec = c1["duration_sec"] + c2["duration_sec"]
    return {
        "corpus1_alta": c1,
        "corpus2_baja": c2,
        "total_count": total_count,
        "total_duration_sec": round(total_sec, 3),
        "total_duration_hours": total_sec / 3600.0,
        "errors": all_errors,
    }


def format_report(summary: dict) -> str:
    """Format a human-readable verification report."""
    lines: list[str] = []
    for key, label in [
        ("corpus1_alta", "Corpus 1 (alta calidad)"),
        ("corpus2_baja", "Corpus 2 (baja calidad)"),
    ]:
        c = summary[key]
        lines.append(
            f"{label}: {c['count']} items | {c['duration_hours']:.4f} h ({c['duration_hours']:.2f} h) | {c['duration_sec']:.3f} s"
        )
        lines.append("  By quality_tier:")
        for k, (n, sec) in c["by_tier"].items():
            lines.append(f"    - {k:<20} {n:>4} items  {sec/3600:>7.4f} h ({sec/3600:.2f} h)")
        lines.append("  By speech_type:")
        for k, (n, sec) in c["by_speech_type"].items():
            lines.append(f"    - {k:<20} {n:>4} items  {sec/3600:>7.4f} h ({sec/3600:.2f} h)")
        lines.append("  By speaker_code:")
        for k, (n, sec) in c["by_speaker"].items():
            lines.append(f"    - {k:<20} {n:>4} items  {sec/3600:>7.4f} h ({sec/3600:.2f} h)")

    lines.append(
        f"Combined total: {summary['total_count']} items | "
        f"{summary['total_duration_hours']:.4f} h ({summary['total_duration_hours']:.2f} h)"
    )
    if summary["errors"]:
        lines.append(f"ERRORS ({len(summary['errors'])}):")
        for err in summary["errors"]:
            lines.append(f"  * {err}")
    else:
        lines.append("Verification status: OK (0 errors)")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Verify audio-text mapping integrity and print corpus statistics."
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=Path("."),
        help="Workspace root containing data/corpus1_alta/ and data/corpus2_baja/ (default: .).",
    )
    args = parser.parse_args(argv)

    try:
        summary = verify_all(args.root)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    print(format_report(summary))
    return 1 if summary["errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
