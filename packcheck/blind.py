"""A copy of the test for a second solver, with nothing that gives answers away."""


def blind_sheet(test):
    lines = [test.title or "Test", "Solve without the key. Write one letter per line.", ""]
    for passage in test.passages:
        lines += [passage.text, ""]
    for q in test.questions:
        lines.append(f"Question {q.number}. {q.stem}".rstrip())
        lines += [f"{o.label}. {o.text}" for o in q.options]
        lines.append("")
    lines.append("Your answers (keep the numbers, add a letter after each):")
    lines += [f"{q.number}. " for q in test.questions if q.options]
    return "\n".join(lines) + "\n"
