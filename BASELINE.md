# Replicating the national experiment of version 1.0

Table and section numbers on this page refer to the [first version](https://github.com/GhoulRabbit/first-republic-interest-premium/tree/v1.0). The full version 2.0 instructions are in [REPLICATION.md](REPLICATION.md).

Version 1.0, 16 December 2026. Run all commands from the directory containing this file. The paper and all verification inputs are local. No credentials, network access or optimization software are needed to check the results.

## Check the results

```sh
python -B -S checks.py --write
python -B -S audit.py
```

Both programs were tested with CPython 3.12.14 and the standard library. Keep assertions enabled. The first command verifies SHA-256 digests in `inputs.sha256`, evaluates all saved price vectors over **every admissible date**, checks the inner and outer monetary endpoints, decomposes group flows into the original advances and checks daily rounding for every schedule constrained by receipts. It writes the 130 signed discrepancies in `residuals.csv`. The signs are fitted minus published. The columns after the date are in cents.

The second command is a separate implementation of the rate theorem, written in the same research project. It imports none of the first program's modules. It splits grouped payments by cumulative-interval overlap, reconstructs every individual daily balance, computes interest by quotient and remainder, and evaluates the separating inequalities from prefix sums. Its origination-year business days are inferred from the union of actual origination dates. They agree with the calendar in `paths.py`. Source data and supplied certificates are shared. No independent human review is implied.

The expected outputs are `run.txt` and `replay.txt`. A clean directory containing only code, price vectors, payment schedules and the digest list was populated from the original workbook, H.4.1 archive and all 26 PDFs. Both checks passed. The primary log and residual file matched the packaged copies byte for byte on that machine. The verifier uses integers and rational numbers for the decisions. Displayed dollars in the logs are rounded for readability.

## Interpretation of the evidence

* Table 1 uses `prices/rounded_97.0.json` and `prices/rounded_103.0.json`. The numbers in the filenames are trial rates used in finding the vectors. The test reuses each vector at the endpoints specified in the proof. The first 105 weights apply to Wednesday closes, the next 105 to seven-day sums, then 26 to congressional closing balances and 26 to scaled cumulative receipts. All blocks are chronological. Divide each signed integer by the file's scale. Receipt weights operate on cent-basis-point-days. The two exclusions omit the Other credit extensions block.
* Table 2 uses `proofs/runrounded_98.json`, `runrounded_99.json`, `runrounded_premium_lo.json` (100), `runrounded_101.json` and `runrounded_102.json`. Each list of payments is in pairs of day index and cents. Day zero is 9 March 2023. Groups are ordered by first appearance of (advance date, final date, annual basis points, First Republic indicator) in workbook order. The additional last group in runrounded files is the outside portion of Other credit extensions. Its artificial initial mass is described in the paper. It contributes zero to BTFP interest. A missing surcharge field means 100 bp. The witness-only objective is zero.
* Table 3 uses `proofs/full_*.json` and the corresponding face-value sums. Full denotes principal observations only. Each lower and upper file gives a feasible grouped schedule and a signed price vector for inequality (6). The lower sign is +1 and the upper sign is -1. The objective is in cent-basis-point-days, converted to dollars by dividing by 365,000,000.
* Table 4 uses the four runrounded files with premium or FRtotal in their names. Their weights include 31 further Wednesday closes and 30 weekly sums for Other credit extensions immediately before the receipt block. FRtotal measures interest on the two transferred advances after the transfer, including the base rate. The outer calculation allows half a cent of error per advance-day. The witnesses use actual daily rounding and satisfy the original receipt bands.

The necessary receipt band is enlarged **only for the outer certificates**. For the inner schedules, `cent.py` reserves one cent on each final date, distributes the remaining dated cash, and checks the actual rounded coupons. No daily rounding tie occurs in these witnesses.

The certificate files contain synthetic schedules. A payment listed there demonstrates compatibility with retained measurements. It is not a reported payment by the institution. The 100 bp figure is already published by the Board. The exercise is retrospective.

## Original material and exact extraction

Source snapshots were obtained on 16 December 2026 Beijing time. The three sources are public Federal Reserve Board materials.

1. Save the [transaction workbook](https://www.federalreserve.gov/publications/files/section-11s-btfp-transaction-specific-disclosures-03-12-25.xlsx) as `raw/btfp.xlsx`. Its hash is enforced in `source.py`. Sheet 1 columns A, B, C and D give the advance date, scheduled maturity, scheduled term and date of payment in full. I identifies the borrower. K, L and M give original principal, annual rate and pledged par. The numeric rate cell is a fraction of one annually. We convert to integral bp and convert dollars to cents, rejecting values materially off-grid. The output keeps workbook row numbers, replaces RSSDs with first-occurrence group numbers and flags public First Republic RSSD 4114567. No names, mailing addresses or routing numbers are copied. Scheduled maturity and pledged values are retained for reference. The model uses the final date and omits collateral restrictions.
2. Save the [H.4.1 Data Download Program archive](https://www.federalreserve.gov/datadownload/Output.aspx?rel=H41&filetype=zip) as `raw/fed.zip`. The snapshot hash in `source.py` documents the downloaded vintage. This is a rolling archive. The check fixes the extracted observations because future archives change. Series H0.RESPPALDK_N.WW and H0.RESPPALDK_XAW_N.WW give the program close and weekly average in millions. RESPPALDC_N.WW and RESPPALDC_XAW_N.WW give Other credit extensions. Only the May 3 close enters for the first week of the latter.
3. Save the PDFs listed in [the report index](https://www.federalreserve.gov/publications/reports-to-congress-pursuant-to-section-13-3-btfp.htm) in `raw/periodic/` under their published filenames. The exact 26 links and hashes are in `data/reports.csv`. Use each report's as-of date. The dates in the URL are publication identifiers. The receipt field is broader than coupons in the source definition.

With Poppler's `pdftotext` on PATH (tested with version 24.03.0), regenerate CSVs and compare the output to the checked inputs.

```sh
python -B -S source.py raw regenerated
python -B -S -c "from pathlib import Path; assert all(p.read_bytes()==(Path('regenerated')/p.name).read_bytes() for p in [Path('data',k+'.csv') for k in ['h41','loans','reports','other']])"
```

The published normalized tables are sufficient for an offline replication. For a fresh source snapshot, inspect any failed comparison before using new data. Keep the paper's certificate checks fixed when testing a different vintage.

## Search and proof

Candidate schedules were found with Python, NumPy and the HiGHS backend of SciPy 1.15.3, using the restricted-column method in section 3.2. The particular search path is immaterial to the mathematical verification. The archive supplies the resulting primal and dual objects and full verification code. It does not depend on an optimizer status or an unpublished transaction source. A fresh optimization may choose different rows on a face with many solutions. Exact agreement is expected for the verification of the supplied certificates.

The paper was typeset with XeLaTeX, Times New Roman and TeX Gyre Termes Math. Run XeLaTeX twice on `paper.tex` to resolve references. See the paper for the source-specific reporting assumptions, coverage of timing and error, citations and authorship disclosure.
