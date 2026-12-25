"""A copy of the test for a second solver, with nothing that gives answers away."""


def blind_sheet(test):
    lines = [test.title or "Test", "Solve without the key. Write one letter per line.", ""]
    # Instructions, passages and questions in the order the test has them: a pronunciation
    # item means nothing without its instruction.
    parts = [(line, [text]) for line, text in test.headings]
    parts += [(p.line, [p.text, ""]) for p in test.passages]
    for q in test.questions:
        shown = [f"Question {q.number}. {q.stem}".rstrip()]
        shown += [f"{o.label}. {o.text}" for o in q.options]
        parts.append((q.line, shown + [""]))
    for _, shown in sorted(parts, key=lambda part: part[0]):
        lines += shown
    lines.append("Your answers (keep the numbers, add a letter after each):")
    lines += [f"{q.number}. " for q in test.questions if q.options]
    return "\n".join(lines) + "\n"
