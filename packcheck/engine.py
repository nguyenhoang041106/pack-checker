"""Run every check and collect the findings."""
from dataclasses import dataclass

from .checks.key import check_key, check_second_key
from .model import SEVERITIES, Finding, Key, Test
from .parse import parse_key, parse_test


@dataclass
class Report:
    test: Test
    key: Key
    findings: list[Finding]

    def count(self, severity):
        return sum(f.severity == severity for f in self.findings)


class NoKey(ValueError):
    """There is no answer key: neither a key file nor a key section in the test."""


def _order(finding):
    return (SEVERITIES.index(finding.severity), finding.question or 0, finding.code,
            finding.line or 0)


def check(test_text, key_text=None, *, grade=None, second_key=None, ignore=()):
    test = parse_test(test_text)
    findings = []
    if key_text is None:
        if not test.embedded_key.strip():
            raise NoKey("No answer key given and no 'ANSWER KEY' section in the test.")
        key = parse_key(test.embedded_key, test.embedded_key_line + 1, source="test")
    else:
        key = parse_key(key_text)
        if test.embedded_key.strip():
            findings.append(Finding(
                "K007", "warning", "The test file also has its own answer key section. "
                "Only the key file was checked, and students must not receive this file.",
                None, test.embedded_key_line))
    if grade is not None:
        test.grade = grade

    findings += test.problems + key.problems + check_key(test, key)
    if second_key is not None:
        second = parse_key(second_key, source="second")
        findings += second.problems + check_second_key(test, key, second)

    ignored = {code.upper() for code in ignore}
    findings = sorted((f for f in findings if f.code not in ignored), key=_order)
    return Report(test, key, findings)
