"""Read input files as text."""
from pathlib import Path

from .docx import read_docx
from .errors import Unreadable


def load(path):
    """(text, findings about the file itself) for a .txt or .docx file."""
    suffix = Path(path).suffix.lower()
    if suffix == ".docx":
        return read_docx(path)
    if suffix in (".doc", ".pdf", ".odt", ".rtf"):
        raise Unreadable(f"{path}: {suffix} files are not read. Save it as .docx or .txt.")
    return read_text(path), []


def read_text(path):
    """UTF-8, or UTF-16 as Windows Notepad writes it. Never guess another encoding:
    a wrong guess would silently damage Vietnamese letters."""
    try:
        data = Path(path).read_bytes()
    except OSError as error:
        raise Unreadable(f"Cannot open {path}: {error.strerror or error}") from None
    encoding = "utf-16" if data[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig"
    try:
        return data.decode(encoding)
    except UnicodeDecodeError:
        raise Unreadable(f"{path} is not UTF-8 text. Save it again as UTF-8.") from None
