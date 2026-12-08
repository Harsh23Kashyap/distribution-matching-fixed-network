# validate

- validate_extension.py: separately written validator (standard library only, imports no producer module). Recomputes the primary endpoint from the raw per-seed files and rejects planted corruptions. Writes results/extension-validation.json.
- compare_rerun.py: compares a clean rerun of one seed with the sealed run under the PROTOCOL.md rerun tolerance. Writes results/rerun.json.

Both refuse to overwrite their output.
