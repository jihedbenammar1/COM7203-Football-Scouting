# Data sources

**Status:** Phase 1A retrieval complete for metadata. Event archive not retrieved.  
**Date:** 7 November 2026  
**Manifest:** [provenance/wyscout_figshare_manifest.json](provenance/wyscout_figshare_manifest.json)  
**Audit:** [../docs/data_audit.md](../docs/data_audit.md)

`data/raw/wyscout/` holds original files and must stay unmodified. Those files are gitignored. This register and the manifest are tracked.

## C1 — Soccer match event dataset (in use for the pilot)

Verified from the Figshare API and the Scientific Data article on 7 November 2026. Not from a third-party repackage.

| Item | Verified value |
|---|---|
| Collection | Soccer match event dataset, id 4415000, version 5 |
| Collection page | https://figshare.com/collections/Soccer_match_event_dataset/4415000 |
| Collection DOI | https://doi.org/10.6084/m9.figshare.c.4415000.v5 |
| Collection citation | Pappalardo, Luca; Massucco, Emanuele (2019). Soccer match event dataset. figshare. Collection. https://doi.org/10.6084/m9.figshare.c.4415000.v5 |
| Data descriptor | Pappalardo, Cintia, Rossi, Massucco, Ferragina, Pedreschi, and Giannotti (2019), *Scientific Data, 6*, Article 236. https://doi.org/10.1038/s41597-019-0247-7 |
| Paper licence | CC BY 4.0, from Crossref |
| Article licence | CC BY 4.0 on each retrieved Figshare article |
| Version gap | The paper's reference 21 cites collection **v2**. This download is **v5**. Do not describe the files as the v2 snapshot. |

The collection page says to cite both the Scientific Data paper and the PlayeRank paper. PlayeRank is a method paper. The PlayeRanks data file in this collection was not downloaded.

### Retrieved on 7 November 2026

| File | Location | Bytes | SHA-256 |
|---|---|---:|---|
| `competitions.json` | `data/raw/wyscout/competitions.json` | 1,209 | `39a738d2bc97638502e1ead01d661b54c623d6d6b37f77de3846f9a94db7a3a1` |
| `teams.json` | `data/raw/wyscout/teams.json` | 27,404 | `9f7a4a3b3d92c0be33f40613ad6e6eb4316c3b9771ec74c61a22c9b8ece23a4d` |
| `players.json` | `data/raw/wyscout/players.json` | 1,737,347 | `877a111cb1005b73df5645e9338bd74fb4b496bace2fbc545a72abb3b73efa2e` |
| `matches.zip` | `data/raw/wyscout/matches.zip` | 645,097 | `c8f92bb7533e5c127e043cee764c991b5c25b4f5e70a65be931baae0b1765ce9` |
| `eventid2name.csv` | `data/raw/wyscout/eventid2name.csv` | 1,001 | `ce7bafb341b36ab4c6093bf1c09c967e9cea10d4223724a1fc679086e5d16842` |
| `tags2name.csv` | `data/raw/wyscout/tags2name.csv` | 1,754 | `e0bc1bd8ff6ea5339586fdfc3e8e9b285a4a18f1ae2f5868ccc9ec9cecc8a922` |

Local MD5 matches Figshare `computed_md5` for each of these files. Download URLs and article DOIs are in the manifest. England matches are the member `matches_England.json` inside `matches.zip`, not a separate download.

### Not retrieved

| File | Bytes | Why it is still out |
|---|---:|---|
| `events.zip` | 77,323,413 | One file for the whole Events article. URL: https://ndownloader.figshare.com/files/14464685 . DOI 10.6084/m9.figshare.7770599.v1. MD5 `7c20e8647e7eda58d7838a0c7b1ec6ab`. Waiting for approval. |
| `coaches.json` | 70,664 | Not needed for the cohort check. |
| `referees.json` | 196,709 | Not needed for the cohort check. |
| `playerank.json` | 6,241,757 | Derived rankings in the same collection. Not the event log. |

## C2 — StatsBomb Open Data

Not audited in Phase 1A. Still a fallback only if the England events file cannot support the study. Licence and season coverage remain **TO VERIFY**.

## England pilot identified in the files

| Item | Value |
|---|---|
| Name in `competitions.json` | English first division |
| `wyId` / `competitionId` | 364 |
| Match member | `matches_England.json` |
| Matches | 380 |
| `seasonId` | 181150 |
| `dateutc` range | 2017-08-11 18:45:00 to 2018-05-13 14:00:00 |
| Teams | 20 |

The string `2017/18` is not stored. The season is identified by that date range and a single `seasonId`.

## Acceptance gate

- [x] Metadata and match files come from the Figshare article download URLs, not a repackage.
- [x] Provider, retrieval date, version, licence, and citations are in the manifest.
- [x] Player birth date and role, match links, and competition labels were inspected for the downloaded files.
- [ ] Event schema. `events.zip` was not opened.
- [ ] A minutes method is written and checked. The match file supports an approximation only. See the audit.
- [x] Young forwards aged 18–23 on the proposed date 1 August 2017 were counted for England under a stated rule (39). Central strikers cannot be counted.
- [x] Missing ids, duplicate ids, and inconsistent winner/score values were checked for the downloaded files.
- [ ] Impossible events and event-code consistency. Requires the events archive.
- [ ] Each performance indicator used in the study is confirmed in the event records. Expected goals and market value are absent from the inspected files and name maps. Assists exist as a tag name only.
- [x] The pilot is one league, English first division, until a multi-league design is justified.

## Schemas

Observed fields are in [../docs/data_dictionary.md](../docs/data_dictionary.md). They are not repeated here.
