"""Mycology behavior for mushroom cultivation."""

from __future__ import annotations

from typing import Optional

from pyfarm.crops.registry import CultivarRegistry
from pyfarm.mycology.contamination import ContaminationAssessment
from pyfarm.mycology.models import ContaminationRisk, MushroomPhenoPhase


class MycologyBehavior:
    """Mushroom-specific behavior and contamination alerts."""

    def __init__(self, registry: CultivarRegistry):
        """Initialize mycology behavior.

        Args:
            registry: Cultivar registry for mushroom data
        """
        self.registry = registry
        self.assessment = ContaminationAssessment()

    async def evaluate_contamination_risk(
        self,
        temperature: float,
        humidity: float,
        airflow_cycles: int = 0,
    ) -> ContaminationRisk:
        """Evaluate contamination risk.

        Args:
            temperature: Current temperature in Celsius
            humidity: Current humidity percentage
            airflow_cycles: Gas exchange cycles since last refresh

        Returns:
            Contamination risk assessment
        """
        return self.assessment.assess_risk(temperature, humidity, airflow_cycles)

    async def check_stage_compliance(
        self,
        cultivar_id: str,
        current_stage_index: int,
        temperature: float,
        humidity: float,
    ) -> dict:
        """Check if current conditions comply with stage requirements.

        Args:
            cultivar_id: Mushroom cultivar ID
            current_stage_index: Current phenophase index
            temperature: Current temperature
            humidity: Current humidity

        Returns:
            Dict with compliance status and alerts
        """
        cultivar = await self.registry.get_cultivar(cultivar_id)
        if not cultivar:
            raise ValueError(f"Cultivar {cultivar_id} not found")

        if current_stage_index >= len(cultivar.phenophases):
            raise ValueError(f"Stage index {current_stage_index} out of range")

        stage = cultivar.phenophases[current_stage_index]
        alerts = []

        # Check temperature
        if not stage.temperature.contains(temperature):
            alerts.append(
                f"Temperature {temperature}°C outside range {stage.temperature.min}-{stage.temperature.max}°C"
            )

        # Check humidity
        if not stage.humidity.contains(humidity):
            alerts.append(
                f"Humidity {humidity}% outside range {stage.humidity.min}-{stage.humidity.max}%"
            )

        return {
            "compliant": len(alerts) == 0,
            "alerts": alerts,
            "stage_name": stage.stage if hasattr(stage, "stage") else "unknown",
        }

    async def diagnose_symptoms(self, symptom_description: str) -> list[str]:
        """Diagnose contamination from visual symptoms.

        Args:
            symptom_description: Description of visible issues

        Returns:
            List of likely pathogens
        """
        return self.assessment.diagnose_visual_symptoms(symptom_description)

    async def get_mitigation_protocol(
        self,
        pathogen_name: str,
        stage_name: str,
    ) -> str:
        """Get mitigation protocol for a pathogen at a stage.

        Args:
            pathogen_name: Name of pathogen
            stage_name: Current stage name

        Returns:
            Mitigation protocol text
        """
        protocols = {
            "green_mold": {
                "colonization": (
                    "Maintain cool (20-24°C) and dry (70-80% RH). "
                    "Increase FAE (fresh air exchange). "
                    "Remove contaminated substrate immediately."
                ),
                "pinning": (
                    "Reduce humidity to 85-90% temporarily. "
                    "Increase fan speed. "
                    "Check for competing mushroom pins in affected area."
                ),
                "fruiting": (
                    "Isolate affected mushrooms. "
                    "Harvest nearby healthy mushrooms immediately. "
                    "Consider removal of entire tub if contamination spreads."
                ),
            },
            "cobweb_mold": {
                "colonization": (
                    "Ensure good air exchange. "
                    "Don't mist directly on substrate. "
                    "Increase temperature slightly (22-24°C) if safe."
                ),
                "pinning": (
                    "Remove affected fruiting bodies and immediately discard. "
                    "Increase air exchange significantly. "
                    "Let pins develop faster by reducing humidity slightly."
                ),
                "fruiting": (
                    "Harvest unaffected mushrooms immediately. "
                    "Remove fruiting block from fruiting chamber. "
                    "Compost and sterilize chamber before next use."
                ),
            },
            "bacterial_blotch": {
                "colonization": (
                    "Mist less frequently, only when necessary. "
                    "Ensure proper drainage from substrate. "
                    "Maintain cooler temperatures (20-22°C)."
                ),
                "pinning": (
                    "Stop misting affected areas. "
                    "Increase air exchange dramatically. "
                    "Isolate block if possible."
                ),
                "fruiting": (
                    "Don't harvest mushrooms with visible blotches. "
                    "Harvest healthy mushrooms and discard affected ones. "
                    "Reduce humidity and improve ventilation."
                ),
            },
        }

        default_protocol = (
            "Isolate affected substrate or mushrooms. "
            "Increase ventilation and reduce humidity. "
            "Monitor closely for spread."
        )

        pathogen_key = pathogen_name.lower().replace(" ", "_").replace("(", "").replace(")", "")
        return (
            protocols.get(pathogen_key, {}).get(stage_name.lower(), default_protocol)
        ) or default_protocol
