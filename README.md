# pyfarm-mycology

Mushroom-specific cultivation protocols and contamination alerts.

## Purpose

Embed mushroom cultivation best practices and contamination risk detection.

## Phase 1 Scope

- **Sterile Technique Guards** — Temperature/humidity thresholds triggering contamination alerts
- **Phenophase Workflow** — Colonization → pinning → fruiting → harvest with stage-specific conditions
- **Contamination ID** — Green mold, cobweb, bacterial blotch; visual cues + environmental patterns
- **Gas Exchange Monitoring** — Detect stale air conditions
- **GrowSpec Templates** — Pre-built specs for oyster, shiitake, lion's mane

## Not in Phase 1

- Vision-based contamination detection (Phase 3: pyfarm-vision)
- Agar/liquid culture automation
- Spawn supplier integration (Phase 2+ commerce)

## Integration

- Extends pyfarm-crops with mushroom-specific phenophases
- Provides example GrowSpecs to pyfarm-protocols
- Logs contamination risks to pyfarm-observability

## Development

```bash
pip install -e ".[dev]"
pytest tests/
```
