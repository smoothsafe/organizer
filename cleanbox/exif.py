"""EXIF metadata extraction using exiftool."""

import subprocess
import json
from pathlib import Path
from datetime import datetime


def get_file_info(filepath: Path) -> dict:
    """
    Extract file information using exiftool.

    Returns dict with:
        - mime_type: MIME type of the file
        - datetime: datetime object from DateTimeOriginal (or None)
    """
    try:
        result = subprocess.run(
            ["exiftool", "-json", "-MIMEType", "-DateTimeOriginal", str(filepath)],
            capture_output=True,
            text=True,
            check=True,
        )
        data = json.loads(result.stdout)[0]

        mime_type = data.get("MIMEType")
        date_str = data.get("DateTimeOriginal")

        # Parse datetime if available
        dt = None
        if date_str:
            # EXIF format is typically "YYYY:MM:DD HH:MM:SS"
            try:
                dt = datetime.strptime(date_str, "%Y:%m:%d %H:%M:%S")
            except ValueError:
                pass

        return {"mime_type": mime_type, "datetime": dt}

    except (subprocess.CalledProcessError, json.JSONDecodeError, IndexError):
        return {"mime_type": None, "datetime": None}
