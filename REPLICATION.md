# Early refinancing of First Republic's emergency loans

Version 4.0, 1 January 2027. Run commands in the repository root. Use Python 3.12 with assertions enabled. The offline calculations use the standard library, integers and fractions. Reported decimal values are rounded. The test environment and output are in [REPRODUCED_V4.txt](REPRODUCED_V4.txt).

## Version 4 offline checks

    python -B -S replay_v4.py
    python -B -S replay_v4.py --new-only
    python -B -S adversary.py

The first call covers all four versions. The second covers just the new sequential calculations. The third checks the lower bound without constructing a policy. Add --write to either replay command to regenerate the corresponding output files in a working copy. The archived run used an isolated copy and compared all regenerated outputs byte for byte. The two annual Treasury files were checked separately against all 96 rows.

* [sequential.py](sequential.py) constructs the affine reserve envelopes and single-issue controls. Quote inputs are bp per unit of face and charges are converted to usable proceeds. The integer scale is 247 times the number of ticks per bp. The lower offer grid, maximum surviving rate and minimum surviving rate are stress parameters. No price ceiling below the break-even charge is imposed.
* [adversary.py](adversary.py) both extracts and checks the four-price sequence in [adversary.csv](funding/adversary.csv). The path need not have occurred. Its role is to prove the lower bound for all causal decisions.
* [causal.py](causal.py) writes [the stress frontier](funding/causal_bounds.csv), [historical scenarios](funding/causal.csv) and [orders](funding/causal_orders.csv). Cash is in millions of dollars except rounded face in dollars. The replay joins [May 1](funding/first_par.csv) to [the original observations](funding/par.csv) and uses only the last available business close. The horizon and scale come from September. Bid spreads are scenarios. The ledger bounds condition on the explicitly stated assignment except for lower_all. The single rule minimizes the reserve conditional on each quote, waiting on ties. Worst-case optimal policies need not be unique.
* [continuous.py](continuous.py) bounds [the real-price optimum](funding/continuous.csv) by interpolation. [sequential_audit.py](sequential_audit.py) checks the timing of all prices, values rounded orders by loan and day, and compares both printed tables. [sequential.tex](sequential.tex) contains the proofs.
* Optionally run python -B tree_check.py with SciPy 1.15.3 and NumPy 2.3.5. This builds 36 independent small information trees with no envelope reduction. The single-issue tests use a binary indicator for each decision history. The reported optima use the rational expressions in the paper and do not depend on this external solver.

## Earlier financing calculations

    python -B -S replay_v3.py --baseline

This verifies the earlier reconciliation and its small exhaustive tests, then the financing results. Omit --baseline to run the financing calculations alone. To rebuild the earlier case table, all six financing result files and the five TeX fragments, run the following in a working copy.

    python -B -S replay_v3.py --baseline --write

On a system with sha256sum, use the following command to compare all files with the release manifest.

    sha256sum -c SHA256SUMS

The supplied PDF is the frozen typesetting. Recompilation can change PDF identifiers, font subset names and dates. Check the original bytes before compiling. The programs use local paths only, except when --fetch is given to a source retrieval program.

## Funding calculations

The issue date is a business day from 2 May to 14 September 2023. The base annual coupon is 444.5 basis points. A dollar of face pays out 0.988 usable dollars in the reference comparison. The stated disbursement calibrates this fraction. Earlier borrowing rates and the fraction actually available to prepay loans are unknown. Unless a header specifies dollars or cents, cash amounts and gains are in millions of dollars. The endpoint bounds and the dates are conditional on the model in the paper.

