# HarnessUnboxed

KiCad project for the OBD-C HarnessUnBoxed harness.

## Project files

- `HarnessUnBoxed.kicad_pro`, `HarnessUnBoxed.kicad_sch`, `HarnessUnBoxed.kicad_pcb` — KiCad project, schematic and board
- `fp-lib-table`, `fabrication-toolkit-options.json` — project settings
- `JLC2KiCad_lib/` — footprints, symbols and 3D models for the JLC parts used in the design

The `fp-lib-table` also references the shared `part` footprint library at `../kicad_common/part.pretty`, which lives in the parent [OpenpilotHardware](https://github.com/dzid26/OpenpilotHardware) repository rather than in this one.
