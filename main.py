from demos import bracket_matching, task_scheduler


def main():
    """Menyja në terminal: thërret demon e kllapave ose të Round-Robin."""
    while True:
        print("\n1. Kontrolli i kllapave (Stack)")
        print("2. Round-Robin (Queue)")
        print("0. Dalje")
        choice = input("Zgjedhja: ").strip()
        if choice == "1":
            bracket_matching.main()
        elif choice == "2":
            task_scheduler.main()
        elif choice == "0":
            break


if __name__ == "__main__":
    main()