* [funding.py](funding.py) expands payment certificates and implements the cash allocation, lower and upper paths, and choice of issue size. [funding_bounds.py](funding_bounds.py) checks shortfall, classification and expense restrictions. [funding_verify.py](funding_verify.py) values the [15 schedules](funding/witnesses.csv) and produces the [dated bounds and size choices](funding/frontier.csv). The columns ending in R use the June assignment of First Republic to the within-15-day column. The free columns drop this assignment. The S examples put Signature there. The post, gross and slack columns impose alternative expense conditions.
* [disclosure.py](disclosure.py) uses a constructed pair of repayment streams. The [disclosure table](funding/disclosure.csv) reports the residual width in millions after each set of releases. The comparison conditions on the observations specified in the paper.
* [regret.py](regret.py) gives [lower and upper bounds](funding/regret.csv) on the minimum worst loss relative to hindsight. The test columns are usable cents. The issue column is face in dollars.
* [staged.py](staged.py) sets each new coupon half a basis point below that day's [five-year Treasury par yield](funding/par.csv). It computes the timing optima by ranking cash and by backward recursion. The [prices and timing bounds](funding/repriced.csv) use a different price for each tranche and assume the entire price path is known. The [issue list](funding/draws.csv) gives each face in dollars, grouped by earliest permissible start.
* [funding_audit.py](funding_audit.py) uses the separate loan engine in [crosscheck.py](crosscheck.py) and shares the certificate decoder. It allocates cash by priority and searches all size breakpoints. [policy_audit.py](policy_audit.py) separately checks the regret bounds and a staged grid. [dated_audit.py](dated_audit.py) values the released tranches and checks the two optimization bounds by differencing full single-issue valuations at adjacent cash levels. These are separate implementations by the same assistant.
* [printed_numbers.py](printed_numbers.py) compares selected manuscript numbers with the reconstructed accounts. The September 14 test recovers each loan balance separately from future principal payments, checks its label and numerical value in [frontier.tex](frontier.tex), then checks the weighted sum, covered face and two critical yields. Keep all seven source TeX files in the working directory during these checks.
* [make_tables.py](make_tables.py) writes the four new table bodies. [plot_policy.py](plot_policy.py) writes exact-breakpoint plot coordinates rounded for display. The paper reads all five TeX files from the funding directory.

## Re-extract the seven additional official files

The [source manifest](funding/sources.csv) gives URLs and fingerprints for three FDIC operating statements, the Federal Financing Bank report and the Treasury release. The September activity appears in the file labeled October. The [Treasury yield importer](treasury_input.py) gives the annual CSV and XML URLs. Both series must agree on all 96 dates, including the preceding May 1 observation for the May 2 opening. The run record gives both source fingerprints. Poppler pdftotext must be on PATH for the PDFs.

    python -B -S funding_sources.py raw --fetch
    python -B -S treasury_input.py raw --fetch

The commands download missing files and compare the extracted values with the released tables. If the Treasury release page has changed its HTML, review the new fingerprint and use --rolling-html with the first command to compare the relevant text and other file fingerprints. Omit --fetch to use existing files. In a clean copy containing the programs, TeX sources and reconstructed Federal Reserve data, use the following to generate the five input tables from a populated raw directory. The target tables must be absent.

    python -B -S funding_sources.py raw --initialize
    python -B -S treasury_input.py raw --initialize

The first command writes [receivers.csv](funding/receivers.csv), [note.csv](funding/note.csv) and [sources.csv](funding/sources.csv). The second writes [par.csv](funding/par.csv). Run the offline rebuild afterward. The package distributes normalized observations, source locations and calculated examples. The agency reports, workbooks and web pages remain at their official sources. The speeches and background references supply context and are outside the estimation inputs.

## Earlier repayment and date tests

The following instructions apply to the retained version 2.0 analysis of 22 December 2026.

### Reproduce offline

    python -B -S reproduce.py --full --write
    python -B -S crosscheck.py

The first command regenerates [cases.csv](cases.csv). The full option adds two exhaustive tests on four rows and dates. Without it the empirical calculations and three-row tests still run. The second program has its own calendars, loan splits, daily ledgers, national price calculations and two-borrower allocation. Both programs were developed by the same assistant. See [REPRODUCED.txt](REPRODUCED.txt) and [SHA256SUMS](SHA256SUMS).

For the original national comparison follow [BASELINE.md](BASELINE.md). That experiment fixes May 1, using fewer observations, and gives 98–102 basis points. Its inputs, residuals, logs, price files and payment files are retained.

### Evidence

