# Migration Notes

Source repository: `Vision-LLM-TAMP`

## Reused concepts

- A4 ArUco marker-center coordinates
- HSV cylinder detection thresholds
- RaccoonBot Cartesian limits
- Five-point teaching as a bootstrap/diagnostic utility
- Mock-first robot control

## Intentionally rewritten

- Corrupted text encoding was not copied.
- Robot hardware access is separated from safety validation.
- Duplicate `pick_and_place` implementations were not migrated.
- GUI and arbitrary LLM-generated Python execution were excluded.
- Local calibration values and teach-point logs were excluded.

## Next migration slice

1. Workspace homography detector with explicit `paper_cm` coordinates.
2. Configurable cylinder detector with marker-polygon filtering.
3. Gripper marker detector and synchronized observation capture.
4. Real RaccoonBot adapter behind explicit operator confirmation.
