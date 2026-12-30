"""Map Mi Fitness cloud records to sensor values.

Pure functions, no Home Assistant imports, so they are unit-tested offline
with synthetic fixtures. Missing data stays ``None`` (unknown in Home
Assistant), never an invented zero.
"""

from __future__ import annotations

from datetime import datetime, timezone


def _by_date(records, date_str):
    for record in records or []:
        if getattr(record, "date", None) == date_str:
            return record
    return None


def _latest(records, key):
    records = [r for r in (records or []) if getattr(r, key, None) is not None]
    if not records:
        return None
    return max(records, key=lambda r: getattr(r, key))


def map_data(
    *,
    today: str,
    steps=None,
    consumption=None,
    activity=None,
    heart_rate_daily=None,
    heart_rate_samples=None,
    sleep=None,
    spo2=None,
    stress=None,
    weight=None,
    workouts=None,
    pai=None,
    vo2max=None,
    read_at: datetime | None = None,
) -> dict:
    """Build the sensor value dict from domain record lists."""
    data: dict = {}

    # A successful read with no row for today yet (just after midnight,
    # before the first sync) is a real zero for the daily totals, not
    # unknown. ``None`` lists mean the read itself failed: unknown.
    step = _by_date(steps, today)
    data["steps_today"] = step.steps if step else (0 if steps is not None else None)
    data["distance_today"] = (
        round(step.distance_m / 1000, 3)
        if step and step.distance_m is not None
        else (0 if steps is not None else None)
    )

    cons = _by_date(consumption, today)
    act = _by_date(activity, today)
    active = None
    if cons is not None and cons.active_kcal is not None:
        active = cons.active_kcal
    elif act is not None:
        active = act.active_kcal
    if active is not None:
        data["active_calories_today"] = round(active)
    else:
        data["active_calories_today"] = (
            0 if (consumption is not None or activity is not None) else None
        )
    if act is not None and act.activity_min is not None:
        data["activity_minutes_today"] = act.activity_min
    else:
        data["activity_minutes_today"] = 0 if activity is not None else None

    hr = _by_date(heart_rate_daily, today)
    data["heart_rate_resting"] = hr.resting_bpm if hr else None
    data["heart_rate_average"] = hr.avg_bpm if hr else None
    data["heart_rate_max"] = hr.max_bpm if hr else None

    sample = _latest(heart_rate_samples, "epoch_s")
    data["heart_rate_latest"] = sample.bpm if sample else None
    data["heart_rate_latest_at"] = (
        datetime.fromtimestamp(sample.epoch_s, tz=timezone.utc) if sample else None
    )

    sleep_record = _latest(
        [r for r in (sleep or []) if r.asleep_min is not None], "epoch_s"
    )
    data["sleep_duration"] = sleep_record.asleep_min if sleep_record else None
    for key, attr in (
        ("sleep_deep", "deep_min"),
        ("sleep_light", "light_min"),
        ("sleep_rem", "rem_min"),
        ("sleep_awake", "awake_min"),
    ):
        data[key] = getattr(sleep_record, attr) if sleep_record else None
    data["sleep_date"] = sleep_record.date if sleep_record else None

    spo2_record = _by_date(spo2, today) or _latest(spo2, "epoch_s")
    data["spo2"] = spo2_record.avg_spo2_pct if spo2_record else None

    stress_record = _by_date(stress, today) or _latest(stress, "epoch_s")
    data["stress_average"] = (
        stress_record.avg_stress_level if stress_record else None
    )

    weighing = _latest(weight, "epoch_s")
    data["weight"] = weighing.weight_kg if weighing else None
    data["bmi"] = weighing.bmi if weighing else None

    workout = _latest(workouts, "start_epoch_s")
    data["last_workout"] = (
        datetime.fromtimestamp(workout.start_epoch_s, tz=timezone.utc)
        if workout
        else None
    )
    data["last_workout_attrs"] = (
        {
            "sport": workout.sport,
            "duration_s": workout.duration_s,
            "distance_m": workout.distance_m,
            "active_kcal": workout.active_kcal,
            "total_kcal": workout.total_kcal,
            "avg_hr_bpm": workout.avg_hr_bpm,
            "max_hr_bpm": workout.max_hr_bpm,
            "steps": workout.steps,
        }
        if workout
        else {}
    )

    pai_point = _latest(pai, "epoch_s")
    data["pai"] = pai_point.value if pai_point else None
    vo2_point = _latest(vo2max, "epoch_s")
    data["vo2max"] = vo2_point.value if vo2_point else None

    data["last_read"] = read_at
    return data


def stabilize_last_read(data: dict, previous: dict | None) -> dict:
    """Keep the previous last-read stamp while the figures do not change.

    The stamp is the time the cloud last gave new figures, not the time
    of the last poll. Advancing it on every poll would write a state
    change (and a logbook/activity entry) every 20 minutes even when
    nothing changed.
    """
    if not previous or previous.get("last_read") is None:
        return data
    changed = any(
        data.get(key) != previous.get(key)
        for key in set(data) | set(previous)
        if key != "last_read"
    )
    if not changed:
        data = {**data, "last_read": previous["last_read"]}
    return data
