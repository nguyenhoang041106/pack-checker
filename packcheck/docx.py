"""Read the text of a Word file with the standard library only.

A .docx file is a zip of XML. This reads the body: paragraphs, tables, line breaks, tabs
and automatic list numbers. What it cannot read is reported, not skipped quietly.
"""
import re
import zipfile
from xml.etree import ElementTree

from .errors import Unreadable
from .model import Finding

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
FALLBACK = "{http://schemas.openxmlformats.org/markup-compatibility/2006}Fallback"
MAX_XML = 30 * 1024 * 1024


class NotWord(ValueError):
    pass


def _xml(archive, name):
    try:
        info = archive.getinfo(name)
    except KeyError:
        return None
    if info.file_size > MAX_XML:
        raise NotWord(f"{name} is too large")
    return ElementTree.fromstring(archive.read(info))


def _value(node, path, default=None):
    found = node.find(path) if node is not None else None
    return default if found is None else found.get(W + "val", default)


class _Numbering:
    """The numbers and letters Word draws itself, which are not in the text."""

    def __init__(self, numbering, styles):
        self.levels = {}  # numId -> {level: (format, pattern, start)}
        self.styles = {}  # styleId -> (numId, level)
        self.counts = {}
        if numbering is not None:
            abstract = {}
            for node in numbering.findall(W + "abstractNum"):
                abstract[node.get(W + "abstractNumId")] = {
                    int(level.get(W + "ilvl")): (
                        _value(level, W + "numFmt", "decimal"),
                        _value(level, W + "lvlText", ""),
                        int(_value(level, W + "start", "1")))
                    for level in node.findall(W + "lvl")}
            for node in numbering.findall(W + "num"):
                levels = dict(abstract.get(_value(node, W + "abstractNumId"), {}))
                for override in node.findall(W + "lvlOverride"):
                    start = _value(override, W + "startOverride")
                    index = int(override.get(W + "ilvl", "0"))
                    if start is not None and index in levels:
                        levels[index] = (*levels[index][:2], int(start))
                self.levels[node.get(W + "numId")] = levels
        if styles is not None:
            raw = {s.get(W + "styleId"): s for s in styles.findall(W + "style")}
            for style_id, style in raw.items():
                seen = set()
                while style is not None and style.get(W + "styleId") not in seen:
                    seen.add(style.get(W + "styleId"))
                    numbered = style.find(f"{W}pPr/{W}numPr")
                    if numbered is not None:
                        self.styles[style_id] = (_value(numbered, W + "numId"),
                                                 int(_value(numbered, W + "ilvl", "0")))
                        break
                    style = raw.get(_value(style, W + "basedOn"))

    def prefix(self, paragraph):
        properties = paragraph.find(W + "pPr")
        if properties is None:
            return ""
        numbered = properties.find(W + "numPr")
        num_id, level = self.styles.get(_value(properties, W + "pStyle"), (None, 0))
        if numbered is not None:
            num_id = _value(numbered, W + "numId", num_id)
            level = int(_value(numbered, W + "ilvl", str(level)))
        levels = self.levels.get(num_id)
        if not levels or level not in levels:
            return ""
        kind, pattern, _ = levels[level]
        counts = self.counts.setdefault(num_id, {})
        counts[level] = counts.get(level, levels[level][2] - 1) + 1
        for deeper in [k for k in counts if k > level]:
            del counts[deeper]
        if kind in ("bullet", "none"):
            return ""

        def show(found):
            index = int(found.group(1)) - 1
            fmt = levels.get(index, ("decimal",))[0]
            number = counts.get(index, levels.get(index, ("", "", 1))[2])
            if fmt in ("upperLetter", "lowerLetter"):
                letter = chr(ord("A") + (number - 1) % 26)
                return letter if fmt == "upperLetter" else letter.lower()
            if fmt in ("upperRoman", "lowerRoman"):
                roman = _roman(number)
                return roman if fmt == "upperRoman" else roman.lower()
            return str(number)

        return re.sub(r"%([1-9])", show, pattern) + " "