* [support.py](support.py) reads five signed price files in certs. Divide each nonzero weight by 10^12. Positions 0–104 are H.4.1 program closes, 105–209 are seven-day sums, and 210–235 are program closes from reports to Congress. Positions 236–311 are reserved zeros. Positions 312–337 are cumulative receipts times 3,650,000. Subsequent positions refer to the extra list. The code ba denotes a program sum of closes and fs a transferred balance, with quarters indexed from zero. The first four cuts stop after July 5. The separate delay check drops the maturity columns. Each score sums the indicators and accrual on one cent up to its exit. Check the slope sign at every possible exit and compare the maxima with the least price on the box.
* [march.py](march.py) and [clocktest.py](clocktest.py) derive the window dates using whole weeks and edge adjustments. SM means March 19 for Signature and March 27 for Silicon Valley. A window lag of one means May 2 for First Republic. A distinct program delay is measured from May 1. [accounting.py](accounting.py) checks the aggregate and the conflicting disclosures. [quantity.py](quantity.py) bounds the program increment. Entries in certs/window.json give category, key, subkey and signed integer. For level prices negate each integer and divide by 10^8. The anchor keys are borrower and day. Annual keys are day and district group, with −1 for the combined total, 0 for New York and 1 for San Francisco. Other keys are Wednesday dates and classes. [window.py](window.py) minimizes the residual annual cost over all exits, pricing the final cent separately.
* [expanded.py](expanded.py) reconstructs individual transactions. A payment pair gives a day relative to 9 March 2023 and cents. The first 6,110 lists use [maturity.py](maturity.py) group order. Within each of the 3,486 original groups split by district and the maturity classes on March 31, June 30, September 30 and December 31. The last three lists give Signature, Silicon Valley and the transferred First Republic window balance. [ordinary.json](ledgers/ordinary.json) is shared across schedules. Its keys are zero-based indices in the ordinary loan list. Omitted rows pay in full at the last modeled date. [ordinary.py](ordinary.py) and [benchmark.py](benchmark.py) specify truncation and the Monday transfer. Receipts are rounded per advance per day. Statement earnings use the unrounded product before the publication band.
* Four rate files demonstrate feasibility. The smaller, larger, valley_low and valley_high examples illustrate amounts inside the bounds. [twins.py](twins.py) derives two further rows from may1_100, fixing daily totals, June 30 row balances and the required final cents. The earlier example equals the starting file. [crosscheck.py](crosscheck.py) allocates First Republic payments in opposite date orders. The S, V, R, F, FR and sum columns in cases.csv measure incremental interest in millions of dollars. FR combines R and F. Both errors are maxima in cents over 26 reports. The schedules are synthetic.
* [orders.py](orders.py) enumerates nonempty row masks up to row permutation and tests sorted matchings on induced submatrices. [slots.py](slots.py) checks the interval algorithm against all tables with small integer margins. The proof is in the appendix.

### Recreate the inputs from official releases

This optional step requires Poppler pdftotext on PATH. Keep the released basenames except as indicated.

1. The raw folder holds the [program workbook](https://www.federalreserve.gov/publications/files/section-11s-btfp-transaction-specific-disclosures-03-12-25.xlsx) as btfp.xlsx, the [H.4.1 ZIP](https://www.federalreserve.gov/datadownload/Output.aspx?rel=H41&filetype=zip) as fed.zip and a periodic subfolder with the 26 [reports](data/reports.csv). The workbook and archive digests are in [source.py](source.py).
2. The window folder holds six [discount-window workbooks](data/window_sources.csv). [extend.py](extend.py) extracts the failed-bank advances and added weeks. [bank_input.py](bank_input.py) reads surrounding draws, original maturities, draw-date totals, rate sheets and weekly series. The ordinary seasonal code S is separate from the Signature label on the transferred book.
3. The financial folder holds the 19 PDFs listed in [statement_sources.csv](data/statement_sources.csv). [statements.py](statements.py) extracts the quarterly accounts, checks comparative columns against 2024 reports and reads the twelve Reserve Bank statements and the combined report.

Use an empty destination to rebuild all eighteen input and provenance tables and compare them with the repository.

    python -B -S reextract.py raw window financial regenerated

H.4.1 is a rolling archive. If only its hash has changed, use the optional --rolling flag with a new output directory. The full comparison with the fixed historical observations remains mandatory. A change in an observation, workbook hash or PDF manifest requires review.

### Finding and checking schedules

The exploratory linear programs use repayment quantities by admissible date. Start from final dates and selected intermediate exits. Add dates that improve a row price, restore district and maturity splits and solve the resulting feasibility problems. Fit the ordinary ledger with draw totals, class bands and year-end controls. For a proposed spread include unrounded income in the equations, reserve final cents and leave slack at the publication boundaries. Split the candidate into integer flows and check actual rounded charges and every retained observation on individual loans. Infeasibility claims use all permitted exits, including any omitted from the search. The archive includes all proof inputs and verification code. It omits the exploratory optimizer history. Other feasible schedules could differ.

Compile paper.tex three times with XeLaTeX, Times New Roman and TeX Gyre Termes Math.
