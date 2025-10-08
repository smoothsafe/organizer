"""Command-line interface for smoothsafe organizer."""

import sys
import argparse
from pathlib import Path
from .media import process_media_files
from .documents import process_documents


def validate_life_directory(life_dir: Path) -> bool:
    """Validate that the life directory has the expected structure."""
    if not life_dir.exists():
        print(f"Error: Directory '{life_dir}' does not exist.")
        return False

    inbox = life_dir / "inbox"
    documents = life_dir / "documents"
    media = life_dir / "media"

    if not inbox.exists():
        print(f"Error: '{inbox}' does not exist.")
        return False

    if not documents.exists():
        print(f"Error: '{documents}' does not exist.")
        return False

    if not media.exists():
        print(f"Error: '{media}' does not exist.")
        return False

    return True


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Process files from inbox to organized archive."
    )
    parser.add_argument("command", choices=["process"], help="Command to run")
    parser.add_argument("life_dir", type=Path, help="Path to life directory")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be done without moving files",
    )

    args = parser.parse_args()

    # Validate life directory structure
    if not validate_life_directory(args.life_dir):
        sys.exit(1)

    inbox_path = args.life_dir / "inbox"
    media_path = args.life_dir / "media"
    documents_path = args.life_dir / "documents"
    tags_file = documents_path / "tags.txt"

    print("=== Phase 1: Processing Media Files ===\n")
    result = process_media_files(inbox_path, media_path, dry_run=args.dry_run)
    print(
        f"\nMedia Summary: {result['processed']} processed, {result['skipped']} skipped"
    )

    print("\n=== Phase 2: Processing Documents ===\n")
    process_documents(inbox_path, documents_path, tags_file, dry_run=args.dry_run)

    print("\n✓ Processing complete!")
