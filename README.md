# Vision-to-Gripper Calibration Agent

Semi-automatic calibration research for reducing the mismatch between camera-detected cylinder coordinates and RaccoonBot grasp coordinates.

The numerical update is deterministic and bounded. The LLM Agent may classify failures and select only predefined recovery actions; it never emits unrestricted robot coordinates.

## Experiment conditions

- `C0`: raw vision coordinate
- `C1`: deterministic closed-loop calibration
- `C2`: LLM-agent-assisted closed-loop calibration

## Quick start

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
calibration-harness mock-session
pytest
```

Real hardware support is intentionally opt-in and will be added after the mock safety harness and vision observation pipeline pass their tests.

