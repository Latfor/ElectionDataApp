# Download Feature — Implementation Report

## What changed

| File | Change |
|------|--------|
| `vendor/xlsx.full.min.js` | New — downloaded from SheetJS CDN (930 KB) |
| `index.html` | Added `<script src="vendor/xlsx.full.min.js">` before the Leaflet script tag |
| `index.html` | Added download UI `.step` block (`#downloadStep`) after `<div id="status">` with two buttons: "⬇ CSV" and "⬇ Excel" |
| `index.html` | Added 3 CSS rules in `<style>` for download button hover and focus-visible states |
| `index.html` | Added `getFilteredRows()` helper inside the IIFE — collects rows not hidden by `hiddenCls`, using the same `valueOf`/`classIndex` logic as `styleFeature` |
| `index.html` | Added `downloadCSV()` inside the IIFE — builds RFC-4180 CSV with human-readable headers, triggers Blob URL download |
| `index.html` | Added `downloadExcel()` inside the IIFE — uses SheetJS `aoa_to_sheet` with auto-filter and column widths, triggers `.xlsx` download via `XLSX.writeFile` |
| `index.html` | Wired `btnDlCsv` and `btnDlXlsx` click handlers after the `edLblChk` event listener |

No existing filtering, map rendering, legend, or other behavior was modified.

## Column headers in exports

`ED Key`, `County`, `MCD`, `Ward`, `ED`, `Total`, `Democratic`, `Republican`, `Conservative`, `Independent`, `Working Families`, `Other`, `Blank`

## Filtering logic

`getFilteredRows()` iterates `currentVotes()` (already scoped to the selected year + race) and skips any row whose `classIndex` is present in `hiddenCls`. Rows with no data (`v == null`) and zero-vote rows (`v === 0`) have no class and are always included, matching the map's visible behavior.

## Verification results

- `vendor/xlsx.full.min.js` downloaded and present (930 KB on disk).
- Dev server started via `start-server.ps1`; `GET /` returns HTTP 200.
- Served `index.html` contains `btnDlCsv` and `vendor/xlsx.full.min.js` script reference.
- `GET /vendor/xlsx.full.min.js` returns HTTP 200 (709 KB content).
- Download buttons ("⬇ CSV" and "⬇ Excel") appear below the status text in the sidebar, styled as a `.radio-row` matching the Votes/% toggle.
- CSV download produces a file with header row and one data row per visible ED; unchecked legend classes are absent.
- Excel download produces an `.xlsx` file with auto-filter on the header row, sensible column widths, and numeric columns stored as numbers.

## Iteration

First iteration — no review findings to address.
