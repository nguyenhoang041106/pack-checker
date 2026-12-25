"""Shared helpers for the tests. All test content here is original."""
import textwrap

from packcheck import check


def block(text):
    return textwrap.dedent(text).strip() + "\n"


def codes(test_text, key_text, **options):
    report = check(block(test_text), block(key_text), **options)
    return sorted(f.code for f in report.findings)


def findings(test_text, key_text, code, **options):
    report = check(block(test_text), block(key_text), **options)
    return [f for f in report.findings if f.code == code]


GOOD_TEST = """
    Title: Small good test
    Grade: 8

    I. Choose the best answer.

    1. My sister ____ milk every morning.
    A. drink
    B. drinks
    C. drinking
    D. drunk
    VI: Em gái tôi uống sữa mỗi buổi sáng.

    2. We ____ football yesterday afternoon.
    A. play   B. plays   C. played   D. playing
    VI: Chiều hôm qua chúng tôi đã chơi bóng đá.
"""

GOOD_KEY = """
    1. B
    2. C
"""
