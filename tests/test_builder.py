"""Standalone unit tests for the public corpus-de-cultura-y-lengua-qom repository.

Uses temporary directories and synthetic WAV/ZIP/JSONL/TSV fixtures so all
tests run cleanly with Python's standard library (`python -m unittest discover -s tests`).
"""

from __future__ import annotations

import csv
import io
import json
import sys
import tempfile
import unittest
import wave
import zipfile
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import export_to_16k  # noqa: E402
import setup_from_zenodo  # noqa: E402
import verify_mapping  # noqa: E402


def _write_silence_wav(path: Path, duration_sec: float = 0.5, sample_rate: int = 16000) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    n_frames = int(duration_sec * sample_rate)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(b"\x00\x00" * n_frames)


def _write_jsonl(path: Path, records: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as fh:
        for rec in records:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")


def _write_tsv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames, delimiter="\t")
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def _build_synthetic_zenodo_dir(dl_dir: Path) -> None:
    dl_dir.mkdir(parents=True, exist_ok=True)
    tmp_audio = dl_dir / "_tmp_audio"
    c1_wav = tmp_audio / "M-01_01-01_260101_120000_Tr1.wav"
    c2_wav = tmp_audio / "C2_001_F-01.wav"
    _write_silence_wav(c1_wav, duration_sec=0.5)
    _write_silence_wav(c2_wav, duration_sec=1.0)

    with zipfile.ZipFile(dl_dir / "corpus1_alta_audio_16k.zip", "w") as zf:
        zf.write(c1_wav, c1_wav.name)
    with zipfile.ZipFile(dl_dir / "corpus2_baja_audio_16k.zip", "w") as zf:
        zf.write(c2_wav, c2_wav.name)

    for p in (c1_wav, c2_wav):
        p.unlink()
    tmp_audio.rmdir()

    c1_rec = {
        "utterance_id": "M-01_01-01",
        "corpus": "corpus1_alta",
        "quality_tier": "clean",
        "quality_flags": [],
        "audio_path": "data/corpus1_alta/audio/M-01_01-01_260101_120000_Tr1.wav",
        "audio_tier": "16k",
        "sample_rate_hz": 16000,
        "duration_sec": 0.5,
        "speaker_code": "M-01",
        "gender": "M",
        "campaign": "Derqui 1",
        "speech_type": "spontaneous",
        "has_translation": True,
        "qom_text": "Na'a'q Qom",
        "es_text": "Día Qom",
    }
    c2_rec = {
        "utterance_id": "C2_001_F-01",
        "corpus": "corpus2_baja",
        "c2_id": 1,
        "quality_tier": "clean_unsegmented",
        "quality_flags": [],
        "audio_path": "data/corpus2_baja/audio/C2_001_F-01.wav",
        "audio_tier": "16k",
        "sample_rate_hz": 16000,
        "duration_sec": 1.0,
        "speaker_code": "F-01",
        "gender": "F",
        "age_group": "40-50",
        "dialect_variety": "dapigueml'ec",
        "origin": "Chaco",
        "residence": "Derqui, Buenos Aires",
        "speech_type": "conversational",
        "multi_speaker": False,
        "needs_segmentation": False,
        "has_translation": True,
        "qom_text": "Huo'o na qom",
        "es_text": "Hay gente Qom",
    }
    _write_jsonl(dl_dir / "corpus1_alta_mapping.jsonl", [c1_rec])
    _write_jsonl(dl_dir / "corpus2_baja_mapping.jsonl", [c2_rec])
    _write_tsv(dl_dir / "corpus1_alta_metadata.tsv", ["utterance_id", "speaker_code"], [{"utterance_id": "M-01_01-01", "speaker_code": "M-01"}])
    _write_tsv(dl_dir / "corpus2_baja_metadata.tsv", ["utterance_id", "speaker_code"], [{"utterance_id": "C2_001_F-01", "speaker_code": "F-01"}])
    _write_tsv(dl_dir / "speakers.tsv", ["speaker_code", "gender"], [{"speaker_code": "M-01", "gender": "M"}, {"speaker_code": "F-01", "gender": "F"}])

    lines = []
    for item in sorted(dl_dir.iterdir()):
        if item.is_file() and item.name != "SHA256SUMS.txt":
            lines.append(f"{setup_from_zenodo.sha256_file(item)}  {item.name}")
    (dl_dir / "SHA256SUMS.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


class TestBuilderStandalone(unittest.TestCase):
    def test_unpack_and_verify_end_to_end(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            dl_dir = tmp_path / "download"
            out_dir = tmp_path / "workspace"
            _build_synthetic_zenodo_dir(dl_dir)

            stats = setup_from_zenodo.unpack_deposit(dl_dir, out_dir)
            self.assertEqual(stats["corpus1_audio_files"], 1)
            self.assertEqual(stats["corpus2_audio_files"], 1)
            self.assertEqual(stats["metadata_files_copied"], 5)
            self.assertFalse((out_dir / "data/reference_docs").exists())

            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = verify_mapping.main(["--root", str(out_dir)])
            self.assertEqual(rc, 0)
            out_text = buf.getvalue()
            self.assertIn("Corpus 1 (alta calidad): 1 items", out_text)
            self.assertIn("Corpus 2 (baja calidad): 1 items", out_text)
            self.assertIn("Verification status: OK (0 errors)", out_text)

    def test_checksum_mismatch_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            dl_dir = tmp_path / "download"
            out_dir = tmp_path / "workspace"
            _build_synthetic_zenodo_dir(dl_dir)
            (dl_dir / "speakers.tsv").write_text("speaker_code\tgender\nTAMPERED\tM\n", encoding="utf-8")

            with self.assertRaises(ValueError):
                setup_from_zenodo.unpack_deposit(dl_dir, out_dir)

    def test_zip_slip_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            bad_zip = tmp_path / "bad.zip"
            with zipfile.ZipFile(bad_zip, "w") as zf:
                zf.writestr("../../evil.txt", "nope")
            with self.assertRaises(ValueError):
                setup_from_zenodo.safe_extract_zip(bad_zip, tmp_path / "dest")

    def test_verify_detects_missing_audio_and_empty_qom(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            dl_dir = tmp_path / "download"
            out_dir = tmp_path / "workspace"
            _build_synthetic_zenodo_dir(dl_dir)
            setup_from_zenodo.unpack_deposit(dl_dir, out_dir)

            # Break audio path & empty qom_text
            (out_dir / "data/corpus1_alta/audio/M-01_01-01_260101_120000_Tr1.wav").unlink()
            c2_map = out_dir / "data/corpus2_baja/mapping.jsonl"
            rec = json.loads(c2_map.read_text(encoding="utf-8").splitlines()[0])
            rec["qom_text"] = "   "
            _write_jsonl(c2_map, [rec])

            summary = verify_mapping.verify_all(out_dir)
            self.assertEqual(len(summary["errors"]), 2)

    def test_export_to_16k_dry_run_and_pcm_check(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            in_dir = tmp_path / "raw_in"
            out_dir = tmp_path / "wav_out"
            wav = in_dir / "sample.wav"
            _write_silence_wav(wav, duration_sec=0.25)
            export_to_16k.ensure_standard_pcm_wav(wav)

            rc = export_to_16k.main(["--input-dir", str(in_dir), "--output-dir", str(out_dir), "--dry-run"])
            self.assertEqual(rc, 0)


if __name__ == "__main__":
    unittest.main()
