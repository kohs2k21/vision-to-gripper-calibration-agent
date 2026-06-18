# LLM Agent Robot Calibration: New Repository Plan

## 1. Project Reframing

### Working title

**LLM-Agent-Assisted Vision-to-Gripper Calibration for RaccoonBot**

Suggested repository name: `raccoon-calibration-agent`

### Research objective

Build and evaluate a semi-automatic calibration system that reduces the mismatch between an object's vision coordinate and the RaccoonBot gripper's actual grasp coordinate.

The numerical correction remains deterministic and bounded. The LLM Agent manages the procedure, classifies failures, chooses among predefined recovery actions, checks safety constraints, and produces reusable calibration guidance.

### Explicit non-goals

- General natural-language task planning
- Arbitrary Python code generation and execution
- Streamlit or another GUI
- General YOLO benchmark work
- Multiple manipulation tasks such as pen writing
- LLM-generated robot coordinates or unrestricted motor commands

These can remain in the original `Vision-LLM-TAMP` repository. The new repository should stay focused on calibration and cylinder grasping.

## 2. Core Research Question

> Does an LLM-assisted closed-loop calibration process improve grasp reliability or reduce human intervention compared with both no calibration and the same deterministic calibration loop without an LLM?

This requires three primary conditions:

| Condition | Name | Purpose |
|---|---|---|
| C0 | Raw Vision | Measures the uncalibrated baseline |
| C1 | Deterministic Closed Loop | Isolates the benefit of CV feedback and bounded numerical correction |
| C2 | LLM-Agent-Assisted Closed Loop | Measures the additional benefit and cost of Agent decisions |

Manual five-point teaching is a bootstrap and diagnostic tool, not the main experimental condition. If time permits, it may be reported separately as an engineering reference baseline.

## 3. System Boundary

```text
Camera
  -> A4 workspace / ArUco detection
  -> cylinder center detection
  -> gripper marker detection
  -> error measurement
  -> bounded calibration controller
  -> safety gate
  -> RaccoonBot motion
  -> grasp/placement observation
  -> trial log

LLM Agent
  -> receives structured observations and failure history
  -> selects only from predefined recovery actions
  -> explains the decision and updates the run procedure
  -> never sends raw coordinates directly to the robot
```

### Responsibility split

| Component | Responsibility |
|---|---|
| CV | Measure object, gripper marker, workspace, and final placement |
| Calibration controller | Compute bounded `dx`, `dy`, and staged Z updates |
| Safety gate | Reject unreachable or unsafe motion before hardware execution |
| LLM Agent | Diagnose failure and select an allowed recovery policy |
| Operator | Place/reset the cylinder and stop the system when physical risk is observed |

## 4. New Repository Layout

```text
raccoon-calibration-agent/
|-- README.md
|-- AGENTS.md
|-- pyproject.toml
|-- .env.example
|-- configs/
|   |-- workspace.yaml
|   |-- robot.yaml
|   |-- calibration.yaml
|   `-- experiments.yaml
|-- assets/
|   `-- aruco_a4_sheet.png
|-- src/raccoon_calibration/
|   |-- cli.py
|   |-- vision/
|   |   |-- workspace_detector.py
|   |   |-- cylinder_detector.py
|   |   |-- gripper_marker_detector.py
|   |   `-- observation.py
|   |-- robot/
|   |   |-- adapter.py
|   |   |-- primitives.py
|   |   `-- safety.py
|   |-- calibration/
|   |   |-- model.py
|   |   |-- controller.py
|   |   |-- z_search.py
|   |   |-- session.py
|   |   `-- store.py
|   |-- agent/
|   |   |-- policy.py
|   |   |-- schemas.py
|   |   |-- prompts.py
|   |   `-- provider.py
|   `-- evaluation/
|       |-- trial_logger.py
|       |-- metrics.py
|       `-- report.py
|-- scripts/
|   |-- camera_preflight.py
|   |-- robot_smoke_test.py
|   |-- teach_five_points.py
|   |-- calibrate.py
|   `-- run_experiment.py
|-- tests/
|   |-- unit/
|   |-- fixtures/
|   `-- hardware/
|-- data/
|   |-- calibration/.gitkeep
|   `-- trials/.gitkeep
`-- docs/
    |-- experiment_protocol.md
    |-- hardware_setup.md
    |-- failure_taxonomy.md
    `-- migration_notes.md
