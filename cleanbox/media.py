"""Media file processing logic."""

from pathlib import Path
from .exif import get_file_info
from .utils import ensure_directories, add_collision_suffix


def process_media_files(
    inbox_path: Path, media_path: Path, dry_run: bool = False
) -> dict:
    """
    Process media files from inbox automatically using EXIF data.

    Returns dict with processed and skipped counts.
    """
    processed = 0
    skipped = 0

    for filepath in inbox_path.iterdir():
        if not filepath.is_file():
            continue

        # Get file info via exiftool
        info = get_file_info(filepath)
        mime_type = info.get("mime_type")
        dt = info.get("datetime")

        # Check if it's media
        if not mime_type or not (
            mime_type.startswith("image/") or mime_type.startswith("video/")
        ):
            continue

        # Skip if no EXIF datetime
        if not dt:
            print(
                f"Warning: {filepath.name} - No EXIF DateTimeOriginal found, skipping"
            )
            skipped += 1
            continue

        # Generate filename: YYYY-MM-DD_HH-MM-SS.ext
        new_filename = dt.strftime("%Y-%m-%d_%H-%M-%S") + filepath.suffix

        # Determine target directory: media/YYYY/MM/
        year_month_dir = media_path / dt.strftime("%Y") / dt.strftime("%m")
        ensure_directories(year_month_dir)

        # Handle collisions
        target_path = add_collision_suffix(filepath, year_month_dir, new_filename)

        # Move file
        if dry_run:
            print(
                f"[DRY RUN] {filepath.name} -> {target_path.relative_to(media_path.parent)}"
            )
        else:
            filepath.rename(target_path)
            print(
                f"Moved: {filepath.name} -> {target_path.relative_to(media_path.parent)}"
            )

        processed += 1

    return {"processed": processed, "skipped": skipped}
