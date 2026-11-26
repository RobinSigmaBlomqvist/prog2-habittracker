from models import Habit, DailyHabit, WeeklyHabit, LimitHabit, HabitManager


def read_integer(prompt: str, minimum: int | None = None, maximum: int | None = None) -> int:
    while True:
        try:
            value = int(input(prompt))
            if minimum is not None and value < minimum:
                print(f"Värdet måste vara minst {minimum}.")
                continue
            if maximum is not None and value > maximum:
                print(f"Värdet får vara högst {maximum}.")
                continue
            return value
        except ValueError:
            print("Skriv ett heltal.")


def choose_habit_id(manager: HabitManager) -> int:
    if not manager.habits:
        print("Det finns inga vanor ännu.")
        return -1
    print_habits(manager)
    return read_integer("Välj vanans nummer: ", 1)


def print_habits(manager: HabitManager) -> None:
    if not manager.habits:
        print("Inga vanor sparade.")
        return
    for habit in manager.habits:
        print(f"{habit.habit_id}. {habit.get_status()}")


def create_habit(manager: HabitManager) -> None:
    print("\nVälj typ av vana:")
    print("1. Grundvana")
    print("2. Daglig vana med streak")
    print("3. Veckovana")
    print("4. Gränsvana")
    choice = read_integer("Val: ", 1, 4)

    name = input("Ange namn på vanan: ").strip()
    if not name:
        print("Namnet får inte vara tomt.")
        return

    try:
        if choice == 1:
            habit = Habit(name)
        elif choice == 2:
            target = read_integer("Målsätt antal dagar i streak: ", 1)
            habit = DailyHabit(name, target)
        elif choice == 3:
            target = read_integer("Målsätt antal gånger per vecka: ", 1)
            habit = WeeklyHabit(name, target)
        else:
            maximum = read_integer("Målsätt max antal per dag: ", 0)
            habit = LimitHabit(name, maximum)

        manager.add_habit(habit)
        print(f"Skapade vanan '{habit.name}'.")
    except ValueError as error:
        print(f"Kunde inte skapa vanan: {error}")


def check_in(manager: HabitManager) -> None:
    habit_id = choose_habit_id(manager)
    if habit_id == -1:
        return
    result = manager.check_in(habit_id)
    print(result["message"])
    if result["status"]:
        print(result["status"])


def log_mood(manager: HabitManager) -> None:
    rating = read_integer("Humör 1–5: ", 1, 5)
    comment = input("Kommentar (valfritt): ").strip()
    try:
        mood = manager.add_mood(rating, comment)
        print(f"Humör loggat för {mood.log_date}: {mood.rating}/5")
    except ValueError as error:
        print(f"Kunde inte logga humör: {error}")


def remove_habit(manager: HabitManager) -> None:
    habit_id = choose_habit_id(manager)
    if habit_id == -1:
        return
    if manager.remove_habit(habit_id):
        print("Vanan togs bort.")
    else:
        print("Vanan hittades inte.")


def show_statistics(manager: HabitManager) -> None:
    stats = manager.get_statistics()
    print("\n--- Statistik ---")
    print(f"Antal vanor: {stats['number_of_habits']}")
    print(f"Avklarade/måluppnådda vanor idag: {stats['completed_habits_today']}")
    print(f"Längsta aktiva streak: {stats['longest_streak']} dagar")
    print(f"Snitthumör: {stats['average_mood']:.1f}/5")
    print(f"Poäng: {stats['points']}")


def print_menu() -> None:
    print("\n=== Habit Tracker ===")
    print("1. Visa vanor")
    print("2. Skapa vana")
    print("3. Checka in")
    print("4. Ta bort vana")
    print("5. Logga humör")
    print("6. Visa statistik")
    print("7. Avsluta")


def main() -> None:
    manager = HabitManager("habits.json")
    print("Dina sparade vanor har laddats från habits.json.")

    while True:
        print_menu()
        choice = input("Val: ").strip()

        if choice == "1":
            print()
            print_habits(manager)
        elif choice == "2":
            create_habit(manager)
        elif choice == "3":
            check_in(manager)
        elif choice == "4":
            remove_habit(manager)
        elif choice == "5":
            log_mood(manager)
        elif choice == "6":
            show_statistics(manager)
        elif choice == "7":
            print("Sparar och avslutar...")
            manager.save()
            break
        else:
            print("Ogiltigt val. Försök igen.")


if __name__ == "__main__":
    main()
