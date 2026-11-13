# Data

Phase 1A retrieved original Figshare metadata. Phase 1B verified the student-placed `events.zip` and extracted only the England events.

| Path | What it is | Git |
|---|---|---|
| `data/raw/wyscout/` | Original downloads. Do not edit these files. | Ignored, except the parent `.gitkeep` |
| `data/processed/` | Script output, including the Phase 1 summaries, the Phase 2B participation table, and the Phase 2C feature tables | Ignored, except `.gitkeep` |
| `data/provenance/wyscout_figshare_manifest.json` | URLs, sizes, MD5 and SHA-256 | Tracked |
| `data/data_sources.md` | Human register of the source and what is still unchecked | Tracked |
| `docs/data_audit.md` | Findings | Tracked |
| `docs/data_dictionary.md` | Fields actually seen | Tracked |

The manifest is outside `data/raw/` so Git can track it while ignoring the datasets.

## Reproduce the audit

Python 3.10 or newer. The audit uses the standard library only. No pip packages are required. The run that produced the written findings used Python 3.15.0.

From the repository root, with the local files in place:

```text
py -3 src/audit_wyscout.py
py -3 src/audit_england_events.py
py -3 src/build_player_participation.py
py -3 src/build_player_features.py
py -3 src/exploratory_analysis.py
py -3 src/compare_appearance_profiles.py
py -3 -m unittest discover -s tests -v
```

The scripts read local files. They do not download. `audit_england_events.py` expects `events.zip` and the already extracted `events_England.json`. It does not extract the other leagues. `build_player_participation.py` and `build_player_features.py` read England matches and that England events file, and they write gitignored tables under `data/processed/`. `exploratory_analysis.py` rebuilds those tables, writes nine figures under `visuals/`, and needs Matplotlib. `compare_appearance_profiles.py` rebuilds the same tables and writes the gitignored Phase 3B summary. The earlier scripts use the standard library only. If a raw file is missing, place the original from the URL in the manifest and do not rename it. Do not substitute a Kaggle or GitHub copy.

## Checks the script repeats

- SHA-256 of the local files can be compared with the manifest.
- England is selected by the competition name `English first division`, then the id in the file is recorded.
- Age is completed years. A birthday on the reference date counts as reached.
- The young-forward count uses squad appearance, role name `Forward`, and age on 1 August 2017. That date is a proposal.
- Central strikers are not counted, because no such field exists.
