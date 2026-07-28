from pathlib import Path

DOWNLOADS_DIR = Path("downloads")
DOWNLOADS_DIR.mkdir(exist_ok=True)


def export_txt(text: str, filename: str):

    txt_name = Path(filename).stem + ".txt"

    txt_path = DOWNLOADS_DIR / txt_name

    txt_path.write_text(
        text,
        encoding="utf-8"
    )

    return str(txt_path)