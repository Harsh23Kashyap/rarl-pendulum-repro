# scripts

- `train_one.py`: trains and evaluates one policy (one mode, one seed) and writes its record.
- `run_baseline_dev.py`: development slice, seeds 0 and 1.
- `run_extension.py`: sealed cohort runner (seeds 100 to 105). Its first run crashed on a child PATH without /usr/sbin.
- `run_extension_a1.py`: AMENDMENT-1 runner, the same with /usr/sbin:/sbin on the child PATH. Refuses to overwrite an existing results folder.
- `analyze_extension.py`: paired contrasts and the protocol label from a run's records.
- `rerun_clean.py`: runs `run_extension_a1.py` unchanged with bytecode writing and the user site turned off.

Run them with `environment/.venv/bin/python` from the package folder.
