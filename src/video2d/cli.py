"""Antarmuka baris perintah Video2d."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from video2d.validation import validate_file


def main() -> int:
    parser = argparse.ArgumentParser(description="Validasi spesifikasi proyek Video2d.")
    parser.add_argument("project", type=Path, help="Path berkas JSON proyek")
    args = parser.parse_args()

    errors = validate_file(args.project)
    if errors:
        print("Spesifikasi tidak valid:")
        for error in errors:
            print(f"- {error}")
        return 1

    print("Spesifikasi valid.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