def _roman(number):
    out = ""
    for value, letters in ((40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")):
        while number >= value:
            out, number = out + letters, number - value
    return out


def _paragraph_text(node, out, skipped):
    for child in node:
        if child.tag == W + "t":
            out.append(child.text or "")
        elif child.tag == W + "tab":
            out.append("\t")
        elif child.tag in (W + "br", W + "cr"):
            out.append("\n")
        elif child.tag == W + "noBreakHyphen":
            out.append("-")
        elif child.tag == W + "txbxContent":
            skipped.add("text boxes")
        elif child.tag == W + "sym":
            skipped.add("inserted symbols")
        elif child.tag in (W + "footnoteReference", W + "endnoteReference"):
            skipped.add("footnotes")
        elif child.tag != FALLBACK and child.tag != W + "pPr":
            if child.tag.endswith("}blip") or child.tag.endswith("}imagedata"):
                skipped.add("pictures")
            _paragraph_text(child, out, skipped)


def _blocks(node):
    """Paragraphs and tables in reading order, looking inside content controls."""
    for child in node:
        if child.tag in (W + "p", W + "tbl"):
            yield child
        elif child.tag != FALLBACK:
            yield from _blocks(child)


def _table_lines(table, numbering, skipped):
    rows = []
    for row in table.iter(W + "tr"):
        cells = []
        for cell in row.findall(W + "tc"):
            cells.append("\n".join(_lines(cell, numbering, skipped)).strip())
        rows.append(cells)

    lines, i = [], 0
    while i < len(rows):
        # A key drawn as a grid: a row of question numbers over a row of letters.
        if i + 1 < len(rows) and (pairs := _grid(rows[i], rows[i + 1])):
            lines += [f"{number}. {letter}" for number, letter in pairs]
            i += 2
            continue
        cells = [c for c in rows[i] if c]
        if (len(cells) >= 2 and cells[0].rstrip(".:").casefold() in ("câu", "question", "no", "q")
                and re.match(r"(?i)^(đáp án|answer|key)", cells[1])):
            i += 1  # the heading row of a two-column key
            continue
        if any("\n" in c for c in cells):
            lines += cells
        elif cells:
            lines.append("\t".join(cells))
        i += 1
    return lines


def _grid(numbers, letters):
    if len(numbers) != len(letters):
        return []
    pairs = [(n.rstrip("."), v) for n, v in zip(numbers, letters)]
    if pairs and not pairs[0][0].isdigit():
        pairs = pairs[1:]  # a label column such as "Question" / "Answer"
    if len(pairs) < 2 or not all(n.isdigit() and re.fullmatch(r"[A-H]?", v) for n, v in pairs):
        return []
    return [(n, v) for n, v in pairs if v]


def _lines(node, numbering, skipped):
    for block in _blocks(node):
        if block.tag == W + "tbl":
            yield from _table_lines(block, numbering, skipped)
        else:
            out = []
            _paragraph_text(block, out, skipped)
            prefix = numbering.prefix(block)
            yield from (prefix + "".join(out)).split("\n")


def read_docx(path):
    """Return (text, findings about anything that was not read)."""
    try:
        with zipfile.ZipFile(path) as archive:
            document = _xml(archive, "word/document.xml")
            if document is None:
                raise NotWord("no word/document.xml inside")
            numbering = _Numbering(_xml(archive, "word/numbering.xml"),
                                   _xml(archive, "word/styles.xml"))
    except (OSError, zipfile.BadZipFile, ElementTree.ParseError, NotWord) as error:
        raise Unreadable(f"{path} could not be read as a Word file: {error}") from None
    skipped = set()
    text = "\n".join(_lines(document.find(W + "body"), numbering, skipped)) + "\n"
    warnings = []
    if skipped:
        warnings.append(Finding("P012", "warning", "The Word file has "
                                f"{', '.join(sorted(skipped))} that were not read."))
    return text, warnings
