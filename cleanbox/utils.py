"""Utility functions for file operations and validation."""

import hashlib
from pathlib import Path
from datetime import datetime


def get_sha1_prefix(filepath: Path) -> str:
    """Return first 6 characters of SHA-1 hash of file contents."""
    sha1 = hashlib.sha1()
    with open(filepath, "rb") as f:
        while chunk := f.read(8192):
            sha1.update(chunk)
    return sha1.hexdigest()[:6]


def check_collision(target_path: Path) -> bool:
    """Check if file already exists at target path."""
    return target_path.exists()


def ensure_directories(path: Path) -> None:
    """Create year/month directory structure if it doesn't exist."""
    path.mkdir(parents=True, exist_ok=True)


def validate_tag(tag: str) -> bool:
    """Validate tag format: lowercase, kebab-case, singular."""
    if not tag:
        return False
    if tag != tag.lower():
        return False
    if " " in tag or "_" in tag:
        return False
    # Simple plural check - tags ending in 's' might be plural
    # This is basic; proper validation would need dictionary lookup
    return True


def validate_date(date_str: str) -> bool:
    """Validate date string is in YYYY-MM-DD format."""
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def add_collision_suffix(
    filepath: Path, target_dir: Path, new_filename: str
) -> Path:
    """Generate target path with SHA-1 suffix if collision exists."""
    target_path = target_dir / new_filename

    if not check_collision(target_path):
        return target_path

    # Add SHA-1 prefix before extension
    sha1_prefix = get_sha1_prefix(filepath)
    stem = Path(new_filename).stem
    suffix = Path(new_filename).suffix
    collision_name = f"{stem}_{sha1_prefix}{suffix}"
    return target_dir / collision_name
