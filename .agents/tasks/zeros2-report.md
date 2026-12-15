# Report: download always excludes zeros

Change in `index.html`, `getFilteredRows()` only (CSV and Excel share it).

- Rows are skipped when `row[0]` (Total) is not > 0 or the row is missing. This applies regardless of legend checkboxes.
- Rows are skipped when `valueOf(row)` is null or not > 0. `valueOf` is the same value used for legend bucketing: the selected field's count, or its % of total in pct mode. This covers every Field to Shade option (Total, Democratic, Republican, Conservative, Working Families, Other, Blank).
- The legend class check is unchanged and runs after these checks. The previous `anyHidden` logic was removed, since zeros are now always excluded.
- Party-column zeros on rows that pass (for example Conservative = 0 on a row shaded by Democratic) are kept as real data.
- The map code (`isHidden`, `styleFeature`) is unchanged.

## Verification
A Python port of the filter ran against `data/votes24.json`: every race, all 7 fields, count and pct modes, and legend selections none, all, top class only, and one random class (1232 combinations). No output row had Total = 0 or a zero shade field. For President, Democratic %, top class only, the output has 1843 rows with a minimum of 74.90%. The 232 Total = 0 rows are never exported. Node is not installed, so the JS itself was not run.
