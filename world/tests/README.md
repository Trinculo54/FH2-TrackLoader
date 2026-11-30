# world/tests

Tests for the track writer. Empty for now. **To be filled from suderek's `tests/test_*.py`**, as sources only (no
`__pycache__`).

Two kinds, kept apart:

- tests that need no game files run on CI (`test_*.py` here);
- round trips against the game's own files (a stock track reproduced byte for byte) run on your own PC, with the
  path to your game folder passed in. They are skipped when no path is given.
