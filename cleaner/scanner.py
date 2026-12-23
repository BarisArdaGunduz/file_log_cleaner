from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Iterable, List, Optional


@dataclass
class MatchedFile:
    path: str
    size_bytes: int
    modified_at: str
    deleted: bool = False
    error: Optional[str] = None

    def to_dict(self) -> dict:
        return asdict(self)


def normalize_extensions(extensions: Iterable[str] | None) -> set[str]:
    if not extensions:
        return set()
    normalized: set[str] = set()
    for ext in extensions:
        cleaned = ext.strip().lower()
        if not cleaned:
            continue
        if not cleaned.startswith("."):
            cleaned = f".{cleaned}"
        normalized.add(cleaned)
    return normalized


def find_matching_files(
    target_dir: Path,
    extensions: Iterable[str] | None = None,
    min_age_days: int | None = None,
    only_empty: bool = False,
    recursive: bool = False,
) -> List[MatchedFile]:
    if not target_dir.exists() or not target_dir.is_dir():
        raise FileNotFoundError(f"Geçerli bir klasör bulunamadı: {target_dir}")

    ext_set = normalize_extensions(extensions)
    cutoff_time: datetime | None = None
    if min_age_days is not None:
        if min_age_days < 0:
            raise ValueError("min_age_days negatif olamaz.")
        cutoff_time = datetime.now(timezone.utc) - timedelta(days=min_age_days)

    entries = target_dir.rglob("*") if recursive else target_dir.iterdir()
    matched: List[MatchedFile] = []

    for entry in entries:
        if not entry.is_file():
            continue

        if ext_set and entry.suffix.lower() not in ext_set:
            continue

        stat = entry.stat()
        size_bytes = stat.st_size
        modified_dt = datetime.fromtimestamp(stat.st_mtime, tz=timezone.utc)

        if only_empty and size_bytes > 0:
            continue

        if cutoff_time is not None and modified_dt > cutoff_time:
            continue

        matched.append(
            MatchedFile(
                path=str(entry.resolve()),
                size_bytes=size_bytes,
                modified_at=modified_dt.isoformat(),
            )
        )

    return matched


def delete_files(files: List[MatchedFile], dry_run: bool = True) -> List[MatchedFile]:
    for item in files:
        if dry_run:
            item.deleted = False
            continue

        try:
            Path(item.path).unlink()
            item.deleted = True
        except OSError as exc:
            item.deleted = False
            item.error = str(exc)

    return files