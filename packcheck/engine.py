"""Run every check and collect the findings."""
from dataclasses import dataclass

from .checks.balance import check_balance, distribution
from .checks.key import check_key, check_second_key
from .checks.options import check_options
from .checks.translation import check_translations
from .checks.vocabulary import check_vocabulary
from .model import SEVERITIES, Finding, Key, Test
from .parse import parse_key, parse_test


@dataclass
class Report:
    test: Test
    key: Key
    findings: list[Finding]
    letters: dict[str, int]

    def count(self, severity):
        return sum(f.severity == severity for f in self.findings)


class NoKey(ValueError):
    """There is no answer key: neither a key file nor a key section in the test."""


def _order(finding):
    return (SEVERITIES.index(finding.severity), finding.question or 0, finding.code,
            finding.line or 0)


def check(test_text, key_text=None, *, grade=None, second_key=None, ignore=(),
          balance_tolerance=0.4, allow=(), translations=True,
          notes=(), word_margin=0):
    test = parse_test(test_text)
    findings = list(notes)  # problems met while reading the files
    if key_text is None:
        if not test.embedded_key.strip():
            raise NoKey("No answer key given and no 'ANSWER KEY' section in the test.")
        key = parse_key(test.embedded_key, test.embedded_key_line + 1, source="test")
    else:
        key = parse_key(key_text)
        if test.embedded_key.strip():
            findings.append(Finding(
                "K009", "warning", "The test file also has its own answer key section. "
                "Only the key file was checked, and students must not receive this file.",
                None, test.embedded_key_line))
    if grade is not None:
        test.grade = grade

    keyed = {}
    for entry in key.entries:
        if entry.letter:
            keyed.setdefault(entry.number, entry.letter)

    findings += test.problems + key.problems + check_key(test, key)
    findings += check_options(test, keyed)
    findings += check_balance(test, keyed, balance_tolerance)
    findings += check_vocabulary(test, allow, key_letters=keyed,
                                 word_margin=word_margin)
    if translations:
        findings += check_translations(test)
    if second_key is not None:
        second = parse_key(second_key, source="second")
        findings += second.problems + check_second_key(test, key, second)

    ignored = {code.upper() for code in ignore}
    findings = sorted((f for f in findings if f.code not in ignored), key=_order)
    return Report(test, key, findings, distribution(test, keyed))
