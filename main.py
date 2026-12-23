from __future__ import annotations

import argparse
import sys
from pathlib import Path

from cleaner.reporter import print_json, print_table
from cleaner.scanner import delete_files, find_matching_files


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Belirli kriterlere uyan log ve geçici dosyaları tarayan veya silen CLI aracı."
    )
    parser.add_argument("target_dir", type=Path, help="Taranacak hedef klasör yolu")
    parser.add_argument(
        "-e",
        "--ext",
        nargs="+",
        help="Filtrelenecek uzantılar (örnek: .log .tmp veya log tmp)",
    )
    parser.add_argument(
        "--min-age-days",
        type=int,
        default=None,
        help="En az kaç gün önce değiştirilmiş dosyaların hedefleneceği",
    )
    parser.add_argument(
        "--empty",
        action="store_true",
        help="Yalnızca 0 byte (boş) dosyaları seç",
    )
    parser.add_argument(
        "-r",
        "--recursive",
        action="store_true",
        help="Alt klasörleri de özyinelemeli tara",
    )
    parser.add_argument(
        "--execute",
        action="store_true",
        help="Dosyaları gerçekten siler (verilmezse varsayılan olarak --dry-run çalışır)",
    )
    parser.add_argument(
        "-y",
        "--yes",
        action="store_true",
        help="Gerçek silme sırasında onay sormadan devam et",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Çıktıyı JSON formatında yazdır",
    )
    return parser


def confirm_deletion(file_count: int) -> bool:
    answer = input(f"{file_count} dosya kalıcı olarak silinecek. Emin misiniz? [e/h]: ").strip().lower()
    return answer in {"e", "evet", "y", "yes"}


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    dry_run = not args.execute

    try:
        matches = find_matching_files(
            target_dir=args.target_dir,
            extensions=args.ext,
            min_age_days=args.min_age_days,
            only_empty=args.empty,
            recursive=args.recursive,
        )
    except (FileNotFoundError, ValueError) as exc:
        print(f"Hata: {exc}", file=sys.stderr)
        return 1

    if not dry_run and matches and not args.yes:
        if not confirm_deletion(len(matches)):
            print("İşlem kullanıcı tarafından iptal edildi.")
            return 0

    processed = delete_files(matches, dry_run=dry_run)

    if args.json:
        print_json(processed, dry_run=dry_run)
    else:
        print_table(processed, dry_run=dry_run)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())