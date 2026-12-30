# Original code for this integration (not adapted from Jenwein/mifit).
"""PAI and VO2max records."""

from __future__ import annotations
from dataclasses import dataclass

@dataclass
class VitalityPoint:
    epoch_s: int
    value: float
