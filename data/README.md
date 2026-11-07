# Data

Phase 1A retrieved original Figshare metadata for the Pappalardo and Massucco soccer match-event collection. Match events were not downloaded.

| Path | What it is | Git |
|---|---|---|
| `data/raw/wyscout/` | Original downloads. Do not edit these files. | Ignored, except the parent `.gitkeep` |
| `data/processed/` | Script output, including `phase1a_audit_summary.json` | Ignored, except `.gitkeep` |
| `data/provenance/wyscout_figshare_manifest.json` | URLs, sizes, MD5 and SHA-256 | Tracked |
| `data/data_sources.md` | Human register of the source and what is still unchecked | Tracked |
| `docs/data_audit.md` | Findings | Tracked |
| `docs/data_dictionary.md` | Fields actually seen | Tracked |

The manifest is outside `data/raw/` so Git can track it while ignoring the datasets.

## Reproduce the audit

Python 3.10 or newer. The audit uses the standard library only. No pip packages are required. The run that produced the written findings used Python 3.15.0.

From the repository root, with the six retrieved files in place:

```text
py -3 src/audit_wyscout.py
py -3 -m unittest discover -s tests -v
```

The script reads local files and writes `data/processed/phase1a_audit_summary.json`. It does not download. If a raw file is missing, place the original from the URL in the manifest and do not rename it.

`events.zip` is deliberately absent. Its Figshare record is in the manifest under `files_not_retrieved`. Do not substitute a Kaggle or GitHub copy.

## Checks the script repeats

- SHA-256 of the local files can be compared with the manifest.
- England is selected by the competition name `English first division`, then the id in the file is recorded.
- Age is completed years. A birthday on the reference date counts as reached.
- The young-forward count uses squad appearance, role name `Forward`, and age on 1 August 2017. That date is a proposal.
- Central strikers are not counted, because no such field exists.
