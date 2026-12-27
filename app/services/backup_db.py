"""Create timestamped SQLite backups and rotate old copies.
Run with: python scripts/backup_db.py"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
import shutil

from app.config import load_settings


def backup_sqlite(db_path: str | Path, backup_dir: str | Path = "backups", keep: int = 10) -> Path:
    src = Path(db_path)
    if not src.exists():
        raise FileNotFoundError(f"Database not found: {src}")

    out_dir = Path(backup_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    dest = out_dir / f"{src.stem}_{stamp}{src.suffix}"
    shutil.copy2(src, dest)

    # Rotate old backups
    backups = sorted(out_dir.glob(f"{src.stem}_*{src.suffix}"), reverse=True)
    for old in backups[keep:]:
        old.unlink()
    return dest


if __name__ == "__main__":
    settings = load_settings()
    saved = backup_sqlite(settings.database_path)
    print(f"Backup saved to: {saved}")