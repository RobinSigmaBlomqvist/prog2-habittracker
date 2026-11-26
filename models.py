from __future__ import annotations

import json
import os
from datetime import date, datetime, timedelta


class Habit:
    """Basklass för en vana."""

    def __init__(self, name: str, habit_id: int | None = None):
        self._habit_id = habit_id
        self.name = name
        self._checkins: list[str] = []
        self._created_date = date.today().isoformat()

    @property
    def habit_id(self) -> int:
        return self._habit_id

    @habit_id.setter
    def habit_id(self, value: int) -> None:
        if not isinstance(value, int) or value < 1:
            raise ValueError("Vanans id måste vara ett positivt heltal.")
        self._habit_id = value

    @property
    def name(self) -> str:
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Namnet får inte vara tomt.")
        self._name = value.strip()

    @property
    def checkins(self) -> list[str]:
        return list(self._checkins)

    @property
    def created_date(self) -> str:
        return self._created_date

    def check_in(self) -> dict:
        today = date.today().isoformat()
        if today not in self._checkins:
            self._checkins.append(today)
            return {"success": True, "message": "Incheckning registrerad.", "status": self.get_status()}
        return {"success": False, "message": "Du har redan checkat in idag.", "status": self.get_status()}

    def get_status(self) -> str:
        return f"{self.name}: {len(self._checkins)} incheckningar"

    def to_dict(self) -> dict:
        return {
            "type": "Habit",
            "habit_id": self._habit_id,
            "name": self._name,
            "checkins": self._checkins,
            "created_date": self._created_date,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Habit":
        habit = cls(data["name"], data.get("habit_id"))
        habit._checkins = list(data.get("checkins", []))
        habit._created_date = data.get("created_date", date.today().isoformat())
        return habit


class DailyHabit(Habit):
    """En daglig vana som bygger en streak."""

    def __init__(self, name: str, target_days: int = 1, habit_id: int | None = None):
        super().__init__(name, habit_id)
        self.target_days = target_days
        self._current_streak = 0

    @property
    def target_days(self) -> int:
        return self._target_days

    @target_days.setter
    def target_days(self, value: int) -> None:
        if not isinstance(value, int) or value < 1:
            raise ValueError("Dagsmålet måste vara minst 1 dag.")
        self._target_days = value

    @property
    def current_streak(self) -> int:
        return self._calculate_streak()

    def _calculate_streak(self) -> int:
        checked = set(date.fromisoformat(value) for value in self._checkins)
        if not checked:
            return 0

        cursor = date.today()
        if cursor not in checked:
            cursor -= timedelta(days=1)
        streak = 0
        while cursor in checked:
            streak += 1
            cursor -= timedelta(days=1)
        return streak

    def check_in(self) -> dict:
        return super().check_in()

    def get_status(self) -> str:
        streak = self.current_streak
        completed = streak >= self._target_days
        state = "mål uppnått" if completed else f"{streak}/{self._target_days} dagar"
        return f"{self.name}: streak {streak} dagar ({state})"

    def to_dict(self) -> dict:
        data = super().to_dict()
        data.update({"type": "DailyHabit", "target_days": self._target_days})
        return data

    @classmethod
    def from_dict(cls, data: dict) -> "DailyHabit":
        habit = cls(data["name"], data.get("target_days", 1), data.get("habit_id"))
        habit._checkins = list(data.get("checkins", []))
        habit._created_date = data.get("created_date", date.today().isoformat())
        return habit


class WeeklyHabit(Habit):
    """En vana med ett antal incheckningar per vecka."""

    def __init__(self, name: str, weekly_target: int, habit_id: int | None = None):
        super().__init__(name, habit_id)
        self.weekly_target = weekly_target

    @property
    def weekly_target(self) -> int:
        return self._weekly_target

    @weekly_target.setter
    def weekly_target(self, value: int) -> None:
        if not isinstance(value, int) or value < 1:
            raise ValueError("Veckomålet måste vara minst 1.")
        self._weekly_target = value

    def _count_this_week(self) -> int:
        today = date.today()
        monday = today - timedelta(days=today.weekday())
        return sum(date.fromisoformat(value) >= monday and date.fromisoformat(value) <= today
                   for value in self._checkins)

    def check_in(self) -> dict:
        today = date.today().isoformat()
        if today not in self._checkins:
            self._checkins.append(today)
            return {"success": True, "message": "Veckoincheckning registrerad.", "status": self.get_status()}
        return {"success": False, "message": "Denna vana är redan checkad in idag.", "status": self.get_status()}

    def get_status(self) -> str:
        count = self._count_this_week()
        result = "mål uppnått" if count >= self._weekly_target else "pågår"
        return f"{self.name}: {count}/{self._weekly_target} denna vecka ({result})"

    def to_dict(self) -> dict:
        data = super().to_dict()
        data.update({"type": "WeeklyHabit", "weekly_target": self._weekly_target})
        return data

    @classmethod
    def from_dict(cls, data: dict) -> "WeeklyHabit":
        habit = cls(data["name"], data.get("weekly_target", 1), data.get("habit_id"))
        habit._checkins = list(data.get("checkins", []))
        habit._created_date = data.get("created_date", date.today().isoformat())
        return habit


class LimitHabit(Habit):
    """En vana som varnar om användaren går över en daglig gräns."""

    def __init__(self, name: str, max_per_day: int, habit_id: int | None = None):
        super().__init__(name, habit_id)
        self.max_per_day = max_per_day

    @property
    def max_per_day(self) -> int:
        return self._max_per_day

    @max_per_day.setter
    def max_per_day(self, value: int) -> None:
        if not isinstance(value, int) or value < 0:
            raise ValueError("Maxgränsen får inte vara negativ.")
        self._max_per_day = value

    def count_today(self) -> int:
        today = date.today().isoformat()
        return sum(value == today for value in self._checkins)

    def check_in(self) -> dict:
        today = date.today().isoformat()
        self._checkins.append(today)
        count = self.count_today()
        if count > self._max_per_day:
            message = f"Varning: du har gått över gränsen ({count}/{self._max_per_day})."
        else:
            message = f"Registrerat ({count}/{self._max_per_day})."
        return {"success": True, "message": message, "status": self.get_status()}

    def get_status(self) -> str:
        count = self.count_today()
        state = "över gränsen" if count > self._max_per_day else "inom gränsen"
        return f"{self.name}: {count}/{self._max_per_day} idag ({state})"

    def to_dict(self) -> dict:
        data = super().to_dict()
        data.update({"type": "LimitHabit", "max_per_day": self._max_per_day})
        return data

    @classmethod
    def from_dict(cls, data: dict) -> "LimitHabit":
        habit = cls(data["name"], data.get("max_per_day", 0), data.get("habit_id"))
        habit._checkins = list(data.get("checkins", []))
        habit._created_date = data.get("created_date", date.today().isoformat())
        return habit


class MoodLog:
    """Lagrar ett humörbetyg och en kommentar för ett datum."""

    def __init__(self, rating: int, comment: str = "", log_date: str | None = None):
        self.rating = rating
        self.comment = comment
        self._log_date = log_date or date.today().isoformat()

    @property
    def rating(self) -> int:
        return self._rating

    @rating.setter
    def rating(self, value: int) -> None:
        if not isinstance(value, int) or not 1 <= value <= 5:
            raise ValueError("Humörbetyget måste vara ett heltal mellan 1 och 5.")
        self._rating = value

    @property
    def comment(self) -> str:
        return self._comment

    @comment.setter
    def comment(self, value: str) -> None:
        if not isinstance(value, str):
            raise ValueError("Kommentaren måste vara text.")
        self._comment = value.strip()

    @property
    def log_date(self) -> str:
        return self._log_date

    def to_dict(self) -> dict:
        return {"rating": self._rating, "comment": self._comment, "log_date": self._log_date}

    @classmethod
    def from_dict(cls, data: dict) -> "MoodLog":
        return cls(data["rating"], data.get("comment", ""), data.get("log_date"))


class HabitManager:
    """Äger vanorna, humörloggen och all JSON-filhantering."""

    def __init__(self, filename: str = "habits.json"):
        self._filename = filename
        self._habits: list[Habit] = []
        self._mood_logs: list[MoodLog] = []
        self._points = 0
        self.load()

    @property
    def filename(self) -> str:
        return self._filename

    @property
    def habits(self) -> list[Habit]:
        return list(self._habits)

    @property
    def mood_logs(self) -> list[MoodLog]:
        return list(self._mood_logs)

    @property
    def points(self) -> int:
        return self._points

    def add_habit(self, habit: Habit) -> Habit:
        if not isinstance(habit, Habit):
            raise TypeError("Objektet måste vara en vana.")
        new_id = max((h.habit_id or 0 for h in self._habits), default=0) + 1
        habit.habit_id = new_id
        self._habits.append(habit)
        self.save()
        return habit

    def remove_habit(self, habit_id: int) -> bool:
        for habit in self._habits:
            if habit.habit_id == habit_id:
                self._habits.remove(habit)
                self.save()
                return True
        return False

    def get_habit(self, habit_id: int) -> Habit | None:
        return next((h for h in self._habits if h.habit_id == habit_id), None)

    def check_in(self, habit_id: int) -> dict:
        habit = self.get_habit(habit_id)
        if habit is None:
            return {"success": False, "message": "Vanan hittades inte.", "status": ""}
        result = habit.check_in()
        if result["success"]:
            self._points += 1
        self.save()
        return result

    def add_mood(self, rating: int, comment: str = "") -> MoodLog:
        today = date.today().isoformat()
        self._mood_logs = [log for log in self._mood_logs if log.log_date != today]
        mood = MoodLog(rating, comment, today)
        self._mood_logs.append(mood)
        self.save()
        return mood

    def longest_streak(self) -> int:
        streaks = [habit.current_streak for habit in self._habits if isinstance(habit, DailyHabit)]
        return max(streaks, default=0)

    def completed_habits_today(self) -> int:
        today = date.today().isoformat()
        count = 0
        for habit in self._habits:
            if isinstance(habit, WeeklyHabit):
                if habit._count_this_week() >= habit.weekly_target:
                    count += 1
            elif isinstance(habit, LimitHabit):
                if habit.count_today() <= habit.max_per_day:
                    count += 1
            elif today in habit.checkins:
                count += 1
        return count

    def average_mood(self) -> float:
        if not self._mood_logs:
            return 0.0
        return sum(log.rating for log in self._mood_logs) / len(self._mood_logs)

    def get_statistics(self) -> dict:
        return {
            "number_of_habits": len(self._habits),
            "completed_habits_today": self.completed_habits_today(),
            "longest_streak": self.longest_streak(),
            "average_mood": self.average_mood(),
            "points": self._points,
        }

    def save(self) -> None:
        data = {
            "points": self._points,
            "habits": [habit.to_dict() for habit in self._habits],
            "mood_logs": [log.to_dict() for log in self._mood_logs],
        }
        directory = os.path.dirname(os.path.abspath(self._filename))
        if directory:
            os.makedirs(directory, exist_ok=True)
        with open(self._filename, "w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=2)

    def load(self) -> None:
        if not os.path.exists(self._filename):
            self.save()
            return

        with open(self._filename, "r", encoding="utf-8") as file:
            data = json.load(file)

        self._points = data.get("points", 0)
        self._habits = []
        for habit_data in data.get("habits", []):
            habit_type = habit_data.get("type")
            if habit_type == "DailyHabit":
                habit = DailyHabit.from_dict(habit_data)
            elif habit_type == "WeeklyHabit":
                habit = WeeklyHabit.from_dict(habit_data)
            elif habit_type == "LimitHabit":
                habit = LimitHabit.from_dict(habit_data)
            else:
                habit = Habit.from_dict(habit_data)
            self._habits.append(habit)

        self._mood_logs = [MoodLog.from_dict(log) for log in data.get("mood_logs", [])]
