import pathlib
import sys
import unittest
from dataclasses import dataclass
from datetime import datetime, timezone

from _loader import load

_data = load("mf_data", "data.py")
map_data = _data.map_data
stabilize_last_read = _data.stabilize_last_read


@dataclass
class Rec:
    date: str = "2026-12-29"
    epoch_s: int = 1798498800
    steps: int = 8911
    distance_m: int = 6249
    active_kcal: float = 870.0
    activity_min: int = 41
    avg_bpm: int = 79
    max_bpm: int = 108
    resting_bpm: int = 64
    asleep_min: int = 420
    deep_min: int = 60
    light_min: int = 240
    rem_min: int = 90
    awake_min: int = 30
    avg_spo2_pct: int = 97
    avg_stress_level: int = 35
    weight_kg: float = 87.5
    bmi: float = 28.6
    start_epoch_s: int = 1798498800
    sport: str = "walking"
    duration_s: int = 1800
    total_kcal: float = 150.0
    avg_hr_bpm: int = 100
    max_hr_bpm: int = 120


@dataclass
class Sample:
    epoch_s: int = 1798500000
    bpm: int = 72


class MapDataTest(unittest.TestCase):
    def test_full_day(self):
        data = map_data(
            today="2026-12-29",
            steps=[Rec()], consumption=[Rec()], activity=[Rec()],
            heart_rate_daily=[Rec()], heart_rate_samples=[Sample()],
            sleep=[Rec()], spo2=[Rec()], stress=[Rec()],
            weight=[Rec()], workouts=[Rec()],
            read_at=datetime(2026, 12, 29, tzinfo=timezone.utc),
        )
        self.assertEqual(data["steps_today"], 8911)
        self.assertEqual(data["distance_today"], 6.249)
        self.assertEqual(data["active_calories_today"], 870)
        self.assertEqual(data["activity_minutes_today"], 41)
        self.assertEqual(data["heart_rate_latest"], 72)
        self.assertEqual(data["heart_rate_resting"], 64)
        self.assertEqual(data["sleep_duration"], 420)
        self.assertEqual(data["spo2"], 97)
        self.assertEqual(data["stress_average"], 35)
        self.assertEqual(data["weight"], 87.5)
        self.assertEqual(data["last_workout_attrs"]["sport"], "walking")

    def test_missing_is_unknown_not_zero(self):
        data = map_data(today="2026-12-29")
        for key in (
            "steps_today", "distance_today", "sleep_duration", "spo2",
            "stress_average", "weight", "bmi", "last_workout",
            "heart_rate_latest",
        ):
            self.assertIsNone(data[key], key)

    def test_last_read_only_advances_with_new_figures(self):
        first = datetime(2026, 12, 30, 15, 0, tzinfo=timezone.utc)
        later = datetime(2026, 12, 30, 15, 20, tzinfo=timezone.utc)
        previous = {"steps_today": 2180, "last_read": first}
        same = stabilize_last_read(
            {"steps_today": 2180, "last_read": later}, previous
        )
        self.assertEqual(same["last_read"], first)
        changed = stabilize_last_read(
            {"steps_today": 2200, "last_read": later}, previous
        )
        self.assertEqual(changed["last_read"], later)
        self.assertEqual(
            stabilize_last_read({"steps_today": 1, "last_read": later}, None)[
                "last_read"
            ],
            later,
        )

    def test_other_day_not_used_for_today(self):
        data = map_data(today="2026-12-30", steps=[Rec()])
        self.assertIsNone(data["steps_today"])


if __name__ == "__main__":
    unittest.main()
