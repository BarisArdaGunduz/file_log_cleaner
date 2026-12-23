from __future__ import annotations

import json
from typing import List

from cleaner.scanner import MatchedFile


def format_size(size_bytes: int) -> str:
    units = ["B", "KB", "MB", "GB", "TB"]
    size = float(size_bytes)
    for unit in units:
        if size < 1024 or unit == units[-1]:
            return f"{size:.2f} {unit}" if unit != "B" else f"{int(size)} B"
        size /= 1024
    return f"{size_bytes} B"


def print_table(files: List[MatchedFile], dry_run: bool) -> None:
    mode_label = "DRY-RUN (Silme yapılmadı)" if dry_run else "GERÇEK SİLME MODU"
    print(f"\n=== Mod: {mode_label} | Eşleşen Dosya: {len(files)} ===\n")

    if not files:
        print("Kriterlere uyan dosya bulunamadı.")
        return

    total_bytes = 0
    for idx, f in enumerate(files, start=1):
        total_bytes += f.size_bytes
        if dry_run:
            status = "SİLİNECEK (Önizleme)"
        elif f.deleted:
            status = "SİLİNDİ"
        elif f.error:
            status = f"HATA: {f.error}"
        else:
            status = "ATLANDI"

        print(f"{idx:>3}. [{status}] {f.path} ({format_size(f.size_bytes)})")

    print(f"\nToplam Boyut: {format_size(total_bytes)}")


def print_json(files: List[MatchedFile], dry_run: bool) -> None:
    payload = {
        "dry_run": dry_run,
        "matched_count": len(files),
        "total_bytes": sum(f.size_bytes for f in files),
        "files": [f.to_dict() for f in files],
    }
    print(json.dumps(payload, indent=2, ensure_ascii=False))