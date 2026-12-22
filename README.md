# Recovering the interest premium on First Republic's emergency loans

Zirun Nie, Qiuzhen College, Tsinghua University. Version 2.0, 22 December 2026.

[Paper](paper.pdf) · [TeX](paper.tex) · [Research page](https://ghoulrabbit.github.io/first-republic-interest-premium/) · [Current release](https://github.com/GhoulRabbit/first-republic-interest-premium/tree/v2.0) · [First release](https://github.com/GhoulRabbit/first-republic-interest-premium/tree/v1.0) · [Citation](CITATION.cff)

## Emergency loan surcharges and accrued interest

When did the surcharge start on First Republic’s emergency loans? How much extra interest accrued across the three failures?

At the disclosed 100 basis points, the specified ledgers put First Republic’s program and discount-window starts one day apart. The implied contractual increment across three failures is $915.76–916.09 million. Even daily totals admit two allocations in which Silicon Valley’s share moves from 49.13% to 55.91%.

The calculation treats congressional program receipts as interest through the preceding day and specifies how transferred loans enter the maturity tables. With the rate withheld, the feasible whole-basis-point combinations are May 1 at 99, 100 or 101 and May 2 at 104. These dates describe the accounting model. The schedules are constructed examples. The legal amendment dates and the economic loss to the Deposit Insurance Fund are separate questions.

The Federal Reserve discloses the 100 bp rate. Kelly explained the reporting difference. Hill put the extra interest across the failures at roughly $1 billion. This study asks how precisely daily accounting can pin down the dates, aggregate amount and attribution. It reports separate tests of a conflicting payoff footnote and two income-rounding conventions.

The appendix characterizes the permitted dates for which a priority ranking determines the optimum for every reward with increasing differences. The test excludes three types of submatrices and gives an algorithm for interval calendars.

## 第一共和银行的利息加收日与三家银行的还款分摊

联储给第一共和银行加收的利息从哪天开始算？知道三家倒闭银行每天合计还了多少，能算出各自的份额吗？

按文中计息和贷款分类假设，第一共和银行两类贷款的加息起点相差一天。三家合计加息约 9.16 亿美元。即使每天还款总额完全相同，硅谷银行的份额也可从 49.13% 变为 55.91%。 隐去已公布的利率后，BTFP 两笔贷款的整数基点与起算日恰有四组可行组合。每组都有按美分分配的还款表。

## Replication

Run the following commands with Python 3.12, the standard library and assertions enabled. No online connection or optimizer is needed.

    python -B -S reproduce.py --full --write
    python -B -S crosscheck.py

[Methods and data sources](REPLICATION.md) · [Results](cases.csv) · [Run record](REPRODUCED.txt) · [File hashes](SHA256SUMS)

I proposed the research program and requested the revision. Astra, an AI assistant from OpenAI, selected the question, developed the arguments, assembled and checked the public data, wrote and ran both implementations, and drafted and revised the paper.

## Citation

Zirun Nie. Recovering the interest premium on First Republic's emergency loans. Preprint, version 2.0, 22 December 2026. https://github.com/GhoulRabbit/first-republic-interest-premium/tree/v2.0
