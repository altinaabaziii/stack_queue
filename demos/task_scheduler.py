"""Planifikimi Round-Robin me Queue."""

from structures.queue import Queue


def round_robin(tasks, quantum):
    """Kthen (steps, finished).

    Detyra e parë merret nga Queue-ja dhe punon së shumti `quantum` njësi kohe.
    Nëse s'ka mbaruar, kthehet në fund të Queue-së.
    """
    if quantum <= 0:
        raise ValueError("Quantum duhet të jetë më i madh se 0.")

    queue = Queue()
    for name, burst in tasks:
        if burst <= 0:
            raise ValueError(f"Koha e detyrës {name} duhet të jetë më e madhe se 0.")
        queue.push((name, burst, burst))

    time = 0
    steps = []
    finished = []

    while not queue.is_empty():
        name, burst, remaining = queue.pop()
        run = min(quantum, remaining)
        time += run
        remaining -= run

        if remaining > 0:
            queue.push((name, burst, remaining))
        else:
            finished.append((name, burst, time, time - burst))

        steps.append((time - run, time, name, remaining, [(n, r) for n, _, r in queue]))

    return steps, finished


def parse_tasks(text):
    """'A 5, B 3' -> [('A', 5), ('B', 3)]"""
    tasks = []
    for part in text.split(","):
        words = part.split()
        if len(words) != 2 or not words[1].isdigit():
            raise ValueError("Shkruaj detyrat si: A 5, B 3, C 1")
        tasks.append((words[0], int(words[1])))
    return tasks


def main():
    """Lexon detyrat dhe quantum-in, thërret round_robin dhe shfaq rezultatin."""
    print("Round-Robin (Enter bosh për të dalë)")
    while True:
        text = input("Detyrat, p.sh. A 5, B 3, C 1: ")
        if not text:
            break
        try:
            tasks = parse_tasks(text)
            steps, finished = round_robin(tasks, int(input("Quantum: ")))
        except ValueError as e:
            print("  GABIM:", e)
            continue

        for start, end, name, remaining, queue in steps:
            content = " ".join(f"{n}({r})" for n, r in queue) or "bosh"
            print(f"  {start:>2}-{end:<2} {name}  mbeten {remaining}  queue: {content}")
        for name, burst, end, waiting in finished:
            print(f"  {name}: mbaroi në {end}, priti {waiting}")
        average = sum(w for _, _, _, w in finished) / len(finished)
        print(f"  Pritja mesatare: {average:.2f}")


if __name__ == "__main__":
    main()
