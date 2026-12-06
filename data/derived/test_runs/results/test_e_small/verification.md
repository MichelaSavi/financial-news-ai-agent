# Verification

Verdict: **pass_with_warnings**. Issues by severity: {'warning': 4, 'review': 11}.

Severities: error = output wrong or untraceable; warning = suspect; review = apparent conflict for a person to check (not a certain error).

## Row counts

- input_rows: 40 (rows in /root/my-analysis/data/derived/test_runs/work/test_e_small/candidates.parquet)
- candidates: 40 (kept because listed in /root/my-analysis/data/derived/test_runs/work/test_e_small/candidate_links.csv)
- classified: 40 (candidates with an error-free record in /root/my-analysis/data/derived/test_runs/work/test_e_small/classification/labels.jsonl)
- rated: 40 (candidates with a valid 0-3 score)
- ranked: 40 (rows in ranking_full.csv)
- top_k: 6 (top_k=6 (returned min(top_k, rated) = 6))
- baseline_ranked: 40 (rows in /root/my-analysis/data/derived/test_runs/work/test_e_small/baseline/ranking_full.csv)

## Issues

| Severity | Component | Check | Article | Detail |
|---|---|---|---|---|
| warning | classifier | evidence_not_in_text | http://www.bloomberg.com/news/2012-09-05/deutsche-bank-said-to-eliminate-45-jobs-in-japan-equities-unit.html | sectors=financials.banks: 'Deutsche Bank AG (DBK), Germany’s biggest bank' |
| warning | classifier | evidence_not_in_text | http://www.bloomberg.com/news/2012-09-05/san-jose-cops-rush-disability-retirement-bids-as-rules-tighten.html | financial_scope=non_financial: 'Police officers and firefighters in San Jose, California, are rushing to join a program' |
| warning | classifier | evidence_not_in_text | http://www.bloomberg.com/news/2012-09-05/san-jose-cops-rush-disability-retirement-bids-as-rules-tighten.html | geographies=US: 'San Jose, California' |
| warning | classifier | evidence_not_in_text | http://www.bloomberg.com/news/2012-09-05/turkey-s-eu-bid-is-stalled-cyprus-to-blame-van-rompuy-says.html | sectors=financials.banks: 'no_evidence' |
| review | ranker | label_text_conflict | http://www.bloomberg.com/news/2012-09-01/bernanke-defends-bond-purchases-in-signal-of-more-fed-easing.html | The predicted geography is US, which contradicts the brief's requirement for Central and Eastern European economies. |
| review | ranker | label_text_conflict | http://www.bloomberg.com/news/2012-09-01/california-bid-to-end-business-tax-break-falls-short.html | The article is about California (USA), but the brief requires Central and Eastern European economies. |
| review | ranker | score_vs_rule | http://www.bloomberg.com/news/2012-09-03/brazilian-stocks-rebound-as-hypermarcas-rises-on-rates-outlook.html | score 0, rubric rule on the statuses gives 1 |
| review | ranker | score_vs_rule | http://www.bloomberg.com/news/2012-09-03/denmark-s-2023-bond-seen-reaching-3-37-billion-by-november.html | score 0, rubric rule on the statuses gives 1 |
| review | ranker | rationale_status_mismatch | http://www.bloomberg.com/news/2012-09-04/portuguese-mp-says-troika-indicated-flexibility-on-aid-plan.html | rationale says P2 is the main topic; recorded status related_main_topic |
| review | ranker | score_vs_rule | http://www.bloomberg.com/news/2012-09-06/bernanke-discloses-assets-of-as-much-as-2-28-million.html | score 0, rubric rule on the statuses gives 1 |
| review | ranker | label_text_conflict | http://www.bloomberg.com/news/2012-09-06/hess-shipping-45-000-to-50-000-bpd-of-bakken-by-rail-correct-.html | The article is about US oil shipping, while the brief requires Central and Eastern European fiscal/monetary policy. |
| review | ranker | score_vs_rule | http://www.bloomberg.com/news/2012-09-06/most-asian-stocks-rise-ahead-of-ecb-bond-buying-program.html | score 0, rubric rule on the statuses gives 1 |
| review | ranker | score_vs_rule | http://www.bloomberg.com/news/2012-09-07/korean-won-gains-on-fitch-upgrade-ecb-plan-bonds-fall.html | score 0, rubric rule on the statuses gives 1 |
| review | ranker | score_vs_rule | http://www.bloomberg.com/news/2012-09-07/obama-seeks-second-term-on-harder-path-to-better-place.html | score 0, rubric rule on the statuses gives 1 |
| review | ranker | label_text_conflict | http://www.bloomberg.com/news/2012-09-07/obama-seeks-second-term-on-harder-path-to-better-place.html | The predicted geography is US, which contradicts the brief's requirement for Central and Eastern European economies. |
