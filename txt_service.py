from pathlib import Path


def txt_to_text(file_path: str):

    path = Path(file_path)

    return path.read_text(
        encoding="utf-8",
        errors="ignore"
    )