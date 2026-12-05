"""Kontrolli i kllapave me Stack."""

from structures.stack import Stack

OPENING = "([{"
CLOSING = ")]}"


def check_brackets(text):
    """Kthen (balanced, position, message, steps).

    Çdo kllapë hapëse futet në Stack; çdo mbyllëse duhet të përputhet me atë në top.
    """
    stack = Stack()
    steps = []

    for i, ch in enumerate(text):
        if ch in OPENING:
            stack.push((ch, i))
            steps.append((i, ch, "push", list(stack)))

        elif ch in CLOSING:
            if stack.is_empty():
                return False, i, f"'{ch}' në pozicionin {i} nuk ka kllapë hapëse.", steps
            open_ch, open_pos = stack.pop()
            steps.append((i, ch, "pop", list(stack)))
            if OPENING.index(open_ch) != CLOSING.index(ch):
                return False, i, f"'{open_ch}' në pozicionin {open_pos} nuk mbyllet me '{ch}'.", steps

    if not stack.is_empty():
        open_ch, open_pos = stack.peek()
        return False, open_pos, f"'{open_ch}' në pozicionin {open_pos} nuk u mbyll.", steps

    return True, -1, "Kllapat janë të balancuara.", steps


def main():
    """Lexon tekst nga terminali, thërret check_brackets dhe shfaq hapat."""
    print("Kontrolli i kllapave (Enter bosh për të dalë)")
    while True:
        text = input("> ")
        if not text:
            break
        balanced, _, message, steps = check_brackets(text)
        for i, ch, action, stack in steps:
            content = " ".join(c for c, _ in stack) or "bosh"
            print(f"  [{i}] {ch}  {action:<4}  stack: {content}")
        print("  OK:" if balanced else "  GABIM:", message)


if __name__ == "__main__":
    main()
