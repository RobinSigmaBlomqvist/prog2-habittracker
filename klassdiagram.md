# Klassdiagram – Habit Tracker

```mermaid
classDiagram
    direction TB

    class Habit {
        -int habit_id
        -str name
        -list checkins
        -str created_date
        +check_in() dict
        +get_status() str
        +to_dict() dict
        +from_dict(dict) Habit
    }

    class DailyHabit {
        -int target_days
        +check_in() dict
        +get_status() str
        +current_streak int
    }

    class WeeklyHabit {
        -int weekly_target
        +check_in() dict
        +get_status() str
    }

    class LimitHabit {
        -int max_per_day
        +check_in() dict
        +get_status() str
        +count_today() int
    }

    class MoodLog {
        -int rating
        -str comment
        -str log_date
        +to_dict() dict
        +from_dict(dict) MoodLog
    }

    class HabitManager {
        -str filename
        -list habits
        -list mood_logs
        -int points
        +add_habit(Habit) Habit
        +remove_habit(int) bool
        +get_habit(int) Habit
        +check_in(int) dict
        +add_mood(int, str) MoodLog
        +save() void
        +load() void
        +get_statistics() dict
    }

    Habit <|-- DailyHabit
    Habit <|-- WeeklyHabit
    Habit <|-- LimitHabit
    HabitManager "1" o-- "*" Habit : äger
    HabitManager "1" o-- "*" MoodLog : äger
```