```

## 5. Migration Scope

### Move after cleanup

| Current file | New destination | Required change |
|---|---|---|
| `src/vision/coordinate_transformer.py` | `vision/workspace_detector.py` | Fix encoding, rename paper coordinates, define marker order explicitly |
| `src/vision/color_cylinder_detector.py` | `vision/cylinder_detector.py` | Make HSV ranges configurable and return typed observations |
| `src/robot/workspace_transform.py` | `calibration/model.py` | Separate transform model, residual correction, and persistence |
| `src/robot/action_primitives.py` | `robot/primitives.py` | Remove duplicate methods and separate hardware adapter from safe primitives |
| `src/app/camera.py` | internal camera utility | Keep only capture/open/retry logic |
| `src/app/camera_preflight.py` | `scripts/camera_preflight.py` | Adapt log schema |
| `src/app/robot_smoke_test.py` | `scripts/robot_smoke_test.py` | Retain explicit confirmation gates |
| `src/app/teach_capture.py` | `scripts/teach_five_points.py` | Keep as bootstrap/reference tool |
| `data/generate_print_sheet.py` and sheet | `assets/` plus generation script | Record exact printed dimensions and marker-center coordinates |
| `RaccoonBot.md` | `docs/hardware_setup.md` | Keep only verified API behavior |

### Do not migrate initially

- Streamlit GUI and all GUI entry points
- General CLI natural-language task loop
- LLM code-generation prompt and arbitrary execution path
- FactChat/Gemini model benchmark runner and pricing tables
- Pen-writing demo profile
- Generic YOLO path unless color detection proves insufficient
- Old generated logs, local calibration values, and API keys

The old repository remains an archive and source of reference. Files should be copied into a fresh repository only after cleanup; do not rewrite the old Git history into the new project.

## 6. Calibration Design

### Coordinate frames

Use distinct names throughout the code and logs:

- `pixel_px`: camera image coordinates
- `paper_cm`: A4 planar coordinates produced by homography
- `robot_cm`: RaccoonBot command coordinates
- `gripper_marker_paper_cm`: observed gripper reference point
- `object_paper_cm`: observed cylinder center

Before implementation, choose one A4 origin and keep it fixed. The Notion draft uses the physical top-left paper corner, while the current code is based on ArUco marker centers. The recommended implementation is to keep marker-center coordinates as measured constants but expose a physical paper coordinate frame whose origin is the A4 top-left corner.

### XY correction

The controller, not the LLM, applies:

```text
error = object_paper_cm - gripper_marker_paper_cm
step = clamp(alpha * error, -max_step_xy, +max_step_xy)
offset_next = offset_current + step
```

Initial pilot values:

- `alpha = 0.5`
- `max_step_xy_cm = 0.5`
- `xy_threshold_cm = 1.0`
- hard iteration cap: `15`

Store both global affine transform parameters and local residuals. Four corner anchors may use bilinear residual interpolation; the center point is retained as an independent validation/diagnostic point rather than silently mixed into a four-corner interpolation model.

### Z correction

Run Z search only after XY convergence. Use discrete, bounded candidates and require operator confirmation during pilot runs.

- Start from verified `safe_z`
- Move to `approach_z`
- Decrease by `z_step_cm = 0.5`
- Stop on success, table-contact risk, range rejection, or maximum attempts

Do not infer Z from a single overhead camera image.

### Agent action space

The LLM must return a schema-constrained action such as:

```json
{
  "failure_type": "PUSHED_OBJECT",
  "action": "REDUCE_XY_STEP",
  "reason": "The object moved during the last descent.",
  "confidence": 0.82
}
```

Allowed actions should be finite, for example:

- `RETRY_OBSERVATION`
- `REQUEST_USER_RESET`
- `REDUCE_XY_STEP`
- `INCREASE_APPROACH_Z`
- `CONTINUE_XY_CALIBRATION`
- `START_Z_SEARCH`
- `ABORT_SESSION`

Every action is validated by deterministic code before use.

## 7. Implementation Milestones

### M0: Repository bootstrap and reproducibility

- Create fresh Git repository and Python package
- Add configuration schemas, `.env.example`, lockfile, and test layout
- Document camera, paper, robot, gripper, and marker placement
- Add a session manifest containing hardware/config versions

Exit criterion: a new machine can install the package and run unit tests without hardware.

### M1: Measurement pipeline

- Detect all four workspace markers
- Detect one cylinder inside the marker polygon
- Detect the gripper marker while the arm is hovering
- Emit a synchronized typed observation with confidence and timestamp
- Reject stale, missing, or out-of-workspace observations

Exit criterion: at all calibration positions, object and gripper-marker coordinates are visible and repeatable; save a no-motion observation log.

### M2: Safe deterministic calibration

- Implement hardware adapter and mock adapter
- Centralize range, speed, Z-order, and timeout checks
- Implement bounded XY loop and staged Z search
- Persist versioned calibration sessions atomically
- Resume interrupted sessions without reusing stale observations

Exit criterion: C1 completes a pilot session without an LLM and never emits an unchecked robot command.

### M3: Closed-loop physical validation

- Run four corner calibration anchors
- Use center as a diagnostic holdout
- Validate grasp at separate test points
- Tune thresholds only from pilot data
- Freeze configuration before comparative experiments

Exit criterion: repeatable grasp improvement is observed and the physical setup no longer changes between conditions.

### M4: LLM Agent integration

- Define failure taxonomy and structured Agent input/output
- Add Gemini provider behind one interface
- Log prompts, model, tokens, latency, response, validated action, and fallback
- Use deterministic fallback when API or schema validation fails
- Generate a session-specific calibration procedure summary; do not overwrite repository `AGENTS.md` automatically

Exit criterion: C2 can complete the same protocol, and disabling the Agent produces C1 with no other behavioral changes.

### M5: Controlled experiment and reporting

- Randomize or counterbalance condition order
- Reset the cylinder using a printed placement guide
- Record every exclusion and operator intervention
- Generate CSV/JSON summaries and plots from immutable raw JSONL logs
- Report success, error, time, interventions, safety events, and LLM cost

Exit criterion: the complete analysis can be regenerated from committed code plus archived raw logs.

## 8. Experiment Protocol

### Calibration points

Use four anchors 4 cm inward from the physical paper corners, subject to robot reachability. Do not place the cylinder over an ArUco marker. Use the center as a fifth diagnostic point.

### Test points

Use different coordinates from calibration, initially 5 cm inward from each corner. Add center and edge-midpoint points only after the primary protocol is stable.

### Trial sequence

1. Fix camera, paper, robot base, lighting, and gripper-marker placement.
2. Run camera and robot preflight checks.
3. Load the frozen experiment configuration.
4. Place the cylinder using the printed position guide.
5. Capture the pre-action observation.
6. Run C0, C1, or C2 according to the randomized schedule.
7. Capture final placement and classify outcome.
8. Record human reset/intervention and physical anomalies.
9. Return the robot to the verified home pose.

### Primary metrics

- Grasp success rate
- Pick-and-place success rate
- Initial and final XY error
- Placement error
- Calibration iterations and elapsed time
- User intervention count
- Safety violation and object push/tip-over rates
- C2 LLM calls, input/output tokens, latency, and estimated cost

### Agent-specific comparison

Report the incremental value of C2 over C1, not only C2 over C0:

- additional success percentage points
- interventions avoided
- recovery decisions accepted/rejected
- added latency and API cost
- deterministic fallback rate

## 9. Data Contracts

Keep raw events append-only. A session should contain:

```text
session.json             hardware/config/model versions
observations.jsonl       CV measurements with timestamps
commands.jsonl           requested, validated, and executed commands
agent_decisions.jsonl    prompt metadata and structured decisions
trials.jsonl             outcomes and failure labels
calibration.json         final parameters plus provenance
```

Never commit `.env`, personal API keys, raw camera video by default, or machine-specific serial identifiers. Commit anonymized sample fixtures for tests.

## 10. Risks and Design Decisions to Resolve First

1. **Gripper marker visibility:** verify a mount position that remains visible at hover and descent without changing the effective grasp center.
2. **Coordinate definition:** reconcile physical A4 corners with current marker-center coordinates before collecting new data.
3. **Robot reachability:** validate all proposed anchor and test points before freezing the protocol.
4. **Ground-truth outcome:** define whether success is manual annotation, CV-based final position, or both.
5. **Agent contribution:** keep C1 and C2 identical except for Agent decisions to avoid a confounded comparison.
6. **Occlusion:** capture the object before approach and the gripper marker at hover; reject observations when the relevant target is occluded instead of reusing old frames silently.
7. **Mechanical drift:** mark the robot base, paper, and camera positions and start a new calibration session whenever one moves.

## 11. Immediate Execution Order

1. Freeze and archive the current repository state; do not delete it.
2. Create `raccoon-calibration-agent` as an empty repository with no copied Git history.
3. Copy only the M0/M1 files listed above and clean their encoding/API boundaries.
4. Attach and validate a visible gripper marker before writing the calibration loop.
5. Standardize the A4 coordinate frame and print calibration/test placement guides.
6. Implement observation logging and deterministic C1 first.
7. Complete a safe C1 pilot before introducing any LLM call.
8. Add C2 as a constrained policy layer and run the controlled comparison.

## 12. Definition of Done

The project is complete when a fresh calibration session can safely produce a versioned `calibration.json`, improve grasp performance at unseen test points, explain every Agent intervention through structured logs, fall back safely without an API, and regenerate the final comparison tables from raw experiment data.
