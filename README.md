# Early refinancing of First Republic's emergency loans

Zirun Nie, Qiuzhen College, Tsinghua University. Version 4.0, 1 January 2027. First version 16 December 2026.

[Paper (PDF)](paper.pdf) · [TeX](paper.tex) · [Replication](REPLICATION.md) · [Run record](REPRODUCED_V4.txt) · [Citation](CITATION.cff)

[Research page](https://ghoulrabbit.github.io/first-republic-interest-premium/) · [v1.0](https://github.com/GhoulRabbit/first-republic-interest-premium/tree/v1.0) · [v2.0](https://github.com/GhoulRabbit/first-republic-interest-premium/tree/v2.0) · [v3.0](https://github.com/GhoulRabbit/first-republic-interest-premium/tree/v3.0) · [v4.0](https://github.com/GhoulRabbit/first-republic-interest-premium/tree/v4.0)

## Refinancing under unknown future offers

A receiver can obtain a quote today and face repayment immediately afterward. We derive the exact fraction of surviving debt to refinance when future rates, offer availability and repayment dates are unknown. The same rule trades off a limit on outright losses against a guarantee relative to perfect foresight. Four prices suffice to check the lower bound independently.

With a $50 billion face limit, 98.8% usable proceeds, 500–700 bp service on surviving loans and integer face quotes of at least 300 bp, permitting multiple placements lowers worst-case regret from $463.80 million to $389.08 million. For continuous rates the gain lies between $75.148 million and $75.155 million. These figures compare guarantees under stress.

On a different test, each opening uses the previous business day’s five-year Treasury par yield. Under the stated June assignment and zero spread, minimum savings over the compatible ledgers are $239.10–239.72 million for the specified repeated rule and $251.59–252.34 million for the specified single rule. The cases use the September horizon and financing scale. Earlier FFB quotes and commitments are unobserved.

[Stress tests](funding/causal_bounds.csv) · [Four-price certificate](funding/adversary.csv) · [Replay](funding/causal.csv) · [Proofs](sequential.tex)

## Timing and size of a fixed-rate issue

How much could the FDIC have saved by refinancing First Republic’s Federal Reserve loans earlier, and how much could it have borrowed without losing money on idle proceeds?

At the September 2023 Federal Financing Bank rate, $14 billion is the largest whole-billion issue guaranteed to cut interest on First Republic’s emergency loans across 94 start dates. The experiment holds repayment resources fixed, assumes 81–100% of face is available and gives idle proceeds zero yield.

Travis Hill proposed arranging financing within days of a bank failure in his July 2024 remarks at the American Enterprise Institute. At the Single Resolution Mechanism’s tenth anniversary conference on October 15, 2025, he reported work on a faster process with the Federal Financing Bank. Jeff Huther’s earlier comparison considered a different mix of funding sources across failures. See [the 2025 address, pp. 6–7, notes 13–17](https://www.fdic.gov/fdic-acting-chairman-hill-srb-speech-final.pdf#page=6) and [the earlier industry estimate](https://bankingjournal.aba.com/2024/03/the-fdics-unusual-loan-from-the-federal-reserve/).

At 4.445% with 98.8% of face usable, two schedules identical in daily balances and interest by Reserve Bank give May 2 gains $711.53 million apart with opposite signs on a $50 billion issue. The repayment schedules are constructed examples consistent with the stated accounts.

Assigning First Republic’s June discount advance to the within-15-day column gives an error under $858,000 for each extreme over all dates and sizes up to $50 billion. On May 2 a $36.72 billion issue improves the guaranteed gain by over $34.7 million. Allowing staged issues and perfect foresight can improve the guarantee over the proposed single issue by less than $750,000 on every date. The separate criterion of minimizing the largest loss relative to hindsight gives a near-optimal May 2 face of $46.21 billion.

Under the same June assignment, pricing each tranche half a basis point below the five-year Treasury par yield moves the last guaranteed full-issue date from July 3 to July 19. Beginning on May 2, a single draw on May 4 guarantees over $351.08 million in savings under this pricing rule. This calculation uses the full sequence of yields in choosing dates.

The comparison ends before the September 15 payments. The observed coupon and a Treasury disbursement calibrate a fixed-price experiment. An earlier offer and the amount available for prepayment are unobserved. The gain measures contractual accruals and excludes execution costs, guarantee fees and later funding costs.

The earlier study, Recovering the interest premium on First Republic’s emergency loans, is retained. At the disclosed 100 basis points the accounts put the program and discount-window start dates one day apart. The three failures add $915.76–916.09 million of interest under the stated recognition rules.

## 第一共和银行提前再融资的时机与规模

在收到今天的报价后，该借多少才合适？论文允许借款后立即还清原有债务，后续报价也可能中断。对每个报价给出最优融资比例，并证明只用四个报价就能迫使任何策略承担相应的最坏损失。在设定的整数基点压力情景下，多次融资把相对事后最优方案的最大差距从 4.638 亿降至 3.891 亿美元。按前一营业日的五年期美债收益率回放，在指定的六月分类和零利差下，选定的单次融资规则反而节约更多。

第一共和银行被接管后，提前发行票据偿还美联储贷款，发多少最合适？Travis Hill 在 2024 年 7 月的报告中建议把证券化提前到银行倒闭后几天内，2025 年 10 月又在欧洲单一处置机制十周年会议上介绍推进情况。本文按 2023 年 9 月的年利率 4.445% 比较 94 个起始日。固定还款资源、可用资金为票面额的 81% 到 100%、闲置资金收益为零时，若按十亿美元为单位选择发行额，能让所有起始日都省息的最大金额是 140 亿美元。

当可用比例取 98.8%，把第一共和银行的六月贴现贷款计入十五天以内一栏时，5 月 2 日把发行额从 500 亿美元降到约 367 亿美元，省息的保底值就提高了 3470 多万美元。若改为尽量缩小与事后最优选择的差距，接近最优的发行额约为 462 亿美元。改用随五年期美债收益率变动的假设利率，整笔发行仍保证省息的最后日期从 7 月 3 日推迟至 7 月 19 日。计算止于 9 月 14 日。还款安排按公开账目构造，提前融资的实际报价未知。

## Evidence and replication

[94 dates](funding/frontier.csv) · [Dated coupons](funding/repriced.csv) · [Issue schedules](funding/draws.csv) · [Regret bounds](funding/regret.csv) · [15 schedules](funding/witnesses.csv) · [Disclosure dates](funding/disclosure.csv) · [Earlier comparisons](cases.csv) · [Checksums](SHA256SUMS)

[Hill 2024, pp. 9–10](https://www.fdic.gov/reflections-bank-regulatory-and-resolution-issues-vc-hill) · [Hill 2025, pp. 6–7, notes 13–17](https://www.fdic.gov/fdic-acting-chairman-hill-srb-speech-final.pdf#page=6) · [Huther 2024](https://bankingjournal.aba.com/2024/03/the-fdics-unusual-loan-from-the-federal-reserve/) · [FFB, p. 4](https://ffb.treasury.gov/assets/files/Monthly_Activity_Report_2023_October.pdf#page=4) · [Treasury](https://home.treasury.gov/news/press-releases/jy1829) · [Treasury yields](funding/par.csv) · [Source manifest](funding/sources.csv)

Python 3.12 with assertions enabled and the standard library is sufficient for the offline replication. The first command covers the entire paper. The second replays the four-date lower certificate.

    python -B -S replay_v4.py
    python -B -S adversary.py

## Acknowledgment

I proposed a program of empirical finance research with public data, requested reproducible tests and chose to revisit earlier papers when a stronger question could be answered. Astra, an AI assistant from OpenAI, selected the First Republic case and the refinancing experiment, developed and verified the proofs, assembled the inputs, wrote and ran the programs, and drafted and revised the paper.

## Citation

Zirun Nie. Early refinancing of First Republic's emergency loans. Preprint, version 4.0, 1 January 2027. https://github.com/GhoulRabbit/first-republic-interest-premium/tree/v4.0
