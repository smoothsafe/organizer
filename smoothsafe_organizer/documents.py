"""Document file processing logic."""

import subprocess
import tempfile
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


def generate_template(files: list[Path]) -> str:
    """Generate template text for batch editing documents."""
    lines = [
        "# Fill in date, description, and tags for each file you want to process.",
        "# Leave sections blank to skip files.",
        "#",
        "# Format:",
        "#   date: YYYY-MM-DD",
        "#   description: lowercase-kebab-case",
        "#   tags: comma-separated, lowercase-kebab-case (optional)",
        "",
    ]

    for filepath in files:
        lines.extend(
            [
                f"# FILE: {filepath.name}",
                "date:",
                "description:",
                "tags:",
                "",
            ]
        )

    return "\n".join(lines)


def parse_template(template_text: str, files: list[Path]) -> dict:
    """
    Parse completed template into file metadata.

    Returns dict mapping filepath to dict with keys: date, description, tags.
    Files with incomplete metadata are omitted.
    """
    result = {}
    current_file = None
    current_data = {}

    for line in template_text.splitlines():
        # Skip empty lines but keep processing comments for FILE: marker
        if not line.strip():
            continue

        line = line.strip()

        # Check for FILE: marker (it's a comment)
        if line.startswith("# FILE:"):
            # Save previous entry if complete
            if (
                current_file
                and current_data.get("date")
                and current_data.get("description")
            ):
                result[current_file] = current_data

            # Start new entry
            filename = line[7:].strip()
            current_file = next((f for f in files if f.name == filename), None)
            current_data = {}

        # Skip other comments
        elif line.startswith("#"):
            continue

        # Parse metadata fields
        elif line.startswith("date:"):
            current_data["date"] = line[5:].strip()
        elif line.startswith("description:"):
            current_data["description"] = line[12:].strip()
        elif line.startswith("tags:"):
            tags_str = line[5:].strip()
            current_data["tags"] = (
                [t.strip() for t in tags_str.split(",")] if tags_str else []
            )

    # Don't forget the last entry
    if current_file and current_data.get("date") and current_data.get("description"):
        result[current_file] = current_data

    return result


def open_editor(template_path: Path, tags: set) -> bool:
    """
    Open neovim on the template file with tags passed as lua global.

    Returns True if editor exited successfully, False otherwise.
    """
    try:
        # Format tags as lua table: {"tag1", "tag2", "tag3"}
        tags_lua = "{" + ", ".join(f'"{tag}"' for tag in sorted(tags)) + "}"
        lua_cmd = f"lua vim.g.smoothsafe_tags = {tags_lua}"

        result = subprocess.run(["nvim", "-c", lua_cmd, str(template_path)])
        return result.returncode == 0
    except Exception as e:
        print(f"Error opening editor: {e}")
        return False


def process_documents(
    inbox_path: Path, documents_path: Path, tags_file: Path, dry_run: bool = False
) -> None:
    """
    Process document files from inbox using batch editor workflow.

    Opens user's editor with template for all files, then processes completed entries.
    """
    # Get all files in inbox
    files = [f for f in inbox_path.iterdir() if f.is_file()]
    if not files:
        print("No files to process in inbox.")
        return

    # Load existing tags
    existing_tags = load_tags(tags_file)

    # Generate template
    template_text = generate_template(files)

    # Create temporary file and open in editor
    with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as tf:
        temp_path = Path(tf.name)
        tf.write(template_text)

    try:
        # Open editor with tags
        print(f"Opening editor for {len(files)} files...")
        if not open_editor(temp_path, existing_tags):
            print("Editor exited with error, aborting.")
            return

        # Parse completed template
        completed_text = temp_path.read_text()
        file_metadata = parse_template(completed_text, files)

        if not file_metadata:
            print("No files to process (all entries were empty or incomplete).")
            return

        # Validate all entries
        errors = []
        for filepath, data in file_metadata.items():
            # Validate date
            if not validate_date(data["date"]):
                errors.append(f"{filepath.name}: Invalid date format '{data['date']}'")

            # Validate description
            if not data["description"]:
                errors.append(f"{filepath.name}: Empty description")

            # Validate tags
            for tag in data.get("tags", []):
                if not validate_tag(tag):
                    errors.append(f"{filepath.name}: Invalid tag '{tag}'")

        if errors:
            print("\nValidation errors:")
            for error in errors:
                print(f"  - {error}")
            retry = input("\nRe-open editor to fix? (y/n): ").strip().lower()
            if retry == "y":
                # Recursive call to re-edit
                temp_path.write_text(completed_text)
                process_documents(inbox_path, documents_path, tags_file, dry_run)
                return
            else:
                print("Aborting.")
                return

        # Check for new tags and confirm
        all_new_tags = set()
        for data in file_metadata.values():
            for tag in data.get("tags", []):
                if tag not in existing_tags:
                    all_new_tags.add(tag)

        if all_new_tags:
            print(f"\nNew tags to add: {', '.join(sorted(all_new_tags))}")
            confirm = input("Add these tags to tags.txt? (y/n): ").strip().lower()
            if confirm != "y":
                print("Aborting.")
                return

            # Add new tags
            for tag in sorted(all_new_tags):
                if not dry_run:
                    save_tag(tags_file, tag)
                existing_tags.add(tag)
            print(f"Added {len(all_new_tags)} new tags.")

        # Process all files
        print(f"\nProcessing {len(file_metadata)} files...")
        for filepath, data in file_metadata.items():
            date_str = data["date"]
            description = data["description"]
            tags = data.get("tags", [])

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

        print(f"\nProcessed {len(file_metadata)} files.")
        remaining = len(files) - len(file_metadata)
        if remaining > 0:
            print(f"{remaining} files left in inbox (not processed).")

    finally:
        # Clean up temp file
        temp_path.unlink(missing_ok=True)
