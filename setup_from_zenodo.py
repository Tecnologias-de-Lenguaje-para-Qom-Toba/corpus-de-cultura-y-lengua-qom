"""Unpack and verify a downloaded Zenodo v1 audio-text mapping deposit.

Expected Zenodo files in ``--download-dir``:
  - corpus1_alta_audio_*.zip       -> data/corpus1_alta/audio/
  - corpus2_baja_audio_*.zip       -> data/corpus2_baja/audio/
  - corpus1_alta_mapping.jsonl     -> data/corpus1_alta/mapping.jsonl
  - corpus1_alta_metadata.tsv      -> data/corpus1_alta/metadata.tsv
  - corpus2_baja_mapping.jsonl     -> data/corpus2_baja/mapping.jsonl
  - corpus2_baja_metadata.tsv      -> data/corpus2_baja/metadata.tsv
  - speakers.tsv                   -> data/speakers.tsv
  - SHA256SUMS.txt                 -> validated before unpacking (unless --skip-checksums)
"""

from __future__ import annotations

import argparse
import hashlib
import shutil
import sys
import zipfile
from pathlib import Path

REQUIRED_METADATA_MAP = {
    "corpus1_alta_mapping.jsonl": Path("data/corpus1_alta/mapping.jsonl"),
    "corpus1_alta_metadata.tsv": Path("data/corpus1_alta/metadata.tsv"),
    "corpus2_baja_mapping.jsonl": Path("data/corpus2_baja/mapping.jsonl"),
    "corpus2_baja_metadata.tsv": Path("data/corpus2_baja/metadata.tsv"),
    "speakers.tsv": Path("data/speakers.tsv"),
}


def sha256_file(path: Path) -> str:
    """Compute hex SHA-256 digest of a file in streaming chunks."""
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_checksums(checksums_path: Path) -> dict[str, str]:
    """Parse standard sha256sum lines (`<hex>  <filename>`)."""
    expected: dict[str, str] = {}
    for line_no, raw in enumerate(checksums_path.read_text(encoding="utf-8").splitlines(), start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split(None, 1)
        if len(parts) != 2:
            raise ValueError(f"Malformed checksum line {line_no} in {checksums_path}: {raw!r}")
        digest, fname = parts[0].lower(), parts[1].strip().lstrip("*")
        expected[fname] = digest
    return expected


def verify_checksums(download_dir: Path, checksums_path: Path) -> list[str]:
    """Verify all files listed in SHA256SUMS.txt exist and match their digests."""
    expected = parse_checksums(checksums_path)
    errors: list[str] = []
    for fname, exp_hex in sorted(expected.items()):
        target = download_dir / fname
        if not target.is_file():
            errors.append(f"Missing file listed in SHA256SUMS.txt: {fname}")
            continue
        actual = sha256_file(target)
        if actual != exp_hex:
            errors.append(f"Checksum mismatch for {fname}: expected {exp_hex}, got {actual}")
    return errors


def safe_extract_zip(zip_path: Path, dest_dir: Path) -> int:
    """Extract zip members into dest_dir while rejecting path traversal."""
    dest_root = dest_dir.resolve()
    dest_root.mkdir(parents=True, exist_ok=True)
    extracted = 0
    with zipfile.ZipFile(zip_path, "r") as zf:
        for member in zf.infolist():
            if member.is_dir():
                continue
            member_path = Path(member.filename)
            if member_path.is_absolute() or ".." in member_path.parts:
                raise ValueError(f"Unsafe zip member path in {zip_path.name}: {member.filename!r}")
            target = (dest_root / member_path).resolve()
            if dest_root not in target.parents and target != dest_root:
                raise ValueError(f"Zip member escapes destination in {zip_path.name}: {member.filename!r}")
            target.parent.mkdir(parents=True, exist_ok=True)
            with zf.open(member, "r") as src_f, target.open("wb") as dst_f:
                shutil.copyfileobj(src_f, dst_f)
            extracted += 1
    return extracted


def _classify_audio_zip(zip_path: Path) -> Path | None:
    name = zip_path.name
    if name.startswith("corpus1_"):
        return Path("data/corpus1_alta/audio")
    if name.startswith("corpus2_"):
        return Path("data/corpus2_baja/audio")
    return None


def unpack_deposit(
    download_dir: Path,
    output_dir: Path,
    skip_checksums: bool = False,
) -> dict[str, int]:
    """Verify checksums (when present) and unpack the Zenodo deposit into output_dir."""
    src = download_dir.resolve()
    out = output_dir.resolve()

    if not src.is_dir():
        raise FileNotFoundError(f"Download directory does not exist: {src}")

    checksums_path = src / "SHA256SUMS.txt"
    if not skip_checksums:
        if not checksums_path.is_file():
            raise FileNotFoundError(
                f"SHA256SUMS.txt not found in {src}. Pass --skip-checksums to unpack without verification."
            )
        errors = verify_checksums(src, checksums_path)
        if errors:
            raise ValueError("Checksum verification failed:\n  - " + "\n  - ".join(errors))

    c1_audio_count = 0
    c2_audio_count = 0
    zips = sorted(src.glob("*.zip"))
    if not zips:
        raise FileNotFoundError(f"No .zip archives found in {src}")

    for zip_path in zips:
        rel_dest = _classify_audio_zip(zip_path)
        if rel_dest is None:
            continue
        count = safe_extract_zip(zip_path, out / rel_dest)
        if rel_dest.parts[1] == "corpus1_alta":
            c1_audio_count += count
        else:
            c2_audio_count += count

    if c1_audio_count == 0:
        raise FileNotFoundError(f"No Corpus 1 audio files unpacked from {src}")
    if c2_audio_count == 0:
        raise FileNotFoundError(f"No Corpus 2 audio files unpacked from {src}")

    copied = 0
    for src_name, rel_dest in REQUIRED_METADATA_MAP.items():
        src_file = src / src_name
        if not src_file.is_file():
            raise FileNotFoundError(f"Missing required metadata file in {src}: {src_name}")
        dest_file = out / rel_dest
        dest_file.parent.mkdir(parents=True, exist_ok=True)
        if src_file.resolve() != dest_file.resolve():
            shutil.copy2(src_file, dest_file)
        copied += 1

    return {
        "corpus1_audio_files": c1_audio_count,
        "corpus2_audio_files": c2_audio_count,
        "metadata_files_copied": copied,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Unpack and validate the Corpus de cultura y lengua qom v1 Zenodo mapping deposit."
    )
    parser.add_argument(
        "--download-dir",
        type=Path,
        default=Path("."),
        help="Directory containing the downloaded Zenodo files (default: current directory).",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("."),
        help="Target workspace directory where data/ will be created (default: current directory).",
    )
    parser.add_argument(
        "--skip-checksums",
        action="store_true",
        help="Skip SHA256SUMS.txt validation before unpacking.",
    )
    args = parser.parse_args(argv)

    try:
        stats = unpack_deposit(
            download_dir=args.download_dir,
            output_dir=args.output_dir,
            skip_checksums=args.skip_checksums,
        )
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    print(f"Unpacked Zenodo v1 mapping release into: {args.output_dir.resolve() / 'data'}")
    print(f"  Corpus 1 audio files : {stats['corpus1_audio_files']}")
    print(f"  Corpus 2 audio files : {stats['corpus2_audio_files']}")
    print(f"  Metadata files copied: {stats['metadata_files_copied']}")
    print("Next step: python verify_mapping.py --root", str(args.output_dir))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
