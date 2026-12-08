# validate

Standard library only; nothing here imports src/ or scripts/.

- `validate_extension.py <run> [out.json]`: recomputes the primary contrast from raw records, checks counts and seal hashes, and plants 5 corruptions that it must reject. Writes results/<run>-validation.json by default; pass an output path to write elsewhere.
- `compare_rerun.py <original> <rerun>`: the PROTOCOL.md rerun rule (heavy score within 50, primary sign unchanged) plus exact curve equality. Writes results/rerun.json and refuses to overwrite it.
