"""Tests for mycology models."""

import pytest

from pyfarm.mycology.models import ContaminationRisk, ContaminationRiskLevel, MushroomPhenoPhase


def test_contamination_risk_creation():
    risk = ContaminationRisk(
        temperature=22.0,
        humidity=95.0,
        risk_level=ContaminationRiskLevel.HIGH,
    )
    assert risk.temperature == 22.0
    assert risk.humidity == 95.0
    assert risk.risk_level == ContaminationRiskLevel.HIGH


def test_mushroom_phenophase_creation():
    phase = MushroomPhenoPhase(
        phase_name="colonization",
        humidity_min_pct=75,
        expected_duration_days=21,
    )
    assert phase.phase_name == "colonization"
    assert phase.humidity_min_pct == 75


def test_mushroom_phenophase_invalid_humidity():
    with pytest.raises(ValueError):
        MushroomPhenoPhase(phase_name="fruiting", humidity_min_pct=150)


def test_mushroom_phenophase_missing_phase_name():
    with pytest.raises(ValueError):
        MushroomPhenoPhase(expected_duration_days=7)
