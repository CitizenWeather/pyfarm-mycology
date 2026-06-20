"""Tests for mycology behavior."""

import pytest

from pyfarm.crops import MemoryRegistry
from pyfarm.mycology import (
    ContaminationRiskLevel,
    MycologyBehavior,
)


@pytest.mark.asyncio
async def test_contamination_risk_assessment():
    registry = MemoryRegistry()
    behavior = MycologyBehavior(registry)

    # Normal conditions
    risk = await behavior.evaluate_contamination_risk(
        temperature=22.0,
        humidity=80.0,
    )
    assert risk.risk_level == ContaminationRiskLevel.LOW


@pytest.mark.asyncio
async def test_green_mold_risk():
    registry = MemoryRegistry()
    behavior = MycologyBehavior(registry)

    # Warm and very humid - green mold risk
    risk = await behavior.evaluate_contamination_risk(
        temperature=25.0,
        humidity=88.0,
    )
    assert risk.risk_level == ContaminationRiskLevel.HIGH


@pytest.mark.asyncio
async def test_cobweb_mold_risk():
    registry = MemoryRegistry()
    behavior = MycologyBehavior(registry)

    # Optimal cobweb conditions: 20-24°C and >90% humidity
    risk = await behavior.evaluate_contamination_risk(
        temperature=22.0,
        humidity=92.0,
    )
    assert risk.risk_level >= ContaminationRiskLevel.MODERATE


@pytest.mark.asyncio
async def test_stale_air_increases_risk():
    registry = MemoryRegistry()
    behavior = MycologyBehavior(registry)

    # Normal conditions but stale air
    risk = await behavior.evaluate_contamination_risk(
        temperature=22.0,
        humidity=80.0,
        airflow_cycles=10,  # Very stale
    )
    assert risk.risk_level >= ContaminationRiskLevel.MODERATE


@pytest.mark.asyncio
async def test_stage_compliance():
    registry = MemoryRegistry()
    behavior = MycologyBehavior(registry)

    # Check oyster in colonization stage
    result = await behavior.check_stage_compliance(
        cultivar_id="oyster-grey-strain-a",
        current_stage_index=0,
        temperature=22.0,
        humidity=78.0,
    )
    assert result["compliant"]


@pytest.mark.asyncio
async def test_stage_non_compliance():
    registry = MemoryRegistry()
    behavior = MycologyBehavior(registry)

    # Temperature out of range for colonization
    result = await behavior.check_stage_compliance(
        cultivar_id="oyster-grey-strain-a",
        current_stage_index=0,
        temperature=28.0,  # Too hot
        humidity=75.0,
    )
    assert not result["compliant"]
    assert len(result["alerts"]) > 0


@pytest.mark.asyncio
async def test_symptom_diagnosis():
    registry = MemoryRegistry()
    behavior = MycologyBehavior(registry)

    # Green/powder indicates green mold
    diagnoses = await behavior.diagnose_symptoms("green powder visible on substrate")
    assert any("green" in d.lower() for d in diagnoses)

    # Cobweb-like indicates cobweb mold
    diagnoses = await behavior.diagnose_symptoms("white cobweb filaments appearing")
    assert any("cobweb" in d.lower() for d in diagnoses)


@pytest.mark.asyncio
async def test_mitigation_protocol():
    registry = MemoryRegistry()
    behavior = MycologyBehavior(registry)

    # Get green mold mitigation at colonization
    protocol = await behavior.get_mitigation_protocol(
        pathogen_name="green_mold",
        stage_name="colonization",
    )
    assert "cool" in protocol.lower() or "temperature" in protocol.lower()

    # Get cobweb mitigation at fruiting
    protocol = await behavior.get_mitigation_protocol(
        pathogen_name="cobweb_mold",
        stage_name="fruiting",
    )
    assert len(protocol) > 0
