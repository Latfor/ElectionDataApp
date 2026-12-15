# Verification: spurious zeros in filtered download

## Where the zeros were
`election_data_2024_President.xlsx` (2024 President, Democratic, top class only, >= 74.9%) had 2103 rows:
- 232 rows with Total = 0 and all party columns 0 (EDs with no reported votes).
- 28 rows with Total > 0 and Democratic = 0 (0%, below 74.9%).
- 1843 correct rows.

## Cause
`getFilteredRows()` in `index.html` only applied the legend-class filter to rows with `v > 0`. Rows with `v == null` (pct mode, Total = 0) and `v === 0` skipped the check and were always exported, even with every lower class unchecked. `build_data.py` and the votes JSON are not at fault.

## Fix (index.html, getFilteredRows only)
- Skip rows with `v == null` (no data).
- Skip rows with `v === 0` when any legend class is unchecked; keep them when nothing is unchecked.
- Party-column zero counts on rows with data are untouched. Map styling (`styleFeature`/`isHidden`) is unchanged.

## Commands and results
Node is not installed, so the old and new filter logic was ported to Python and run against `data/votes24.json` (race 1) with the app's class breaks (`[32.4, 40.0, 46.9, 54.2, 64.2, 74.9]`; top class = >= 74.9), with only the top class checked.
- Old logic: 2103 rows, 232 with Total 0, 28 with Dem 0, min Dem % 0.0. This matches the user's file row count (2103).
- New logic: 1843 rows, 0 with Total 0, 0 with Dem 0, min Dem % 74.902. 463 legitimate zeros in party columns (Rep/Con/WF/Other/Blank) were kept.
- New logic with nothing unchecked: 12986 rows, including the 28 rows at 0%, so the unfiltered download is unchanged for real zeros.
- Regenerated export saved as `scratch_export_2024_President_dem749.xlsx` (not committed; user's file untouched).

Limitation: the JS itself was not executed (no node/browser). The JS change is a direct translation of the tested logic. CSV and Excel share `getFilteredRows()`, so they agree.
