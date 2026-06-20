"""Contamination risk assessment for mushroom cultivation."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Optional

from pyfarm.mycology.models import (
    ContaminationPathogen,
    ContaminationRisk,
    ContaminationRiskLevel,
)


class ContaminationAssessment:
    """Evaluates contamination risk based on environmental conditions."""

    def __init__(self):
        """Initialize contamination assessment."""
        self._last_air_exchange: Optional[datetime] = None
        self._stale_air_threshold = timedelta(hours=12)

    def assess_risk(
        self,
        temperature: float,
        humidity: float,
        airflow_cycles_since_last_exchange: int = 0,
    ) -> ContaminationRisk:
        """Assess contamination risk based on environment.

        Args:
            temperature: Current temperature in Celsius
            humidity: Current humidity as percentage
            airflow_cycles_since_last_exchange: Gas exchange cycles since last refresh

        Returns:
            Contamination risk assessment
        """
        risk_level = ContaminationRiskLevel.LOW
        pathogens = []
        mitigations = []

        # Green mold (Trichoderma) - favors warm, humid, stagnant conditions
        if temperature > 24 and humidity > 85:
            risk_level = ContaminationRiskLevel.HIGH
            pathogens.append(ContaminationPathogen.GREEN_MOLD)
            mitigations.append(
                "Reduce temperature below 24°C and humidity to 75-85%. Increase air exchange."
            )

        # Cobweb mold (Dactylium) - prefers 20-24°C and very high humidity
        if 20 <= temperature <= 24 and humidity > 90:
            if risk_level != ContaminationRiskLevel.HIGH:
                risk_level = ContaminationRiskLevel.MODERATE
            pathogens.append(ContaminationPathogen.COBWEB_MOLD)
            if not mitigations:
                mitigations.append("Reduce humidity to 80-85% and increase air exchange.")

        # Bacterial blotch - favors warm, very wet conditions
        if temperature > 22 and humidity > 95:
            risk_level = ContaminationRiskLevel.HIGH
            pathogens.append(ContaminationPathogen.BACTERIAL_BLOTCH)
            mitigations.append(
                "Reduce humidity to <90% and increase ventilation. "
                "Avoid direct water contact on substrates."
            )

        # Stale air increases risk across all pathogens
        if airflow_cycles_since_last_exchange > 6:
            if risk_level == ContaminationRiskLevel.LOW:
                risk_level = ContaminationRiskLevel.MODERATE
            elif risk_level == ContaminationRiskLevel.MODERATE:
                risk_level = ContaminationRiskLevel.HIGH
            mitigations.append("Increase gas exchange immediately - air is stale.")

        # Trichoderma also favors stagnant air
        if airflow_cycles_since_last_exchange > 8:
            if ContaminationPathogen.TRICHODERMA not in pathogens:
                pathogens.append(ContaminationPathogen.TRICHODERMA)

        # Low temperature reduces some risks
        if temperature < 15:
            risk_level = max(
                ContaminationRiskLevel.LOW,
                risk_level,
            )  # Can't drop below low

        return ContaminationRisk(
            temperature=temperature,
            humidity=humidity,
            airflow_stale_hours=airflow_cycles_since_last_exchange * 2,  # Approximate
            risk_level=risk_level,
            likely_pathogens=pathogens,
            mitigation="\n".join(mitigations) if mitigations else "Conditions favorable.",
        )

    @staticmethod
    def get_stage_optimal_conditions(stage_name: str) -> dict:
        """Get optimal conditions for a mushroom stage.

        Args:
            stage_name: Stage name (colonization, pinning, fruiting)

        Returns:
            Dict with optimal temperature and humidity ranges
        """
        stages = {
            "colonization": {
                "temperature_min": 18,
                "temperature_max": 25,
                "humidity_min": 65,
                "humidity_max": 85,
            },
            "pinning": {
                "temperature_min": 12,
                "temperature_max": 20,
                "humidity_min": 85,
                "humidity_max": 95,
            },
            "fruiting": {
                "temperature_min": 12,
                "temperature_max": 20,
                "humidity_min": 80,
                "humidity_max": 90,
            },
        }
        return stages.get(stage_name, {})

    @staticmethod
    def diagnose_visual_symptoms(symptom_description: str) -> list[str]:
        """Diagnose contamination based on visual symptoms.

        Args:
            symptom_description: Description of visible symptoms

        Returns:
            List of likely contaminants
        """
        symptoms_lower = symptom_description.lower()
        likely = []

        if any(word in symptoms_lower for word in ["green", "powder", "dust"]):
            likely.append("Green mold (Trichoderma)")

        if any(word in symptoms_lower for word in ["cobweb", "white", "filament", "web"]):
            likely.append("Cobweb mold (Dactylium)")

        if any(word in symptoms_lower for word in ["yellow", "blotch", "bacterial", "wet"]):
            likely.append("Bacterial blotch")

        if any(word in symptoms_lower for word in ["black", "dark", "mold"]):
            likely.append("Unidentified mold - isolate and monitor")

        return likely if likely else ["Unable to determine - photo recommended"]
