"""Data models for mycology."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class ContaminationPathogen(str, Enum):
    """Known contamination pathogens."""
    GREEN_MOLD = "green_mold"
    COBWEB_MOLD = "cobweb_mold"
    BACTERIAL_BLOTCH = "bacterial_blotch"
    TRICHODERMA = "trichoderma"
    COMPETITOR_MOLD = "competitor_mold"


class ContaminationRiskLevel(str, Enum):
    """Contamination risk severity."""
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class ContaminationRisk:
    """Assessment of contamination risk."""
    temperature: float = 22.0
    humidity: float = 80.0
    airflow_stale_hours: int = 0
    risk_level: ContaminationRiskLevel = ContaminationRiskLevel.LOW
    likely_pathogens: list[ContaminationPathogen] = field(default_factory=list)
    mitigation: str = ""


@dataclass
class MushroomPhenoPhase:
    """Mushroom-specific phenological phase."""
    phase_name: str = ""
    humidity_min_pct: float = 80.0
    humidity_max_pct: float = 95.0
    temperature_min: float = 15.0
    temperature_max: float = 20.0
    co2_max_ppm: Optional[float] = None
    gas_exchange_required: bool = True
    light_required: bool = False
    expected_duration_days: int = 7

    def __post_init__(self):
        if not self.phase_name:
            raise ValueError("phase_name is required")
        if not 0 <= self.humidity_min_pct <= 100:
            raise ValueError("humidity_min_pct must be between 0 and 100")
