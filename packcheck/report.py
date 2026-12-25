"""Turn a report into text, Markdown or JSON."""
import json
import textwrap

from .model import SEVERITIES

HEADINGS = {"error": "ERRORS", "warning": "WARNINGS", "info": "NOTES"}
LEVEL_NOTE = "Rules only: a clean result does not mean the answers are right."


def plural(count, word):
    return f"{count} {word}{'' if count == 1 else 's'}"


def summary(report):
    return (f"{plural(report.count('error'), 'error')}, "
            f"{plural(report.count('warning'), 'warning')}, "
            f"{plural(report.count('info'), 'note')}")


def _where(finding, names):
    if finding.line is None:
        return ""
    return f"({names.get(finding.source, finding.source)} line {finding.line})"


def _wrap(text, width, indent):
    return textwrap.wrap(text, width, initial_indent=indent, subsequent_indent=indent,
                         break_on_hyphens=False) or [indent.rstrip()]


def as_text(report, names, width=80):
    width = max(width, 30)
    info = [plural(len(report.test.questions), "question")]
    if report.test.grade is not None:
        info.insert(0, f"grade {report.test.grade}")
    lines = _wrap(f"packcheck: {names['test']}", width, "")
    lines += _wrap(", ".join(info), width, "")
    if report.letters:
        shares = ", ".join(f"{k} {v}" for k, v in report.letters.items())
        lines += _wrap(f"Keyed answers: {shares}", width, "")
    for severity in SEVERITIES:
        found = [f for f in report.findings if f.severity == severity]
        if not found:
            continue
        lines += ["", f"{HEADINGS[severity]} ({len(found)})"]
        for finding in found:
            number = f"Q{finding.question}" if finding.question else "-"
            head = f"  {number:<5}{finding.code}  "
            message = f"{finding.message} {_where(finding, names)}".strip()
            if width < 60:
                lines.append(head.rstrip())
                lines += _wrap(message, width, "    ")
            else:
                wrapped = _wrap(message, width - len(head), "")
                lines.append(head + wrapped[0])
                lines += [" " * len(head) + more for more in wrapped[1:]]
    lines.append("")
    lines += _wrap(f"Result: {summary(report)}", width, "")
    lines += _wrap(LEVEL_NOTE, width, "")
    return "\n".join(lines)


def _cell(text):
    return str(text).replace("|", "\\|").replace("\n", " ")


def as_markdown(report, names):
    lines = [f"# Check of {_cell(names['test'])}", "", f"Result: {summary(report)}.", ""]
    if report.findings:
        lines += ["| Severity | Code | Question | Problem | Where |",
                  "|---|---|---|---|---|"]
        for f in report.findings:
            lines.append(f"| {f.severity} | {f.code} | {f.question or '-'} | "
                         f"{_cell(f.message)} | {_cell(_where(f, names).strip('()'))} |")
        lines.append("")
    lines.append(LEVEL_NOTE)
    return "\n".join(lines)


def as_json(report, names):
    return json.dumps({
        "files": names,
        "grade": report.test.grade,
        "questions": len(report.test.questions),
        "keyed_letters": report.letters,
        "summary": {f"{s}s": report.count(s) for s in SEVERITIES},
        "findings": [
            {"code": f.code, "severity": f.severity, "question": f.question,
             "line": f.line, "file": f.source, "message": f.message}
            for f in report.findings],
    }, ensure_ascii=False, indent=2)
