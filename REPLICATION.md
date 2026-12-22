# Daily repayments and date tests

Version 2.0, 22 December 2026. Use Python 3.12 with assertions enabled. Run the commands below in the repository root. Proof checking uses integer and rational arithmetic in the standard library. Display values are rounded.

## Reproduce offline

    python -B -S reproduce.py --full --write
    python -B -S crosscheck.py

The first command regenerates [cases.csv](cases.csv). The full option adds two exhaustive tests on four rows and dates. Without it the empirical calculations and three-row tests still run. The second program has its own calendars, loan splits, daily ledgers, national price calculations and two-borrower allocation. Both programs were developed by the same assistant. See [REPRODUCED.txt](REPRODUCED.txt) and [SHA256SUMS](SHA256SUMS).

For the original national comparison follow [BASELINE.md](BASELINE.md). That experiment fixes May 1, using fewer observations, and gives 98–102 basis points. Its inputs, residuals, logs, price files and payment files are retained.

## Evidence

* [support.py](support.py) reads five signed price files in certs. Divide each nonzero weight by 10^12. Positions 0–104 are H.4.1 program closes, 105–209 are seven-day sums, and 210–235 are program closes from reports to Congress. Positions 236–311 are reserved zeros. Positions 312–337 are cumulative receipts times 3,650,000. Subsequent positions refer to the extra list. The code ba denotes a program sum of closes and fs a transferred balance, with quarters indexed from zero. The first four cuts stop after July 5. The separate delay check drops the maturity columns. Each score sums the indicators and accrual on one cent up to its exit. Check the slope sign at every possible exit and compare the maxima with the least price on the box.
* [march.py](march.py) and [clocktest.py](clocktest.py) derive the window dates using whole weeks and edge adjustments. SM means March 19 for Signature and March 27 for Silicon Valley. A window lag of one means May 2 for First Republic. A distinct program delay is measured from May 1. [accounting.py](accounting.py) checks the aggregate and the conflicting disclosures. [quantity.py](quantity.py) bounds the program increment. Entries in certs/window.json give category, key, subkey and signed integer. For level prices negate each integer and divide by 10^8. The anchor keys are borrower and day. Annual keys are day and district group, with −1 for the combined total, 0 for New York and 1 for San Francisco. Other keys are Wednesday dates and classes. [window.py](window.py) minimizes the residual annual cost over all exits, pricing the final cent separately.
* [expanded.py](expanded.py) reconstructs individual transactions. A payment pair gives a day relative to 9 March 2023 and cents. The first 6,110 lists use [maturity.py](maturity.py) group order. Within each of the 3,486 original groups split by district and the maturity classes on March 31, June 30, September 30 and December 31. The last three lists give Signature, Silicon Valley and the transferred First Republic window balance. [ordinary.json](ledgers/ordinary.json) is shared across schedules. Its keys are zero-based indices in the ordinary loan list. Omitted rows pay in full at the last modeled date. [ordinary.py](ordinary.py) and [benchmark.py](benchmark.py) specify truncation and the Monday transfer. Receipts are rounded per advance per day. Statement earnings use the unrounded product before the publication band.
* Four rate files demonstrate feasibility. The smaller, larger, valley_low and valley_high examples illustrate amounts inside the bounds. [twins.py](twins.py) derives two further rows from may1_100, fixing daily totals, June 30 row balances and the required final cents. The earlier example equals the starting file. [crosscheck.py](crosscheck.py) allocates First Republic payments in opposite date orders. The S, V, R, F, FR and sum columns in cases.csv measure incremental interest in millions of dollars. FR combines R and F. Both errors are maxima in cents over 26 reports. The schedules are synthetic.
* [orders.py](orders.py) enumerates nonempty row masks up to row permutation and tests sorted matchings on induced submatrices. [slots.py](slots.py) checks the interval algorithm against all tables with small integer margins. The proof is in the appendix.

## Recreate the inputs from official releases

This optional step requires Poppler pdftotext on PATH. Keep the released basenames except as indicated.

1. The raw folder holds the [program workbook](https://www.federalreserve.gov/publications/files/section-11s-btfp-transaction-specific-disclosures-03-12-25.xlsx) as btfp.xlsx, the [H.4.1 ZIP](https://www.federalreserve.gov/datadownload/Output.aspx?rel=H41&filetype=zip) as fed.zip and a periodic subfolder with the 26 [reports](data/reports.csv). The workbook and archive digests are in [source.py](source.py).
2. The window folder holds six [discount-window workbooks](data/window_sources.csv). [extend.py](extend.py) extracts the failed-bank advances and added weeks. [bank_input.py](bank_input.py) reads surrounding draws, original maturities, draw-date totals, rate sheets and weekly series. The ordinary seasonal code S is separate from the Signature label on the transferred book.
3. The financial folder holds the 19 PDFs listed in [statement_sources.csv](data/statement_sources.csv). [statements.py](statements.py) extracts the quarterly accounts, checks comparative columns against 2024 reports and reads the twelve Reserve Bank statements and the combined report.

Use an empty destination to rebuild all eighteen input and provenance tables and compare them with the repository.

    python -B -S reextract.py raw window financial regenerated

H.4.1 is a rolling archive. If only its hash has changed, use the optional --rolling flag with a new output directory. The full comparison with the fixed historical observations remains mandatory. A change in an observation, workbook hash or PDF manifest requires review.

## Finding and checking schedules

The exploratory linear programs use repayment quantities by admissible date. Start from final dates and selected intermediate exits. Add dates that improve a row price, restore district and maturity splits and solve the resulting feasibility problems. Fit the ordinary ledger with draw totals, class bands and year-end controls. For a proposed spread include unrounded income in the equations, reserve final cents and leave slack at the publication boundaries. Split the candidate into integer flows and check actual rounded charges and every retained observation on individual loans. Infeasibility claims use all permitted exits, including any omitted from the search. The archive includes all proof inputs and verification code. It omits the exploratory optimizer history. Other feasible schedules could differ.

Compile paper.tex three times with XeLaTeX, Times New Roman and TeX Gyre Termes Math.
