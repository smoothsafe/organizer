"""Document file processing logic."""

from pathlib import Path
from .utils import (
    validate_date,
    validate_tag,
    ensure_directories,
    add_collision_suffix,
)


def load_tags(tags_file: Path) -> set:
    """Load existing tags from tags.txt file."""
    if not tags_file.exists():
        return set()
    return {line.strip() for line in tags_file.read_text().splitlines() if line.strip()}


def save_tag(tags_file: Path, tag: str) -> None:
    """Append a new tag to tags.txt file."""
    with tags_file.open("a") as f:
        f.write(f"{tag}\n")


def process_documents(
    inbox_path: Path, documents_path: Path, tags_file: Path, dry_run: bool = False
) -> None:
    """
    Process document files from inbox interactively.

    Prompts user for each file with y/n/q options.
    """
    # Load existing tags
    existing_tags = load_tags(tags_file)

    for filepath in inbox_path.iterdir():
        if not filepath.is_file():
            continue

        print(f"\n--- {filepath.name} ---")
        response = input("Process this file? (y/n/q): ").strip().lower()

        if response == "q":
            print("Exiting.")
            return
        elif response != "y":
            continue

        # Prompt for date
        while True:
            date_str = input("Date (YYYY-MM-DD): ").strip()
            if validate_date(date_str):
                break
            print("Invalid date format. Please use YYYY-MM-DD.")

        # Prompt for description
        description = input("Description: ").strip()
        if not description:
            print("Description cannot be empty.")
            continue

        # Prompt for tags
        while True:
            tags_input = input("Tags (comma-separated): ").strip()
            if not tags_input:
                tags = []
                break

            tags = [tag.strip() for tag in tags_input.split(",")]

            # Validate all tags
            invalid_tags = [tag for tag in tags if not validate_tag(tag)]
            if invalid_tags:
                print(
                    f"Invalid tags (must be lowercase, kebab-case): {', '.join(invalid_tags)}"
                )
                continue

            # Check for new tags
            new_tags = [tag for tag in tags if tag not in existing_tags]
            if new_tags:
                for tag in new_tags:
                    add_response = (
                        input(f"Tag '{tag}' not in tags.txt. Add? (y/n): ")
                        .strip()
                        .lower()
                    )
                    if add_response == "y":
                        if not dry_run:
                            save_tag(tags_file, tag)
                        existing_tags.add(tag)
                        print(f"Added '{tag}' to tags.txt")
                    else:
                        print(f"Tag '{tag}' not added. Please re-enter tags.")
                        tags = None
                        break

            if tags is not None:
                break

        # Generate filename: YYYY-MM-DD_description@@tag1,tag2.ext
        if tags:
            tags_str = "@@" + ",".join(sorted(tags))
        else:
            tags_str = ""

        new_filename = f"{date_str}_{description}{tags_str}{filepath.suffix}"

        # Determine target directory: documents/YYYY/MM/
        year, month = date_str.split("-")[:2]
        year_month_dir = documents_path / year / month
        ensure_directories(year_month_dir)

        # Handle collisions
        target_path = add_collision_suffix(filepath, year_month_dir, new_filename)

        # Move file
        if dry_run:
            print(
                f"[DRY RUN] {filepath.name} -> {target_path.relative_to(documents_path.parent)}"
            )
        else:
            filepath.rename(target_path)
            print(
                f"Moved: {filepath.name} -> {target_path.relative_to(documents_path.parent)}"
            )
