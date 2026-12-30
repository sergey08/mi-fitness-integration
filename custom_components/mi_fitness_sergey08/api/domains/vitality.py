# Original code for this integration (not adapted from Jenwein/mifit).
"""PAI and VO2max raw rows from the fitness-data endpoint.

Keys ``pai`` and ``vo2max`` (the app's pai_record / v02max_record tables).
The value dict shape varies by device firmware, so the figure is read
from the first usable of the known field names. An account whose
devices never record them returns no rows: unknown, never zero."""

from __future__ import annotations
from ..domains.base import DomainResult, as_int, as_positive_float, decode_value, register
from ..domains.raw_window import fetch_raw_window
from ..models.vitality import VitalityPoint
from ..transport import Transport

_FIELDS = {
    "pai": ("pai", "total_pai", "pai_value", "value"),
    "vo2max": ("vo2max", "vo2_max", "v02max", "value"),
}

def _fetch(t, key, start, end):
    kept, unusable, stalled = fetch_raw_window(t, key, start, end)
    result = DomainResult()
    for entry in kept:
        value, problem = decode_value(entry)
        if problem is not None:
            continue
        result.raw.append(value)
        figure = None
        for field in _FIELDS[key]:
            figure = as_positive_float(value.get(field))
            if figure is not None:
                break
        if figure is None:
            continue
        result.records.append(VitalityPoint(epoch_s=as_int(entry["time"]), value=figure))
    return result

@register("pai")
def fetch_pai(t: Transport, start_epoch_s: int, end_epoch_s: int) -> DomainResult:
    return _fetch(t, "pai", start_epoch_s, end_epoch_s)

@register("vo2max")
def fetch_vo2max(t: Transport, start_epoch_s: int, end_epoch_s: int) -> DomainResult:
    return _fetch(t, "vo2max", start_epoch_s, end_epoch_s)
