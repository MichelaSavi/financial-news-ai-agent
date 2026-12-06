# osservazioni.md

These are 1,000 observations of Bloomberg News articles taken at random from
`data/raw/bloomberg_financial_data.parquet.gzip`. They were written to design
the taxonomy in `codebook.md`. **They are not labels.**

Each observation has five parts:
- the article's scope;
- a short rewrite of its content in financial and economic terms;
- free-text **cues** for the four taxonomy dimensions. Cues are candidate
  topics, not labels from the codebook.

## How the sample was drawn (one-off, 2026-12-05, no script kept in `src/`)

1. **Read the raw file.** It has 446,762 rows.
2. **Drop duplicated `Link`s,** keeping the first occurrence: 134 rows
   dropped, 446,628 left.
3. **Draw 1,000 rows at random** without replacement, using
   `numpy.random.default_rng(42).choice`.
4. **Sort by `Date`** and number the rows 1–1000. Each row has a
   `raw_row_index`: its 0-based position in the raw file.

**Overlap with `data/derived/`** (checked on `Link`):
- 669 observations are in `training.parquet`;
- 330 are in `testing.parquet`;
- 1 is in `sample_400_gaussian_dates.parquet`.

**Rows per year:** 2009: 1, 2010: 130, 2011: 285, 2012: 320, 2013: 264.

## Model log

- **Model:** `claude-opus-5-5` (Claude Code session), 2026-12-05.
- **Input given to the model** for each article:
  - the `Headline`;
  - the start of `Article`, after removing the "To contact the
    reporter/editor…" boilerplate.
- **Length of the start of `Article`,** by observation range. These limits
  were lowered during the work to keep the reading volume manageable:

  | Observations | Characters |
  |---|---|
  | 1–100 | 700 |
  | 101–160 | 500 |
  | 161–225 | 420 |
  | 226–290 | 380 |
  | 291–360 | 370 |
  | 361–430 | 360 |
  | 431–500 | 350 |
  | 501–850 | 330 |
  | 851–1000 | 320 |

  From observation 161 on, automated tables ("(Table)" headlines or
  `=====` rulers) were cut to 140 characters. **The full article was not
  read.**
- **Instruction followed for each article:**
  > Using only the headline and text shown, write a 1–2 sentence observation
  > of the article's content from a financial/economic point of view. State
  > its scope (financial / non_financial / out_of_scope). List cues for
  > topics, geographies, sectors and structural themes that the text
  > supports; leave a cue empty when the text gives no evidence. Do not use
  > outside knowledge.
- **Output:** the observations below.

## Warnings

- **These are AI-generated and not verified by a person.** Do not use them as
  ground truth.
- **330 of these articles are in `testing.parquet`.** Human annotations of the
  test set must stay independent of these observations: see rule 9 in
  `codebook.md`.
- **The `Scope:` lines follow the codebook v0.2 definitions** (decision D2).
  They were re-coded on 2026-12-05 by the same model, `claude-opus-5-5`,
  using the headline and the existing observation. Each changed line shows
  its old value, for example ``Scope: `out_of_scope` (v0.1: `non_financial`)``.
  - 71 lines went from `non_financial` to `out_of_scope`: sports, culture,
    lifestyle, ordinary crime and accidents, weather, health and science
    news, management advice.
  - 7 lines went from `out_of_scope` to `financial`: economic video and
    audio blurbs and data headers, now classified on their headline.
  - Result: 850 `financial`, 77 `non_financial`, 73 `out_of_scope`.
  - The `Cues` lines were not changed.

## Format

```
### <id> · <Date> · raw_row_index <n>
**<Headline>**
Scope: `financial` | `non_financial` | `out_of_scope`
Observation: <text>
Cues — topics: … · geographies: … · sectors: … · structural themes: …
```

`—` means no cue.

---

### 0001 · 2009-01-06 · raw_row_index 165417
**Coking Coal Contract Price May Drop to $85, Metal Bulletin Says**  
Scope: `financial`  
Observation: Trade-press forecast that coking coal contract prices could fall up to 72% as steel demand collapses after the 2008 supply shock; bearish price signal for met-coal miners.  
Cues — topics: commodity prices (coal); demand shock · geographies: australia; global · sectors: metals_mining; steel · structural themes: commodity cycle

### 0002 · 2010-04-23 · raw_row_index 92961
**Japanese Bonds Post Second Weekly Gain Amid Weaker Stocks, Deflation Risk**  
Scope: `financial`  
Observation: Japanese government bonds rally on equity weakness and persistent deflation, which supports expectations of continued BoJ easing; regulatory capital rules may push insurers into JGBs.  
Cues — topics: sovereign bonds; monetary policy expectations; deflation · geographies: japan · sectors: insurance · structural themes: deflation; regulation-driven demand for bonds

### 0003 · 2010-04-27 · raw_row_index 329784
**Home Prices Probably Increased First Time in 3 Years**  
Scope: `financial`  
Observation: Economists expect the first year-on-year rise in US home prices in three years and better consumer confidence, a sign of housing-led recovery after the crisis.  
Cues — topics: housing market; macro data preview; consumer confidence · geographies: united_states · sectors: real_estate · structural themes: post-crisis recovery

### 0004 · 2010-04-27 · raw_row_index 329632
**Abu Dhabi National, Emirates NBD, Julphar, Sahara: Gulf Equity Preview**  
Scope: `financial`  
Observation: Gulf equity preview listing stock movers and index levels across Dubai, Saudi Arabia, Oman, Abu Dhabi, with company earnings snippets.  
Cues — topics: equity market preview; earnings · geographies: gcc (uae, saudi_arabia, oman) · sectors: banks; materials · structural themes: —

### 0005 · 2010-04-27 · raw_row_index 329523
**Teck Resouces Long-Term Debt Rating Raised to Baa3 From Ba1 by Moody's**  
Scope: `financial`  
Observation: Moody's upgrades Teck Resources to investment grade (Baa3) with positive outlook; improves miner's credit standing and funding cost.  
Cues — topics: credit rating action · geographies: canada · sectors: metals_mining · structural themes: —

### 0006 · 2010-04-27 · raw_row_index 294066
**Canadian Stocks Decline as S&P Cuts Portugal, Greece Ratings**  
Scope: `financial`  
Observation: Canadian stocks fall as S&P downgrades Portugal and Greece, spreading euro sovereign-debt fears to commodity and financial shares.  
Cues — topics: equity market move; sovereign rating downgrade; contagion · geographies: canada; portugal; greece; euro_area · sectors: energy; banks; metals_mining · structural themes: euro sovereign debt crisis

### 0007 · 2010-04-27 · raw_row_index 329569
**Brazil Rates Set to Surge 2.25 Points in Trading on Accelerating Inflation**  
Scope: `financial`  
Observation: Brazilian rate futures price a 225bp Selic hike after the central bank pledges vigorous action on inflation.  
Cues — topics: monetary policy expectations; rates derivatives; inflation · geographies: brazil · sectors: — · structural themes: —

### 0008 · 2010-06-13 · raw_row_index 425437
**Australia's Rudd, Facing Mining-Tax Revolt, Gets Backing for Next Election**  
Scope: `financial`  
Observation: Political pressure on Australian PM Rudd over proposed 40% resource super-profits tax; miners warn of investment flight.  
Cues — topics: fiscal policy (resource tax); politics · geographies: australia · sectors: metals_mining · structural themes: resource taxation

### 0009 · 2010-06-14 · raw_row_index 427983
**Slovak Opposition Parties Seek to Form New Cabinet as President Taps Fico**  
Scope: `non_financial`  
Observation: Coalition formation after Slovak elections; opposition parties pledging spending cuts vs Fico's social spending. Mostly political, with fiscal stance as context.  
Cues — topics: elections; government formation · geographies: slovakia · sectors: — · structural themes: —

### 0010 · 2010-06-15 · raw_row_index 428045
**Big 12 Staves off Collapse as Texas, Oklahoma, A&M Commit to Conference**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: US college sports conference Big 12 survives as Texas stays after TV payout increase; sports business but not market-relevant.  
Cues — topics: sports; media rights · geographies: united_states · sectors: media · structural themes: —

### 0011 · 2010-06-16 · raw_row_index 179338
**Bullard Joins Two Colleagues Backing Derivatives Curb**  
Scope: `financial`  
Observation: St. Louis Fed's Bullard backs the Lincoln amendment forcing banks to separate swaps desks, a split with Bernanke on derivatives reform.  
Cues — topics: financial regulation (derivatives); central bank officials · geographies: united_states · sectors: banks · structural themes: post-crisis financial reform

### 0012 · 2010-06-17 · raw_row_index 213989
**Stocks in U.S. Halt Global Rally; Treasuries, Gold Gain on Economy Concern**  
Scope: `financial`  
Observation: Cross-asset market move: US stocks pause, Treasuries and gold rally after weak jobless claims and Philly Fed data.  
Cues — topics: cross-asset market wrap; macro data · geographies: united_states; global · sectors: — · structural themes: —

### 0013 · 2010-06-22 · raw_row_index 419232
**China's Exim  Bank Lends Mozambique $65 Million for Airport, Pais Reports**  
Scope: `financial`  
Observation: China Exim Bank lends Mozambique $65m for an airport terminal and social projects; Chinese development finance in Africa.  
Cues — topics: development finance; infrastructure lending · geographies: mozambique; china · sectors: transport infrastructure · structural themes: china-africa financing

### 0014 · 2010-06-23 · raw_row_index 398831
**Visteon Shareholders Appeal Bankuptcy Court Decision to Allow Stock Sale**  
Scope: `financial`  
Observation: Visteon shareholders appeal a bankruptcy court order allowing a $1.25bn stock sale to fund reorganisation.  
Cues — topics: bankruptcy/restructuring; litigation; equity issuance · geographies: united_states · sectors: autos · structural themes: —

### 0015 · 2010-06-24 · raw_row_index 395414
**Asia Naphtha Leads Losses Among Oil Products; Fuel Oil Margins Rise: Wrap**  
Scope: `financial`  
Observation: Asian oil-product swaps: naphtha leads losses on weaker Chinese petrochemical demand; fuel-oil margins rise.  
Cues — topics: commodity prices (oil products); refining margins · geographies: asia; china; singapore · sectors: energy · structural themes: —

### 0016 · 2010-06-27 · raw_row_index 186964
**Sino Land Hong Kong Home Project Gets 2% More in New Sale, Standard Says**  
Scope: `financial`  
Observation: Hong Kong residential project sells new batch at 2% higher price; signal of property price momentum.  
Cues — topics: housing market; property sales · geographies: hong_kong · sectors: real_estate · structural themes: —

### 0017 · 2010-06-28 · raw_row_index 212024
**Caltagirone Buys Banca Monte dei Paschi Shares Worth $19 Million Last Week**  
Scope: `financial`  
Observation: Italian investor Caltagirone buys MPS shares worth EUR15.4m per regulatory filing.  
Cues — topics: shareholding disclosure · geographies: italy · sectors: banks · structural themes: —

### 0018 · 2010-06-28 · raw_row_index 212108
**Serena Williams' Serve, Power Help Defeat Maria Sharapova at Wimbledon**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: Wimbledon tennis match report (Serena Williams beats Sharapova).  
Cues — topics: sports · geographies: united_kingdom · sectors: — · structural themes: —

### 0019 · 2010-06-28 · raw_row_index 212425
**U.S. Financial Overhaul Legislation Would Alter Municipal Bond Regulations**  
Scope: `financial`  
Observation: US Dodd-Frank overhaul would change municipal bond regulation: MSRB governance, adviser registration, swap rules for local governments.  
Cues — topics: financial regulation; municipal bonds · geographies: united_states · sectors: banks; public finance · structural themes: post-crisis financial reform

### 0020 · 2010-07-05 · raw_row_index 57102
**European Stocks Already Pricing In Economic Slowdown, RBS Strategists Say**  
Scope: `financial`  
Observation: RBS strategists say European equities already price in a slowdown after a 13% drop on sovereign-debt fears; buy recommendation.  
Cues — topics: equity strategy; valuation · geographies: euro_area; europe · sectors: — · structural themes: euro sovereign debt crisis

### 0021 · 2010-07-05 · raw_row_index 57093
**Alitalia Will Join Air France-Delta Joint Venture to Share Costs, Revenue**  
Scope: `financial`  
Observation: Alitalia joins Air France-KLM/Delta transatlantic joint venture to share revenue and costs, expected EUR50m pretax benefit.  
Cues — topics: corporate alliance/strategy · geographies: italy; france; united_states · sectors: airlines · structural themes: airline consolidation

### 0022 · 2010-07-07 · raw_row_index 327882
**Wuxi Little Swan Says First-Half Net Income May Increase as Much as 150%**  
Scope: `financial`  
Observation: Chinese appliance maker Wuxi Little Swan guides first-half profit up to 150% higher.  
Cues — topics: earnings guidance · geographies: china · sectors: consumer durables · structural themes: —

### 0023 · 2010-07-07 · raw_row_index 328019
**Money Manager Ken Starr Faces Nov. 1 Trial on Fraud Charges, Judge Says**  
Scope: `financial`  
Observation: Investment adviser Ken Starr's fraud trial date set (Nov. 1).  
Cues — topics: securities fraud; criminal case · geographies: united_states · sectors: asset management · structural themes: —

### 0024 · 2010-07-08 · raw_row_index 327976
**Swaps Show Higher Greek Debt Losses Than Stress Tests**  
Scope: `financial`  
Observation: Recovery swaps imply ~60% loss on Greek bonds in default, far above the 17% haircut in EU bank stress tests.  
Cues — topics: sovereign credit risk; credit derivatives; bank stress tests · geographies: greece; euro_area · sectors: banks · structural themes: euro sovereign debt crisis

### 0025 · 2010-07-09 · raw_row_index 324201
**Point Blank, General Growth, Tronox: Bankruptcy**  
Scope: `financial`  
Observation: Bankruptcy roundup: Point Blank explores sale under Chapter 11 with DIP financing; also General Growth, Tronox.  
Cues — topics: bankruptcy/restructuring · geographies: united_states · sectors: defense; real_estate; chemicals · structural themes: —

### 0026 · 2010-07-12 · raw_row_index 368432
**Russian Economy May Expand Annual 3% This Quarter, RenCap Economists Say**  
Scope: `financial`  
Observation: RenCap forecasts Russian GDP +3% y/y in Q3 driven by government spending and industrial output.  
Cues — topics: economic growth forecast · geographies: russia · sectors: — · structural themes: —

### 0027 · 2010-07-12 · raw_row_index 367932
**Japanese Stocks Fall Amid Political Uncertainty; Mitsubishi UFJ Declines**  
Scope: `financial`  
Observation: Japanese stocks fall, led by banks, after ruling party loses upper-house majority; political uncertainty hits equities.  
Cues — topics: equity market move; political risk · geographies: japan · sectors: banks; retail · structural themes: —

### 0028 · 2010-07-13 · raw_row_index 341981
**Sappi South Africa Sells Kangas Mill Buildings in Finland Back to M-Real**  
Scope: `financial`  
Observation: M-real buys back Kangas mill land and buildings in Finland from Sappi.  
Cues — topics: asset sale/acquisition · geographies: finland; south_africa · sectors: paper_forest_products · structural themes: —

### 0029 · 2010-07-13 · raw_row_index 342242
**Applied Materials Says Demand Growing for Solar Equipment**  
Scope: `financial`  
Observation: Applied Materials sees fast-growing European and Chinese demand for solar and chip equipment despite debt crisis.  
Cues — topics: corporate outlook; demand · geographies: europe; china; united_states · sectors: semiconductors; renewable_energy · structural themes: energy transition (solar)

### 0030 · 2010-07-14 · raw_row_index 345628
**Canadian Bankruptcies Fall 1.3% in April From March, Decline 21% on Year**  
Scope: `financial`  
Observation: Canadian bankruptcies fall 1.3% m/m and 21% y/y in April; consumer insolvency rate rose in 2009.  
Cues — topics: insolvency statistics; macro data · geographies: canada · sectors: — · structural themes: —

### 0031 · 2010-07-15 · raw_row_index 362892
**Iranian Scientist Who Says He Was `Abducted' by the U.S. Arrives in Tehran**  
Scope: `non_financial`  
Observation: Iranian scientist alleging US abduction returns to Tehran; nuclear-related geopolitics, no market content.  
Cues — topics: geopolitics; nuclear · geographies: iran; united_states · sectors: — · structural themes: —

### 0032 · 2010-07-16 · raw_row_index 149670
**Three-Month Euro Libor May Increase to 0.787% Today, Credit Agricole Says**  
Scope: `financial`  
Observation: Strategist forecast for daily euro and dollar Libor/Euribor fixings.  
Cues — topics: money markets; interbank rates · geographies: euro_area; united_kingdom; united_states · sectors: banks · structural themes: —

### 0033 · 2010-07-19 · raw_row_index 119873
**Inflation Will Quicken in July on Fuel, Government's Top Statistician Says**  
Scope: `financial`  
Observation: India's chief statistician expects higher July inflation from fuel price hikes, adding pressure for RBI rate rise.  
Cues — topics: inflation; monetary policy expectations; fuel price deregulation · geographies: india · sectors: energy · structural themes: —

### 0034 · 2010-07-20 · raw_row_index 154668
**Tottenham, Arsenal Ban Vuvuzelas From Soccer Stadium on Safety Concerns**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: English football clubs ban vuvuzelas from stadiums for safety reasons.  
Cues — topics: sports · geographies: united_kingdom · sectors: — · structural themes: —

### 0035 · 2010-07-20 · raw_row_index 154904
**Ukrainian Government May Resell Ammonium Producer Odeskyi for $630 Million**  
Scope: `financial`  
Observation: Ukraine may resell ammonia producer Odeskyi for $630m; privatization revenue targets for the budget.  
Cues — topics: privatization; fiscal revenue · geographies: ukraine · sectors: chemicals; telecom · structural themes: —

### 0036 · 2010-07-21 · raw_row_index 125952
**Drilling-Ban Suit Shows Judge Too Invested in Case: Ann Woolner**  
Scope: `financial`  
Observation: Columnist argues the judge who lifted the deepwater-drilling moratorium had conflicting energy stock holdings; judicial ethics in an energy-policy case.  
Cues — topics: opinion; energy regulation; litigation · geographies: united_states · sectors: energy · structural themes: —

### 0037 · 2010-07-22 · raw_row_index 336087
**WBL's Ex-Chief Financial Officer Lew Fined $49,100 for Insider Trading**  
Scope: `financial`  
Observation: Singapore's first civil insider-trading case: former WBL CFO fined S$67,500.  
Cues — topics: securities enforcement; insider trading · geographies: singapore · sectors: — · structural themes: —

### 0038 · 2010-07-25 · raw_row_index 338196
**Russia Plans to Raise $29 Billion Selling Company Stakes, Reuters Reports**  
Scope: `financial`  
Observation: Russia plans to raise $29bn by selling minority stakes in state firms (Rosneft, Transneft, VTB, Sberbank) to plug budget gaps.  
Cues — topics: privatization; fiscal deficit · geographies: russia · sectors: energy; banks; transport · structural themes: —

### 0039 · 2010-07-26 · raw_row_index 120961
**Hulamin Says Sales Volumes Increased by 32% During Six Months Through June**  
Scope: `financial`  
Observation: South African aluminium maker Hulamin reports 32% rise in half-year sales volumes.  
Cues — topics: corporate operating results · geographies: south_africa · sectors: metals_mining · structural themes: —

### 0040 · 2010-07-26 · raw_row_index 120898
**Brazil Interest-Rate Futures Yields Drop as Inflation Forecast Is Reduced**  
Scope: `financial`  
Observation: Brazil rate futures yields fall as inflation forecasts are cut after a surprise smaller Selic hike.  
Cues — topics: rates derivatives; monetary policy; inflation expectations · geographies: brazil · sectors: — · structural themes: —

### 0041 · 2010-07-28 · raw_row_index 158003
**BAE Said to Win $773 Million Indian Order for BAE Hawk Trainers**  
Scope: `financial`  
Observation: BAE and Rolls-Royce sign ~GBP700m deal to supply 57 Hawk trainers to India.  
Cues — topics: contracts/orders; defense procurement · geographies: united_kingdom; india · sectors: aerospace_defense · structural themes: —

### 0042 · 2010-07-28 · raw_row_index 126748
**ConocoPhillips to Sell Lukoil Stake After Posting Profit Gain**  
Scope: `financial`  
Observation: ConocoPhillips to sell its 20% Lukoil stake (~$9bn) after quarterly profit jumps on crude prices.  
Cues — topics: divestiture; earnings · geographies: united_states; russia · sectors: energy · structural themes: —

### 0043 · 2010-07-28 · raw_row_index 126892
**Models Miss Risk of Falling Confidence: David G. Blanchflower**  
Scope: `financial`  
Observation: Economist column: falling consumer confidence is underweighted in forecasting models and threatens recovery.  
Cues — topics: opinion; consumer confidence; macro outlook · geographies: global; united_states · sectors: — · structural themes: post-crisis recovery

### 0044 · 2010-07-29 · raw_row_index 127031
**Sanofi Board Said to Support Genzyme Bid of Up to $18.7 Billion**  
Scope: `financial`  
Observation: Sanofi board backs a bid up to $70/share (~$18.7bn) for Genzyme; acquisition to replace revenue lost to generic competition.  
Cues — topics: m&a · geographies: france; united_states · sectors: pharma_biotech · structural themes: patent cliff

### 0045 · 2010-07-29 · raw_row_index 147854
**Japanese, Australian Stock Futures Fall on Earnings Outlook; Honda Drops**  
Scope: `financial`  
Observation: Japanese and Australian stock futures fall on lowered company forecasts and stronger yen; ADR moves.  
Cues — topics: equity market move; earnings guidance; fx · geographies: japan; australia · sectors: technology; autos · structural themes: —

### 0046 · 2010-07-30 · raw_row_index 299779
**Chevron Second-Quarter Profit Rises as Energy Demand Increases**  
Scope: `financial`  
Observation: Chevron Q2 profit triples and beats estimates on recovering fuel demand and refining margins.  
Cues — topics: earnings · geographies: united_states · sectors: energy · structural themes: —

### 0047 · 2010-08-06 · raw_row_index 356745
**Catlin Profit Slides 64% After Foreign-Exchange Loss, Catastrophe Claims**  
Scope: `financial`  
Observation: Catlin first-half profit down 64% on FX loss and catastrophe claims (Chile quake).  
Cues — topics: earnings; catastrophe losses · geographies: united_kingdom; bermuda · sectors: insurance · structural themes: —

### 0048 · 2010-09-20 · raw_row_index 15465
**Moody's to Raise Rating Fees to Offset New Rule Costs, Piper Jaffray Says**  
Scope: `financial`  
Observation: Analyst says Moody's will raise rating fees ~5% to offset new regulatory costs.  
Cues — topics: ratings industry; regulation; analyst note · geographies: united_states · sectors: financial_services · structural themes: —

### 0049 · 2010-09-20 · raw_row_index 15685
**Sub-Saharan African Stocks: Housing Finance and Kenya Power Shares Move**  
Scope: `financial`  
Observation: Sub-Saharan Africa equity wrap: Kenya index at highest since 2008; Nigeria, Namibia, Ghana, Mauritius moves.  
Cues — topics: equity market move · geographies: kenya; nigeria; namibia; ghana; mauritius · sectors: utilities; banks · structural themes: —

### 0050 · 2010-09-21 · raw_row_index 46105
**Volkswagen's Van Division Chief Forecasts Profit, Sales Growth This Year**  
Scope: `financial`  
Observation: Volkswagen commercial-vehicle head forecasts higher van profit and sales this year.  
Cues — topics: corporate outlook · geographies: germany · sectors: autos · structural themes: —

### 0051 · 2010-09-24 · raw_row_index 222668
**Liberia Inflation Accelerates to 4.7% in July From 2.5%, Central Bank Says**  
Scope: `financial`  
Observation: Liberia's inflation rises to 4.7% in July from 2.5%, central bank says.  
Cues — topics: inflation data · geographies: liberia · sectors: — · structural themes: —

### 0052 · 2010-09-24 · raw_row_index 222708
**Zell's Firm in Talks to Invest in Mexican Property Companies**  
Scope: `financial`  
Observation: Sam Zell's Equity International in talks to invest in Mexican and Colombian real-estate firms, citing middle-class growth.  
Cues — topics: private investment; real estate investment · geographies: mexico; colombia; united_states · sectors: real_estate · structural themes: emerging-market middle class

### 0053 · 2010-09-28 · raw_row_index 42975
**Reliance Power to Increase Generation Capacity to 5,000 MW in 24 Months**  
Scope: `financial`  
Observation: Reliance Power plans eightfold generation capacity increase in two years, funded with share and overseas securities sales.  
Cues — topics: capex/capacity expansion; capital raising · geographies: india · sectors: utilities · structural themes: —

### 0054 · 2010-09-28 · raw_row_index 42712
**Berlusconi Stakes Survival on Italian Confidence Vote to Revive Leadership**  
Scope: `non_financial`  
Observation: Berlusconi faces confidence vote after party split; government survival at stake. Political news with indirect market relevance.  
Cues — topics: politics; government stability · geographies: italy · sectors: — · structural themes: —

### 0055 · 2010-09-29 · raw_row_index 24335
**Citigroup Trust Preferred Securities Will Be Sold by Treasury at a Profit**  
Scope: `financial`  
Observation: US Treasury to sell Citigroup trust preferred securities received in the 2009 asset guarantee, at a profit to taxpayers.  
Cues — topics: bank bailout exit; government stake sale · geographies: united_states · sectors: banks · structural themes: post-crisis bailout unwinding

### 0056 · 2010-10-01 · raw_row_index 437235
**Total, Shell, Eni to End Iran Investments, U.S. Says**  
Scope: `financial`  
Observation: Shell, Total, Eni, Statoil ending Iran investments under expanded US sanctions.  
Cues — topics: sanctions; corporate exit · geographies: iran; united_states; europe · sectors: energy · structural themes: —

### 0057 · 2010-10-01 · raw_row_index 141882
**Goldman Sachs Raises India's Economic Growth Forecast to 8.5% From 8.2%**  
Scope: `financial`  
Observation: Goldman raises India GDP forecast to 8.5% and expects up to 100bp of rate hikes.  
Cues — topics: economic forecast; monetary policy expectations · geographies: india · sectors: — · structural themes: —

### 0058 · 2010-10-03 · raw_row_index 347197
**India's JSW Steel in Talks to Invest in JFE Holding's Unit, Nikkei Reports**  
Scope: `financial`  
Observation: JSW Steel in talks to buy a small stake in JFE Steel (cross-shareholding).  
Cues — topics: strategic investment/cross-holding · geographies: india; japan · sectors: steel · structural themes: —

### 0059 · 2010-10-04 · raw_row_index 353812
**India's Monthly Services Index, Weekly Food Price Inflation: Week Ahead**  
Scope: `financial`  
Observation: Week-ahead for India: services PMI and weekly food inflation data.  
Cues — topics: macro data calendar; inflation · geographies: india · sectors: — · structural themes: —

### 0060 · 2010-10-04 · raw_row_index 353786
**Medvedev Orders Review of Russia's Grain Export Ban at the End of Harvest**  
Scope: `financial`  
Observation: Medvedev orders review of the grain export ban after harvest.  
Cues — topics: trade policy (export ban); agricultural commodities · geographies: russia · sectors: agriculture · structural themes: —

### 0061 · 2010-10-04 · raw_row_index 353677
**Centrica to Start Supplying Natural Gas From Sewage to U.K. Homes Today**  
Scope: `financial`  
Observation: Centrica starts injecting sewage-derived biomethane into the UK gas grid to cut emissions.  
Cues — topics: corporate project; low-carbon energy · geographies: united_kingdom · sectors: utilities; energy · structural themes: energy transition (biogas)

### 0062 · 2010-10-05 · raw_row_index 380547
**Philippine Inflation Slows to 10-Month Low, Easing Pressure on Policy Rate**  
Scope: `financial`  
Observation: Philippine inflation slows to 3.5%, below forecast, giving the central bank room to hold rates.  
Cues — topics: inflation data; monetary policy · geographies: philippines · sectors: — · structural themes: —

### 0063 · 2010-10-06 · raw_row_index 144172
**Crude Oil Increases to Five-Month High as Dollar Drops on Fed Speculation**  
Scope: `financial`  
Observation: Crude rises to five-month high as the dollar falls on Fed QE speculation.  
Cues — topics: commodity prices (oil); fx; monetary policy expectations · geographies: united_states; global · sectors: energy · structural themes: —

### 0064 · 2010-10-12 · raw_row_index 78564
**Oil Falls a Second Day After Stronger Dollar Reduces Appeal of Commodities**  
Scope: `financial`  
Observation: Oil falls on stronger dollar, expected US inventory build and OPEC holding quotas.  
Cues — topics: commodity prices (oil); inventories; opec · geographies: united_states; global · sectors: energy · structural themes: —

### 0065 · 2010-10-13 · raw_row_index 97850
**Biden, Obama's Traveling Salesman, Makes Hard Sell to Voters**  
Scope: `non_financial`  
Observation: Profile of VP Biden campaigning for the stimulus before midterms; political, with unemployment rate as context.  
Cues — topics: elections; fiscal stimulus (politics) · geographies: united_states · sectors: — · structural themes: —

### 0066 · 2010-10-15 · raw_row_index 77735
**General Electric Profit Rises on Finance, Health-Care Units; Revenue Drops**  
Scope: `financial`  
Observation: GE Q3 continuing-operations EPS 29 cents beats estimates.  
Cues — topics: earnings · geographies: united_states · sectors: industrials; financial_services · structural themes: —

### 0067 · 2010-10-18 · raw_row_index 280150
**Swiss Franc Gains Versus the Euro as Stock Losses Boost Safe-Haven Bids**  
Scope: `financial`  
Observation: Swiss franc gains vs euro on safe-haven demand as stocks fall and ECB easing bets rise.  
Cues — topics: fx; risk sentiment · geographies: switzerland; euro_area · sectors: — · structural themes: —

### 0068 · 2010-10-18 · raw_row_index 77920
**Republican Senate Candidates Lead in Campaign Cash (Correct)**  
Scope: `non_financial`  
Observation: Republican Senate candidates out-raise Democrats in campaign fundraising.  
Cues — topics: elections; campaign finance · geographies: united_states · sectors: — · structural themes: —

### 0069 · 2010-10-18 · raw_row_index 280341
**Cameroon to Sell $425 Million in First-Ever T-Bill Auction, Minister Says**  
Scope: `financial`  
Observation: Cameroon plans first-ever T-bill auction ($425m) to finance energy projects.  
Cues — topics: sovereign debt issuance; public debt management · geographies: cameroon · sectors: energy · structural themes: frontier market debt development

### 0070 · 2010-10-19 · raw_row_index 313894
**Sri Lanka to Relax Foreign-Exchange Controls in a Few Weeks, Cabraal Says**  
Scope: `financial`  
Observation: Sri Lanka central bank to relax FX controls, contrasting with countries curbing capital inflows.  
Cues — topics: capital controls; fx policy; monetary policy · geographies: sri_lanka · sectors: — · structural themes: capital flows to emerging markets

### 0071 · 2010-10-21 · raw_row_index 319114
**China Fear of Echoing Post-Plaza Japan Limits `Hyundai Accord'**  
Scope: `financial`  
Observation: Analysis: China resists fast yuan appreciation fearing a Japan post-Plaza outcome; G20 currency tensions.  
Cues — topics: fx policy; currency tensions; g20 · geographies: china; japan; global · sectors: — · structural themes: global imbalances; currency wars

### 0072 · 2010-10-22 · raw_row_index 101271
**Corbett's Lead Over Democrat Onorato Narrows in Pennsylvania Governor Race**  
Scope: `non_financial`  
Observation: Pennsylvania governor race poll narrows.  
Cues — topics: elections; polls · geographies: united_states · sectors: — · structural themes: —

### 0073 · 2010-10-25 · raw_row_index 106509
**Tough Guys Have an Invitation to Take a Ride: Scott Soshnick**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: Sports column on athletes' gaffes and NFL controversy.  
Cues — topics: sports; opinion · geographies: united_states · sectors: — · structural themes: —

### 0074 · 2010-10-25 · raw_row_index 69304
**Abu Dhabi Shares Rise to April-High on Earnings Outlook, Growth Prospects**  
Scope: `financial`  
Observation: Abu Dhabi shares rise to April high on earnings and growth outlook, led by banks.  
Cues — topics: equity market move · geographies: uae · sectors: banks; real_estate · structural themes: —

### 0075 · 2010-10-25 · raw_row_index 106776
**Japan's Government Bonds May Rise as Yen's Gain Weighs on Stocks, Recovery**  
Scope: `financial`  
Observation: JGBs may rise as yen strength weighs on stocks and recovery; two-year note auction ahead.  
Cues — topics: sovereign bonds; fx · geographies: japan · sectors: — · structural themes: —

### 0076 · 2010-10-26 · raw_row_index 314320
**Pakistan, Islamic Development Plan Sales: Islamic Bond Alert**  
Scope: `financial`  
Observation: Islamic bond (sukuk) pipeline: Pakistan and IsDB issuance; global sukuk sales down 24%.  
Cues — topics: islamic finance; bond issuance · geographies: pakistan; global · sectors: — · structural themes: islamic finance growth

### 0077 · 2010-10-26 · raw_row_index 106446
**Hermes Family Members Didn't Sell `Significant' Shares to LVMH**  
Scope: `financial`  
Observation: Hermes family denies significant sales to LVMH as LVMH raises stake to 17.1% via derivatives.  
Cues — topics: stake building; ownership/control · geographies: france · sectors: luxury_goods · structural themes: —

### 0078 · 2010-10-26 · raw_row_index 316350
**James Bond’s Aston Martin DB5 May Fetch $5.6 Million at Auction**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: James Bond's Aston Martin DB5 expected to fetch $5.6m at auction.  
Cues — topics: collectibles; lifestyle · geographies: united_kingdom · sectors: — · structural themes: —

### 0079 · 2010-10-28 · raw_row_index 306285
**Australia & New Zealand Daybook: N.Z. Trade, Building Permit Approvals**  
Scope: `financial`  
Observation: Australia & New Zealand daybook: overnight US market recap and day-ahead data calendar.  
Cues — topics: market recap; data calendar · geographies: australia; new_zealand; united_states · sectors: — · structural themes: —

### 0080 · 2010-10-28 · raw_row_index 306197
**Macquarie Group Reports First-Half Net Income of A$403 Million, Down 16%**  
Scope: `financial`  
Observation: Macquarie first-half net income A$403m, down 16%.  
Cues — topics: earnings · geographies: australia · sectors: banks; financial_services · structural themes: —

### 0081 · 2010-10-28 · raw_row_index 306023
**KKR Is Said to Consider Leaving Seagate Bidding Group**  
Scope: `financial`  
Observation: KKR may leave the Seagate buyout group led by TPG; shares drop 8.4%.  
Cues — topics: leveraged buyout; private equity · geographies: united_states · sectors: technology_hardware · structural themes: —

### 0082 · 2010-10-29 · raw_row_index 305966
**South Korea's Industrial Production Rises at the Slowest Pace in 11 Months**  
Scope: `financial`  
Observation: South Korea industrial output growth slows to 3.9% y/y, below forecast; won strength and exports risks.  
Cues — topics: industrial production; macro data · geographies: south_korea · sectors: — · structural themes: —

### 0083 · 2010-11-01 · raw_row_index 169479
**Vietnam Food, Drinks Stocks May Beat Index Amid Inflation, ThangLong Says**  
Scope: `financial`  
Observation: Vietnamese broker expects defensive food and beverage stocks to outperform amid inflation.  
Cues — topics: equity strategy; inflation · geographies: vietnam · sectors: food_beverage · structural themes: —

### 0084 · 2010-11-01 · raw_row_index 169341
**Cyrela, Light, Petrobras, Sare: Latin America Equity Preview**  
Scope: `financial`  
Observation: Latin America equity preview: Cyrela sales drop, Embraer, Petrobras and others.  
Cues — topics: equity market preview; corporate news · geographies: brazil; latin_america · sectors: real_estate; aerospace_defense; energy · structural themes: —

### 0085 · 2010-11-02 · raw_row_index 415787
**China Copper Consumption May Grow to 8.5 Million Tons in 2015, Zhang Says**  
Scope: `financial`  
Observation: Chinese official projects copper consumption reaching 8.5m tons by 2015 on appliances and power-grid demand.  
Cues — topics: commodity demand outlook (copper) · geographies: china · sectors: metals_mining · structural themes: china commodity demand; urbanization

### 0086 · 2010-11-02 · raw_row_index 415820
**Treasuries Rise, Led by 30-Year, Before Federal Reserve Decision on Easing**  
Scope: `financial`  
Observation: Treasuries rise, led by 30-year, ahead of expected Fed QE2 announcement and midterm elections.  
Cues — topics: sovereign bonds; monetary policy expectations (QE) · geographies: united_states · sectors: — · structural themes: quantitative easing

### 0087 · 2010-11-03 · raw_row_index 430175
**AB InBev Misses Profit Estimates as Ad Spending Rises**  
Scope: `financial`  
Observation: AB InBev Q3 EBITDA growth misses estimates on higher marketing spend and emerging-market expansion.  
Cues — topics: earnings · geographies: belgium; global · sectors: food_beverage · structural themes: —

### 0088 · 2010-11-05 · raw_row_index 409065
**Mobius Says World Bull Market Faces No Risks `Any Time Soon'**  
Scope: `financial`  
Observation: Mobius sees no near-term risk to the global bull market; Fed QE to lift stocks and commodities.  
Cues — topics: investor outlook; monetary policy (QE) · geographies: global; united_states · sectors: — · structural themes: quantitative easing

### 0089 · 2010-11-05 · raw_row_index 409198
**Democrat Dan Malloy Beats Foley to Win Connecticut Governor Race, AP Says**  
Scope: `non_financial`  
Observation: Malloy wins Connecticut governor race.  
Cues — topics: elections · geographies: united_states · sectors: — · structural themes: —

### 0090 · 2010-11-08 · raw_row_index 165736
**New Home Prices in Shanghai Fall 5% in Week Ended Nov. 7, Consultant Says**  
Scope: `financial`  
Observation: Shanghai new home prices fall 5% in a week, consultant data.  
Cues — topics: housing market data · geographies: china · sectors: real_estate · structural themes: —

### 0091 · 2010-11-09 · raw_row_index 199384
**New Zealand's Says Exports Face Headwinds Created By Weak U.S. Dollar**  
Scope: `financial`  
Observation: NZ finance minister says a weak US dollar and QE-type policies hurt NZ export recovery.  
Cues — topics: fx; trade; policy commentary · geographies: new_zealand; united_states · sectors: — · structural themes: currency wars

### 0092 · 2010-11-09 · raw_row_index 199403
**Pretoria Portland Cement Says It Will Pay Final Dividend of $0.19 a Share**  
Scope: `financial`  
Observation: Pretoria Portland Cement declares final dividend of 1.30 rand.  
Cues — topics: dividend · geographies: south_africa · sectors: materials (cement) · structural themes: —

### 0093 · 2010-11-09 · raw_row_index 199333
**Hanjin, China Shipping May Lead Revival in Ship Orders on `Roaring' Trade**  
Scope: `financial`  
Observation: Hanjin and China Shipping near new ship orders as world trade rebounds.  
Cues — topics: capex/orders; trade recovery · geographies: south_korea; china · sectors: shipping · structural themes: —

### 0094 · 2010-11-09 · raw_row_index 199305
**PPC May Build Its Own African Cement Plants After Not Finding Acquisitions**  
Scope: `financial`  
Observation: PPC may build its own cement plants in Africa after not finding acquisition targets.  
Cues — topics: corporate strategy; expansion · geographies: south_africa; africa · sectors: materials (cement) · structural themes: —

### 0095 · 2010-11-10 · raw_row_index 228717
**Crude Oil Increases to Two-Year High on Unexpected Drop in U.S. Supplies**  
Scope: `financial`  
Observation: Crude climbs to two-year high on unexpected US inventory draw.  
Cues — topics: commodity prices (oil); inventories · geographies: united_states · sectors: energy · structural themes: —

### 0096 · 2010-11-11 · raw_row_index 256133
**ASX Says It Will `Cooperate Fully' in Competition Review of Singapore Bid**  
Scope: `financial`  
Observation: ASX will cooperate with ACCC competition review of SGX takeover bid.  
Cues — topics: m&a; competition review · geographies: australia; singapore · sectors: exchanges · structural themes: exchange consolidation

### 0097 · 2010-11-12 · raw_row_index 52269
**Finance Ministry Sells 182-Day Treasury Bill at 2.0387% Yield, Traders Say**  
Scope: `financial`  
Observation: China's finance ministry sells 182-day bills at 2.0387% yield after PBOC hike.  
Cues — topics: sovereign debt issuance; rates · geographies: china · sectors: — · structural themes: —

### 0098 · 2010-11-12 · raw_row_index 52610
**College Savings Guarantees May Leave Parents Short on Tuition**  
Scope: `financial`  
Observation: Personal finance: guaranteed 529 college savings plans may leave parents short as returns lag.  
Cues — topics: personal finance; savings products · geographies: united_states · sectors: insurance; asset management · structural themes: —

### 0099 · 2010-11-13 · raw_row_index 14232
**Asian Stocks Post Biggest Weekly Drop Since August on China Rate Concerns**  
Scope: `financial`  
Observation: Asian stocks post biggest weekly drop since August on China tightening fears; property and banks hit.  
Cues — topics: equity market move; monetary tightening · geographies: china; asia · sectors: real_estate; banks · structural themes: —

### 0100 · 2010-11-15 · raw_row_index 49370
**Swiss Stocks Advance as Richemont, Holcim, Implenia Increase in Zurich**  
Scope: `financial`  
Observation: Swiss stocks rise led by Richemont and Holcim on global growth optimism.  
Cues — topics: equity market move · geographies: switzerland · sectors: luxury_goods; materials · structural themes: —

### 0101 · 2010-11-16 · raw_row_index 264338
**ASX Deal Difficult Without Bipartisan Support in Australia, JPMorgan Says**  
Scope: `financial`  
Observation: JPMorgan analysts say SGX's takeover of ASX needs bipartisan parliamentary support to pass.  
Cues — topics: m&a; political/regulatory approval · geographies: australia; singapore · sectors: exchanges · structural themes: exchange consolidation

### 0102 · 2010-11-17 · raw_row_index 220716
**Batista’s EBX Bids for Canadian Gold Explorer Ventana**  
Scope: `financial`  
Observation: Batista's EBX bids C$1.5bn (26% premium) for Canadian gold explorer Ventana.  
Cues — topics: m&a; takeover bid · geographies: canada; brazil · sectors: metals_mining (gold) · structural themes: —

### 0103 · 2010-11-17 · raw_row_index 220957
**Resverlogix Falls on Safety Concerns, Merck Success**  
Scope: `financial`  
Observation: Resverlogix shares plunge 39% after its lead drug misses a trial goal and raises liver-safety concerns.  
Cues — topics: clinical trial results; stock move · geographies: canada · sectors: pharma_biotech · structural themes: —

### 0104 · 2010-11-18 · raw_row_index 252679
**SEC's Henry Hu Stepping Down as Director of Regulator's Division of Risk**  
Scope: `financial`  
Observation: SEC risk-division director Henry Hu leaves the regulator.  
Cues — topics: regulator personnel · geographies: united_states · sectors: financial_regulators · structural themes: —

### 0105 · 2010-11-24 · raw_row_index 39772
**Roger Federer's `Grit' Moves Him Closer to ATP Semis With Defeat of Murray**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: Tennis ATP Finals match report (Federer beats Murray).  
Cues — topics: sports · geographies: united_kingdom · sectors: — · structural themes: —

### 0106 · 2010-11-25 · raw_row_index 27280
**U.K. Buys 2,100 Railcars, Keeps Hitachi Waiting on InterCity Bid**  
Scope: `financial`  
Observation: UK government funds 2,100 railcars and rail upgrades; Hitachi intercity contract delayed.  
Cues — topics: public infrastructure spending; procurement · geographies: united_kingdom; japan · sectors: transport; industrials · structural themes: —

### 0107 · 2010-11-26 · raw_row_index 233331
**Tottenham Needs to Toughen Up, Retain Gareth Bale, Gary Lineker Says**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: Football commentary on Tottenham's squad needs.  
Cues — topics: sports · geographies: united_kingdom · sectors: — · structural themes: —

### 0108 · 2010-11-26 · raw_row_index 233272
**Treasuries Head for Third Weekly Decline on Outlook for Quicker Inflation**  
Scope: `financial`  
Observation: Treasuries head for third weekly loss as breakeven inflation widens on Fed stimulus and spending recovery.  
Cues — topics: sovereign bonds; inflation expectations · geographies: united_states · sectors: — · structural themes: quantitative easing

### 0109 · 2010-11-29 · raw_row_index 260432
**Global Logistic Properties Second-Quarter Profit Triples on Japan, China**  
Scope: `financial`  
Observation: Global Logistic Properties' quarterly profit triples after Singapore's biggest IPO since 1993.  
Cues — topics: earnings; ipo · geographies: singapore; japan; china · sectors: real_estate (logistics) · structural themes: —

### 0110 · 2010-11-30 · raw_row_index 159660
**Novartis Plans to Cut 1,400 Drug Sales Jobs in U.S.; Cost Is $85 Million**  
Scope: `financial`  
Observation: Novartis to cut 1,400 US sales jobs (one-time $85m cost) ahead of patent expirations.  
Cues — topics: restructuring; job cuts · geographies: switzerland; united_states · sectors: pharma_biotech · structural themes: patent cliff

### 0111 · 2010-12-03 · raw_row_index 40553
**Kent Reliance Owner Flowers Eyes Irish, U.K. Acquisitions Amid Debt Crisis**  
Scope: `financial`  
Observation: J.C. Flowers plans Irish and UK bank acquisitions, expecting the debt crisis to be contained for Spain and Italy.  
Cues — topics: private equity; bank m&a; sovereign debt crisis outlook · geographies: ireland; united_kingdom; spain; italy; euro_area · sectors: banks · structural themes: euro sovereign debt crisis

### 0112 · 2010-12-07 · raw_row_index 248318
**PNC Seeking Regulator Approval for Dividend Boost, Share Buyback, CEO Says**  
Scope: `financial`  
Observation: PNC seeks regulatory approval for dividend increase or buyback.  
Cues — topics: capital return; bank regulation · geographies: united_states · sectors: banks · structural themes: —

### 0113 · 2010-12-08 · raw_row_index 223348
**Simon Property May End Interest in Buying U.K. Mall Owner Capital Shopping**  
Scope: `financial`  
Observation: Simon Property threatens to drop interest in Capital Shopping Centres if denied due diligence.  
Cues — topics: m&a · geographies: united_states; united_kingdom · sectors: real_estate · structural themes: —

### 0114 · 2010-12-08 · raw_row_index 222982
**Medtronic Received U.S. Subpoena on Sales of Brain Stimulation Devices**  
Scope: `financial`  
Observation: Medtronic receives US subpoena over sales/marketing of brain stimulation devices.  
Cues — topics: legal investigation; compliance · geographies: united_states · sectors: medical_devices · structural themes: —

### 0115 · 2010-12-09 · raw_row_index 255664
**Technology Growth Signals Post-Internet Bubble Stock Highs: Chart of Day**  
Scope: `financial`  
Observation: Chart-of-day: tech activity suggests Nasdaq-100 may reach post-dot-com highs.  
Cues — topics: equity market outlook; technical/indicator analysis · geographies: united_states · sectors: technology · structural themes: —

### 0116 · 2010-12-09 · raw_row_index 255612
**African Union Suspends Ivory Coast, Calls for Gbagbo to Transfer Power**  
Scope: `non_financial`  
Observation: African Union suspends Ivory Coast and urges Gbagbo to cede power after disputed election.  
Cues — topics: politics; election dispute · geographies: ivory_coast; africa · sectors: — · structural themes: —

### 0117 · 2010-12-09 · raw_row_index 255497
**Gasoline Exports From Europe to U.S. Tumble on Profit Drop: Energy Markets**  
Scope: `financial`  
Observation: European gasoline exports to the US fall as the arbitrage profit drops.  
Cues — topics: commodity trade flows; refined products · geographies: europe; united_states · sectors: energy · structural themes: —

### 0118 · 2010-12-10 · raw_row_index 163410
**Molecular Insight Seeks Bankruptcy After Bondholders Reject Restructuring**  
Scope: `financial`  
Observation: Molecular Insight files Chapter 11 after bondholders reject restructuring; PE firm provides $45m.  
Cues — topics: bankruptcy/restructuring · geographies: united_states · sectors: pharma_biotech · structural themes: —

### 0119 · 2010-12-10 · raw_row_index 163291
**Build America End May Raise Muni Costs up to $29.6 Billion, Lockyer Says**  
Scope: `financial`  
Observation: California treasurer says ending Build America Bonds could add $14.8–29.6bn interest costs for muni issuers.  
Cues — topics: municipal bonds; fiscal policy · geographies: united_states · sectors: public finance · structural themes: —

### 0120 · 2010-12-12 · raw_row_index 445248
**OPEC Dismisses $90 Oil Price as `Blip,' Maintains Production Targets Again**  
Scope: `financial`  
Observation: OPEC keeps output targets unchanged, calls $90 oil a blip.  
Cues — topics: commodity supply policy (opec); oil prices · geographies: global; saudi_arabia · sectors: energy · structural themes: —

### 0121 · 2010-12-13 · raw_row_index 445283
**Glory Targets China, India as Demand for Cash Machines Shifts to Asia**  
Scope: `financial`  
Observation: Japanese cash-machine maker Glory expands in China and India as demand shifts to Asia.  
Cues — topics: corporate expansion strategy · geographies: japan; china; india · sectors: industrials (machinery) · structural themes: shift of growth to emerging asia

### 0122 · 2010-12-17 · raw_row_index 161305
**Bonus Rules in U.K. to Divide Financial Firms Into Four Groups, FSA Says**  
Scope: `financial`  
Observation: UK FSA approves bonus rules restricting guaranteed bonuses, tiering firms by size.  
Cues — topics: financial regulation (compensation) · geographies: united_kingdom; european_union · sectors: banks · structural themes: post-crisis financial reform

### 0123 · 2010-12-18 · raw_row_index 195958
**Senate Advances Repeal of `Don't Ask, Don't Tell' Ban on Gays in Military**  
Scope: `non_financial`  
Observation: US Senate advances repeal of the military ban on openly gay service members.  
Cues — topics: politics; social policy · geographies: united_states · sectors: — · structural themes: —

### 0124 · 2010-12-23 · raw_row_index 433972
**Lagarde, Schaeuble to Meet in Strasbourg Today, Sueddeutsche Zeitung Says**  
Scope: `financial`  
Observation: French and German finance ministers meet on joint economic forecasts; France rejects euro bonds for now.  
Cues — topics: fiscal coordination; euro governance · geographies: france; germany; euro_area · sectors: — · structural themes: euro area governance reform

### 0125 · 2010-12-23 · raw_row_index 434208
**Junk-Rated Bonds May Offer `Equity-Like' Returns in 2011: New Issue Alert**  
Scope: `financial`  
Observation: JPMorgan says high-yield bonds may deliver equity-like returns in 2011.  
Cues — topics: credit market outlook; high yield · geographies: united_states · sectors: — · structural themes: —

### 0126 · 2010-12-24 · raw_row_index 432454
**Sony to Buy Back Nagasaki Semiconductor Production Lines From Toshiba**  
Scope: `financial`  
Observation: Sony buys back Nagasaki chip lines from Toshiba, ending JV.  
Cues — topics: asset purchase; jv unwinding · geographies: japan · sectors: semiconductors · structural themes: —

### 0127 · 2010-12-24 · raw_row_index 432407
**MTN's Rwanda Plans Unit To Increase Bandwidth Next Year, New Times Reports**  
Scope: `financial`  
Observation: MTN Rwanda plans broadband capacity increase after submarine cable link.  
Cues — topics: telecom investment · geographies: rwanda; south_africa · sectors: telecom · structural themes: digital infrastructure in africa

### 0128 · 2010-12-24 · raw_row_index 432485
**Halifax Unable to Process Overnight Card Transactions**  
Scope: `financial`  
Observation: Halifax (Lloyds) unable to process card transactions overnight due to IT problem.  
Cues — topics: operational incident · geographies: united_kingdom · sectors: banks · structural themes: —

### 0129 · 2010-12-24 · raw_row_index 432418
**Inter Milan Is Said to Plan Appointment of Leonardo as Benitez Successor**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: Inter Milan plans to appoint Leonardo as coach.  
Cues — topics: sports · geographies: italy · sectors: — · structural themes: —

### 0130 · 2010-12-29 · raw_row_index 203932
**Colombia Confirms Killing of Drug Warlord Wanted With $2.5 Million Bounty**  
Scope: `non_financial`  
Observation: Colombia confirms killing of drug lord Cuchillo.  
Cues — topics: crime; security · geographies: colombia · sectors: — · structural themes: —

### 0131 · 2010-12-30 · raw_row_index 221858
**Truck Production in Germany May Increase 11% Next Year, VDA Group Predicts**  
Scope: `financial`  
Observation: German truck production may rise 11% next year, VDA forecasts.  
Cues — topics: industry production forecast · geographies: germany · sectors: autos (trucks) · structural themes: —

### 0132 · 2011-02-03 · raw_row_index 107038
**Dow Earnings Top Estimates on Chemicals, Plastics**  
Scope: `financial`  
Observation: Dow Chemical Q4 earnings beat estimates on caustic soda and plastics.  
Cues — topics: earnings · geographies: united_states · sectors: chemicals · structural themes: —

### 0133 · 2011-02-05 · raw_row_index 111275
**Review: Rumsfeld Comes Out Jabbing, Has No Regrets for Abu Ghraib, WMDs**  
Scope: `non_financial`  
Observation: Book review of Rumsfeld memoir.  
Cues — topics: books; politics · geographies: united_states · sectors: — · structural themes: —

### 0134 · 2011-02-08 · raw_row_index 380161
**Natural Gas Falls Near 12-Week Low on Forecasts of Mild Weather**  
Scope: `financial`  
Observation: US natural gas falls near 12-week low on mild weather forecasts.  
Cues — topics: commodity prices (natural gas); weather · geographies: united_states · sectors: energy · structural themes: —

### 0135 · 2011-02-11 · raw_row_index 76452
**Duratex Gains Most Since May on “Outperform” Rating**  
Scope: `financial`  
Observation: Duratex rises 5.3% on JPMorgan outperform initiation; Brazil housing demand driver.  
Cues — topics: analyst rating; stock move · geographies: brazil · sectors: materials (building products) · structural themes: —

### 0136 · 2011-02-11 · raw_row_index 76065
**MGIC, Radian Advance as Geithner Aims to Curtail FHA**  
Scope: `financial`  
Observation: Mortgage insurers MGIC and Radian rally as Geithner proposes curbing FHA role.  
Cues — topics: housing finance policy; stock move · geographies: united_states · sectors: insurance (mortgage) · structural themes: housing finance reform

### 0137 · 2011-02-13 · raw_row_index 309676
**IRS Asks Julius Baer Clients in U.S. for Information, NZZ Says**  
Scope: `financial`  
Observation: IRS asks US clients of Julius Baer and Basler Kantonalbank for account information.  
Cues — topics: tax enforcement; offshore banking · geographies: united_states; switzerland · sectors: banks (private banking) · structural themes: crackdown on offshore tax evasion

### 0138 · 2011-02-14 · raw_row_index 310428
**TPG-Axon Capital Mgmt Largest Holdings in 4th Qtr: 13F Alert**  
Scope: `financial`  
Observation: 13F alert listing TPG-Axon's top holdings (table only).  
Cues — topics: fund holdings disclosure · geographies: united_states · sectors: asset management · structural themes: —

### 0139 · 2011-02-14 · raw_row_index 310623
**Amtrak May Lose Money in Obama Transportation Plan**  
Scope: `financial`  
Observation: Obama transportation plan could cut Amtrak operating subsidies; rail users concerned.  
Cues — topics: fiscal policy (transport spending) · geographies: united_states · sectors: transport (rail) · structural themes: —

### 0140 · 2011-02-18 · raw_row_index 71800
**Ex-Sadia Executives Sentenced in Insider Trading Case**  
Scope: `financial`  
Observation: Ex-Sadia executives sentenced in Brazil's first insider-trading court ruling.  
Cues — topics: securities enforcement; insider trading · geographies: brazil · sectors: food_beverage · structural themes: —

### 0141 · 2011-02-18 · raw_row_index 71895
**Cardinals' Jim Edmonds Retires After 17 Years, 8 Gold Gloves; Cites Injury**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: Baseball player Jim Edmonds retires.  
Cues — topics: sports · geographies: united_states · sectors: — · structural themes: —

### 0142 · 2011-02-21 · raw_row_index 105634
**Ch. Karnchang to SellHydro Power Plant's Stake to PTT, Kao Hoon Says**  
Scope: `financial`  
Observation: Ch. Karnchang to sell 25% of a Laos hydro project to PTT.  
Cues — topics: asset sale; project finance · geographies: thailand; laos · sectors: utilities; construction · structural themes: —

### 0143 · 2011-02-21 · raw_row_index 105584
**Attijariwafa Bank Closes Its Ivory Coast Unit Amid Crisis**  
Scope: `financial`  
Observation: Attijariwafa closes its Ivory Coast unit as the country's financial system collapses amid political crisis.  
Cues — topics: banking crisis; political crisis impact · geographies: ivory_coast; morocco · sectors: banks · structural themes: —

### 0144 · 2011-02-23 · raw_row_index 283222
**China May Quicken Convertible Yuan Progress, PBOC Official Says**  
Scope: `financial`  
Observation: PBOC official says no timetable for yuan convertibility, but liberalisation progressing.  
Cues — topics: fx policy; capital account liberalisation · geographies: china · sectors: — · structural themes: renminbi internationalization

### 0145 · 2011-02-23 · raw_row_index 283115
**U.S. Stock-Index Futures Erase Advance as Oil Climbs on Libya Concerns**  
Scope: `financial`  
Observation: US stock futures erase gains as oil rises on Libya uprising supply fears.  
Cues — topics: equity futures; oil prices; geopolitical risk · geographies: united_states; libya · sectors: energy · structural themes: —

### 0146 · 2011-02-23 · raw_row_index 283417
**Democratic Senators Object to Bid to Stop Internet-Access Rules**  
Scope: `financial`  
Observation: Democratic senators oppose House bid to block FCC net-neutrality rules.  
Cues — topics: telecom regulation; legislation · geographies: united_states · sectors: telecom · structural themes: —

### 0147 · 2011-02-25 · raw_row_index 320783
**TPSA Shortlists Two Private-Equity Bidders For Emitel Sale, Dziennik Says**  
Scope: `financial`  
Observation: TPSA shortlists two PE bidders for Emitel tower unit.  
Cues — topics: m&a; divestiture; private equity · geographies: poland · sectors: telecom · structural themes: —

### 0148 · 2011-02-26 · raw_row_index 320410
**Citigroup Says U.S. Probes Examining CDO Structuring, Sales**  
Scope: `financial`  
Observation: Citigroup discloses US probes into its CDO structuring and sales.  
Cues — topics: regulatory investigation; mortgage-related · geographies: united_states · sectors: banks · structural themes: post-crisis litigation

### 0149 · 2011-03-01 · raw_row_index 411025
**Europe `Ahead' of Fed on Inflation, BlackRock's Fisher Says**  
Scope: `financial`  
Observation: BlackRock's Fisher expects ECB to hike before the Fed on commodity inflation pass-through.  
Cues — topics: monetary policy expectations; inflation · geographies: euro_area; united_states · sectors: — · structural themes: —

### 0150 · 2011-03-01 · raw_row_index 411288
**Saudi Stocks Slump Most Since 2008 on Concern Unrest to Spread**  
Scope: `financial`  
Observation: Saudi stocks slump most since 2008, enter bear market on regional unrest contagion fears.  
Cues — topics: equity market move; geopolitical risk · geographies: saudi_arabia; middle_east · sectors: banks; chemicals · structural themes: arab spring

### 0151 · 2011-03-01 · raw_row_index 410815
**Mauritius Medical Tourism to Advance 36% in 2011, Board of Investment Says**  
Scope: `financial`  
Observation: Mauritius expects 36% rise in medical tourism in 2011.  
Cues — topics: sector growth forecast · geographies: mauritius · sectors: healthcare; tourism · structural themes: —

### 0152 · 2011-03-01 · raw_row_index 411200
**Ecopetrol Net Income Rises 57% on Oil Price, Production Gains**  
Scope: `financial`  
Observation: Ecopetrol Q4 net income up 57% on oil prices and output gains.  
Cues — topics: earnings · geographies: colombia · sectors: energy · structural themes: —

### 0153 · 2011-03-02 · raw_row_index 172708
**Soybeans, Grains May Open Higher as Too Much Rain May Hurt Crops**  
Scope: `financial`  
Observation: US grain opening calls: soybeans higher on excess rain in Brazil.  
Cues — topics: commodity prices (agriculture); weather · geographies: united_states; brazil · sectors: agriculture · structural themes: —

### 0154 · 2011-03-04 · raw_row_index 193632
**OTP Snaps Three-Day Drop on Expected ‘Expansion’ in Russia**  
Scope: `financial`  
Observation: OTP Bank rises on expected consumer-lending growth in Russia and Ukraine.  
Cues — topics: stock move; bank lending outlook · geographies: hungary; russia; ukraine · sectors: banks · structural themes: —

### 0155 · 2011-03-04 · raw_row_index 193985
**Gross Says Inflation Matters More Than Fed Indicates: Tom Keene**  
Scope: `financial`  
Observation: Bill Gross says headline inflation matters more than the Fed suggests; oil may cut US GDP.  
Cues — topics: inflation; monetary policy; investor view · geographies: united_states · sectors: — · structural themes: —

### 0156 · 2011-03-04 · raw_row_index 194046
**JDS Uniphase Shares Get Boost From Agilent’s Rosy Outlook**  
Scope: `financial`  
Observation: JDS Uniphase jumps on Agilent's bullish outlook for test-and-measurement.  
Cues — topics: stock move; read-across · geographies: united_states · sectors: technology_hardware · structural themes: —

### 0157 · 2011-03-07 · raw_row_index 432223
**Nigeria’s Kaduna State Plan Shares Sale to Investors, Trust Says**  
Scope: `financial`  
Observation: Nigeria's Kaduna State plans to sell 70% stakes in three state companies.  
Cues — topics: privatization (subnational) · geographies: nigeria · sectors: pharma; food · structural themes: —

### 0158 · 2011-03-08 · raw_row_index 408165
**Bayer, Ajinomoto, Lady Gaga: Intellectual Property**  
Scope: `financial`  
Observation: IP roundup: Supreme Court refuses to revive Bayer pay-for-delay antitrust case; other IP items.  
Cues — topics: intellectual property; antitrust litigation · geographies: united_states · sectors: pharma_biotech · structural themes: —

### 0159 · 2011-03-09 · raw_row_index 441424
**Treasuries Advance as Report Shows Jobless Claims Rose More Than Forecast**  
Scope: `financial`  
Observation: Treasuries rise as jobless claims beat forecasts and Libya-driven fuel costs threaten growth.  
Cues — topics: sovereign bonds; macro data; rate expectations · geographies: united_states; libya · sectors: — · structural themes: —

### 0160 · 2011-03-10 · raw_row_index 19398
**LITEMAX ELECTRON February Sales Rise 34.93% (Table) : 4995 TT**  
Scope: `financial`  
Observation: Taiwan company monthly sales table (Litemax, +34.9% y/y), automated.  
Cues — topics: automated company sales table · geographies: taiwan · sectors: technology_hardware · structural themes: —

### 0161 · 2011-03-10 · raw_row_index 19719
**TUL CORPORATION February Sales Fall 49.67% (Table) : 6150 TT**  
Scope: `financial`  
Observation: Taiwan company monthly sales table (TUL, -49.7% y/y), automated.  
Cues — topics: automated company sales table · geographies: taiwan · sectors: technology_hardware · structural themes: —

### 0162 · 2011-03-10 · raw_row_index 19975
**CHANG HO FIBRE February Sales Fall 5.33% (Table) : 1468 TT**  
Scope: `financial`  
Observation: Taiwan company monthly sales table (Chang Ho Fibre, -5.3% y/y), automated.  
Cues — topics: automated company sales table · geographies: taiwan · sectors: textiles · structural themes: —

### 0163 · 2011-03-10 · raw_row_index 20029
**Kosmos Rejects Cnooc, BP Bid for Jubilee Field, Ghana Says**  
Scope: `financial`  
Observation: Kosmos rejects joint CNOOC/BP/GNPC bid for its Jubilee field stake.  
Cues — topics: m&a; upstream oil assets · geographies: ghana; united_states; china; united_kingdom · sectors: energy · structural themes: resource nationalism

### 0164 · 2011-03-10 · raw_row_index 19294
**Mossad Ex-Chief Halevy Says Mideast Talks Won’t Settle Borders**  
Scope: `non_financial`  
Observation: Former Mossad chief says Israeli-Palestinian talks won't settle borders soon.  
Cues — topics: geopolitics; conflict · geographies: israel; palestinian_territories · sectors: — · structural themes: —

### 0165 · 2011-03-10 · raw_row_index 19522
**Treasuries Surge as U.S. 30-Year Bond Sale Draws Highest Demand Since 2000**  
Scope: `financial`  
Observation: Treasuries surge as 30-year auction draws record demand amid weak jobs data, Spain downgrade and slower China exports.  
Cues — topics: sovereign bonds; auction; macro data · geographies: united_states; spain; china · sectors: — · structural themes: —

### 0166 · 2011-03-11 · raw_row_index 47510
**FSA Orders Special Reports From Record 140 Companies, FT Says**  
Scope: `financial`  
Observation: UK FSA orders a record 140 skilled-person reports on capital, governance and complaints.  
Cues — topics: financial supervision · geographies: united_kingdom · sectors: financial_services · structural themes: post-crisis financial reform

### 0167 · 2011-03-11 · raw_row_index 47629
**Vietnam’s Petrolimex Seeks to Import 107,000 Tons of Gasoil**  
Scope: `financial`  
Observation: Petrolimex tenders to import 107,000 tons of gasoil.  
Cues — topics: commodity tender; fuel imports · geographies: vietnam · sectors: energy · structural themes: —

### 0168 · 2011-03-13 · raw_row_index 221716
**Sudan to Recognize Independent South After Talks Suspension**  
Scope: `financial`  
Observation: Sudan's ruling party to recognise South Sudan; South studies oil export routes avoiding the north.  
Cues — topics: geopolitics; oil export infrastructure · geographies: sudan; south_sudan · sectors: energy · structural themes: —

### 0169 · 2011-03-14 · raw_row_index 225384
**Depot on Fire in Miyagi After Quake Wasn’t Kamei’s**  
Scope: `financial`  
Observation: Correction: burning oil depot near Sendai after quake was not Kamei's.  
Cues — topics: corporate clarification; disaster impact · geographies: japan · sectors: energy · structural themes: —

### 0170 · 2011-03-14 · raw_row_index 225130
**Alpha Bank’s Filaretos Says National Bank Deal ‘Dead,’ FT Says**  
Scope: `financial`  
Observation: Alpha Bank says a merger with National Bank of Greece is dead.  
Cues — topics: bank m&a · geographies: greece · sectors: banks · structural themes: —

### 0171 · 2011-03-14 · raw_row_index 225276
**Inflation Unexpectedly Quickens to 8.31% in India, Adding to Rate Pressure**  
Scope: `financial`  
Observation: India WPI inflation unexpectedly accelerates to 8.31%, adding pressure for an eighth rate hike.  
Cues — topics: inflation data; monetary policy expectations · geographies: india · sectors: — · structural themes: —

### 0172 · 2011-03-14 · raw_row_index 225371
**Japanese Earthquake May Boost Shipping Rates, Clarkson Says**  
Scope: `financial`  
Observation: Clarkson says Japan's quake may lift short-term shipping rates as ports close.  
Cues — topics: disaster impact; freight rates · geographies: japan · sectors: shipping · structural themes: —

### 0173 · 2011-03-14 · raw_row_index 225112
**Ping An Gets $2.5 Billion Selling Shares to Boost Solvency Ratio**  
Scope: `financial`  
Observation: Ping An raises $2.5bn selling shares to Cheng Yu-tung's family to boost solvency.  
Cues — topics: equity capital raising; insurance solvency · geographies: china; hong_kong · sectors: insurance · structural themes: —

### 0174 · 2011-03-15 · raw_row_index 257622
**Vietnam Expects Fewer Japanese Tourists After Quake**  
Scope: `financial`  
Observation: Vietnam expects fewer Japanese tourists after the earthquake.  
Cues — topics: tourism; disaster impact · geographies: vietnam; japan · sectors: tourism · structural themes: —

### 0175 · 2011-03-16 · raw_row_index 54342
**GE $1 Billion Nuclear Unit at Risk as Nations Mull Atomic Future**  
Scope: `financial`  
Observation: GE nuclear unit at risk as governments reconsider nuclear power after Fukushima.  
Cues — topics: policy risk; nuclear energy · geographies: united_states; japan; germany; china; india · sectors: industrials; utilities (nuclear) · structural themes: nuclear policy reassessment

### 0176 · 2011-03-17 · raw_row_index 13737
**Goldman Sachs CEO Blankfein Ready to Leave, Gasparino Says**  
Scope: `financial`  
Observation: Report that Goldman CEO Blankfein may leave; Goldman denies.  
Cues — topics: corporate leadership · geographies: united_states · sectors: banks · structural themes: —

### 0177 · 2011-03-20 · raw_row_index 40956
**Arabs Back Allied Offensive on Libya as Leader Qaddafi Remains Defiant**  
Scope: `non_financial`  
Observation: Arab states back allied military offensive in Libya; Qaddafi defiant.  
Cues — topics: geopolitics; military conflict · geographies: libya; qatar; middle_east · sectors: — · structural themes: arab spring

### 0178 · 2011-03-21 · raw_row_index 25990
**China’s Coal Purchases Drop to 23-Month Low on Higher Prices**  
Scope: `financial`  
Observation: China's net coal imports drop to 23-month low on higher prices and holiday.  
Cues — topics: commodity trade (coal); customs data · geographies: china · sectors: energy; metals_mining · structural themes: —

### 0179 · 2011-03-21 · raw_row_index 41061
**Wheat Seen Rebounding 11% as Global Stockpiles Decline the Most Since 2007**  
Scope: `financial`  
Observation: Analysts see wheat rebounding 11% as global stockpiles decline most since 2007.  
Cues — topics: commodity prices (wheat); supply outlook · geographies: global; united_states · sectors: agriculture · structural themes: food price inflation

### 0180 · 2011-03-22 · raw_row_index 231076
**Polkomtel of Poland May Bid for Exatel, Bauc Tells Puls Biznesu**  
Scope: `financial`  
Observation: Polkomtel may bid for Exatel and P4 telecom assets.  
Cues — topics: m&a interest · geographies: poland · sectors: telecom · structural themes: —

### 0181 · 2011-03-22 · raw_row_index 231408
**Cotton Surges by Exchange Limit on Concern Rain May Hurt Australian Crops**  
Scope: `financial`  
Observation: Cotton jumps by exchange limit on rain risk to Australian crop.  
Cues — topics: commodity prices (cotton); weather · geographies: australia; united_states · sectors: agriculture · structural themes: —

### 0182 · 2011-03-23 · raw_row_index 254943
**Iberdrola Renovables Shares Decline After Receiving Improved Buyout Offer**  
Scope: `financial`  
Observation: Iberdrola Renovables board accepts improved buyout offer from parent.  
Cues — topics: minority buyout; m&a · geographies: spain · sectors: utilities; renewable_energy · structural themes: —

### 0183 · 2011-03-23 · raw_row_index 254883
**Hewlett-Packard Investors Vote Against Executive-Compensation Packages**  
Scope: `financial`  
Observation: HP shareholders vote against executive pay packages.  
Cues — topics: corporate governance; say-on-pay · geographies: united_states · sectors: technology_hardware · structural themes: —

### 0184 · 2011-03-25 · raw_row_index 236785
**Cotton Planting May Jump in U.S. as Prices Soar, Survey Shows**  
Scope: `financial`  
Observation: Survey: US cotton planting may jump 20% after record prices.  
Cues — topics: agricultural supply; planting · geographies: united_states · sectors: agriculture · structural themes: —

### 0185 · 2011-03-25 · raw_row_index 236906
**Peru Stocks: Atacocha, Cerro Verde, Buenaventura, Casa Grande**  
Scope: `financial`  
Observation: Peru equity movers; mining stocks drop as Humala gains in polls.  
Cues — topics: equity market move; political risk · geographies: peru · sectors: metals_mining · structural themes: —

### 0186 · 2011-03-27 · raw_row_index 42423
**U.K. Executive Pay Rises Will Likely Come in Bonuses, PwC Says**  
Scope: `financial`  
Observation: PwC: UK executive pay rises to come mainly through bonuses.  
Cues — topics: executive compensation · geographies: united_kingdom · sectors: — · structural themes: —

### 0187 · 2011-03-28 · raw_row_index 42441
**Kan Told to Decentralize Japan on Tokyo Annihilation Danger**  
Scope: `financial`  
Observation: Adviser urges Japan to decentralise from Tokyo after quake; large urban-planning investment and population decline.  
Cues — topics: public investment; disaster policy; demographics · geographies: japan · sectors: — · structural themes: population decline

### 0188 · 2011-03-29 · raw_row_index 42535
**Ship Rejected in China on Radiation Heads to Japan**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: Ship with abnormal radiation rejected in China returns to Japan.  
Cues — topics: nuclear incident; shipping · geographies: japan; china · sectors: shipping · structural themes: —

### 0189 · 2011-03-29 · raw_row_index 51051
**Chelsea Lines Up $48 Million Neymar to Replace Drogba: Soccer Roundup**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: Soccer transfer roundup (Chelsea and Neymar).  
Cues — topics: sports · geographies: united_kingdom; brazil · sectors: — · structural themes: —

### 0190 · 2011-03-29 · raw_row_index 51527
**Dodd-Frank, JPMorgan, Sprint, Berkshire Hathaway: Compliance**  
Scope: `financial`  
Observation: Compliance roundup: GAO says Dodd-Frank implementation needs ~$1bn and 2,000 staff; other compliance items.  
Cues — topics: financial regulation; implementation cost · geographies: united_states · sectors: banks; telecom · structural themes: post-crisis financial reform

### 0191 · 2011-03-30 · raw_row_index 400610
**Andhra Pradesh Paper Surges by Limit on Sale; Rivals Advance**  
Scope: `financial`  
Observation: Andhra Pradesh Paper surges as International Paper agrees to buy majority at a big premium.  
Cues — topics: m&a; stock move · geographies: india; united_states · sectors: paper_forest_products · structural themes: —

### 0192 · 2011-03-30 · raw_row_index 400422
**Chilean Stocks: AES Gener, Cencosud, Falabella, Quinenco Gain**  
Scope: `financial`  
Observation: Chilean equity movers (AES Gener, Cencosud, Falabella).  
Cues — topics: equity market move · geographies: chile · sectors: utilities; retail · structural themes: —

### 0193 · 2011-03-31 · raw_row_index 444962
**Ohio Lawmakers Pass Government Union Curbs That Let Kasich Channel Walker**  
Scope: `non_financial`  
Observation: Ohio passes curbs on public-sector union bargaining. Labour/political issue with fiscal motivation.  
Cues — topics: labour law; state politics · geographies: united_states · sectors: — · structural themes: —

### 0194 · 2011-04-01 · raw_row_index 53681
**Austar Denies Report Foxtel, Liberty Agreed on $1.96 Billion Takeover Bid**  
Scope: `financial`  
Observation: Austar denies report that Foxtel agreed on a A$1.9bn takeover offer.  
Cues — topics: m&a rumour · geographies: australia · sectors: media · structural themes: —

### 0195 · 2011-04-01 · raw_row_index 53443
**Manufacturing Grows for 24th Month in India, Increasing Pressure on Rates**  
Scope: `financial`  
Observation: India manufacturing PMI expands for 24th month, supporting rate-hike case.  
Cues — topics: pmi; monetary policy expectations · geographies: india · sectors: — · structural themes: —

### 0196 · 2011-04-02 · raw_row_index 258119
**Netanyahu Urges UN to Cancel Goldstone Report on Gaza**  
Scope: `non_financial`  
Observation: Netanyahu urges UN to cancel the Goldstone report.  
Cues — topics: geopolitics; diplomacy · geographies: israel · sectors: — · structural themes: —

### 0197 · 2011-04-05 · raw_row_index 262607
**Europe Retail Sales Unexpectedly Fall as Energy Costs Soar**  
Scope: `financial`  
Observation: Euro-area retail sales unexpectedly fall as energy costs rise.  
Cues — topics: retail sales; macro data · geographies: euro_area · sectors: — · structural themes: —

### 0198 · 2011-04-05 · raw_row_index 262735
**Deutsche Bank May Seek to Raise Up to 18 Billion Euros, WSJ Says**  
Scope: `financial`  
Observation: Deutsche Bank may seek approval to raise up to EUR18bn of capital.  
Cues — topics: bank capital raising · geographies: germany · sectors: banks · structural themes: —

### 0199 · 2011-04-06 · raw_row_index 48047
**Crude ‘Marie and Bruce’ Reveals Marriage Made in Hell: Review**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: Theatre review.  
Cues — topics: arts; culture · geographies: united_states · sectors: — · structural themes: —

### 0200 · 2011-04-06 · raw_row_index 48418
**AccessKenya Rises Most in 2 Years as RenCap Says ‘Target’**  
Scope: `financial`  
Observation: AccessKenya surges after RenCap calls it a takeover target.  
Cues — topics: stock move; analyst note · geographies: kenya · sectors: telecom · structural themes: —

### 0201 · 2011-04-07 · raw_row_index 18554
**EDF, GDF Suez Workers Strike to Keep Heating Bill Subsidies**  
Scope: `financial`  
Observation: EDF and GDF Suez workers strike over staff perks, cutting nuclear output.  
Cues — topics: labour action; energy supply · geographies: france · sectors: utilities · structural themes: —

### 0202 · 2011-04-07 · raw_row_index 18910
**Shui On Construction Plans to Exit Cement-Making, Standard Says**  
Scope: `financial`  
Observation: Shui On Construction plans to exit cement JV with Lafarge.  
Cues — topics: divestiture · geographies: hong_kong; china; france · sectors: materials (cement) · structural themes: —

### 0203 · 2011-04-08 · raw_row_index 39149
**Vietnam Dong at Record Low as Fixing Weakest in Six Years**  
Scope: `financial`  
Observation: Vietnam fixes dong at weakest in six years to close gap with black-market rate.  
Cues — topics: fx policy; devaluation · geographies: vietnam · sectors: — · structural themes: —

### 0204 · 2011-04-08 · raw_row_index 39076
**EU Says It Will Probe Chinese State Influence in Merger Review**  
Scope: `financial`  
Observation: EU antitrust to probe Chinese state influence in merger reviews of SOEs.  
Cues — topics: competition policy; m&a regulation · geographies: european_union; china · sectors: — · structural themes: state capitalism

### 0205 · 2011-04-11 · raw_row_index 431633
**China Stocks: Hebei Iron, ICBC, SAIC Motor, Vanke, Weichai Power**  
Scope: `financial`  
Observation: China equity movers (SAIC, ICBC, Vanke, Hebei Iron).  
Cues — topics: equity market move · geographies: china · sectors: autos; banks; real_estate; steel · structural themes: —

### 0206 · 2011-04-11 · raw_row_index 414381
**Ghana Lacks Key Safeguards for Regulating Its Oil, Gas Industry Group Says**  
Scope: `financial`  
Observation: Transparency groups say Ghana lacks oil-sector contracting and environmental safeguards.  
Cues — topics: resource governance; regulation · geographies: ghana; united_kingdom · sectors: energy · structural themes: resource governance

### 0207 · 2011-04-13 · raw_row_index 194843
**Nova Ljubljanska Bad Loans Totaled $3.13 Billion, Finance Says**  
Scope: `financial`  
Observation: Nova Ljubljanska Banka bad loans reach 14.5% of loans; 2010 loss.  
Cues — topics: asset quality; bank losses · geographies: slovenia · sectors: banks · structural themes: —

### 0208 · 2011-04-13 · raw_row_index 194675
**Silgan to Buy Blackstone’s Graham Packaging for $1.3 Billion**  
Scope: `financial`  
Observation: Silgan agrees to buy Blackstone's Graham Packaging for $1.3bn.  
Cues — topics: m&a; private equity exit · geographies: united_states · sectors: packaging · structural themes: —

### 0209 · 2011-04-20 · raw_row_index 406696
**Egyptian Stocks: Amer, CIB Egypt, EFIC, Egytrans, Palm Hills**  
Scope: `financial`  
Observation: Egypt equity movers; EGX 30 falls.  
Cues — topics: equity market move · geographies: egypt · sectors: real_estate; banks · structural themes: —

### 0210 · 2011-04-21 · raw_row_index 439362
**DuPont Net Tops Analysts’ Estimates; 2011 Forecast Raised**  
Scope: `financial`  
Observation: DuPont Q1 beats estimates and raises 2011 forecast on titanium-dioxide pricing.  
Cues — topics: earnings; guidance · geographies: united_states · sectors: chemicals · structural themes: —

### 0211 · 2011-04-27 · raw_row_index 444185
**Rajaratnam Jury Listens Again to Wiretaps, Deliberations Set for Third Day**  
Scope: `financial`  
Observation: Rajaratnam insider-trading trial jury re-hears wiretaps.  
Cues — topics: securities fraud trial; insider trading · geographies: united_states · sectors: hedge_funds · structural themes: —

### 0212 · 2011-04-27 · raw_row_index 401128
**BP Delays Texas City Refinery Start After Power Plant Trip**  
Scope: `financial`  
Observation: BP delays Texas City refinery restart after power failure.  
Cues — topics: operational disruption · geographies: united_states; united_kingdom · sectors: energy (refining) · structural themes: —

### 0213 · 2011-04-28 · raw_row_index 437813
**Danish Solar, Mollel Electric May Team Up for Solar Equipment, Daily Says**  
Scope: `financial`  
Observation: Danish Solar and Mollel Electric may build a solar equipment factory in Tanzania.  
Cues — topics: investment project · geographies: tanzania; denmark · sectors: renewable_energy · structural themes: energy transition (solar)

### 0214 · 2011-04-28 · raw_row_index 437753
**Ruble Rises to 28-Month High Versus Dollar on Oil, U.S. Rates**  
Scope: `financial`  
Observation: Ruble at 28-month high vs dollar on oil above $113 and Fed low-rate pledge.  
Cues — topics: fx; oil prices · geographies: russia; united_states · sectors: — · structural themes: —

### 0215 · 2011-04-28 · raw_row_index 437700
**Soybean Premiums Steady as Price Decline Slows Sales by Farmers**  
Scope: `financial`  
Observation: US Gulf soybean cash premiums steady as farmer sales slow.  
Cues — topics: commodity prices (agriculture); physical markets · geographies: united_states · sectors: agriculture · structural themes: —

### 0216 · 2011-04-29 · raw_row_index 412631
**Panthers Opt for Auburn Quarterback Cam Newton With Top Pick in NFL Draft**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: NFL draft results.  
Cues — topics: sports · geographies: united_states · sectors: — · structural themes: —

### 0217 · 2011-04-29 · raw_row_index 412666
**Vietnam’s Dong Has Best Week Since 1997 After Dollar Rates Curb**  
Scope: `financial`  
Observation: Vietnam dong has best week since 1997 after cap on dollar deposit rates; bonds fall.  
Cues — topics: fx; monetary policy; dollarization · geographies: vietnam · sectors: — · structural themes: dollarization

### 0218 · 2011-04-29 · raw_row_index 412805
**White Sox Manager Guillen Suspended Two Games for Ejection, Twitter Post**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: MLB manager suspended.  
Cues — topics: sports · geographies: united_states · sectors: — · structural themes: —

### 0219 · 2011-05-02 · raw_row_index 285402
**Ecuador Confidence Falls to Lowest in Two Years, Deloitte Says**  
Scope: `financial`  
Observation: Ecuador business confidence at two-year low amid conflict with the US.  
Cues — topics: business confidence; trade risk · geographies: ecuador; united_states · sectors: — · structural themes: —

### 0220 · 2011-05-03 · raw_row_index 310773
**Williams Says Technical Director to Leave at Year’s End After Poor Start**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: Williams F1 technical director to leave.  
Cues — topics: sports · geographies: united_kingdom · sectors: — · structural themes: —

### 0221 · 2011-05-05 · raw_row_index 290250
**Mexico, Russia, Thailand Add $6 Billion in Gold to Reserves on Dollar Drop**  
Scope: `financial`  
Observation: Mexico, Russia and Thailand add $6bn of gold to reserves as the dollar weakens.  
Cues — topics: central bank reserves; gold · geographies: mexico; russia; thailand · sectors: metals_mining (gold) · structural themes: reserve diversification

### 0222 · 2011-05-05 · raw_row_index 289923
**Turkish Opposition Objects to Trainee Imams in Police, Star Says**  
Scope: `non_financial`  
Observation: Turkish opposition challenges law letting imam-school graduates join police.  
Cues — topics: politics; religion · geographies: turkey · sectors: — · structural themes: —

### 0223 · 2011-05-05 · raw_row_index 289749
**MAG. LAYERS SCIE April Sales Fall 20.64% (Table) : 3068 TT**  
Scope: `financial`  
Observation: Taiwan company monthly sales table (Mag. Layers, -20.6% y/y), automated.  
Cues — topics: automated company sales table · geographies: taiwan · sectors: technology_hardware · structural themes: —

### 0224 · 2011-05-06 · raw_row_index 75603
**Morocco Arrests Three for Deadly Marrakesh Cafe Bomb; Al-Qaeda Tie Alleged**  
Scope: `non_financial`  
Observation: Morocco arrests suspects in Marrakesh cafe bombing.  
Cues — topics: terrorism; security · geographies: morocco · sectors: — · structural themes: —

### 0225 · 2011-05-08 · raw_row_index 68367
**Africa-Israel, Gilat, Ormat, Paz Oil: Israeli Equity Preview**  
Scope: `financial`  
Observation: Israeli equity preview (Africa-Israel, Gilat, Ormat, Paz Oil).  
Cues — topics: equity market preview · geographies: israel · sectors: real_estate; energy · structural themes: —

### 0226 · 2011-05-09 · raw_row_index 104284
**TRI OCEAN TEXT March Sales Rise 49.32% (Table) : 1472 TT**  
Scope: `financial`  
Observation: Taiwan company monthly sales table (Tri Ocean Textile, +49.3% y/y), automated.  
Cues — topics: automated company sales table · geographies: taiwan · sectors: textiles · structural themes: —

### 0227 · 2011-05-10 · raw_row_index 349300
**CHAMPION BUILDIN April Sales Rise 26.05% (Table) : 1806 TT**  
Scope: `financial`  
Observation: Taiwan company monthly sales table (Champion Building, +26.1% y/y), automated.  
Cues — topics: automated company sales table · geographies: taiwan · sectors: construction · structural themes: —

### 0228 · 2011-05-10 · raw_row_index 349027
**Assad Ally Links Israeli, Syrian Stability, New York Times Says**  
Scope: `non_financial`  
Observation: Assad's cousin links Israel's stability to Syria's amid protests.  
Cues — topics: geopolitics; unrest · geographies: syria; israel · sectors: — · structural themes: arab spring

### 0229 · 2011-05-10 · raw_row_index 349915
**Peru Bank to Raise Rate to 4.25%, Credicorp’s Bayly Says**  
Scope: `financial`  
Observation: Credicorp CEO expects Peru's central bank to hike to 4.25% to curb inflation.  
Cues — topics: monetary policy expectations; inflation · geographies: peru · sectors: banks · structural themes: —

### 0230 · 2011-05-10 · raw_row_index 348797
**Peso Bond Rally Shows Calderon Averting BRICs ‘Overheating’: Mexico Credit**  
Scope: `financial`  
Observation: Mexican peso bonds rally on slower inflation and low rates, outperforming BRICs.  
Cues — topics: sovereign bonds; emerging markets · geographies: mexico · sectors: — · structural themes: —

### 0231 · 2011-05-11 · raw_row_index 349453
**BSkyB Directors Face Cadbury Conundrum as Hedge Funds Purchase Shares**  
Scope: `financial`  
Observation: BSkyB board may push News Corp. for a higher price as hedge funds buy shares.  
Cues — topics: m&a; takeover premium · geographies: united_kingdom; united_states · sectors: media · structural themes: —

### 0232 · 2011-05-11 · raw_row_index 384259
**Derivatives Group Selects DTCC for Rate Swap Repository**  
Scope: `financial`  
Observation: ISDA picks DTCC as interest-rate swap trade repository.  
Cues — topics: market infrastructure; derivatives regulation · geographies: global; united_states · sectors: financial_services (market infrastructure) · structural themes: post-crisis financial reform

### 0233 · 2011-05-13 · raw_row_index 110570
**Indian Stocks Swing Between Gains, Losses; Mahindra Leads Drop**  
Scope: `financial`  
Observation: Indian stocks swing; Goldman stays underweight on inflation and rate concerns.  
Cues — topics: equity market move; strategy · geographies: india · sectors: autos · structural themes: —

### 0234 · 2011-05-13 · raw_row_index 140359
**RBA Set for Longest Rates Pause Since 2007 as Jobs Slump: Australia Credit**  
Scope: `financial`  
Observation: Money markets price longest RBA pause since 2007 after job growth slows.  
Cues — topics: monetary policy expectations; labour data · geographies: australia · sectors: — · structural themes: —

### 0235 · 2011-05-16 · raw_row_index 381277
**Estonians Kidnapped in Lebanon May Be in Syria, Daily Star Says**  
Scope: `non_financial`  
Observation: Kidnapped Estonians may be held in Syria.  
Cues — topics: security; kidnapping · geographies: lebanon; syria; estonia · sectors: — · structural themes: —

### 0236 · 2011-05-16 · raw_row_index 381323
**Orascom Construction Said to Prepare Bid for Burrup Fertilisers**  
Scope: `financial`  
Observation: Orascom Construction prepares bid for Burrup Fertilisers.  
Cues — topics: m&a · geographies: egypt; australia · sectors: chemicals (fertilizers) · structural themes: —

### 0237 · 2011-05-16 · raw_row_index 381563
**Orbimed Advisors LLC Holdings in 1st Quarter: 13F Alert**  
Scope: `financial`  
Observation: 13F alert on Orbimed Advisors' holdings (table only).  
Cues — topics: fund holdings disclosure · geographies: united_states · sectors: asset management · structural themes: —

### 0238 · 2011-05-17 · raw_row_index 381557
**MGM China Sets Price Range for $1.5 Billion Hong Kong IPO**  
Scope: `financial`  
Observation: MGM China sets price range for $1.5bn Hong Kong IPO.  
Cues — topics: ipo · geographies: hong_kong; macau; united_states · sectors: gaming · structural themes: —

### 0239 · 2011-05-19 · raw_row_index 360130
**Heat Defeat Bulls 85-75 to Tie NBA Eastern Conference Finals Series 1-1**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: NBA playoff game report.  
Cues — topics: sports · geographies: united_states · sectors: — · structural themes: —

### 0240 · 2011-05-20 · raw_row_index 379887
**Takeda-Nycomed Agitating Investment Too Familiar With 40% Loss: Real M&A**  
Scope: `financial`  
Observation: Takeda pursues Nycomed acquisition despite poor shareholder returns (Real M&A column).  
Cues — topics: m&a; shareholder value · geographies: japan; switzerland · sectors: pharma_biotech · structural themes: —

### 0241 · 2011-05-20 · raw_row_index 379808
**Boeing 787 Woes Won’t Be Repeated on Airbus A350, Umeco Says**  
Scope: `financial`  
Observation: Supplier says Airbus A350 composites production will avoid Boeing 787 problems.  
Cues — topics: manufacturing/technology; supply chain · geographies: united_kingdom; europe; united_states · sectors: aerospace_defense · structural themes: —

### 0242 · 2011-05-23 · raw_row_index 133764
**U.S. Companies Reporting Higher Quarterly EPS, May 23**  
Scope: `financial`  
Observation: List of US companies reporting higher quarterly EPS (table).  
Cues — topics: earnings list (automated) · geographies: united_states · sectors: — · structural themes: —

### 0243 · 2011-05-25 · raw_row_index 114153
**Shell, Rosneft Discuss Arctic, Black Sea With Putin Deputy**  
Scope: `financial`  
Observation: Shell and Rosneft discuss Arctic and Black Sea exploration with Sechin.  
Cues — topics: upstream partnership; energy diplomacy · geographies: russia; netherlands; united_kingdom · sectors: energy · structural themes: —

### 0244 · 2011-05-26 · raw_row_index 358691
**Distressed Homes in U.S. Sold at 27% Discount in First Quarter**  
Scope: `financial`  
Observation: US distressed homes sold at 27% discount in Q1; distressed purchases well below peak.  
Cues — topics: housing market; foreclosures · geographies: united_states · sectors: real_estate · structural themes: post-crisis housing adjustment

### 0245 · 2011-05-26 · raw_row_index 358706
**Prepaid Cards Help Banks Replace Lost Debit, Credit Fee Revenue**  
Scope: `financial`  
Observation: Banks push prepaid cards to replace lost debit/credit fee revenue after regulation.  
Cues — topics: banking products; fee regulation · geographies: united_states · sectors: banks · structural themes: post-crisis financial reform

### 0246 · 2011-05-26 · raw_row_index 358333
**Naftogaz to Store 21 Billion Cubic Meters of Gas, IFX Reports**  
Scope: `financial`  
Observation: Naftogaz plans to store 21bn cubic meters of gas by mid-October.  
Cues — topics: gas storage; energy security · geographies: ukraine · sectors: energy · structural themes: energy security

### 0247 · 2011-05-28 · raw_row_index 354882
**BTG Pactual to Purchase Banco Panamericano’s Shares Outstanding**  
Scope: `financial`  
Observation: BTG Pactual to buy outstanding Banco Panamericano shares.  
Cues — topics: bank m&a · geographies: brazil · sectors: banks · structural themes: —

### 0248 · 2011-06-01 · raw_row_index 357293
**South Korea May Crude Oil Imports Rise 4.1 Percent by Volume**  
Scope: `financial`  
Observation: South Korea May crude imports up 4.1%, smallest rise since October.  
Cues — topics: commodity trade (oil); macro data · geographies: south_korea · sectors: energy · structural themes: —

### 0249 · 2011-06-01 · raw_row_index 357452
**South Sudan Faces Food, Fuel Shortages Ahad of Independence, Fewsnet Says**  
Scope: `financial`  
Observation: South Sudan faces food and fuel shortages ahead of independence, prices up to 70%.  
Cues — topics: food security; fuel prices · geographies: south_sudan; sudan · sectors: agriculture; energy · structural themes: —

### 0250 · 2011-06-02 · raw_row_index 113091
**Target Enters Court Mediation in Dispute Over Naming Rights in Canada**  
Scope: `financial`  
Observation: Target and Fairweather enter mediation over Target name in Canada.  
Cues — topics: trademark litigation; market entry · geographies: united_states; canada · sectors: retail · structural themes: —

### 0251 · 2011-06-03 · raw_row_index 136075
**China Resources Top Pick Among Hong Kong Power Shares, Credit Suisse Says**  
Scope: `financial`  
Observation: Credit Suisse names China Resources Power top pick after tariff increase.  
Cues — topics: analyst rating; utility tariffs · geographies: china; hong_kong · sectors: utilities · structural themes: —

### 0252 · 2011-06-03 · raw_row_index 136412
**China Stocks Erase Weekly Drop as Automakers, Solar Energy Shares Advance**  
Scope: `financial`  
Observation: China stocks rebound on hopes inflation will peak, easing tightening; autos and solar gain.  
Cues — topics: equity market move; inflation expectations · geographies: china · sectors: autos; real_estate; renewable_energy · structural themes: —

### 0253 · 2011-06-07 · raw_row_index 379370
**Glaxo’s Advair Faces Sales Decline on Swedish Generic Approval**  
Scope: `financial`  
Observation: GSK's Advair faces sales decline after Swedish generic approval.  
Cues — topics: generic competition · geographies: united_kingdom; sweden · sectors: pharma_biotech · structural themes: patent cliff

### 0254 · 2011-06-07 · raw_row_index 379060
**Kenya’s Shilling Weakens to 17-Year-Low on Oil Paymments, Diageo Unit Buy**  
Scope: `financial`  
Observation: Kenya shilling at 17-year low on oil payments and Diageo deal flows.  
Cues — topics: fx · geographies: kenya · sectors: food_beverage; energy · structural themes: —

### 0255 · 2011-06-07 · raw_row_index 378816
**Crude Oil Volatility Edges Up as Futures Rise 8 Cents in N.Y.**  
Scope: `financial`  
Observation: Oil options implied volatility edges up as futures rise; OPEC quota debate.  
Cues — topics: commodity derivatives; volatility · geographies: united_states; global · sectors: energy · structural themes: —

### 0256 · 2011-06-08 · raw_row_index 350087
**YOUNG FAST OPTO May Sales Fall 15.11% (Table) : 3622 TT**  
Scope: `financial`  
Observation: Taiwan company monthly sales table (Young Fast Opto, -15.1% y/y), automated.  
Cues — topics: automated company sales table · geographies: taiwan · sectors: technology_hardware · structural themes: —

### 0257 · 2011-06-08 · raw_row_index 350305
**ENERMAX TECH COR May Sales Rise 0.41% (Table) : 8093 TT**  
Scope: `financial`  
Observation: Taiwan company monthly sales table (Enermax, +0.4% y/y), automated.  
Cues — topics: automated company sales table · geographies: taiwan · sectors: technology_hardware · structural themes: —

### 0258 · 2011-06-08 · raw_row_index 350129
**Hyundai Heavy, Hyundai Motor, SK: South Korea Stocks Preview**  
Scope: `financial`  
Observation: South Korea stocks preview on quadruple-witching day.  
Cues — topics: equity market preview · geographies: south_korea · sectors: industrials; autos · structural themes: —

### 0259 · 2011-06-10 · raw_row_index 69795
**CYBERPOWER SYSTE May Sales Fall 27.35% (Table) : 3617 TT**  
Scope: `financial`  
Observation: Taiwan company monthly sales table (CyberPower, -27.4% y/y), automated.  
Cues — topics: automated company sales table · geographies: taiwan · sectors: technology_hardware · structural themes: —

### 0260 · 2011-06-10 · raw_row_index 70354
**Czech Stocks Rise From Three-Month Low; CEZ, Erste Bank Advance**  
Scope: `financial`  
Observation: Czech stocks rebound from three-month low led by CEZ and Erste.  
Cues — topics: equity market move · geographies: czech_republic; austria · sectors: utilities; banks · structural themes: —

### 0261 · 2011-06-10 · raw_row_index 69539
**Russian Movers: Magnit, Rosneft, X5 Retail Group Are Active**  
Scope: `financial`  
Observation: Russian stock movers (Magnit, Rosneft, X5).  
Cues — topics: equity market move · geographies: russia · sectors: retail; energy · structural themes: —

### 0262 · 2011-06-13 · raw_row_index 281306
**German Government Bonds Advance as Asian Stock Declines Boost Haven Demand**  
Scope: `financial`  
Observation: German bunds rise on haven demand as Asian stocks fall.  
Cues — topics: sovereign bonds; risk sentiment · geographies: germany; euro_area · sectors: — · structural themes: —

### 0263 · 2011-06-13 · raw_row_index 281513
**Japanese, Australian Stock Futures Drop on Oil Price, Greek Credit Rating**  
Scope: `financial`  
Observation: Japan and Australia stock futures fall on oil drop and S&P cut of Greece.  
Cues — topics: equity futures; sovereign downgrade · geographies: japan; australia; greece · sectors: — · structural themes: euro sovereign debt crisis

### 0264 · 2011-06-14 · raw_row_index 279593
**Ethiopian Airlines Flights Disrupted by Ash Cloud From Eritrean Volcano**  
Scope: `financial`  
Observation: Ethiopian Airlines flights disrupted by Eritrean volcano ash.  
Cues — topics: operational disruption · geographies: ethiopia; eritrea · sectors: airlines · structural themes: —

### 0265 · 2011-06-14 · raw_row_index 279697
**Nokia Wins Apple Patent-License Deal Cash, Settles Lawsuits**  
Scope: `financial`  
Observation: Nokia wins patent settlement with Apple: one-time payment plus royalties.  
Cues — topics: patent litigation settlement · geographies: finland; united_states · sectors: technology_hardware · structural themes: —

### 0266 · 2011-06-16 · raw_row_index 101763
**Stocks in Europe Drop for Second Day as Papandreou Calls Confidence Vote**  
Scope: `financial`  
Observation: European stocks fall as Papandreou calls a confidence vote; miners lead declines.  
Cues — topics: equity market move; political risk · geographies: euro_area; greece · sectors: metals_mining; retail · structural themes: euro sovereign debt crisis

### 0267 · 2011-06-17 · raw_row_index 74038
**U.S. Leading Indicators Probably Rose in May**  
Scope: `financial`  
Observation: US leading indicators probably rebounded in May (preview).  
Cues — topics: macro data preview · geographies: united_states · sectors: — · structural themes: —

### 0268 · 2011-06-17 · raw_row_index 74100
**U.S. Consumer Confidence Falls to 71.8 From May’s 74.3 in Michigan Index**  
Scope: `financial`  
Observation: University of Michigan consumer sentiment falls to 71.8, below forecast.  
Cues — topics: consumer confidence · geographies: united_states · sectors: — · structural themes: —

### 0269 · 2011-06-17 · raw_row_index 73853
**Blackboard Shareholders Seen Losing 50% Gain With Private Equity: Real M&A**  
Scope: `financial`  
Observation: Blackboard shareholders may get a low LBO price as private equity circles (Real M&A).  
Cues — topics: leveraged buyout; valuation · geographies: united_states · sectors: software · structural themes: —

### 0270 · 2011-06-18 · raw_row_index 95655
**Prolonged Battle Likely Over Plans to Rank 30 Banks, FT Says**  
Scope: `financial`  
Observation: Regulators plan tiered capital surcharges for ~30 global banks; long negotiations expected.  
Cues — topics: bank capital regulation (G-SIB) · geographies: global · sectors: banks · structural themes: post-crisis financial reform

### 0271 · 2011-06-19 · raw_row_index 78112
**BP to Choose Winner of Oilfield Bid in Perenco, Premier Fight**  
Scope: `financial`  
Observation: BP to pick winner for Wytch Farm stake as Premier challenges Perenco.  
Cues — topics: asset sale; bidding contest · geographies: united_kingdom; france · sectors: energy · structural themes: —

### 0272 · 2011-06-21 · raw_row_index 77307
**German Investor Confidence Fell More Than Forecast to Two-Year Low in June**  
Scope: `financial`  
Observation: German ZEW investor confidence falls to two-year low on debt crisis.  
Cues — topics: investor sentiment survey · geographies: germany; euro_area · sectors: — · structural themes: euro sovereign debt crisis

### 0273 · 2011-06-22 · raw_row_index 291386
**Nigeria to Ship 2.08 Million Barrels of Oil a Day in August**  
Scope: `financial`  
Observation: Nigeria's August crude export plan at 2.08m b/d.  
Cues — topics: oil exports; loading programmes · geographies: nigeria · sectors: energy · structural themes: —

### 0274 · 2011-06-22 · raw_row_index 291698
**U.A.E. Central Bank to Offer Repo Facility for Islamic Banks**  
Scope: `financial`  
Observation: UAE central bank launches Islamic repo facility for liquidity.  
Cues — topics: central bank liquidity; islamic finance · geographies: uae · sectors: banks · structural themes: islamic finance growth

### 0275 · 2011-06-23 · raw_row_index 291713
**Canadian Stocks Decline as Trichet Warns of Risks to Stability**  
Scope: `financial`  
Observation: Canadian stocks fall as Trichet warns on stability and jobless claims rise.  
Cues — topics: equity market move; central bank warnings · geographies: canada; euro_area; united_states · sectors: energy; banks · structural themes: euro sovereign debt crisis

### 0276 · 2011-06-26 · raw_row_index 78815
**Larrazabal Defeats Countryman Sergio Garcia to Win BMW International Golf**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: Golf tournament report.  
Cues — topics: sports · geographies: germany; spain · sectors: — · structural themes: —

### 0277 · 2011-06-27 · raw_row_index 97191
**L.A. Dodgers Will Pay 10% for Bankruptcy Loan From JPMorgan’s Highbridge**  
Scope: `financial`  
Observation: LA Dodgers file bankruptcy with $150m Highbridge DIP loan at Libor+7%.  
Cues — topics: bankruptcy; dip financing · geographies: united_states · sectors: sports business; hedge_funds · structural themes: —

### 0278 · 2011-06-29 · raw_row_index 100750
**Chelsea’s New Manager Andre Villas-Boas Names Di Matteo as His Assistant**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: Chelsea manager names assistant.  
Cues — topics: sports · geographies: united_kingdom · sectors: — · structural themes: —

### 0279 · 2011-07-01 · raw_row_index 442715
**South Africa Cuts Gasoline Price 3% as International Crude Oil Prices Fall**  
Scope: `financial`  
Observation: South Africa cuts regulated gasoline price 3% as crude falls.  
Cues — topics: regulated fuel prices · geographies: south_africa · sectors: energy · structural themes: —

### 0280 · 2011-07-01 · raw_row_index 442635
**Russia Stocks Reach 2-Month High as Medvedev Lifts Trade Limits**  
Scope: `financial`  
Observation: Russian stocks reach two-month high after Medvedev lifts share-trading curbs.  
Cues — topics: equity market move; capital market regulation · geographies: russia · sectors: telecom · structural themes: —

### 0281 · 2011-07-03 · raw_row_index 163783
**Sudan Is ‘Very Tense’ Amid Concern Fighting Might Erupt on Southern Border**  
Scope: `non_financial`  
Observation: Tension on Sudan's southern border; risk of wider war.  
Cues — topics: conflict · geographies: sudan; south_sudan · sectors: — · structural themes: —

### 0282 · 2011-07-05 · raw_row_index 203299
**Yuan Forwards Snap Five-Day Gain on Economic Growth Concern**  
Scope: `financial`  
Observation: Yuan forwards weaken on growth concerns and expected PBOC limits on appreciation.  
Cues — topics: fx; fx policy · geographies: china · sectors: — · structural themes: —

### 0283 · 2011-07-05 · raw_row_index 203208
**Ghana Cocoa Board Builds 100,000-Ton Warehouse After Record 2010-11 Crop**  
Scope: `financial`  
Observation: Ghana Cocoa Board builds 100,000-ton warehouse after record crop.  
Cues — topics: agricultural supply; infrastructure · geographies: ghana · sectors: agriculture · structural themes: —

### 0284 · 2011-07-06 · raw_row_index 440563
**MGIC Discriminates Against Mothers on Paid Leave, U.S. Says in Lawsuit**  
Scope: `financial`  
Observation: US sues MGIC for alleged discrimination against mothers on maternity leave.  
Cues — topics: legal action; fair lending · geographies: united_states · sectors: insurance (mortgage) · structural themes: —

### 0285 · 2011-07-08 · raw_row_index 433595
**EDISON OPTO CORP June Sales Fall 32.08% (Table) : 3591 TT**  
Scope: `financial`  
Observation: Taiwan company monthly sales table (Edison Opto, -32.1% y/y), automated.  
Cues — topics: automated company sales table · geographies: taiwan · sectors: technology_hardware · structural themes: —

### 0286 · 2011-07-08 · raw_row_index 432744
**Vietnamese Coffee Premium Said to Drop 27% in Week on Supply**  
Scope: `financial`  
Observation: Vietnamese robusta coffee premium drops 27% in a week on supply.  
Cues — topics: commodity prices (coffee); physical premiums · geographies: vietnam; europe · sectors: agriculture · structural themes: —

### 0287 · 2011-07-15 · raw_row_index 235093
**U.K. Pound Approaches One-Month High Versus Euro Before Bank Stress Tests**  
Scope: `financial`  
Observation: Pound near one-month high vs euro before EU bank stress tests.  
Cues — topics: fx; bank stress tests · geographies: united_kingdom; euro_area · sectors: banks · structural themes: euro sovereign debt crisis

### 0288 · 2011-07-17 · raw_row_index 44225
**Germany Expects $14 Billion From Swiss Tax Deal, Spiegel Says**  
Scope: `financial`  
Observation: Germany expects EUR10bn from Swiss tax-evasion deal.  
Cues — topics: tax policy; cross-border tax · geographies: germany; switzerland · sectors: banks (private banking) · structural themes: crackdown on offshore tax evasion

### 0289 · 2011-07-18 · raw_row_index 12947
**European Insurer Rules to Boost Volatility, Allianz, Zurich Say**  
Scope: `financial`  
Observation: Allianz and Zurich say Solvency II will make insurer capital more volatile.  
Cues — topics: insurance regulation · geographies: european_union; germany; switzerland · sectors: insurance · structural themes: post-crisis financial reform

### 0290 · 2011-07-19 · raw_row_index 50737
**Adele, P.J. Harvey, Elbow Lead U.K. Mercury Prize Shortlist**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: Mercury music prize shortlist.  
Cues — topics: arts; music · geographies: united_kingdom · sectors: — · structural themes: —

### 0291 · 2011-07-19 · raw_row_index 50780
**Nordea Profit Rises 30% as Loan-Loss Provisions Drop, Bank Plans Cost Cuts**  
Scope: `financial`  
Observation: Nordea Q2 profit up 30% as loan-loss provisions fall; cost cuts planned.  
Cues — topics: earnings; credit quality · geographies: sweden; nordics · sectors: banks · structural themes: —

### 0292 · 2011-07-26 · raw_row_index 51726
**U.S. Companies Reporting Higher Quarterly EPS, July 26**  
Scope: `financial`  
Observation: List of US companies reporting higher quarterly EPS (table).  
Cues — topics: earnings list (automated) · geographies: united_states · sectors: — · structural themes: —

### 0293 · 2011-07-27 · raw_row_index 14454
**Nymex Heating Oil Contracts to Be Replaced by ULSD in 2013**  
Scope: `financial`  
Observation: CME to replace Nymex heating-oil contract with ULSD after New York sulfur rules.  
Cues — topics: exchange product change; environmental regulation · geographies: united_states · sectors: exchanges; energy · structural themes: —

### 0294 · 2011-07-28 · raw_row_index 41969
**Gamesa Says First-Half Net Income Rises 29% to 29 Million Euros**  
Scope: `financial`  
Observation: Gamesa first-half net income up 29%.  
Cues — topics: earnings · geographies: spain · sectors: renewable_energy (wind) · structural themes: —

### 0295 · 2011-07-28 · raw_row_index 41714
**Japan to Examine Separation of Tepco Power Plants, Distribution**  
Scope: `financial`  
Observation: Tepco oversight committee to examine separating generation and distribution.  
Cues — topics: utility restructuring; regulation · geographies: japan · sectors: utilities · structural themes: post-Fukushima energy reform

### 0296 · 2011-07-28 · raw_row_index 42221
**Rand Snaps Longest Rally in 15 Months as Jobless Rate Rises in 2nd Quarter**  
Scope: `financial`  
Observation: Rand snaps rally as South African unemployment rises unexpectedly.  
Cues — topics: fx; labour market data · geographies: south_africa · sectors: — · structural themes: —

### 0297 · 2011-07-28 · raw_row_index 42132
**Shell Profit Almost Doubles as Surging Oil Price Counters Production Drop**  
Scope: `financial`  
Observation: Shell Q2 profit nearly doubles on oil prices and new projects.  
Cues — topics: earnings · geographies: netherlands; united_kingdom · sectors: energy · structural themes: —

### 0298 · 2011-08-02 · raw_row_index 266636
**Oil Declines for Third Day on U.S. Economic Outlook; Stockpiles May Climb**  
Scope: `financial`  
Observation: Oil falls a third day on US slowdown signs despite debt-limit deal progress.  
Cues — topics: commodity prices (oil); fiscal risk · geographies: united_states · sectors: energy · structural themes: —

### 0299 · 2011-08-03 · raw_row_index 6506
**Five Ways Japan Could Get Creative on Deflation: The Ticker**  
Scope: `financial`  
Observation: Column proposes unconventional BoJ tools against deflation; public debt at 226% of GDP.  
Cues — topics: monetary policy; deflation; public debt · geographies: japan · sectors: — · structural themes: deflation; public debt burden

### 0300 · 2011-08-04 · raw_row_index 11196
**Asahi Said to Lead Bidding for Independent Liquor, WSJ Says**  
Scope: `financial`  
Observation: Asahi leads bidding for New Zealand's Independent Liquor (up to NZ$1.4bn).  
Cues — topics: m&a; private equity exit · geographies: japan; new_zealand · sectors: food_beverage · structural themes: —

### 0301 · 2011-08-05 · raw_row_index 30169
**Canadian Currency Declines for Second Week on Global Slowdown Speculation**  
Scope: `financial`  
Observation: Canadian dollar falls a second week on global slowdown fears.  
Cues — topics: fx; risk sentiment · geographies: canada; united_states · sectors: — · structural themes: —

### 0302 · 2011-08-06 · raw_row_index 30270
**Syrians Protest in Cities as U.S. Advises Its Citizens to Leave Country**  
Scope: `non_financial`  
Observation: Syrian protests spread; US advises citizens to leave.  
Cues — topics: unrest; geopolitics · geographies: syria · sectors: — · structural themes: arab spring

### 0303 · 2011-08-11 · raw_row_index 175631
**Gold Retreats After Exceeding $1,800 for First Time on Demand for Safety**  
Scope: `financial`  
Observation: Gold retreats after first move above $1,800.  
Cues — topics: commodity prices (gold); safe haven · geographies: global · sectors: metals_mining (gold) · structural themes: —

### 0304 · 2011-08-12 · raw_row_index 390199
**Belarus Raises Refinancing Rate for Seventh Time This Year**  
Scope: `financial`  
Observation: Belarus raises refinancing rate to 22% (seventh hike) to fight inflation.  
Cues — topics: monetary policy decision; inflation · geographies: belarus · sectors: — · structural themes: —

### 0305 · 2011-08-12 · raw_row_index 389823
**Colombia Bank’s Global Concerns Boosts Chance for Pause**  
Scope: `financial`  
Observation: Colombian central bank minutes raise chance of a rate pause amid global risks.  
Cues — topics: monetary policy · geographies: colombia · sectors: — · structural themes: —

### 0306 · 2011-08-15 · raw_row_index 387139
**Argentine Stocks: Edenor, Transener, Pampa Energia, Tenaris**  
Scope: `financial`  
Observation: Argentine equity movers; energy stocks fall after Fernandez primary win.  
Cues — topics: equity market move; political risk · geographies: argentina · sectors: energy; utilities · structural themes: —

### 0307 · 2011-08-15 · raw_row_index 387239
**Google’s Motorola Mobility Takeover May Survive U.S. Regulatory Scrutiny**  
Scope: `financial`  
Observation: Google's $12.5bn Motorola Mobility deal may need concessions for DOJ approval.  
Cues — topics: m&a; antitrust review · geographies: united_states · sectors: technology · structural themes: —

### 0308 · 2011-08-17 · raw_row_index 211138
**Finland Gets Collateral Deal With Greece**  
Scope: `financial`  
Observation: Finland gets collateral deal with Greece for bailout contribution; rejects euro bonds.  
Cues — topics: sovereign bailout; euro governance · geographies: finland; greece; euro_area · sectors: — · structural themes: euro sovereign debt crisis

### 0309 · 2011-08-18 · raw_row_index 185399
**Europe Sugar-Quota Changes Must Be Considered, Commission Says**  
Scope: `financial`  
Observation: EU Commission says sugar quota changes for 2015 must be considered.  
Cues — topics: agricultural policy; trade quotas · geographies: european_union · sectors: agriculture · structural themes: —

### 0310 · 2011-08-19 · raw_row_index 208500
**Zimbabwe Tells Barclays to Ready Stake for Blacks, Herald Says**  
Scope: `financial`  
Observation: Zimbabwe gives Barclays and StanChart two weeks to plan 51% black ownership.  
Cues — topics: indigenization policy; regulatory risk · geographies: zimbabwe; united_kingdom · sectors: banks · structural themes: resource/economic nationalism

### 0311 · 2011-08-19 · raw_row_index 208286
**Solar Millennium Sinks for Fourth Day on Losses, Financing Delay**  
Scope: `financial`  
Observation: Solar Millennium plunges on forecast losses and financing delay.  
Cues — topics: stock move; profit warning; project finance · geographies: germany · sectors: renewable_energy (solar) · structural themes: —

### 0312 · 2011-08-22 · raw_row_index 416349
**Rosneft Gains for First Day in 3 as Crude Rises in New York**  
Scope: `financial`  
Observation: Rosneft rises with crude rebound.  
Cues — topics: stock move; oil prices · geographies: russia · sectors: energy · structural themes: —

### 0313 · 2011-08-22 · raw_row_index 416458
**Microsoft Says Motorola’s Android Phones Infringe Its Patents**  
Scope: `financial`  
Observation: Microsoft argues at ITC that Motorola Android phones infringe its patents.  
Cues — topics: patent litigation · geographies: united_states · sectors: technology · structural themes: smartphone patent wars

### 0314 · 2011-08-23 · raw_row_index 396841
**PBOC Adviser Xia Says August Inflation Likely Similar to July**  
Scope: `financial`  
Observation: PBOC adviser expects August inflation similar to July's three-year high.  
Cues — topics: inflation outlook · geographies: china · sectors: — · structural themes: —

### 0315 · 2011-08-26 · raw_row_index 205509
**HKEx Should Review System Security More Frequently, SFC Says**  
Scope: `financial`  
Observation: SFC tells HKEx to strengthen security after website attack.  
Cues — topics: market infrastructure; cybersecurity · geographies: hong_kong · sectors: exchanges · structural themes: —

### 0316 · 2011-08-31 · raw_row_index 244313
**Buffett’s Tax Idea Withstands ‘Write a Check’ Critique: View**  
Scope: `financial`  
Observation: Opinion defends Buffett's proposal for higher taxes on the rich.  
Cues — topics: tax policy; opinion · geographies: united_states · sectors: — · structural themes: inequality

### 0317 · 2011-09-01 · raw_row_index 295101
**U.S. July Construction Spending Report (Text)**  
Scope: `financial`  
Observation: Full text of the US July construction spending report.  
Cues — topics: macro data (text release) · geographies: united_states · sectors: construction · structural themes: —

### 0318 · 2011-09-05 · raw_row_index 58459
**South African Lawmakers Panel Backs Legislation to Safeguard State Secrets**  
Scope: `non_financial`  
Observation: South African committee backs state secrets bill; civil-liberties concerns.  
Cues — topics: legislation; civil rights · geographies: south_africa · sectors: — · structural themes: —

### 0319 · 2011-09-06 · raw_row_index 298542
**Solyndra, Solar-Panel Maker in California, Seeks Bankruptcy**  
Scope: `financial`  
Observation: Solyndra files bankruptcy after $535m federal loan guarantee.  
Cues — topics: bankruptcy; government loan guarantees · geographies: united_states · sectors: renewable_energy (solar) · structural themes: energy transition (solar)

### 0320 · 2011-09-06 · raw_row_index 298758
**Ethanol Declines on Speculation Global Economy May Slow Down**  
Scope: `financial`  
Observation: Ethanol futures fall on fears European debt crisis will curb fuel demand.  
Cues — topics: commodity prices (ethanol) · geographies: united_states; euro_area · sectors: energy; agriculture · structural themes: —

### 0321 · 2011-09-07 · raw_row_index 329206
**Philippines’ August Grain Prices: Summary**  
Scope: `financial`  
Observation: Philippines August grain prices summary (table).  
Cues — topics: agricultural price data (automated) · geographies: philippines · sectors: agriculture · structural themes: —

### 0322 · 2011-09-07 · raw_row_index 329367
**Stocks Gain on Speculation RBI Will Halt Rate Increases; Jaiprakash Rises**  
Scope: `financial`  
Observation: Indian stocks rise on speculation RBI will halt hikes; Jaiprakash surges.  
Cues — topics: equity market move; monetary policy expectations · geographies: india · sectors: construction; materials · structural themes: —

### 0323 · 2011-09-07 · raw_row_index 328869
**Seychelles Candidates Seek Election to Parliament, Nation Says**  
Scope: `non_financial`  
Observation: Seychelles parliamentary election candidates registered.  
Cues — topics: elections · geographies: seychelles · sectors: — · structural themes: —

### 0324 · 2011-09-08 · raw_row_index 303188
**Sovereign, Corporate Credit-Default Swap Indexes Fall in Europe**  
Scope: `financial`  
Observation: European sovereign and corporate CDS indexes fall, signalling improved credit perception.  
Cues — topics: credit derivatives; sovereign risk · geographies: euro_area; europe · sectors: — · structural themes: euro sovereign debt crisis

### 0325 · 2011-09-08 · raw_row_index 303915
**ACBEL POLYTECH I August Sales Fall 2.54% (Table) : 6282 TT**  
Scope: `financial`  
Observation: Taiwan company monthly sales table (AcBel, -2.5% y/y), automated.  
Cues — topics: automated company sales table · geographies: taiwan · sectors: technology_hardware · structural themes: —

### 0326 · 2011-09-08 · raw_row_index 303720
**Lowe’s Upgrades Website, Adds 42,000 IPhones to Spur Sales**  
Scope: `financial`  
Observation: Lowe's upgrades website and equips staff with iPhones to boost sales.  
Cues — topics: retail strategy; digitalisation · geographies: united_states · sectors: retail · structural themes: retail digitalisation

### 0327 · 2011-09-09 · raw_row_index 321735
**Ceramic Industries Halts Tile-Plant Plan on License, Business Report Says**  
Scope: `financial`  
Observation: Ceramic Industries halts tile-plant plan over mining permit delays.  
Cues — topics: investment delay; regulatory licensing · geographies: south_africa · sectors: materials · structural themes: —

### 0328 · 2011-09-09 · raw_row_index 321923
**Schmalzl May Not Be New Federal Prosecutor, Tagesspiegel Says**  
Scope: `non_financial`  
Observation: German federal prosecutor candidate lacks state support.  
Cues — topics: politics; judiciary · geographies: germany · sectors: — · structural themes: —

### 0329 · 2011-09-09 · raw_row_index 322578
**Usiminas Rallies on Report Gerdau Mulls Counter Bid for Stake**  
Scope: `financial`  
Observation: Usiminas rallies on report Gerdau may counter-bid for 26% stake.  
Cues — topics: m&a; stock move · geographies: brazil · sectors: steel · structural themes: —

### 0330 · 2011-09-09 · raw_row_index 322183
**Crude Oil Volatility Increases as Futures Fall Most in a Week**  
Scope: `financial`  
Observation: Oil options volatility rises as futures fall on Greek default fears.  
Cues — topics: commodity derivatives; volatility · geographies: united_states; greece · sectors: energy · structural themes: euro sovereign debt crisis

### 0331 · 2011-09-09 · raw_row_index 322030
**Ford Sees U.S. Auto Sales Falling Below 13 Million Forecast**  
Scope: `financial`  
Observation: Ford CFO sees US auto sales below 13m this year.  
Cues — topics: industry sales outlook · geographies: united_states · sectors: autos · structural themes: —

### 0332 · 2011-09-12 · raw_row_index 366109
**Assad Adviser Shaaban Says Western Actions Fuel Syria Unrest**  
Scope: `non_financial`  
Observation: Assad adviser blames Western sanctions for Syria violence.  
Cues — topics: geopolitics; sanctions · geographies: syria; russia · sectors: — · structural themes: arab spring

### 0333 · 2011-09-12 · raw_row_index 366043
**RIM to Pay Dolby Royalties to End Lawsuits Over Audio Patents**  
Scope: `financial`  
Observation: RIM agrees to pay Dolby royalties to settle audio patent suits.  
Cues — topics: patent litigation settlement · geographies: canada; united_states · sectors: technology_hardware · structural themes: —

### 0334 · 2011-09-13 · raw_row_index 340721
**Mozambique May Get $800 Million From Donors for Budget, Noticias Reports**  
Scope: `financial`  
Observation: Mozambique to get $700–800m from donors for 2012 budget.  
Cues — topics: budget support; fiscal · geographies: mozambique · sectors: — · structural themes: —

### 0335 · 2011-09-13 · raw_row_index 340972
**Japan’s 20-Year Bonds Rise After Auction Demand Climbs to Three-Month High**  
Scope: `financial`  
Observation: JGB 20-year yields fall after strongest auction demand since May.  
Cues — topics: sovereign bonds; auction · geographies: japan · sectors: — · structural themes: —

### 0336 · 2011-09-14 · raw_row_index 341003
**Ford, UAW Agree to Bargain Past Tonight’s Contract Expiration**  
Scope: `financial`  
Observation: Ford and UAW agree to bargain past contract expiry.  
Cues — topics: labour negotiations · geographies: united_states · sectors: autos · structural themes: —

### 0337 · 2011-09-14 · raw_row_index 342777
**Solutia Falls After Cutting Profit Forecast on Demand**  
Scope: `financial`  
Observation: Solutia falls after cutting profit forecast on weak demand.  
Cues — topics: profit warning; stock move · geographies: united_states · sectors: chemicals · structural themes: —

### 0338 · 2011-09-15 · raw_row_index 360906
**Oil Tanker Newlead Avra Heads to Cyprus After Failing to Load Libya Cargo**  
Scope: `financial`  
Observation: Tanker fails to load Libyan cargo, diverts to Cyprus.  
Cues — topics: oil supply disruption; shipping · geographies: libya; cyprus; greece · sectors: energy; shipping · structural themes: —

### 0339 · 2011-09-16 · raw_row_index 148925
**Philippine Tax Agency Misses August Collection Goal by 4.63%**  
Scope: `financial`  
Observation: Philippine tax agency misses August collection goal by 4.6%.  
Cues — topics: tax revenue; fiscal data · geographies: philippines · sectors: — · structural themes: —

### 0340 · 2011-09-16 · raw_row_index 149112
**Sudan Cotton Co. Reports Increase in Revenue for 2010/2011**  
Scope: `financial`  
Observation: Sudan Cotton revenue rises; plans to expand acreage.  
Cues — topics: corporate results; agricultural expansion · geographies: sudan · sectors: agriculture · structural themes: —

### 0341 · 2011-09-16 · raw_row_index 149027
**UAW ‘Close to a Framework’ for GM Agreement, Official Says**  
Scope: `financial`  
Observation: UAW close to framework deal with GM.  
Cues — topics: labour negotiations · geographies: united_states · sectors: autos · structural themes: —

### 0342 · 2011-09-19 · raw_row_index 123002
**Weidmann Says ‘Very Dangerous’ to Give EFSF Bank License**  
Scope: `financial`  
Observation: Bundesbank's Weidmann says giving EFSF a bank license would monetize state debt.  
Cues — topics: euro crisis policy; central bank independence · geographies: germany; euro_area · sectors: — · structural themes: euro sovereign debt crisis

### 0343 · 2011-09-20 · raw_row_index 153058
**New Zealand Migration Rises for First Time in Six Months**  
Scope: `financial`  
Observation: NZ net migration turns positive, supporting consumption and housing outlook.  
Cues — topics: migration data; macro · geographies: new_zealand · sectors: real_estate · structural themes: —

### 0344 · 2011-09-21 · raw_row_index 124182
**Smetters Sees Risk of U.S. Double-Dip Economic Recession**  
Scope: `financial`  
Observation: Video: Wharton professor sees risk of US double-dip recession (video blurb only).  
Cues — topics: macro outlook (video) · geographies: united_states · sectors: — · structural themes: —

### 0345 · 2011-09-21 · raw_row_index 124578
**Insider-Trading Sentences Offer Preview to Rajaratnam Term**  
Scope: `financial`  
Observation: Ex-Galleon trader and expert-network consultant sentenced in insider-trading case.  
Cues — topics: securities fraud; insider trading · geographies: united_states · sectors: hedge_funds · structural themes: —

### 0346 · 2011-09-22 · raw_row_index 333060
**HP Is Said to Be Preparing to Name Whitman Permanent CEO Today**  
Scope: `financial`  
Observation: HP preparing to name Meg Whitman CEO, ousting Apotheker.  
Cues — topics: corporate leadership change · geographies: united_states · sectors: technology_hardware · structural themes: —

### 0347 · 2011-09-22 · raw_row_index 333073
**Ikea to Accelerate China Store Openings to Shift Away From European Gloom**  
Scope: `financial`  
Observation: Ikea to triple pace of China store openings to offset European weakness.  
Cues — topics: corporate expansion; emerging markets · geographies: china; sweden; europe · sectors: retail · structural themes: shift of growth to emerging asia

### 0348 · 2011-09-23 · raw_row_index 332827
**Romney-Perry Sparring During TV Debate Shapes Republican Bid for President**  
Scope: `non_financial`  
Observation: Romney and Perry spar in Republican debate over Social Security and health care.  
Cues — topics: elections · geographies: united_states · sectors: — · structural themes: —

### 0349 · 2011-09-24 · raw_row_index 368475
**Baroin Says Financial Transaction Tax Is Technically Feasible**  
Scope: `financial`  
Observation: French finance minister says a financial transaction tax is feasible; G-20 agenda.  
Cues — topics: tax policy; g20 · geographies: france; global · sectors: — · structural themes: —

### 0350 · 2011-09-24 · raw_row_index 368483
**Vietnam’s September Consumer Price Index: Summary**  
Scope: `financial`  
Observation: Vietnam September CPI table.  
Cues — topics: inflation data (automated) · geographies: vietnam · sectors: — · structural themes: —

### 0351 · 2011-09-26 · raw_row_index 120759
**Kenyan Nobel Peace Prize Winner Wangari Maathai Dies**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: Obituary of Kenyan Nobel laureate Wangari Maathai.  
Cues — topics: obituary · geographies: kenya · sectors: — · structural themes: —

### 0352 · 2011-09-28 · raw_row_index 128600
**Chaoda, Galleon, UBS, SEC, Goodrich, S&P, RBS in Court News**  
Scope: `financial`  
Observation: Court news roundup: Hong Kong insider-trading accusation at Chaoda; Galleon, UBS, SEC cases.  
Cues — topics: securities litigation roundup · geographies: hong_kong; united_states · sectors: agriculture; banks · structural themes: —

### 0353 · 2011-09-28 · raw_row_index 128497
**Heliopolis Slumps to Lowest in 2 Years After Auction Report**  
Scope: `financial`  
Observation: Heliopolis Housing slumps on plan to auction land to raise liquidity.  
Cues — topics: stock move; liquidity · geographies: egypt · sectors: real_estate · structural themes: —

### 0354 · 2011-09-28 · raw_row_index 128514
**Commercial Papers Reported: India Money Markets**  
Scope: `financial`  
Observation: India commercial paper issuance table (automated).  
Cues — topics: money markets data (automated) · geographies: india · sectors: — · structural themes: —

### 0355 · 2011-09-29 · raw_row_index 128448
**Swiss Franc’s Ceiling Is ‘Very Credible’ as Market Heeds SNB, Jordan Says**  
Scope: `financial`  
Observation: SNB's Jordan says the 1.20 franc ceiling is very credible.  
Cues — topics: fx policy; central bank · geographies: switzerland; euro_area · sectors: — · structural themes: —

### 0356 · 2011-09-29 · raw_row_index 127777
**BTA Seeks $1 Billion From Farmer Amid Fight With Ex-Chairman**  
Scope: `financial`  
Observation: Defaulted BTA Bank sues a Belarus farmer to recover assets tied to ex-chairman Ablyazov.  
Cues — topics: asset recovery litigation; bank fraud · geographies: kazakhstan; united_kingdom; belarus · sectors: banks · structural themes: —

### 0357 · 2011-10-02 · raw_row_index 240047
**Endemol Owners to Lose Control to Hedge Funds, Sunday Times Says**  
Scope: `financial`  
Observation: Endemol owners to lose control to hedge funds in debt restructuring.  
Cues — topics: debt restructuring · geographies: netherlands; italy · sectors: media · structural themes: —

### 0358 · 2011-10-03 · raw_row_index 274513
**Kevin Na Collects First PGA Tour Victory in 211 Career Starts**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: PGA Tour golf report.  
Cues — topics: sports · geographies: united_states · sectors: — · structural themes: —

### 0359 · 2011-10-03 · raw_row_index 274198
**Hong Kong Housing Prices May Be in Bubble, Face Collapse: Fitch**  
Scope: `financial`  
Observation: Fitch warns Hong Kong housing may be in a bubble; affirms ratings.  
Cues — topics: housing bubble risk; sovereign rating · geographies: hong_kong · sectors: real_estate · structural themes: asset bubbles

### 0360 · 2011-10-04 · raw_row_index 270355
**Three-Month Dollar Libor Rises for 18th Day, Reaches 0.38094%**  
Scope: `financial`  
Observation: Three-month dollar Libor rises for 18th day to highest since 2010.  
Cues — topics: money markets; funding stress · geographies: united_kingdom; united_states · sectors: banks · structural themes: euro sovereign debt crisis

### 0361 · 2011-10-04 · raw_row_index 270701
**Airtel Nigeria Closes Call Centres After Ex-Workers Make Threats**  
Scope: `financial`  
Observation: Airtel Nigeria call centres closed after threats by former workers in employment dispute.  
Cues — topics: labour dispute; operational disruption · geographies: nigeria · sectors: telecom · structural themes: —

### 0362 · 2011-10-04 · raw_row_index 270533
**Ivory Coast Crude, Rubber, Cashew-Nut Exports Climbed in August**  
Scope: `financial`  
Observation: Ivory Coast August exports of crude, rubber and cashews rise sharply.  
Cues — topics: trade data; commodity exports · geographies: ivory_coast · sectors: agriculture; energy · structural themes: —

### 0363 · 2011-10-04 · raw_row_index 274101
**RWE, EON Keep U.K. Reactor Spending After German Nuclear Ban**  
Scope: `financial`  
Observation: RWE and EON keep investing in UK reactors after Germany's nuclear exit.  
Cues — topics: energy investment; nuclear policy · geographies: united_kingdom; germany · sectors: utilities · structural themes: nuclear policy reassessment

### 0364 · 2011-10-05 · raw_row_index 241041
**AstraZeneca Settles With Accord, Intas Over Seroquel XR**  
Scope: `financial`  
Observation: AstraZeneca settles Seroquel XR patent suit; generic entry licensed from 2016.  
Cues — topics: patent settlement; generic competition · geographies: united_kingdom; united_states; india · sectors: pharma_biotech · structural themes: patent cliff

### 0365 · 2011-10-05 · raw_row_index 241057
**Gasoline Advances on U.S. Jobs Data, Report Inventories Fell**  
Scope: `financial`  
Observation: Gasoline futures gain on better ADP jobs and inventory draw.  
Cues — topics: commodity prices (gasoline); macro data · geographies: united_states · sectors: energy · structural themes: —

### 0366 · 2011-10-07 · raw_row_index 36889
**Caixa Galicia’s Mendez Given $22 Million Pension, El Pais Says**  
Scope: `financial`  
Observation: Ex-Caixa Galicia chief received EUR16.5m severance and pension before bank's seizure.  
Cues — topics: executive pay; bank rescue · geographies: spain · sectors: banks · structural themes: spanish savings-bank crisis

### 0367 · 2011-10-10 · raw_row_index 395823
**China Unlikely to Raise Rates, Securities Journal Editorial Says**  
Scope: `financial`  
Observation: China Securities Journal says further rate or RRR hikes unlikely this quarter.  
Cues — topics: monetary policy expectations · geographies: china · sectors: — · structural themes: —

### 0368 · 2011-10-12 · raw_row_index 206554
**Jerram Expects U.S. Economy Will Escape Double Dip**  
Scope: `financial` (v0.1: `out_of_scope`)  
Observation: Video blurb: economist interview on US double-dip risk; no article text beyond description.  
Cues — topics: video blurb · geographies: united_states · sectors: — · structural themes: —

### 0369 · 2011-10-12 · raw_row_index 206162
**Estonian Watchdog May Impose Water Tariff for Tallinna Vesi**  
Scope: `financial`  
Observation: Estonian watchdog may impose 29% tariff cut on Tallinna Vesi.  
Cues — topics: utility regulation · geographies: estonia · sectors: utilities (water) · structural themes: —

### 0370 · 2011-10-12 · raw_row_index 206520
**Malta August Industrial Production: Summary**  
Scope: `financial` (v0.1: `out_of_scope`)  
Observation: Malta industrial production summary; headline and table header only, no textual content.  
Cues — topics: data table without text · geographies: malta · sectors: — · structural themes: —

### 0371 · 2011-10-12 · raw_row_index 206334
**IEA Cuts Oil Demand Forecast a Second Month on Slower Growth**  
Scope: `financial`  
Observation: IEA cuts 2012 oil demand forecast for second month on slower growth.  
Cues — topics: oil demand outlook · geographies: global · sectors: energy · structural themes: —

### 0372 · 2011-10-12 · raw_row_index 205907
**Low Blood Pressure Sidelines Argentina’s Fernandez for Third Time in 2011**  
Scope: `non_financial`  
Observation: Argentine president cancels activities due to low blood pressure before election.  
Cues — topics: politics; health · geographies: argentina · sectors: — · structural themes: —

### 0373 · 2011-10-12 · raw_row_index 206525
**Christie Says Romney Hasn’t Asked Him to Be Running Mate**  
Scope: `non_financial`  
Observation: Christie says Romney hasn't asked him to be running mate.  
Cues — topics: elections · geographies: united_states · sectors: — · structural themes: —

### 0374 · 2011-10-13 · raw_row_index 186858
**Cheung Kong Finance Mtn Sells HKD400 Mln 3.45% 10-Year EMTN**  
Scope: `financial`  
Observation: Bond issue notice: Cheung Kong Finance HKD400m 3.45% 10-year EMTN (automated).  
Cues — topics: bond issuance notice (automated) · geographies: hong_kong · sectors: real_estate; conglomerates · structural themes: —

### 0375 · 2011-10-13 · raw_row_index 186826
**Doosan E&C Sells KRW60 billion 7.9% 2-Year Sr Unsecured Bond**  
Scope: `financial`  
Observation: Bond issue notice: Doosan E&C KRW60bn 7.9% 2-year bond (automated).  
Cues — topics: bond issuance notice (automated) · geographies: south_korea · sectors: construction · structural themes: —

### 0376 · 2011-10-13 · raw_row_index 186457
**Hurricane Jova Kills Four in Mexico; Irwin Weakens to Depression**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: Hurricane Jova kills four in Mexico.  
Cues — topics: natural disaster; weather · geographies: mexico · sectors: — · structural themes: —

### 0377 · 2011-10-13 · raw_row_index 186851
**Yudhoyono ’Finalizing’ Cabinet Decision, Changes ‘On Time’**  
Scope: `non_financial`  
Observation: Indonesia's president finalising cabinet reshuffle.  
Cues — topics: politics · geographies: indonesia · sectors: — · structural themes: —

### 0378 · 2011-10-13 · raw_row_index 186021
**India RBI Opposes $20 Billion Fund From Forex Reserves, PTI Says**  
Scope: `financial`  
Observation: RBI opposes a $20bn sovereign wealth fund from FX reserves for overseas energy assets.  
Cues — topics: fx reserves; sovereign wealth fund · geographies: india · sectors: energy · structural themes: energy security

### 0379 · 2011-10-13 · raw_row_index 186324
**Egyptian Stocks: Telecom Egypt, Orascom Telecom and Juhayna**  
Scope: `financial`  
Observation: Egypt equity movers; EGX 30 biggest gain in two months.  
Cues — topics: equity market move · geographies: egypt · sectors: telecom; food_beverage · structural themes: —

### 0380 · 2011-10-13 · raw_row_index 186038
**Brazil Stock Movers: Localiza, MMX Mineracao, Petrobras, Tim**  
Scope: `financial`  
Observation: Brazil stock movers (Localiza, MMX, Petrobras, Tim).  
Cues — topics: equity market move · geographies: brazil · sectors: autos (rental); metals_mining; energy; telecom · structural themes: —

### 0381 · 2011-10-14 · raw_row_index 182559
**U.K. John Lewis Partnership Sales: Week to October 8**  
Scope: `financial` (v0.1: `out_of_scope`)  
Observation: John Lewis weekly sales summary; headline and template only, no figures in text.  
Cues — topics: data table without text · geographies: united_kingdom · sectors: retail · structural themes: —

### 0382 · 2011-10-14 · raw_row_index 182111
**Fannie Mae to Redeem 1.75% Notes Due 2015**  
Scope: `financial`  
Observation: Redemption notice: Fannie Mae 1.75% notes called (automated).  
Cues — topics: bond redemption notice (automated) · geographies: united_states · sectors: housing finance (GSE) · structural themes: —

### 0383 · 2011-10-14 · raw_row_index 182412
**Mexico to Lift Tariffs as U.S. Approves Trucking Permit**  
Scope: `financial`  
Observation: Mexico to lift tariffs on 99 US goods after first cross-border trucking permit.  
Cues — topics: trade policy; tariffs · geographies: mexico; united_states · sectors: transport (trucking) · structural themes: —

### 0384 · 2011-10-15 · raw_row_index 210195
**Bundesbank’s Dombret Says IMF Currently Has Sufficient Funds**  
Scope: `financial`  
Observation: Bundesbank's Dombret says the IMF currently has sufficient funds.  
Cues — topics: international financial institutions; crisis funding · geographies: germany; global · sectors: — · structural themes: euro sovereign debt crisis

### 0385 · 2011-10-17 · raw_row_index 398166
**Hong Kong Short Selling Turnover Recorded 10/17/2011**  
Scope: `financial`  
Observation: Hong Kong short-selling turnover table (automated).  
Cues — topics: short selling data (automated) · geographies: hong_kong · sectors: banks · structural themes: —

### 0386 · 2011-10-17 · raw_row_index 398594
**Telecom Egypt Workers Threaten Work Stoppage, Al Shorouk Reports**  
Scope: `financial`  
Observation: Telecom Egypt workers threaten strike demanding CEO's resignation.  
Cues — topics: labour dispute; governance · geographies: egypt · sectors: telecom · structural themes: —

### 0387 · 2011-10-17 · raw_row_index 397931
**South Africa Must Spend $29 Billion on Aircraft, Bus. Day Says**  
Scope: `financial`  
Observation: Airbus forecast: South Africa needs $29bn of new aircraft over 20 years.  
Cues — topics: industry demand forecast · geographies: south_africa · sectors: aerospace_defense; airlines · structural themes: —

### 0388 · 2011-10-18 · raw_row_index 424010
**China’s Stocks Retreat Most in a Month as Economic Growth Slows**  
Scope: `financial`  
Observation: China stocks fall most in a month as GDP growth slows; commodity producers lead.  
Cues — topics: equity market move; growth data · geographies: china; euro_area · sectors: energy; metals_mining · structural themes: china slowdown

### 0389 · 2011-10-18 · raw_row_index 424747
**Fannie Mae to Redeem 1.6% Notes Due 2015**  
Scope: `financial`  
Observation: Redemption notice: Fannie Mae 1.6% notes called (automated).  
Cues — topics: bond redemption notice (automated) · geographies: united_states · sectors: housing finance (GSE) · structural themes: —

### 0390 · 2011-10-20 · raw_row_index 428970
**National Australia Bank 3rd-Qtr Business Confidence**  
Scope: `financial` (v0.1: `out_of_scope`)  
Observation: NAB business confidence survey table; headline and notes only, no values in text.  
Cues — topics: data table without text · geographies: australia · sectors: — · structural themes: —

### 0391 · 2011-10-20 · raw_row_index 428492
**Consob Says UniCredit, Cariverona Lists for Mediobanca Linked**  
Scope: `financial`  
Observation: Consob rules UniCredit and Cariverona auditor-board lists for Mediobanca are linked.  
Cues — topics: corporate governance; market regulator · geographies: italy · sectors: banks · structural themes: —

### 0392 · 2011-10-20 · raw_row_index 428089
**Russian Railways Readies EU600 Million High-Speed Rail Tender**  
Scope: `financial`  
Observation: Russian Railways to tender EUR600m high-speed rail works.  
Cues — topics: infrastructure procurement · geographies: russia · sectors: transport (rail) · structural themes: —

### 0393 · 2011-10-20 · raw_row_index 428561
**Colombia Yields Hold at Two-Week High on Inflation Concern**  
Scope: `financial`  
Observation: Colombian peso bond yields at two-week high on rain-driven food inflation risk.  
Cues — topics: sovereign bonds; inflation expectations · geographies: colombia · sectors: — · structural themes: —

### 0394 · 2011-10-20 · raw_row_index 428775
**Cirrus, KeyCorp, Southwest, Union Pacific: U.S. Equity Movers**  
Scope: `financial`  
Observation: US equity movers (Amylin, KeyCorp, Southwest, Union Pacific).  
Cues — topics: equity market move; earnings · geographies: united_states · sectors: pharma_biotech; banks; airlines; transport · structural themes: —

### 0395 · 2011-11-29 · raw_row_index 333871
**Anglo Irish Bank Wins Dismissal of U.S. Noteholder’s Suit Over Bank’s Sale**  
Scope: `financial`  
Observation: Anglo Irish Bank wins dismissal of US noteholder suit on sovereign immunity grounds.  
Cues — topics: litigation; nationalised bank · geographies: ireland; united_states · sectors: banks · structural themes: euro sovereign debt crisis

### 0396 · 2011-11-29 · raw_row_index 334045
**Russia Stock Movers: Rusal, X5, Magnitogorsk, Rosneft Are Active**  
Scope: `financial`  
Observation: Russian stock movers (Rusal, X5, Magnitogorsk, Rosneft).  
Cues — topics: equity market move · geographies: russia · sectors: metals_mining; retail; steel; energy · structural themes: —

### 0397 · 2011-12-05 · raw_row_index 151111
**Lap Dances Find Academic Champion as Cities Rein in Strip Clubs**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: Feature on academic defending strip clubs as cities tighten rules.  
Cues — topics: culture; local regulation · geographies: united_states · sectors: — · structural themes: —

### 0398 · 2011-12-05 · raw_row_index 150940
**Barclays to Buy Back $3.9 Billion of Debt to Bolster Capital**  
Scope: `financial`  
Observation: Barclays offers to buy back up to GBP2.5bn Tier 1 securities to improve capital quality.  
Cues — topics: liability management; bank capital · geographies: united_kingdom · sectors: banks · structural themes: post-crisis financial reform

### 0399 · 2011-12-07 · raw_row_index 364312
**Blagojevich Could Get 20-Year Term for Trying to Sell Obama Senate Seat**  
Scope: `non_financial`  
Observation: Blagojevich faces up to 20 years for corruption.  
Cues — topics: political corruption; crime · geographies: united_states · sectors: — · structural themes: —

### 0400 · 2011-12-07 · raw_row_index 344317
**LELON ELECTRONIC November Sales Fall 11.73% (Table) : 2472 TT**  
Scope: `financial`  
Observation: Taiwan company monthly sales table (Lelon, -11.7% y/y), automated.  
Cues — topics: automated company sales table · geographies: taiwan · sectors: technology_hardware · structural themes: —

### 0401 · 2011-12-07 · raw_row_index 344741
**Pfizer Wins FDA Panel’s Backing for Kidney-Cancer Treatment Axitinib**  
Scope: `financial`  
Observation: FDA panel backs Pfizer's kidney-cancer drug axitinib.  
Cues — topics: drug approval · geographies: united_states · sectors: pharma_biotech · structural themes: —

### 0402 · 2011-12-08 · raw_row_index 368619
**Mexico Peso Drops as Europe Concern Overshadows Export Optimism**  
Scope: `financial`  
Observation: Mexican peso drops on Europe debt concern despite better US jobless claims.  
Cues — topics: fx; risk sentiment · geographies: mexico; euro_area · sectors: — · structural themes: euro sovereign debt crisis

### 0403 · 2011-12-08 · raw_row_index 368854
**White House Seeks to Spur Cloud-Computing Use by Agencies**  
Scope: `financial`  
Observation: White House program standardises cloud-computing procurement for agencies.  
Cues — topics: government it procurement · geographies: united_states · sectors: software · structural themes: cloud adoption

### 0404 · 2011-12-09 · raw_row_index 337857
**UNIVACCO November Sales Rise 13.90% (Table) : 3303 TT**  
Scope: `financial`  
Observation: Taiwan company monthly sales table (Univacco, +13.9% y/y), automated.  
Cues — topics: automated company sales table · geographies: taiwan · sectors: technology_hardware · structural themes: —

### 0405 · 2011-12-09 · raw_row_index 337745
**Lew Bush Becomes Seventh Member of Chargers’ 1994 Super Bowl Team to Die**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: Obituary of former NFL linebacker.  
Cues — topics: sports; obituary · geographies: united_states · sectors: — · structural themes: —

### 0406 · 2011-12-12 · raw_row_index 293643
**Mauritius to Increase Container Handling Charges, l’Express Says**  
Scope: `financial`  
Observation: Mauritius port operator to raise container charges in line with inflation.  
Cues — topics: port tariffs · geographies: mauritius · sectors: transport (ports) · structural themes: —

### 0407 · 2011-12-15 · raw_row_index 296348
**U.S. Stock Futures Extend Gains on Data**  
Scope: `financial`  
Observation: US stock futures extend gains on Empire manufacturing and jobless claims.  
Cues — topics: equity futures; macro data · geographies: united_states · sectors: — · structural themes: —

### 0408 · 2011-12-16 · raw_row_index 55778
**Asian Stocks Drop for Second Week on Economy, Europe Debt Crisis Concerns**  
Scope: `financial`  
Observation: Asian stocks drop for second week on China/Japan slowdown and Europe debt worries.  
Cues — topics: equity market move · geographies: asia; china; japan; euro_area · sectors: banks; industrials · structural themes: euro sovereign debt crisis

### 0409 · 2011-12-18 · raw_row_index 64441
**Iran Releases 2 Kuwaitis Held for Breaching Visa Law, KUNA Says**  
Scope: `non_financial`  
Observation: Iran releases two Kuwaitis detained over visa breach.  
Cues — topics: diplomacy · geographies: iran; kuwait · sectors: — · structural themes: —

### 0410 · 2011-12-19 · raw_row_index 86196
**Draghi Says ‘Substantial Downside Risks’ to Economy Remain**  
Scope: `financial`  
Observation: Draghi says substantial downside risks remain; ECB bound by treaty ban on monetary financing.  
Cues — topics: central bank communication; euro crisis · geographies: euro_area · sectors: — · structural themes: euro sovereign debt crisis

### 0411 · 2011-12-21 · raw_row_index 81954
**Australia to Have Shortage of 640,000 Homes by 2030, Housing Council Says**  
Scope: `financial`  
Observation: Australia faces 640,000-home shortage by 2030, housing council says.  
Cues — topics: housing supply · geographies: australia · sectors: real_estate · structural themes: housing supply shortage

### 0412 · 2011-12-22 · raw_row_index 325312
**Corn, Soy May Open Higher on Dry Weather Threat; Wheat May Gain**  
Scope: `financial`  
Observation: US grain opening calls: corn and soy higher on dry weather in Argentina.  
Cues — topics: commodity prices (agriculture); weather · geographies: united_states; argentina · sectors: agriculture · structural themes: —

### 0413 · 2011-12-26 · raw_row_index 84447
**Topix Turnover Falls to Lowest Since ’04 on Gloom, Holidays**  
Scope: `financial`  
Observation: Topix turnover falls to lowest since 2004 amid gloom and holidays.  
Cues — topics: market liquidity; equity market · geographies: japan · sectors: exchanges · structural themes: —

### 0414 · 2011-12-27 · raw_row_index 63853
**Fibria Celulose Gains on Optimism Pulp Prices to Increase**  
Scope: `financial`  
Observation: Fibria gains on expectations of pulp price increases.  
Cues — topics: stock move; commodity prices (pulp) · geographies: brazil · sectors: paper_forest_products · structural themes: —

### 0415 · 2011-12-29 · raw_row_index 57728
**Acta to Run Kapitalforvaltning as Long as Necessary, DN Says**  
Scope: `financial`  
Observation: Acta to keep its asset-management unit after handing back licence.  
Cues — topics: asset management; licensing · geographies: norway · sectors: asset management · structural themes: —

### 0416 · 2011-12-30 · raw_row_index 57758
**Fatal Turkish Strike on Civilians Was Error by Forces Seeking PKK Members**  
Scope: `non_financial`  
Observation: Turkish airstrike kills civilians mistaken for PKK.  
Cues — topics: conflict; security · geographies: turkey · sectors: — · structural themes: —

### 0417 · 2012-01-01 · raw_row_index 202499
**ECB’s Noyer Says Euro May Become Leading Currency, JDD Reports**  
Scope: `financial`  
Observation: ECB's Noyer says the euro may become the leading reserve currency.  
Cues — topics: reserve currencies; fx · geographies: euro_area; global · sectors: — · structural themes: international monetary system

### 0418 · 2012-01-03 · raw_row_index 405198
**Vestas Cuts Sales Forecast for Second Time on Project Delays**  
Scope: `financial`  
Observation: Vestas cuts revenue forecast a second time on project delays.  
Cues — topics: profit warning; guidance · geographies: denmark; europe · sectors: renewable_energy (wind) · structural themes: —

### 0419 · 2012-01-05 · raw_row_index 443853
**JESS-LINK PRODUC December Sales Fall 34.63% (Table) : 6197 TT**  
Scope: `financial`  
Observation: Taiwan company monthly sales table (Jess-Link, -34.6% y/y), automated.  
Cues — topics: automated company sales table · geographies: taiwan · sectors: technology_hardware · structural themes: —

### 0420 · 2012-01-06 · raw_row_index 196723
**Fed’s Dudley Calls for Government Action to Revive Housing**  
Scope: `financial`  
Observation: NY Fed's Dudley calls for new government housing programs; Fed may still ease.  
Cues — topics: monetary policy; housing policy · geographies: united_states · sectors: real_estate · structural themes: post-crisis housing adjustment

### 0421 · 2012-01-09 · raw_row_index 174525
**Merkel Meets Sarkozy; New Hampshire Votes: Week Ahead Jan. 9-13**  
Scope: `financial`  
Observation: Week ahead: Merkel-Sarkozy on fiscal coordination, ECB meeting, New Hampshire primary.  
Cues — topics: event calendar; euro crisis; elections · geographies: euro_area; germany; france; united_states · sectors: — · structural themes: euro sovereign debt crisis

### 0422 · 2012-01-10 · raw_row_index 252021
**JINTEX CORP LTD December Sales Fall 38.86% (Table) : 1787 TT**  
Scope: `financial`  
Observation: Taiwan company monthly sales table (Jintex, -38.9% y/y), automated.  
Cues — topics: automated company sales table · geographies: taiwan · sectors: chemicals · structural themes: —

### 0423 · 2012-01-10 · raw_row_index 251602
**Affichage Sells Stake in First Avenue to Minority Shareholder**  
Scope: `financial`  
Observation: Affichage sells its 85% stake in First Avenue to minority holder.  
Cues — topics: divestiture · geographies: switzerland; italy · sectors: media (advertising) · structural themes: —

### 0424 · 2012-01-10 · raw_row_index 252157
**U.S. Companies Reporting Quarterly EPS Reversals, Jan. 10**  
Scope: `financial`  
Observation: List of US companies reporting EPS reversals (table).  
Cues — topics: earnings list (automated) · geographies: united_states · sectors: — · structural themes: —

### 0425 · 2012-01-11 · raw_row_index 251957
**Aluminum Prices May Climb to Six-Month High This Quarter**  
Scope: `financial`  
Observation: Vedanta expects aluminium to reach six-month high as restocking meets demand.  
Cues — topics: commodity price outlook (aluminium) · geographies: india; global · sectors: metals_mining · structural themes: —

### 0426 · 2012-01-12 · raw_row_index 22381
**General Growth Completes Spinoff of 30 Retail Centers Into New Rouse REIT**  
Scope: `financial`  
Observation: General Growth completes spinoff of 30 malls into Rouse Properties REIT.  
Cues — topics: spinoff · geographies: united_states · sectors: real_estate · structural themes: —

### 0427 · 2012-01-17 · raw_row_index 232336
**Portugal to Test Market With Longest Maturity Sale Since Financial Rescue**  
Scope: `financial`  
Observation: Portugal auctions longest-maturity bills since bailout as yields at records.  
Cues — topics: sovereign debt issuance; bailout · geographies: portugal; euro_area · sectors: — · structural themes: euro sovereign debt crisis

### 0428 · 2012-01-17 · raw_row_index 232417
**Aussie, N.Z. Dollars Reach 11-Week High on Outlook for Exports to China**  
Scope: `financial`  
Observation: Australian and NZ dollars hit 11-week high on stronger China growth.  
Cues — topics: fx; growth data · geographies: australia; new_zealand; china · sectors: — · structural themes: —

### 0429 · 2012-01-17 · raw_row_index 253513
**Highland Crusader Asks Court to Reject UBS $686 Million Suit**  
Scope: `financial`  
Observation: Highland Crusader asks court to dismiss UBS $686m fraudulent-conveyance suit.  
Cues — topics: litigation · geographies: united_states; switzerland · sectors: hedge_funds; banks · structural themes: post-crisis litigation

### 0430 · 2012-01-18 · raw_row_index 217909
**Renewable Energy Tests U.S. IPO Market in First Deal of 2012**  
Scope: `financial`  
Observation: Renewable Energy Group launches first US IPO of 2012.  
Cues — topics: ipo · geographies: united_states · sectors: renewable_energy (biofuels) · structural themes: —

### 0431 · 2012-01-18 · raw_row_index 217944
**Nanya, Inotera Post Eighth Quarter of Losses as DRAM Chip Prices Decline**  
Scope: `financial`  
Observation: Nanya and Inotera post eighth straight quarterly loss as DRAM prices fall on weak PC demand.  
Cues — topics: earnings (losses); price cycle · geographies: taiwan · sectors: semiconductors · structural themes: memory-chip cycle

### 0432 · 2012-01-18 · raw_row_index 218344
**Gild Arbitrage Says Liabilities Exceed Assets, BNS Reports**  
Scope: `financial`  
Observation: Estonian hedge fund Gild Arbitrage says liabilities exceed assets after Armenian writedown.  
Cues — topics: fund insolvency · geographies: estonia; armenia · sectors: hedge_funds · structural themes: —

### 0433 · 2012-01-20 · raw_row_index 229004
**Ethanol Gains Second Day as Corn Advances to One-Week High**  
Scope: `financial`  
Observation: Ethanol gains as corn hits one-week high on export sales.  
Cues — topics: commodity prices (ethanol, corn) · geographies: united_states; mexico; south_korea · sectors: agriculture; energy · structural themes: —

### 0434 · 2012-01-22 · raw_row_index 53239
**Sinn Fein Says EU Fiscal Pact Requires Irish Constitutional Vote**  
Scope: `financial`  
Observation: Sinn Fein says the EU fiscal pact requires an Irish referendum.  
Cues — topics: euro governance; fiscal rules; politics · geographies: ireland; euro_area · sectors: — · structural themes: euro sovereign debt crisis

### 0435 · 2012-01-24 · raw_row_index 16104
**Rand Falls To One-Week Low Versus Dollar as Greek Debt Talks Damps Demand**  
Scope: `financial`  
Observation: Rand falls to one-week low as Greek debt-swap stalemate hurts EM demand.  
Cues — topics: fx; contagion · geographies: south_africa; greece · sectors: — · structural themes: euro sovereign debt crisis

### 0436 · 2012-01-24 · raw_row_index 16145
**Army Corps Official to Plead Guilty to Bribery, U.S. Says**  
Scope: `non_financial`  
Observation: Army Corps contracting official to plead guilty to bribery in $20m billing scheme.  
Cues — topics: corruption; procurement fraud · geographies: united_states · sectors: — · structural themes: —

### 0437 · 2012-01-26 · raw_row_index 263367
**Standard Chartered Said to Fund $1 Billion Borneo Lumbung Loan**  
Scope: `financial`  
Observation: Standard Chartered funds $1bn loan to Borneo Lumbung ahead of syndication.  
Cues — topics: syndicated loan · geographies: indonesia; united_kingdom · sectors: banks; metals_mining (coal) · structural themes: —

### 0438 · 2012-01-26 · raw_row_index 263755
**Lloyds Said to Sell 1.5 Billion Euros of Unsecured Bonds**  
Scope: `financial`  
Observation: Lloyds sells EUR1.5bn five-year senior unsecured bonds at mid-swaps +305bp.  
Cues — topics: bank bond issuance · geographies: united_kingdom · sectors: banks · structural themes: —

### 0439 · 2012-01-26 · raw_row_index 263372
**Bahraini Detained for Vandalism Dies in Hospital, Ministry Says**  
Scope: `non_financial`  
Observation: Bahraini detainee dies in hospital; opposition blames police.  
Cues — topics: unrest; human rights · geographies: bahrain · sectors: — · structural themes: arab spring

### 0440 · 2012-01-26 · raw_row_index 263489
**Perry’s Popularity Drops in Texas After His Failed Bid for U.S. Presidency**  
Scope: `non_financial`  
Observation: Perry's approval in Texas falls after failed presidential bid.  
Cues — topics: politics; polls · geographies: united_states · sectors: — · structural themes: —

### 0441 · 2012-01-27 · raw_row_index 219705
**German Bunds Advance for Third Day as Greek Debt Talks Spur Safety Demand**  
Scope: `financial`  
Observation: Bunds rise a third day as Greek debt-swap talks fail.  
Cues — topics: sovereign bonds; safe haven · geographies: germany; greece; euro_area · sectors: — · structural themes: euro sovereign debt crisis

### 0442 · 2012-01-27 · raw_row_index 220010
**USDA Boxed Beef Cutout Closing Prices for January 27**  
Scope: `financial`  
Observation: USDA boxed beef cutout prices table (automated).  
Cues — topics: agricultural price data (automated) · geographies: united_states · sectors: agriculture (livestock) · structural themes: —

### 0443 · 2012-01-27 · raw_row_index 219671
**T. Rowe Price’s Net Income Declines 1.7% After Stock Markets Drop**  
Scope: `financial`  
Observation: T. Rowe Price quarterly profit falls 1.7% as markets declined.  
Cues — topics: earnings · geographies: united_states · sectors: asset management · structural themes: —

### 0444 · 2012-02-01 · raw_row_index 262024
**Taiwan Dollar Reverses Gains on Growth Concern; Bonds Advance**  
Scope: `financial`  
Observation: Taiwan dollar reverses gains as GDP growth slows to 1.9%; bonds rise.  
Cues — topics: fx; gdp data · geographies: taiwan · sectors: — · structural themes: —

### 0445 · 2012-02-01 · raw_row_index 262229
**Nomura’s Profit Rebound on Private-Equity Gains Leaves Doubts Over Future**  
Scope: `financial`  
Observation: Nomura returns to profit via private-equity sale, but core earnings doubtful.  
Cues — topics: earnings quality · geographies: japan · sectors: banks (securities) · structural themes: —

### 0446 · 2012-02-03 · raw_row_index 17927
**Motorola Solutions Agrees to Pay $200 Million to Settle Suit**  
Scope: `financial`  
Observation: Motorola Solutions to pay $200m to settle investor suit over sales forecasts.  
Cues — topics: securities class action settlement · geographies: united_states · sectors: technology_hardware · structural themes: —

### 0447 · 2012-02-06 · raw_row_index 258249
**TAI-SAW TECHNOLO January Sales Fall 28.59% (Table) : 3221 TT**  
Scope: `financial`  
Observation: Taiwan company monthly sales table (Tai-Saw, -28.6% y/y), automated.  
Cues — topics: automated company sales table · geographies: taiwan · sectors: technology_hardware · structural themes: —

### 0448 · 2012-02-06 · raw_row_index 258527
**Azerbaijan’s Central Bank Reserves Grew 0.97% in January**  
Scope: `financial`  
Observation: Azerbaijan central bank reserves rise 0.97% m/m to $10.58bn.  
Cues — topics: fx reserves data · geographies: azerbaijan · sectors: — · structural themes: —

### 0449 · 2012-02-08 · raw_row_index 247675
**As Super-PACs Rule, Obama Ducks Fight Over Their Future: View**  
Scope: `non_financial`  
Observation: Opinion on Obama embracing super-PACs.  
Cues — topics: campaign finance; opinion · geographies: united_states · sectors: — · structural themes: —

### 0450 · 2012-02-08 · raw_row_index 247065
**Boston Red Sox Sign 17-Year-Old Australian Pitching Prospect Dan McGrath**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: Red Sox sign Australian pitching prospect.  
Cues — topics: sports · geographies: united_states; australia · sectors: — · structural themes: —

### 0451 · 2012-02-08 · raw_row_index 247749
**AXIOMTEK CO LTD January Sales Fall 32.15% (Table) : 3088 TT**  
Scope: `financial`  
Observation: Taiwan company monthly sales table (Axiomtek, -32.2% y/y), automated.  
Cues — topics: automated company sales table · geographies: taiwan · sectors: technology_hardware · structural themes: —

### 0452 · 2012-02-08 · raw_row_index 247441
**ELITE ADVANCED L January Sales Fall 27.89% (Table) : 3450 TT**  
Scope: `financial`  
Observation: Taiwan company monthly sales table (Elite Advanced Laser, -27.9% y/y), automated.  
Cues — topics: automated company sales table · geographies: taiwan · sectors: technology_hardware · structural themes: —

### 0453 · 2012-02-08 · raw_row_index 247665
**Paulson Tells Hartford CEO McGee to Do ‘Something Drastic’**  
Scope: `financial`  
Observation: Paulson, Hartford's top holder, urges CEO to do something drastic about low valuation.  
Cues — topics: shareholder activism · geographies: united_states · sectors: insurance; hedge_funds · structural themes: —

### 0454 · 2012-02-08 · raw_row_index 247158
**ResCap Swaps Soar as Lender Said to Seek Prearranged Bankruptcy**  
Scope: `financial`  
Observation: ResCap CDS soar on report it may seek a prearranged bankruptcy.  
Cues — topics: credit derivatives; distress · geographies: united_states · sectors: banks (mortgage) · structural themes: post-crisis housing adjustment

### 0455 · 2012-02-09 · raw_row_index 233521
**MEGAWIN TECHNOLO January Sales Fall 63.63% (Table) : 3122 TT**  
Scope: `financial`  
Observation: Taiwan company monthly sales table (Megawin, -63.6% y/y), automated.  
Cues — topics: automated company sales table · geographies: taiwan · sectors: semiconductors · structural themes: —

### 0456 · 2012-02-09 · raw_row_index 233702
**SHEH FUNG SCREWS January Sales Fall 11.36% (Table) : 2065 TT**  
Scope: `financial`  
Observation: Taiwan company monthly sales table (Sheh Fung Screws, -11.4% y/y), automated.  
Cues — topics: automated company sales table · geographies: taiwan · sectors: industrials · structural themes: —

### 0457 · 2012-02-10 · raw_row_index 189998
**Currency Volatility Falls to Lowest Since August 2008 Amid Signs of Growth**  
Scope: `financial`  
Observation: G7 currency volatility at lowest since 2008 as growth improves.  
Cues — topics: fx volatility; risk sentiment · geographies: global · sectors: — · structural themes: —

### 0458 · 2012-02-12 · raw_row_index 411504
**Egyptian Stocks: Egyptian Kuwaiti, National Co. for Maize**  
Scope: `financial`  
Observation: Egypt equity movers; EGX30 at six-month high.  
Cues — topics: equity market move · geographies: egypt · sectors: conglomerates; agriculture · structural themes: —

### 0459 · 2012-02-13 · raw_row_index 434828
**LED Maker Bridgelux Gets $25 Million Investment From Kaistar**  
Scope: `financial`  
Observation: LED maker Bridgelux gets $25m from Chinese JV Kaistar.  
Cues — topics: private funding; cross-border investment · geographies: united_states; china · sectors: semiconductors (LED) · structural themes: —

### 0460 · 2012-02-14 · raw_row_index 435003
**Business Mailers Rankled by Obama Call to End Saturday Delivery**  
Scope: `financial`  
Observation: Business mailers oppose Obama plan to end Saturday postal delivery and raise rates.  
Cues — topics: public enterprise reform; fiscal · geographies: united_states · sectors: postal/logistics · structural themes: —

### 0461 · 2012-02-14 · raw_row_index 434906
**Santorum Draws Even With Romney in Poll Showing Both Men Trailing Obama**  
Scope: `non_financial`  
Observation: Poll: Santorum draws even with Romney.  
Cues — topics: elections · geographies: united_states · sectors: — · structural themes: —

### 0462 · 2012-02-14 · raw_row_index 431341
**Cattle Futures Rise; Wheat Prices Decline: Commodities at Close**  
Scope: `financial`  
Observation: Commodities-at-close wrap: GSCI slips; crude at two-week high; cattle up, wheat down.  
Cues — topics: commodity market wrap · geographies: global; united_states · sectors: energy; agriculture · structural themes: —

### 0463 · 2012-02-14 · raw_row_index 431160
**Chilean Peso Weakens as Copper Declines on European Debt Concern**  
Scope: `financial`  
Observation: Chilean peso weakens as copper falls on European debt concerns.  
Cues — topics: fx; commodity prices (copper) · geographies: chile; euro_area · sectors: metals_mining · structural themes: euro sovereign debt crisis

### 0464 · 2012-02-15 · raw_row_index 413232
**Bahrain Deports U.S. Activists for Joining Shiite Protests**  
Scope: `non_financial`  
Observation: Bahrain deports US activists who joined protests.  
Cues — topics: unrest; diplomacy · geographies: bahrain; united_states · sectors: — · structural themes: arab spring

### 0465 · 2012-02-15 · raw_row_index 413142
**Honduras Prison Fire Kills at Least 350 Inmates After Riot, Officials Say**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: Honduras prison fire kills at least 350.  
Cues — topics: disaster; crime · geographies: honduras · sectors: — · structural themes: —

### 0466 · 2012-02-15 · raw_row_index 413452
**U.K. Stocks Recoup Losses as Benchmark FTSE 100 Index Is Little Changed**  
Scope: `financial`  
Observation: FTSE 100 little changed after recouping losses (brief).  
Cues — topics: equity market move · geographies: united_kingdom · sectors: — · structural themes: —

### 0467 · 2012-02-16 · raw_row_index 166934
**Drunk-Driving Interlock Sales May Jump**  
Scope: `financial`  
Observation: Market for drunk-driving ignition interlocks may surge if Congress passes bill.  
Cues — topics: regulation-driven demand · geographies: united_states · sectors: autos (equipment) · structural themes: —

### 0468 · 2012-02-16 · raw_row_index 166653
**Vontobel Slumps as It Cuts Dividend, Profit Drops: Zurich Mover**  
Scope: `financial`  
Observation: Vontobel slumps after profit drop and dividend cut.  
Cues — topics: earnings; dividend cut; stock move · geographies: switzerland · sectors: banks · structural themes: —

### 0469 · 2012-02-16 · raw_row_index 166709
**VW May Join Peugeot in Tapping European Central Bank’s Bank-Rescue Cash**  
Scope: `financial`  
Observation: VW and Peugeot finance units may tap ECB LTRO funding.  
Cues — topics: central bank liquidity (LTRO); corporate funding · geographies: euro_area; germany; france · sectors: autos; banks · structural themes: euro sovereign debt crisis

### 0470 · 2012-02-17 · raw_row_index 193445
**SIPC Tells Federal Judge Stanford Investments Aren’t Eligible for Payouts**  
Scope: `financial`  
Observation: SIPC tells court Stanford fraud victims aren't eligible for payouts.  
Cues — topics: investor protection; fraud · geographies: united_states · sectors: brokerage · structural themes: —

### 0471 · 2012-02-17 · raw_row_index 193502
**U.S. Says Rajaratnam and Gupta Lawyers May Be Sharing Memos**  
Scope: `financial`  
Observation: Prosecutor says Gupta's lawyers may have Rajaratnam witness memos (insider-trading case).  
Cues — topics: securities fraud trial; insider trading · geographies: united_states · sectors: banks; hedge_funds · structural themes: —

### 0472 · 2012-02-17 · raw_row_index 193519
**Tang Refuses Calls to Quit H.K. Chief Bid**  
Scope: `non_financial`  
Observation: Hong Kong chief-executive candidate Tang refuses to quit over illegal basement.  
Cues — topics: politics · geographies: hong_kong · sectors: — · structural themes: —

### 0473 · 2012-02-17 · raw_row_index 193612
**Elektra’s Fourth-Quarter Profit Soars on Banking, Derivative**  
Scope: `financial`  
Observation: Grupo Elektra Q4 profit soars on lending growth and own-stock derivatives.  
Cues — topics: earnings · geographies: mexico · sectors: retail; banks · structural themes: —

### 0474 · 2012-02-20 · raw_row_index 163506
**Medvedev Meets Putin’s Opponents for First Time Since Protests**  
Scope: `non_financial`  
Observation: Medvedev meets protest organisers after disputed elections.  
Cues — topics: politics; protests · geographies: russia · sectors: — · structural themes: —

### 0475 · 2012-02-21 · raw_row_index 198903
**EU 2010 Budget Accounts Rejected by U.K., Netherlands, Sweden**  
Scope: `financial`  
Observation: UK, Netherlands, Sweden refuse to approve EU 2010 budget accounts amid austerity.  
Cues — topics: eu budget; fiscal austerity · geographies: european_union; united_kingdom; netherlands; sweden · sectors: — · structural themes: fiscal austerity

### 0476 · 2012-02-21 · raw_row_index 198695
**Short Selling and the Great Depression: Echoes**  
Scope: `financial`  
Observation: History column on short selling during the Great Depression.  
Cues — topics: market history; short selling regulation · geographies: united_states · sectors: — · structural themes: —

### 0477 · 2012-02-21 · raw_row_index 198632
**Paulson Fund Sued Over Sino-Forest Losses**  
Scope: `financial`  
Observation: Investor sues Paulson fund over Sino-Forest losses.  
Cues — topics: investor litigation · geographies: united_states; canada; china · sectors: hedge_funds · structural themes: —

### 0478 · 2012-02-23 · raw_row_index 401629
**Apple to Elect Board by Majority After Investor Pressure**  
Scope: `financial`  
Observation: Apple adopts majority voting for directors after investor pressure; cash-use discussions.  
Cues — topics: corporate governance · geographies: united_states · sectors: technology_hardware · structural themes: —

### 0479 · 2012-02-24 · raw_row_index 406163
**Green Biologics to Raise $6 Million for Brazil Butanol Facility**  
Scope: `financial`  
Observation: Green Biologics to raise $6m for Brazil butanol demo plant.  
Cues — topics: venture funding · geographies: united_kingdom; brazil · sectors: renewable_energy (biofuels) · structural themes: —

### 0480 · 2012-03-02 · raw_row_index 74858
**Dish Bid for Waivers Needed for Mobile Service Denied by FCC**  
Scope: `financial`  
Observation: FCC lets Dish buy airwaves but denies waivers needed for quick mobile service.  
Cues — topics: telecom regulation; spectrum · geographies: united_states · sectors: telecom; media · structural themes: —

### 0481 · 2012-03-05 · raw_row_index 79957
**CVC, ValueAct Work on Joint Cash Offer for British Software Maker Misys**  
Scope: `financial`  
Observation: CVC and ValueAct work on joint cash offer for Misys.  
Cues — topics: m&a; private equity · geographies: united_kingdom · sectors: software · structural themes: —

### 0482 · 2012-03-05 · raw_row_index 80015
**Germany Says Lukashenko’s ‘Dictator’ Comment Says It All**  
Scope: `non_financial`  
Observation: Germany rebukes Lukashenko's remarks.  
Cues — topics: diplomacy · geographies: belarus; germany · sectors: — · structural themes: —

### 0483 · 2012-03-07 · raw_row_index 311707
**Rand Drops for Fourth Day, Set for Longest Losing Streak Since November**  
Scope: `financial`  
Observation: Rand falls a fourth day on Greek debt-swap deadline concerns.  
Cues — topics: fx; contagion · geographies: south_africa; greece · sectors: — · structural themes: euro sovereign debt crisis

### 0484 · 2012-03-07 · raw_row_index 311952
**Chow Tai Fook Sees Steady Growth for Affordable Jewelry in China**  
Scope: `financial`  
Observation: Chow Tai Fook expects steady demand for affordable jewellery; 500 new stores in greater China.  
Cues — topics: corporate expansion; consumer demand · geographies: china; hong_kong · sectors: luxury_goods; retail · structural themes: rising chinese consumer

### 0485 · 2012-03-07 · raw_row_index 311380
**Mavericks Point Guard Kidd Fined $25,000 by NBA for Criticizing Referees**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: NBA fines Jason Kidd.  
Cues — topics: sports · geographies: united_states · sectors: — · structural themes: —

### 0486 · 2012-03-08 · raw_row_index 277332
**SOLTEAM ELECTRON February Sales Rise 32.26% (Table) : 3484 TT**  
Scope: `financial`  
Observation: Taiwan company monthly sales table (Solteam, +32.3% y/y), automated.  
Cues — topics: automated company sales table · geographies: taiwan · sectors: technology_hardware · structural themes: —

### 0487 · 2012-03-09 · raw_row_index 316851
**CHIALIN PRECISIO February Sales Rise 65.22% (Table) : 3310 TT**  
Scope: `financial`  
Observation: Taiwan company monthly sales table (Chialin Precision, +65.2% y/y), automated.  
Cues — topics: automated company sales table · geographies: taiwan · sectors: industrials · structural themes: —

### 0488 · 2012-03-09 · raw_row_index 316987
**CGS INTL INC February Sales Rise 9.41% (Table) : 5310 TT**  
Scope: `financial`  
Observation: Taiwan company monthly sales table (CGS Intl, +9.4% y/y), automated.  
Cues — topics: automated company sales table · geographies: taiwan · sectors: technology_hardware · structural themes: —

### 0489 · 2012-03-12 · raw_row_index 382054
**Japanese Stocks Reverse Advance on Chinese Trade Data, Strengthening Yen**  
Scope: `financial`  
Observation: Japanese stocks reverse on China's record trade deficit and stronger yen.  
Cues — topics: equity market move; trade data; fx · geographies: japan; china · sectors: industrials · structural themes: —

### 0490 · 2012-03-14 · raw_row_index 347328
**Megafon and Rostelecom to Get 4G for Olympics, Vedomosti Reports**  
Scope: `financial`  
Observation: Russia to grant 4G frequencies to MegaFon and Rostelecom for Sochi Olympics.  
Cues — topics: spectrum allocation · geographies: russia · sectors: telecom · structural themes: —

### 0491 · 2012-03-14 · raw_row_index 347836
**Analyst Kinnucan Pleads Not Guilty to Insider Trading**  
Scope: `financial`  
Observation: Analyst Kinnucan pleads not guilty to insider trading.  
Cues — topics: securities fraud; insider trading · geographies: united_states · sectors: research/expert networks · structural themes: —

### 0492 · 2012-03-14 · raw_row_index 347612
**NPC International Sets Rate on $375 Million Refinancing Loan**  
Scope: `financial`  
Observation: NPC International sets rate on $375m refinancing term loan.  
Cues — topics: leveraged loan · geographies: united_states · sectors: restaurants · structural themes: —

### 0493 · 2012-03-14 · raw_row_index 347824
**World Bank Boosts India Support by $4.3 Billion Under Bond Plan**  
Scope: `financial`  
Observation: World Bank boosts India lending by $4.3bn via special bond arrangement.  
Cues — topics: multilateral lending · geographies: india; global · sectors: — · structural themes: —

### 0494 · 2012-03-16 · raw_row_index 139227
**Chalco Swings to 2nd-Half Loss, May Continue Unprofitable**  
Scope: `financial`  
Observation: Chalco swings to second-half loss and may stay unprofitable.  
Cues — topics: earnings (loss) · geographies: china · sectors: metals_mining (aluminium) · structural themes: —

### 0495 · 2012-03-18 · raw_row_index 134790
**Ireland May Have Option to Defer Anglo Note Payment, Post Says**  
Scope: `financial`  
Observation: Ireland may be able to defer EUR3.1bn Anglo promissory-note payment.  
Cues — topics: bank-rescue debt; sovereign finance · geographies: ireland; euro_area · sectors: banks · structural themes: euro sovereign debt crisis

### 0496 · 2012-03-19 · raw_row_index 118908
**Manchester City Coaches Watch Eden Hazard, Sun Says: Roundup**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: Soccer transfer roundup.  
Cues — topics: sports · geographies: united_kingdom; france · sectors: — · structural themes: —

### 0497 · 2012-03-19 · raw_row_index 119049
**Enerkem Seeking Up to $137.8 Million in Initial Public Offering**  
Scope: `financial`  
Observation: Enerkem seeks up to $137.8m IPO for waste-to-biofuels.  
Cues — topics: ipo · geographies: canada; united_states · sectors: renewable_energy (biofuels) · structural themes: energy transition

### 0498 · 2012-03-20 · raw_row_index 135491
**South African Stocks: Anglo American, Cashbuild, Gold One Move**  
Scope: `financial`  
Observation: South African equity movers (Anglo American, Cashbuild, Gold One).  
Cues — topics: equity market move · geographies: south_africa · sectors: metals_mining; retail · structural themes: —

### 0499 · 2012-03-21 · raw_row_index 114986
**Singapore Stocks: Otto Marine, Sakari Resources, ST Engineering**  
Scope: `financial`  
Observation: Singapore equity movers (Otto Marine, Sakari, ST Engineering).  
Cues — topics: equity market move · geographies: singapore · sectors: shipping; energy; aerospace_defense · structural themes: —

### 0500 · 2012-03-22 · raw_row_index 358775
**Neiman Marcus to Enter China With Glamour Sales Investment**  
Scope: `financial`  
Observation: Neiman Marcus invests $28m in Chinese e-commerce firm to enter China luxury market.  
Cues — topics: strategic investment; market entry · geographies: united_states; china · sectors: luxury_goods; retail · structural themes: rising chinese consumer

### 0501 · 2012-03-22 · raw_row_index 358992
**Tecnisa Heads for Seven-Month Low on Loss: Sao Paulo Mover**  
Scope: `financial`  
Observation: Tecnisa heads for multi-week low after unexpected Q4 loss.  
Cues — topics: earnings miss; stock move · geographies: brazil · sectors: real_estate (homebuilders) · structural themes: —

### 0502 · 2012-03-22 · raw_row_index 358832
**Oracle Investor Sues Over $200 Million Whistle-Blower Accord**  
Scope: `financial`  
Observation: Oracle directors sued by investor over $200m whistle-blower settlement.  
Cues — topics: shareholder derivative suit; governance · geographies: united_states · sectors: software · structural themes: —

### 0503 · 2012-03-23 · raw_row_index 376425
**Belarus to Boost Soybean Planting This Year, UkrAgroConsult Says**  
Scope: `financial`  
Observation: Belarus to expand soybean planting to 18,200 hectares.  
Cues — topics: agricultural supply · geographies: belarus · sectors: agriculture · structural themes: —

### 0504 · 2012-03-25 · raw_row_index 354973
**Lufthansa May Sell Freight Fleet on Night Flight Ban**  
Scope: `financial`  
Observation: Lufthansa may sell freighter fleet if Frankfurt night-flight ban stands.  
Cues — topics: regulatory impact; asset sale · geographies: germany · sectors: airlines (cargo) · structural themes: —

### 0505 · 2012-03-26 · raw_row_index 117059
**Nigeria Detains Two After Shots Fired at U.S. Embassy**  
Scope: `non_financial`  
Observation: Shots fired near US embassy in Abuja; two detained.  
Cues — topics: security · geographies: nigeria; united_states · sectors: — · structural themes: —

### 0506 · 2012-03-27 · raw_row_index 133386
**Sri Lanka Leads England by 209 After Day Two of Cricket Test**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: Cricket Test match report.  
Cues — topics: sports · geographies: sri_lanka; united_kingdom · sectors: — · structural themes: —

### 0507 · 2012-03-27 · raw_row_index 133258
**Ireland Deserves Breathing Room on Debt to Revive Economy**  
Scope: `financial`  
Observation: Editorial argues Ireland deserves debt relief to revive its economy.  
Cues — topics: sovereign debt relief; opinion · geographies: ireland; euro_area · sectors: — · structural themes: euro sovereign debt crisis; fiscal austerity

### 0508 · 2012-03-30 · raw_row_index 143007
**U.S. Lawmakers Target Iran Energy Sector for Expanded Sanctions**  
Scope: `financial`  
Observation: US lawmakers propose expanding Iran sanctions to gas purchases and oil services.  
Cues — topics: sanctions; energy policy · geographies: iran; united_states · sectors: energy · structural themes: —

### 0509 · 2012-03-30 · raw_row_index 142917
**GrainCorp at Lowest Valuation Seen Ripe for Plucking: Real M&A**  
Scope: `financial`  
Observation: GrainCorp seen as cheap takeover target after Glencore-Viterra deal (Real M&A).  
Cues — topics: m&a speculation; valuation · geographies: australia; switzerland; canada · sectors: agriculture (grain handling) · structural themes: —

### 0510 · 2012-03-30 · raw_row_index 282931
**FIRST STEAMSHIP December Sales Rise 243.90% (Table) : 2601 TT**  
Scope: `financial`  
Observation: Taiwan company monthly sales table (First Steamship, +243.9% y/y), automated.  
Cues — topics: automated company sales table · geographies: taiwan · sectors: shipping · structural themes: —

### 0511 · 2012-03-30 · raw_row_index 282964
**U.S. Says Europe Firewall Decision Strengthens Confidence**  
Scope: `financial`  
Observation: US Treasury says Eurogroup firewall decision strengthens confidence.  
Cues — topics: euro crisis firewall; official reaction · geographies: united_states; euro_area · sectors: — · structural themes: euro sovereign debt crisis

### 0512 · 2012-03-30 · raw_row_index 282808
**Lockheed F-35 Cost Estimate by U.S. Increases 9% in Year**  
Scope: `financial`  
Observation: Pentagon raises F-35 lifetime cost estimate 9% to $1.51tn.  
Cues — topics: defense procurement cost · geographies: united_states · sectors: aerospace_defense · structural themes: —

### 0513 · 2012-04-03 · raw_row_index 348308
**Algeria Wheat Prospects Mixed on Early Halt to Rain, FAO Says**  
Scope: `financial`  
Observation: FAO says Algeria's wheat prospects mixed after early end to rains.  
Cues — topics: crop outlook · geographies: algeria · sectors: agriculture · structural themes: —

### 0514 · 2012-04-03 · raw_row_index 348003
**New York Gasoline Strengthens With European Fuel Grade at Record**  
Scope: `financial`  
Observation: New York gasoline strengthens as European gasoline hits record.  
Cues — topics: commodity prices (gasoline) · geographies: united_states; europe · sectors: energy · structural themes: —

### 0515 · 2012-04-04 · raw_row_index 348322
**Wheat Declines as Rains in U.S., Russia Improve Crop Prospects**  
Scope: `financial`  
Observation: Wheat falls as rain improves US/Russia/Ukraine crops and Fed minutes damp stimulus hopes.  
Cues — topics: commodity prices (wheat); weather; monetary policy · geographies: united_states; russia; ukraine · sectors: agriculture · structural themes: —

### 0516 · 2012-04-04 · raw_row_index 351688
**ECB Keeps Rate at 1% as Economy Shrinks, Price Risks Grow**  
Scope: `financial`  
Observation: ECB keeps rate at 1% as economy shrinks and price risks rise.  
Cues — topics: monetary policy decision · geographies: euro_area; germany · sectors: — · structural themes: euro sovereign debt crisis

### 0517 · 2012-04-04 · raw_row_index 351778
**Cold Air May Boost Energy Use for Heating in Eastern U.S.**  
Scope: `financial`  
Observation: Cold air may raise eastern US heating demand 10–30% above normal.  
Cues — topics: weather-driven energy demand · geographies: united_states · sectors: energy; utilities · structural themes: —

### 0518 · 2012-04-05 · raw_row_index 382805
**Former SNB Head Hildebrand Had 5.4 Percent Pay Rise in 2011**  
Scope: `financial`  
Observation: Former SNB chief Hildebrand had a 5.4% pay rise in 2011 before resigning.  
Cues — topics: central bank governance; pay · geographies: switzerland · sectors: — · structural themes: —

### 0519 · 2012-04-05 · raw_row_index 382634
**U.K. Drought in 22nd Month Forces Water Restrictions**  
Scope: `financial`  
Observation: UK water companies impose restrictions after 22-month drought.  
Cues — topics: drought; utility operations · geographies: united_kingdom · sectors: utilities (water) · structural themes: climate/water stress

### 0520 · 2012-04-05 · raw_row_index 382744
**Inrix Says $1 Billion Valuation Possible as IPO Is Considered**  
Scope: `financial`  
Observation: Inrix considers IPO at possible $1bn valuation.  
Cues — topics: ipo plans; venture capital · geographies: united_states · sectors: technology · structural themes: —

### 0521 · 2012-04-06 · raw_row_index 145219
**Treasury Says Total Compensation for TARP CEO’s at 2011 Levels**  
Scope: `financial`  
Observation: Treasury says pay for CEOs of TARP-assisted AIG, GM, Ally unchanged from 2011.  
Cues — topics: executive pay; bailout oversight · geographies: united_states · sectors: insurance; autos; banks · structural themes: post-crisis bailout unwinding

### 0522 · 2012-04-07 · raw_row_index 107475
**Euro Falls Most in 11 Months Versus Yen on Debt Concern**  
Scope: `financial`  
Observation: Euro falls most in 11 months vs yen as Spanish yields rise.  
Cues — topics: fx; sovereign risk · geographies: euro_area; spain; japan · sectors: — · structural themes: euro sovereign debt crisis

### 0523 · 2012-04-07 · raw_row_index 107520
**Stansted Could Double Passengers on Deregulation, Times Reports**  
Scope: `financial`  
Observation: Stansted says it could double passengers if deregulated.  
Cues — topics: airport regulation · geographies: united_kingdom · sectors: transport (airports) · structural themes: —

### 0524 · 2012-04-10 · raw_row_index 312118
**Czech Ministers Agree on Steps to Narrow Budget Gap, CTK Says**  
Scope: `financial`  
Observation: Czech ministers agree on steps to narrow 2013 budget deficit.  
Cues — topics: fiscal consolidation; coalition politics · geographies: czech_republic · sectors: — · structural themes: fiscal austerity

### 0525 · 2012-04-10 · raw_row_index 312492
**Canada Natural Gas Drops on Mild Weather Forecast for U.S. East**  
Scope: `financial`  
Observation: Canadian natural gas drops on mild US weather forecast.  
Cues — topics: commodity prices (natural gas); weather · geographies: canada; united_states · sectors: energy · structural themes: —

### 0526 · 2012-04-10 · raw_row_index 312203
**Gupta Prosecutors Add One Alleged Tip Claim to Prosecution**  
Scope: `financial`  
Observation: Prosecutors add alleged P&G tip to Gupta insider case.  
Cues — topics: securities fraud; insider trading · geographies: united_states · sectors: banks; consumer goods · structural themes: —

### 0527 · 2012-04-11 · raw_row_index 286712
**Petrobras to Identify Origin of Roncador Leak by Today**  
Scope: `financial`  
Observation: Petrobras to identify origin of Roncador field leak.  
Cues — topics: operational incident; environmental · geographies: brazil · sectors: energy · structural themes: —

### 0528 · 2012-04-11 · raw_row_index 286695
**U.S. Companies Reporting Negative EPS Surprises, April 11**  
Scope: `financial`  
Observation: List of US companies with negative EPS surprises (table).  
Cues — topics: earnings list (automated) · geographies: united_states · sectors: — · structural themes: —

### 0529 · 2012-04-11 · raw_row_index 286942
**David Suchet Barks; Olivier Award Tips: London Stage**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: London theatre reviews.  
Cues — topics: arts; culture · geographies: united_kingdom · sectors: — · structural themes: —

### 0530 · 2012-04-12 · raw_row_index 80588
**Dubai Group Proposes Extending Debt for 12 Years, Reuters Says**  
Scope: `financial`  
Observation: Dubai Group proposes extending its debt 12 years at 1%.  
Cues — topics: debt restructuring · geographies: uae · sectors: financial_services (investment company) · structural themes: dubai debt overhang

### 0531 · 2012-04-12 · raw_row_index 80983
**Zimmerman Arraignment Set for May 29 in Florida Shooting**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: Zimmerman arraignment date set in Trayvon Martin case.  
Cues — topics: crime; justice · geographies: united_states · sectors: — · structural themes: —

### 0532 · 2012-04-12 · raw_row_index 80952
**Best Buy Said to Probe Dunn Relationship With Employee**  
Scope: `financial`  
Observation: Best Buy board probe of ex-CEO Dunn centres on relationship with employee.  
Cues — topics: corporate governance; leadership · geographies: united_states · sectors: retail · structural themes: —

### 0533 · 2012-04-14 · raw_row_index 99642
**Flyers Take 2-0 Lead Over Penguins; Devils, Red Wings, Kings Win**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: NHL playoff results.  
Cues — topics: sports · geographies: united_states · sectors: — · structural themes: —

### 0534 · 2012-04-16 · raw_row_index 289382
**Novorossiysk Port’s Sales Climb 65% Following Primorsk Deal**  
Scope: `financial`  
Observation: Novorossiysk port sales up 65% after Primorsk acquisition.  
Cues — topics: earnings; acquisition integration · geographies: russia · sectors: transport (ports) · structural themes: —

### 0535 · 2012-04-17 · raw_row_index 308524
**Petrobras Argentine Oil Assets Not Seizure Target, Folha Reports**  
Scope: `financial`  
Observation: Report: Petrobras' Argentine assets not targeted after YPF seizure from Repsol.  
Cues — topics: expropriation; resource nationalism · geographies: argentina; brazil; spain · sectors: energy · structural themes: resource nationalism

### 0536 · 2012-04-18 · raw_row_index 280695
**Hollande Says German Crisis Fix Is Misguided, Handelsblatt Says**  
Scope: `financial`  
Observation: Hollande calls German crisis approach misguided; pushes euro bonds and activist ECB.  
Cues — topics: euro crisis policy; elections · geographies: france; germany; euro_area · sectors: — · structural themes: euro sovereign debt crisis

### 0537 · 2012-04-18 · raw_row_index 280993
**Cameroon Cocoa Farmgate Price Rose 0.3% in Week**  
Scope: `financial`  
Observation: Cameroon cocoa farmgate price table for the week.  
Cues — topics: agricultural prices · geographies: cameroon · sectors: agriculture · structural themes: —

### 0538 · 2012-04-19 · raw_row_index 313522
**Murdoch Ties to U.K. Politics Face Ethics Pane Scrutiny**  
Scope: `financial`  
Observation: Ethics inquiry to examine Murdoch's influence on UK politics.  
Cues — topics: media regulation; governance inquiry · geographies: united_kingdom · sectors: media · structural themes: —

### 0539 · 2012-04-20 · raw_row_index 278281
**Australian, N.Z., Stocks: Boral, Bradken, Lynas, Cavalier**  
Scope: `financial`  
Observation: Australia and NZ equity movers (Boral, Bradken, Lynas, Cavalier).  
Cues — topics: equity market move · geographies: australia; new_zealand · sectors: materials; metals_mining · structural themes: —

### 0540 · 2012-04-23 · raw_row_index 73411
**OTP Bank Falls to Lowest in Three Months on Tax, Euro Crisis**  
Scope: `financial`  
Observation: OTP falls to three-month low on Hungarian transaction tax plan and euro crisis.  
Cues — topics: stock move; bank tax · geographies: hungary; euro_area · sectors: banks · structural themes: euro sovereign debt crisis

### 0541 · 2012-04-23 · raw_row_index 73685
**Twitter Subpoena of N.Y. Protester Is Approved by Judge**  
Scope: `non_financial`  
Observation: Judge approves subpoena of Twitter for Occupy protester's account.  
Cues — topics: legal; privacy · geographies: united_states · sectors: technology · structural themes: —

### 0542 · 2012-04-24 · raw_row_index 70522
**Sri Trang, Thai Rubber, Thai Stanley: Thailand Equity Preview**  
Scope: `financial`  
Observation: Thailand equity preview; rubber producers as government plans price support.  
Cues — topics: equity market preview; commodity price support · geographies: thailand · sectors: agriculture (rubber) · structural themes: —

### 0543 · 2012-04-24 · raw_row_index 73637
**Huawei Founder Ren Splits CEO Role With Rotating Panel**  
Scope: `financial`  
Observation: Huawei founder shares CEO role with rotating panel of three executives.  
Cues — topics: corporate governance; leadership · geographies: china · sectors: technology_hardware (telecom equipment) · structural themes: —

### 0544 · 2012-04-25 · raw_row_index 105448
**Oil Trades Near One-Week High; Goldman Sees Demand Gain**  
Scope: `financial`  
Observation: Oil near one-week high after API inventory draw; Goldman sees demand gain.  
Cues — topics: commodity prices (oil); inventories · geographies: united_states · sectors: energy · structural themes: —

### 0545 · 2012-04-25 · raw_row_index 105207
**Nigeria Inflation Accelerates, Keeping Pressure on Rates**  
Scope: `financial`  
Observation: Nigerian inflation accelerates to 12.1%, keeping rate pressure.  
Cues — topics: inflation data; monetary policy · geographies: nigeria · sectors: — · structural themes: —

### 0546 · 2012-04-25 · raw_row_index 105071
**Treasuries Recover Losses as Bernanke Keeps QE Hope Alive**  
Scope: `financial`  
Observation: Treasuries recover as Bernanke keeps QE3 hopes alive.  
Cues — topics: sovereign bonds; monetary policy · geographies: united_states · sectors: — · structural themes: quantitative easing

### 0547 · 2012-04-27 · raw_row_index 282463
**Tanzania Boosts Tanzanite Output by 17% Amid Certification Drive**  
Scope: `financial`  
Observation: Tanzania tanzanite output up 17% with certification drive.  
Cues — topics: mining output; export policy · geographies: tanzania · sectors: metals_mining (gemstones) · structural themes: —

### 0548 · 2012-05-02 · raw_row_index 413839
**Durban to Explore Sea-Current Power With Hydro Alternative**  
Scope: `financial`  
Observation: Durban explores sea-current power with Hydro Alternative Energy.  
Cues — topics: energy project · geographies: south_africa · sectors: renewable_energy · structural themes: energy transition

### 0549 · 2012-05-03 · raw_row_index 413882
**Euro Gains Versus Yen as ECB Refrains From Signaling Cut**  
Scope: `financial`  
Observation: Euro gains vs yen as Draghi signals no rate-cut discussion.  
Cues — topics: fx; central bank communication · geographies: euro_area; japan · sectors: — · structural themes: —

### 0550 · 2012-05-07 · raw_row_index 189189
**Proview Sees ‘Big Gap’ After Apple Offers IPad Settlement**  
Scope: `financial`  
Observation: Proview says big gap remains after Apple's iPad trademark settlement offer.  
Cues — topics: trademark dispute · geographies: china; united_states · sectors: technology_hardware · structural themes: —

### 0551 · 2012-05-08 · raw_row_index 165247
**CAP SECURITIES April Sales Fall 29.78% (Table) : 6005 TT**  
Scope: `financial`  
Observation: Taiwan company monthly sales table (CAP Securities, -29.8% y/y), automated.  
Cues — topics: automated company sales table · geographies: taiwan · sectors: banks (brokerage) · structural themes: —

### 0552 · 2012-05-08 · raw_row_index 165113
**ARDENTEC CORP April Sales Rise 3.24% (Table) : 3264 TT**  
Scope: `financial`  
Observation: Taiwan company monthly sales table (Ardentec, +3.2% y/y), automated.  
Cues — topics: automated company sales table · geographies: taiwan · sectors: semiconductors · structural themes: —

### 0553 · 2012-05-09 · raw_row_index 200386
**Egypt Plans 15% Spending Increase Next Fiscal Year, Ahram Says**  
Scope: `financial`  
Observation: Egypt plans 15% spending increase and large deficit next fiscal year.  
Cues — topics: budget; fiscal deficit · geographies: egypt · sectors: — · structural themes: —

### 0554 · 2012-05-09 · raw_row_index 200345
**Hungary May Cut Main Rate to 6% on IMF, Citigroup Says**  
Scope: `financial`  
Observation: Citigroup says Hungary may cut rates sharply after obtaining IMF/EU aid.  
Cues — topics: monetary policy expectations; imf program · geographies: hungary · sectors: — · structural themes: —

### 0555 · 2012-05-10 · raw_row_index 226772
**LONG BON INTERNA April Sales Rise 4.79% (Table) : 2514 TT**  
Scope: `financial`  
Observation: Taiwan company monthly sales table (Long Bon, +4.8% y/y), automated.  
Cues — topics: automated company sales table · geographies: taiwan · sectors: real_estate · structural themes: —

### 0556 · 2012-05-10 · raw_row_index 227015
**TONG LUNG METAL April Sales Rise 0.61% (Table) : 8705 TT**  
Scope: `financial`  
Observation: Taiwan company monthly sales table (Tong Lung Metal, +0.6% y/y), automated.  
Cues — topics: automated company sales table · geographies: taiwan · sectors: industrials · structural themes: —

### 0557 · 2012-05-11 · raw_row_index 227422
**South Sudan Hunts for Loans as Oil-Output Halt Dents Economy**  
Scope: `financial`  
Observation: South Sudan seeks loans as oil shutdown drains reserves.  
Cues — topics: sovereign financing; fx reserves · geographies: south_sudan; qatar · sectors: energy · structural themes: —

### 0558 · 2012-05-11 · raw_row_index 259092
**Spain Will Miss Budget-Deficit Goals Through 2013, EU Forecasts**  
Scope: `financial`  
Observation: EU forecasts Spain will miss deficit targets through 2013; unemployment above 25%.  
Cues — topics: fiscal deficit; labour market · geographies: spain; euro_area · sectors: — · structural themes: euro sovereign debt crisis

### 0559 · 2012-05-11 · raw_row_index 259209
**Linamar Outpaces Magna in Canada Auto Recovery Race**  
Scope: `financial`  
Observation: Linamar outpaces Magna in Canadian auto-parts recovery.  
Cues — topics: equity performance; sector recovery · geographies: canada · sectors: autos (parts) · structural themes: —

### 0560 · 2012-05-12 · raw_row_index 259210
**Depp’s ‘Shadows’ Is DOA; ‘Where Do We Go?’ Rivets: Movies**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: Film reviews.  
Cues — topics: arts; culture · geographies: united_states · sectors: — · structural themes: —

### 0561 · 2012-05-12 · raw_row_index 54427
**Merkel’s Party Bids to Recapture Germany’s Most Populous State**  
Scope: `non_financial`  
Observation: North Rhine-Westphalia state election test for Merkel's CDU.  
Cues — topics: elections · geographies: germany · sectors: — · structural themes: —

### 0562 · 2012-05-15 · raw_row_index 47239
**U.S. Companies Reporting Positive EPS Surprises, May 15**  
Scope: `financial`  
Observation: List of US companies with positive EPS surprises (table).  
Cues — topics: earnings list (automated) · geographies: united_states · sectors: — · structural themes: —

### 0563 · 2012-05-15 · raw_row_index 47318
**House Panel Proposes Adding $874 Million for Weapons**  
Scope: `financial`  
Observation: House panel adds $874m for weapons over Pentagon plan.  
Cues — topics: defense budget · geographies: united_states · sectors: aerospace_defense · structural themes: —

### 0564 · 2012-05-16 · raw_row_index 46969
**LightSquared, Failed Wireless Venture, Files Bankruptcy**  
Scope: `financial`  
Observation: LightSquared files bankruptcy; dispute with lenders on cash use.  
Cues — topics: bankruptcy · geographies: united_states · sectors: telecom · structural themes: —

### 0565 · 2012-05-18 · raw_row_index 253045
**California Dairy Farms Released From Mad Cow Quarantine**  
Scope: `financial`  
Observation: California dairy farms released from mad-cow quarantine.  
Cues — topics: food safety; agriculture · geographies: united_states · sectors: agriculture (livestock) · structural themes: —

### 0566 · 2012-05-20 · raw_row_index 249274
**Switzerland Probes Syrians Over Money Laundering, NZZ Reports**  
Scope: `financial`  
Observation: Swiss prosecutors probe Syrians for money laundering.  
Cues — topics: anti-money laundering; sanctions · geographies: switzerland; syria · sectors: banks · structural themes: —

### 0567 · 2012-05-21 · raw_row_index 237560
**Rabobank Sees Coffee Surplus of 5.3 Million Bags in 2012-13**  
Scope: `financial`  
Observation: Rabobank sees 2012-13 coffee surplus of 5.3m bags.  
Cues — topics: commodity supply outlook (coffee) · geographies: global · sectors: agriculture · structural themes: —

### 0568 · 2012-05-22 · raw_row_index 237746
**Koreans Need to Recoup Woori Funds Soon, Regulator Says**  
Scope: `financial`  
Observation: Korean regulator urges sale of government's 57% Woori stake to recoup bailout funds.  
Cues — topics: privatization; bailout recovery · geographies: south_korea · sectors: banks · structural themes: —

### 0569 · 2012-05-22 · raw_row_index 237777
**Suicide Bomber in Yemen Capital Kills Scores of Soldiers**  
Scope: `non_financial`  
Observation: Suicide bomber kills soldiers in Sana'a.  
Cues — topics: terrorism; security · geographies: yemen · sectors: — · structural themes: —

### 0570 · 2012-05-22 · raw_row_index 23676
**Keystone XL Pipeline Will Raise U.S. Gasoline Prices, Group Says**  
Scope: `financial`  
Observation: Environmental group says Keystone XL would raise US gasoline prices.  
Cues — topics: energy infrastructure; fuel prices · geographies: united_states; canada · sectors: energy (pipelines) · structural themes: energy policy debate

### 0571 · 2012-05-22 · raw_row_index 23817
**Colombia Sees Oil Output of 1 Million Barrels by Year-End**  
Scope: `financial`  
Observation: Colombia expects oil output to reach 1m b/d by year-end, pending environmental permits.  
Cues — topics: oil production outlook · geographies: colombia · sectors: energy · structural themes: —

### 0572 · 2012-05-23 · raw_row_index 43335
**Japan Stocks Fall on BOJ Decision, Exports, Ratings Cut**  
Scope: `financial`  
Observation: Japanese stocks fall after BoJ holds stimulus and Greek euro-exit fears.  
Cues — topics: equity market move; monetary policy · geographies: japan; greece · sectors: — · structural themes: euro sovereign debt crisis

### 0573 · 2012-05-24 · raw_row_index 40216
**WilmerHale, Jones Day, Dechert: Business of Law**  
Scope: `financial`  
Observation: Business-of-law roundup: Chicago US Attorney Fitzgerald stepping down; law-firm news.  
Cues — topics: legal industry news · geographies: united_states · sectors: legal_services · structural themes: —

### 0574 · 2012-05-24 · raw_row_index 40370
**Ukrainian Parliament Votes to Ban Smoking in Public Places**  
Scope: `non_financial`  
Observation: Ukraine bans smoking in public places ahead of Euro 2012.  
Cues — topics: public health regulation · geographies: ukraine · sectors: — · structural themes: —

### 0575 · 2012-05-24 · raw_row_index 40377
**Swiss Stocks Advance for Third Day in Four; Banks Rally**  
Scope: `financial`  
Observation: Swiss stocks advance as banks rally; watchmakers decline.  
Cues — topics: equity market move · geographies: switzerland · sectors: banks; luxury_goods · structural themes: —

### 0576 · 2012-05-24 · raw_row_index 40143
**Hollande Gets A-Minus on Promise to Women on Egalite in Power**  
Scope: `non_financial`  
Observation: Assessment of Hollande's gender-parity cabinet.  
Cues — topics: politics; gender · geographies: france · sectors: — · structural themes: —

### 0577 · 2012-05-25 · raw_row_index 25553
**Spanish Cabinet Names Luis Maria Linde to Central Bank Board**  
Scope: `financial`  
Observation: Spain names Luis Maria Linde to Bank of Spain board ahead of governor change.  
Cues — topics: central bank appointment · geographies: spain · sectors: — · structural themes: euro sovereign debt crisis

### 0578 · 2012-05-28 · raw_row_index 218813
**Bovespa Advances as PDG Leads Rally in Homebuilders**  
Scope: `financial`  
Observation: Bovespa rises as PDG gets 800m-real investment offer; homebuilders rally.  
Cues — topics: equity market move; capital injection · geographies: brazil · sectors: real_estate (homebuilders) · structural themes: —

### 0579 · 2012-05-30 · raw_row_index 161052
**Billionaire Kantor Boosts Acron Stake to 84.6% in Reorganization**  
Scope: `financial`  
Observation: Kantor raises Acron stake to 84.6% via treasury-share reorganisation.  
Cues — topics: ownership change; corporate restructuring · geographies: russia · sectors: chemicals (fertilizers) · structural themes: —

### 0580 · 2012-05-30 · raw_row_index 161079
**Corn, Copper, Crude Oil, Natural Gas Drop: Commodities at Close**  
Scope: `financial`  
Observation: Commodities-at-close wrap: corn, copper, crude, gas fall; oil heads for biggest monthly drop in three years.  
Cues — topics: commodity market wrap · geographies: global · sectors: energy; metals_mining; agriculture · structural themes: —

### 0581 · 2012-05-31 · raw_row_index 200714
**Egypt Offers T-Bills Before Mubarak Verdict; Dollar Bonds Gain**  
Scope: `financial`  
Observation: Egypt offers T-bills before Mubarak verdict; dollar bonds gain.  
Cues — topics: sovereign debt issuance; political risk · geographies: egypt · sectors: — · structural themes: arab spring

### 0582 · 2012-05-31 · raw_row_index 200752
**Edwards Jury Reaches Verdict, Ordered to Continue Talks**  
Scope: `non_financial`  
Observation: Edwards campaign-finance trial jury reaches partial verdict.  
Cues — topics: political trial · geographies: united_states · sectors: — · structural themes: —

### 0583 · 2012-06-01 · raw_row_index 232181
**Vietnam's Bonds Gain This Week on Inflation, Rate Outlook**  
Scope: `financial`  
Observation: Vietnam bonds rally on slowing inflation and expected rate cuts.  
Cues — topics: sovereign bonds; inflation; monetary policy · geographies: vietnam · sectors: — · structural themes: —

### 0584 · 2012-06-04 · raw_row_index 45366
**Platts Starts Forward-Month Price Assessments for Asia LNG**  
Scope: `financial`  
Observation: Platts launches forward-month Asia LNG swap price assessments.  
Cues — topics: price reporting; commodity derivatives · geographies: asia · sectors: energy (lng) · structural themes: —

### 0585 · 2012-06-05 · raw_row_index 21977
**SIMPLO TECHNOLOG May Sales Rise 19.81% (Table) : 6121 TT**  
Scope: `financial`  
Observation: Taiwan company monthly sales table (Simplo, +19.8% y/y), automated.  
Cues — topics: automated company sales table · geographies: taiwan · sectors: technology_hardware · structural themes: —

### 0586 · 2012-06-06 · raw_row_index 236560
**Implied Stock-Price Moves for U.S. Companies Reporting Results**  
Scope: `financial`  
Observation: Table of options-implied stock moves for companies reporting results (automated).  
Cues — topics: options data (automated) · geographies: united_states · sectors: — · structural themes: —

### 0587 · 2012-06-08 · raw_row_index 223370
**Indonesian Coffee Premium Narrows as Harvesting Gathers Pace**  
Scope: `financial`  
Observation: Indonesian robusta premium narrows as harvest accelerates.  
Cues — topics: commodity prices (coffee) · geographies: indonesia · sectors: agriculture · structural themes: —

### 0588 · 2012-06-08 · raw_row_index 224623
**Norway Forces Mediation to End Airport Guard Strike, Avinor Says**  
Scope: `financial`  
Observation: Norway forces mediation to end airport guard strike that threatened oil output.  
Cues — topics: labour dispute; energy supply · geographies: norway · sectors: transport; energy · structural themes: —

### 0589 · 2012-06-10 · raw_row_index 164005
**Bahrain Saudi Bank to Delist June 28 From Bahrain Stock Exchange**  
Scope: `financial`  
Observation: Bahrain Saudi Bank to delist after Al Salam merger.  
Cues — topics: delisting; bank m&a · geographies: bahrain · sectors: banks · structural themes: —

### 0590 · 2012-06-11 · raw_row_index 197684
**Eurocopter Joins Kenyan Probe of Helicopter Crash**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: Eurocopter helps probe Kenyan helicopter crash that killed a minister.  
Cues — topics: accident investigation · geographies: kenya; france · sectors: aerospace_defense · structural themes: —

### 0591 · 2012-06-11 · raw_row_index 197612
**Monday’s Latest Euro 2012 Scores: Ukraine 2-1 Sweden**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: Euro 2012 soccer score (headline only).  
Cues — topics: sports · geographies: ukraine; sweden · sectors: — · structural themes: —

### 0592 · 2012-06-13 · raw_row_index 402549
**Drug Cartel Laundered Money Through Racehorses, U.S. Says**  
Scope: `financial`  
Observation: US charges Zetas cartel leader with laundering money through racehorses.  
Cues — topics: money laundering; crime · geographies: united_states; mexico · sectors: — · structural themes: —

### 0593 · 2012-06-13 · raw_row_index 402907
**Argentine Bonds Rally on Fernandez Pledge for Dollar Repayment**  
Scope: `financial`  
Observation: Argentine bonds rally after Fernandez pledges dollar bonds will be repaid in dollars.  
Cues — topics: sovereign bonds; capital controls · geographies: argentina · sectors: — · structural themes: —

### 0594 · 2012-06-17 · raw_row_index 202378
**Mexico Urges G-20 to Reconsider World Challenges Amid Crisis**  
Scope: `financial`  
Observation: G-20 summit in Mexico opens amid euro crisis; host urges rethink of global challenges.  
Cues — topics: g20 summit; global economy · geographies: mexico; global · sectors: — · structural themes: euro sovereign debt crisis

### 0595 · 2012-06-18 · raw_row_index 195474
**Ecuador Foreign Reserves Rose 9.3% Last Week to $4.26 Billion**  
Scope: `financial`  
Observation: Ecuador foreign reserves rise 9.3% in a week.  
Cues — topics: fx reserves data · geographies: ecuador · sectors: — · structural themes: —

### 0596 · 2012-06-19 · raw_row_index 171109
**CTC Media Inc.’s Moscow Audience Unchanged, TNS-Global Says**  
Scope: `financial`  
Observation: CTC Media's Moscow audience share unchanged (ratings data).  
Cues — topics: media audience data · geographies: russia · sectors: media · structural themes: —

### 0597 · 2012-06-20 · raw_row_index 191094
**France, Iran Join UN Talks Rebuked by Climate Groups**  
Scope: `non_financial`  
Observation: Rio+20 UN sustainability talks criticised by climate groups.  
Cues — topics: climate diplomacy · geographies: global; brazil · sectors: — · structural themes: climate change

### 0598 · 2012-06-21 · raw_row_index 171844
**Yakult Jumps After Saying Danone Talks Continue: Tokyo Mover**  
Scope: `financial`  
Observation: Yakult jumps after saying talks with Danone continue.  
Cues — topics: stock move; strategic stake · geographies: japan; france · sectors: food_beverage · structural themes: —

### 0599 · 2012-06-25 · raw_row_index 429233
**Pakistan’s PM Says Power Crisis, Law and Order Top Goals**  
Scope: `financial`  
Observation: New Pakistani PM prioritises power crisis and Karachi law and order.  
Cues — topics: energy shortages; politics · geographies: pakistan · sectors: utilities · structural themes: —

### 0600 · 2012-06-26 · raw_row_index 168068
**Kenya Electricity Gains for 3rd Day on Hydro Lift: Nairobi Mover**  
Scope: `financial`  
Observation: KenGen rises on increased hydropower capacity.  
Cues — topics: stock move · geographies: kenya · sectors: utilities · structural themes: —

### 0601 · 2012-06-26 · raw_row_index 168007
**Glass-Steagall Return Would Boost Banks, FDIC’s Hoenig Says**  
Scope: `financial`  
Observation: FDIC's Hoenig says reviving Glass-Steagall is necessary.  
Cues — topics: bank structure regulation · geographies: united_states · sectors: banks · structural themes: post-crisis financial reform; too big to fail

### 0602 · 2012-06-27 · raw_row_index 192656
**Coutts’ Villamin Says EU Summit Must Address Banking Union Issue**  
Scope: `financial`  
Observation: Coutts CIO says EU summit must address banking union before fiscal union.  
Cues — topics: euro governance; banking union · geographies: euro_area · sectors: — · structural themes: euro sovereign debt crisis; banking union

### 0603 · 2012-06-27 · raw_row_index 192752
**Audi Investigates Glitch on Le Mans-Winning Hybrid Racing Car**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: Audi investigates software glitch on Le Mans-winning hybrid.  
Cues — topics: motorsport · geographies: france; germany · sectors: autos · structural themes: —

### 0604 · 2012-06-27 · raw_row_index 192966
**Triangle Points to Decrease in 10-Year Yield: Technical Analysis**  
Scope: `financial`  
Observation: Technical analysis points to lower 10-year Treasury yields.  
Cues — topics: sovereign bonds; technical analysis · geographies: united_states · sectors: — · structural themes: —

### 0605 · 2012-06-27 · raw_row_index 192681
**Google Unveils Nexus Tablet, Stepping Up Apple Challenge**  
Scope: `financial`  
Observation: Google unveils $199 Nexus 7 tablet to challenge Apple and Amazon.  
Cues — topics: product launch; competition · geographies: united_states · sectors: technology · structural themes: —

### 0606 · 2012-06-27 · raw_row_index 192543
**College Football Playoff Wagering May Reach $6 Billion**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: College football playoff may generate $6bn in betting.  
Cues — topics: sports betting · geographies: united_states · sectors: gaming · structural themes: —

### 0607 · 2012-06-28 · raw_row_index 162566
**New World Resources Set for Lowest in Two Weeks as Coal Slides**  
Scope: `financial`  
Observation: New World Resources falls with European coal prices.  
Cues — topics: stock move; commodity prices (coal) · geographies: czech_republic; europe · sectors: metals_mining (coal) · structural themes: —

### 0608 · 2012-06-28 · raw_row_index 162175
**Rafael Nadal Restarts Match Against Rosol Under Wimbledon Roof**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: Wimbledon match report.  
Cues — topics: sports · geographies: united_kingdom · sectors: — · structural themes: —

### 0609 · 2012-06-28 · raw_row_index 162187
**Vitro Order Blocking Bondholders Extended by Court**  
Scope: `financial`  
Observation: Court extends order blocking Vitro bondholders from seizing assets during appeal.  
Cues — topics: cross-border bankruptcy; creditor rights · geographies: mexico; united_states · sectors: materials (glass) · structural themes: —

### 0610 · 2012-06-29 · raw_row_index 204559
**BMW Extends Toyota Cooperation to Fuel Cells, Sports Cars**  
Scope: `financial`  
Observation: BMW and Toyota extend cooperation to fuel cells and sports cars.  
Cues — topics: strategic alliance; r&d · geographies: germany; japan · sectors: autos · structural themes: energy transition (vehicles)

### 0611 · 2012-07-04 · raw_row_index 74435
**INOTERA MEMORIES June Sales Fall 0.49% (Table) : 3474 TT**  
Scope: `financial`  
Observation: Taiwan company monthly sales table (Inotera, -0.5% y/y), automated.  
Cues — topics: automated company sales table · geographies: taiwan · sectors: semiconductors · structural themes: —

### 0612 · 2012-07-05 · raw_row_index 102435
**Kenya Shilling Weakens Most in 2 Weeks as Central Bank Cuts Rate**  
Scope: `financial`  
Observation: Kenya shilling weakens as central bank cuts rate for first time in 18 months.  
Cues — topics: fx; monetary policy decision · geographies: kenya · sectors: — · structural themes: —

### 0613 · 2012-07-05 · raw_row_index 102664
**Neo-Nazi Terrorists Went Camping After Murder Spree**  
Scope: `non_financial`  
Observation: Feature on German neo-Nazi murder cell.  
Cues — topics: crime; terrorism · geographies: germany · sectors: — · structural themes: —

### 0614 · 2012-07-06 · raw_row_index 319619
**PNB & SBOP CDs Deals: Indian Money Market**  
Scope: `financial`  
Observation: Indian certificate-of-deposit deals table (automated).  
Cues — topics: money markets data (automated) · geographies: india · sectors: banks · structural themes: —

### 0615 · 2012-07-06 · raw_row_index 319739
**Stockton Judge Limits Release of Mediation Details**  
Scope: `financial`  
Observation: Stockton bankruptcy judge limits release of mediation details.  
Cues — topics: municipal bankruptcy · geographies: united_states · sectors: public finance · structural themes: municipal fiscal stress

### 0616 · 2012-07-07 · raw_row_index 319669
**Employers Get More From U.S. Workers as Job Gains Lag**  
Scope: `financial`  
Observation: US employers rely on longer hours and temps instead of hiring.  
Cues — topics: labour market · geographies: united_states · sectors: — · structural themes: —

### 0617 · 2012-07-09 · raw_row_index 284397
**WAFER WORKS CORP June Sales Fall 37.91% (Table) : 6182 TT**  
Scope: `financial`  
Observation: Taiwan company monthly sales table (Wafer Works, -37.9% y/y), automated.  
Cues — topics: automated company sales table · geographies: taiwan · sectors: semiconductors · structural themes: —

### 0618 · 2012-07-09 · raw_row_index 283822
**BROGENT TECH June Sales Fall 50.98% (Table) : 5263 TT**  
Scope: `financial`  
Observation: Taiwan company monthly sales table (Brogent, -51.0% y/y), automated.  
Cues — topics: automated company sales table · geographies: taiwan · sectors: technology · structural themes: —

### 0619 · 2012-07-09 · raw_row_index 283946
**MILDEX OPTICAL June Sales Rise 40.29% (Table) : 4729 TT**  
Scope: `financial`  
Observation: Taiwan company monthly sales table (Mildex Optical, +40.3% y/y), automated.  
Cues — topics: automated company sales table · geographies: taiwan · sectors: technology_hardware · structural themes: —

### 0620 · 2012-07-10 · raw_row_index 137625
**PACIFIC IMAGE EL June Sales Fall 113.38% (Table) : 6228 TT**  
Scope: `financial`  
Observation: Taiwan company monthly sales table (Pacific Image, negative sales), automated.  
Cues — topics: automated company sales table · geographies: taiwan · sectors: technology_hardware · structural themes: —

### 0621 · 2012-07-10 · raw_row_index 284187
**Norway Shows Oil Strike Ultimatums Won’t Be Tolerated**  
Scope: `financial`  
Observation: Norway warns oil industry after intervening to end longest-ever oil strike.  
Cues — topics: labour dispute; oil supply · geographies: norway · sectors: energy · structural themes: —

### 0622 · 2012-07-12 · raw_row_index 357852
**Audi Allroad Braves Colorado Forest Blazes, Harley Hogs**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: Car review of the Audi allroad.  
Cues — topics: lifestyle; product review · geographies: united_states · sectors: autos · structural themes: —

### 0623 · 2012-07-12 · raw_row_index 113638
**AUO, LG Display, Toshiba Will Settle LCD Case, Lawyer Say**  
Scope: `financial`  
Observation: AUO, LG Display, Toshiba agree $543.5m settlement in LCD price-fixing case.  
Cues — topics: antitrust settlement · geographies: united_states; taiwan; south_korea; japan · sectors: technology_hardware · structural themes: —

### 0624 · 2012-07-12 · raw_row_index 357627
**Uganda Coffee Development Authority’s Robusta Prices**  
Scope: `financial`  
Observation: Uganda coffee authority's robusta export price quotes.  
Cues — topics: commodity prices (coffee) · geographies: uganda · sectors: agriculture · structural themes: —

### 0625 · 2012-07-12 · raw_row_index 357890
**’No More Solyndras’ Bill Seen Hurting Clean-Energy Innovation**  
Scope: `financial`  
Observation: DOE says 'No More Solyndras' bill would hurt clean-energy loan program.  
Cues — topics: energy policy; loan guarantees · geographies: united_states · sectors: renewable_energy · structural themes: energy transition

### 0626 · 2012-07-15 · raw_row_index 355186
**Egypt Agreed to Export 2,216 Metric Tons of Cotton Last Week**  
Scope: `financial`  
Observation: Egypt agreed to export 2,216 tons of cotton last week.  
Cues — topics: commodity exports · geographies: egypt · sectors: agriculture · structural themes: —

### 0627 · 2012-07-17 · raw_row_index 132268
**Illinois Jobless-Debt Sale Buoyed by Lowest Yields: Muni Credit**  
Scope: `financial`  
Observation: Illinois to sell $1.5bn bonds at near-record low yields despite pension shortfall.  
Cues — topics: municipal bonds; public pensions · geographies: united_states · sectors: public finance · structural themes: public pension underfunding

### 0628 · 2012-07-18 · raw_row_index 111756
**J.C. Penney’s Johnson Vows to Stick to ‘Everyday Low Prices’**  
Scope: `financial`  
Observation: J.C. Penney CEO sticks to everyday low pricing in four-year turnaround.  
Cues — topics: corporate strategy; pricing · geographies: united_states · sectors: retail · structural themes: —

### 0629 · 2012-07-18 · raw_row_index 111471
**Natural Gas Rises to Highest in Six Months: Commodities at Close**  
Scope: `financial`  
Observation: Commodities-at-close: natural gas at six-month high leads GSCI gain.  
Cues — topics: commodity market wrap · geographies: united_states; global · sectors: energy · structural themes: —

### 0630 · 2012-07-19 · raw_row_index 143197
**Hong Kong Short Selling Turnover (GEM) Recorded 07/19/2012 (Tabl**  
Scope: `financial`  
Observation: Hong Kong GEM short-selling turnover table (automated).  
Cues — topics: short selling data (automated) · geographies: hong_kong · sectors: — · structural themes: —

### 0631 · 2012-07-19 · raw_row_index 143103
**Senate Republicans Block Democrats’ Anti-Outsourcing Plan**  
Scope: `financial`  
Observation: Senate blocks Democratic anti-outsourcing tax proposal.  
Cues — topics: tax policy; legislation · geographies: united_states · sectors: — · structural themes: offshoring

### 0632 · 2012-07-20 · raw_row_index 108753
**Ethanol Declines as Production Cuts Not Enough to Trim Supply**  
Scope: `financial`  
Observation: Ethanol falls as supply stays ample despite drought-driven output cuts.  
Cues — topics: commodity prices (ethanol); drought · geographies: united_states · sectors: energy; agriculture · structural themes: —

### 0633 · 2012-07-24 · raw_row_index 346746
**FSA’s Turner Says Libor, Bonus Scandals Destroy Public Trust**  
Scope: `financial`  
Observation: FSA's Turner says Libor and bonus scandals destroyed trust in UK finance.  
Cues — topics: banking scandal; regulation · geographies: united_kingdom · sectors: banks · structural themes: post-crisis financial reform; libor scandal

### 0634 · 2012-07-24 · raw_row_index 346909
**South Africa’s Corn Harvest Forecast to Rise 7% This Year by UN**  
Scope: `financial`  
Observation: FAO forecasts South Africa's corn harvest up 7%.  
Cues — topics: crop outlook · geographies: south_africa · sectors: agriculture · structural themes: —

### 0635 · 2012-07-24 · raw_row_index 346799
**U.S. June Imports of Steel Products Report (Text)**  
Scope: `financial`  
Observation: Text of US June steel imports report.  
Cues — topics: trade data (text release) · geographies: united_states · sectors: steel · structural themes: —

### 0636 · 2012-07-26 · raw_row_index 141434
**Canon Declines Most in Three Years as Profit Forecast Cut**  
Scope: `financial`  
Observation: Canon falls most in three years after cutting profit forecast on strong yen.  
Cues — topics: profit warning; fx impact · geographies: japan · sectors: technology_hardware · structural themes: —

### 0637 · 2012-07-26 · raw_row_index 141227
**Chile’s Calichera Seeks Covenant Changes on Dollar Debt**  
Scope: `financial`  
Observation: Pampa Calichera seeks bondholder approval to loosen covenants.  
Cues — topics: bond covenants; holding-company debt · geographies: chile · sectors: chemicals; metals_mining · structural themes: —

### 0638 · 2012-07-27 · raw_row_index 109422
**Zon Generating Enough Cash Flow to Pay Investors Dividends**  
Scope: `financial`  
Observation: Zon says free cash flow supports dividends while cutting debt.  
Cues — topics: dividend policy · geographies: portugal · sectors: media; telecom · structural themes: —

### 0639 · 2012-07-27 · raw_row_index 141590
**Amgen Rises as Profit Tops Estimates on Drug Sales**  
Scope: `financial`  
Observation: Amgen rises as profit beats estimates and 2012 forecast raised.  
Cues — topics: earnings; guidance · geographies: united_states · sectors: pharma_biotech · structural themes: —

### 0640 · 2012-07-31 · raw_row_index 291016
**Rosneft Said to Sell Primorsk Urals Crude to Shell, Vitol**  
Scope: `financial`  
Observation: Rosneft sells four Primorsk Urals cargoes to Shell and Vitol via tender.  
Cues — topics: physical oil trade · geographies: russia · sectors: energy · structural themes: —

### 0641 · 2012-07-31 · raw_row_index 291237
**Microsoft Says It Wants Patent Peace With Google’s Motorola**  
Scope: `financial`  
Observation: Microsoft says it is open to comprehensive patent settlement with Motorola Mobility.  
Cues — topics: patent litigation · geographies: united_states; germany · sectors: technology · structural themes: smartphone patent wars

### 0642 · 2012-07-31 · raw_row_index 290846
**Oil Falls on Speculation Fed to Forgo Stimulus**  
Scope: `financial`  
Observation: Oil falls on speculation the Fed will forgo stimulus after stronger data.  
Cues — topics: commodity prices (oil); monetary policy expectations · geographies: united_states · sectors: energy · structural themes: —

### 0643 · 2012-08-07 · raw_row_index 343760
**Tepco Weighed Using Firearms to Avoid Fukushima Explosion**  
Scope: `financial`  
Observation: Tepco considered firearms to vent Fukushima reactor building (accident inquiry).  
Cues — topics: nuclear accident; corporate crisis management · geographies: japan · sectors: utilities · structural themes: —

### 0644 · 2012-08-07 · raw_row_index 343959
**Mondi Sees Unchanged Prices in Short Term for Uncoated Paper**  
Scope: `financial`  
Observation: Mondi sees flat uncoated-paper prices, rising corrugated prices, growing EM sales.  
Cues — topics: pricing outlook; emerging markets · geographies: south_africa; united_kingdom; europe · sectors: paper_forest_products · structural themes: —

### 0645 · 2012-08-07 · raw_row_index 343949
**Oil at Two-Month High as Equities Gain, Dollar Declines**  
Scope: `financial`  
Observation: Oil at two-month high with equities and weaker dollar; Middle East tension.  
Cues — topics: commodity prices (oil); geopolitical risk · geographies: united_states; middle_east · sectors: energy · structural themes: —

### 0646 · 2012-08-09 · raw_row_index 339196
**NHL Not Prepared to Play Unless New Deal Reached, Bettman Says**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: NHL won't play without new labour deal (sports labour dispute).  
Cues — topics: sports; labour dispute · geographies: united_states; canada · sectors: — · structural themes: —

### 0647 · 2012-08-10 · raw_row_index 89782
**Imperial Oil Imports Help Fuel Record Machinery Imports**  
Scope: `financial`  
Observation: Imperial Oil oil-sands project drives record Canadian machinery imports, a gauge of business investment.  
Cues — topics: business investment; trade data · geographies: canada; south_korea · sectors: energy · structural themes: oil sands development

### 0648 · 2012-08-11 · raw_row_index 62371
**Treasuries’ Slide Is Longest Since February on Economic Views**  
Scope: `financial`  
Observation: Treasuries slide for third week as data dim stimulus prospects; heavy auctions.  
Cues — topics: sovereign bonds; auctions · geographies: united_states · sectors: — · structural themes: —

### 0649 · 2012-08-12 · raw_row_index 295687
**South Korean Brokerages’ April-June Profit Drops 73%, FSS Says**  
Scope: `financial`  
Observation: South Korean brokerages' Q2 profit falls 73% as trading value drops.  
Cues — topics: sector earnings; market activity · geographies: south_korea · sectors: banks (brokerage) · structural themes: —

### 0650 · 2012-08-14 · raw_row_index 328551
**K+S May Raise 2012 Dividend After Selling Nitrogen Unit**  
Scope: `financial`  
Observation: K+S may raise dividend after selling nitrogen unit and beating estimates.  
Cues — topics: dividend; divestiture; earnings · geographies: germany · sectors: chemicals (fertilizers) · structural themes: —

### 0651 · 2012-08-14 · raw_row_index 328399
**Chilean Senate Looks to Cap Interest Rates on Credit Cards**  
Scope: `financial`  
Observation: Chilean Senate seeks to cap credit-card interest rates.  
Cues — topics: consumer credit regulation · geographies: chile · sectors: banks; consumer finance · structural themes: —

### 0652 · 2012-08-14 · raw_row_index 328536
**SBI Global and TATA Motors CP:India Money Markets**  
Scope: `financial`  
Observation: India commercial paper table (automated).  
Cues — topics: money markets data (automated) · geographies: india · sectors: — · structural themes: —

### 0653 · 2012-08-14 · raw_row_index 109336
**Growth in U.S. Slows as Consumers Restrain Spending**  
Scope: `financial`  
Observation: US GDP growth slows to 1.5% as consumers and local governments cut back.  
Cues — topics: gdp data · geographies: united_states · sectors: — · structural themes: —

### 0654 · 2012-08-15 · raw_row_index 297941
**Verizon Commits to Utilize Airwaves Acquired in Cable Deal**  
Scope: `financial`  
Observation: Verizon commits to use spectrum bought from cable firms to win FCC approval.  
Cues — topics: spectrum; regulatory approval · geographies: united_states · sectors: telecom · structural themes: —

### 0655 · 2012-08-16 · raw_row_index 57906
**Hall of Fame Football Coach Donnan Accused in Ponzi Scheme**  
Scope: `financial`  
Observation: Former football coach Donnan accused of running a Ponzi scheme.  
Cues — topics: investment fraud · geographies: united_states · sectors: — · structural themes: —

### 0656 · 2012-08-24 · raw_row_index 305587
**Kansai Electric Needs More Seismic Checks at Mihama, NISA Says**  
Scope: `financial`  
Observation: Regulator orders more seismic checks at Kansai Electric's Mihama and Monju.  
Cues — topics: nuclear safety regulation · geographies: japan · sectors: utilities · structural themes: nuclear policy reassessment

### 0657 · 2012-08-27 · raw_row_index 64808
**Soybeans, Corn May Open Higher on Crop Erosion; Wheat May Fall**  
Scope: `financial`  
Observation: US grain opening calls: soy and corn higher on worsening crop ratings.  
Cues — topics: commodity prices (agriculture); drought · geographies: united_states · sectors: agriculture · structural themes: —

### 0658 · 2012-08-29 · raw_row_index 56294
**D’Ieteren Soars as Bonus Reversal Boosts Belron: Brussels Mover**  
Scope: `financial`  
Observation: D'Ieteren soars on profit beat from bonus reversal at Belron.  
Cues — topics: earnings; stock move · geographies: belgium · sectors: autos (services) · structural themes: —

### 0659 · 2012-09-04 · raw_row_index 211749
**CPG International Seeks $465 Million in Loans for TimberTech**  
Scope: `financial`  
Observation: CPG International seeks $465m loans to fund TimberTech purchase.  
Cues — topics: leveraged loan; acquisition finance · geographies: united_states · sectors: materials (building products) · structural themes: —

### 0660 · 2012-09-04 · raw_row_index 211751
**Wells Fargo Has Biggest Risk Appetite, CreditSight Says**  
Scope: `financial`  
Observation: CreditSights says Wells Fargo has the biggest securities risk appetite among US banks.  
Cues — topics: bank balance sheet risk · geographies: united_states · sectors: banks · structural themes: —

### 0661 · 2012-09-05 · raw_row_index 178985
**Boeing Raises China 20-Year Plane Demand Forecast 5.2%**  
Scope: `financial`  
Observation: Boeing raises 20-year China aircraft demand forecast 5.2%.  
Cues — topics: industry demand forecast · geographies: china; united_states · sectors: aerospace_defense; airlines · structural themes: rising chinese consumer

### 0662 · 2012-09-12 · raw_row_index 267338
**Grammer Jumps Most in Three Months on Order: Frankfurt Mover**  
Scope: `financial`  
Observation: Grammer jumps on Deutsche Bahn order for 46,000 train seats.  
Cues — topics: orders; stock move · geographies: germany · sectors: autos (parts); transport · structural themes: —

### 0663 · 2012-09-12 · raw_row_index 267053
**Certificate of Deposits Reported: India Money Markets**  
Scope: `financial`  
Observation: India certificate-of-deposit table (automated).  
Cues — topics: money markets data (automated) · geographies: india · sectors: banks · structural themes: —

### 0664 · 2012-09-13 · raw_row_index 246851
**Sodic Seeks to Void Land Deal With Solidere, Wants Compensation**  
Scope: `financial`  
Observation: Sodic seeks arbitration to void land deal with Solidere.  
Cues — topics: commercial dispute; real estate · geographies: egypt; lebanon · sectors: real_estate · structural themes: —

### 0665 · 2012-09-13 · raw_row_index 246764
**Ryan Returns From Campaign for Vote He’d Rather Avoid**  
Scope: `non_financial`  
Observation: Ryan returns to Congress for spending vote during campaign.  
Cues — topics: elections; budget politics · geographies: united_states · sectors: — · structural themes: —

### 0666 · 2012-09-13 · raw_row_index 246812
**Top Ten Companies that Skip the Carbon Disclosure Project**  
Scope: `financial`  
Observation: Top companies that skip Carbon Disclosure Project reporting.  
Cues — topics: esg disclosure · geographies: global · sectors: — · structural themes: climate change; esg investing

### 0667 · 2012-09-19 · raw_row_index 2904
**Macmahon Slumps on Project Cost, Profit Forecast: Sydney Mover**  
Scope: `financial`  
Observation: Macmahon slumps 39% after cutting profit forecast on project costs.  
Cues — topics: profit warning · geographies: australia · sectors: construction; metals_mining services · structural themes: —

### 0668 · 2012-09-19 · raw_row_index 3157
**Fed Funds Projected to Open at 0.14% to 0.18%, ICAP Says**  
Scope: `financial`  
Observation: ICAP projects fed funds opening range.  
Cues — topics: money markets · geographies: united_states · sectors: — · structural themes: —

### 0669 · 2012-09-20 · raw_row_index 38300
**Serbia to Add New Measures to Ensure 2013 Gap of 3.5% of GDP**  
Scope: `financial`  
Observation: Serbia to add measures to meet 3.5% 2013 deficit goal; seeks multilateral loans.  
Cues — topics: fiscal consolidation; financing · geographies: serbia · sectors: — · structural themes: fiscal austerity

### 0670 · 2012-09-21 · raw_row_index 2367
**Fed Funds Projected to Open at 0.14% to 0.18%, ICAP Says**  
Scope: `financial`  
Observation: ICAP projects fed funds opening range (near-duplicate of 668, different day).  
Cues — topics: money markets · geographies: united_states · sectors: — · structural themes: —

### 0671 · 2012-09-21 · raw_row_index 2183
**Pena Nieto Says He Wants Mexican Congress to Pass Labor Bill**  
Scope: `financial`  
Observation: Mexico's president-elect backs labour reform easing hiring and firing.  
Cues — topics: labour market reform · geographies: mexico · sectors: — · structural themes: structural reform

### 0672 · 2012-09-26 · raw_row_index 4421
**Ukraine Sovereign Debt Fell 1% in August, Ministry Says**  
Scope: `financial`  
Observation: Ukraine sovereign debt falls 1% in August after VTB repayment.  
Cues — topics: public debt data · geographies: ukraine; russia · sectors: — · structural themes: —

### 0673 · 2012-09-27 · raw_row_index 35334
**Commercial Papers Reported: India Money Market 25-Sep-2012**  
Scope: `financial`  
Observation: India commercial paper table (automated).  
Cues — topics: money markets data (automated) · geographies: india · sectors: — · structural themes: —

### 0674 · 2012-09-27 · raw_row_index 35302
**Euro Weakens to Two-Week Low Versus Dollar After Spain’s Budget**  
Scope: `financial`  
Observation: Euro at two-week low vs dollar after new Spanish budget cuts amid bailout prospect.  
Cues — topics: fx; fiscal austerity · geographies: euro_area; spain · sectors: — · structural themes: euro sovereign debt crisis

### 0675 · 2012-09-28 · raw_row_index 10124
**Friedland’s Ivanplats May Raise Up to $333 Million in IPO**  
Scope: `financial`  
Observation: Ivanplats may raise up to $333m in Toronto IPO to develop African mines.  
Cues — topics: ipo · geographies: canada; africa · sectors: metals_mining · structural themes: —

### 0676 · 2012-09-28 · raw_row_index 10168
**Canadian Dollar Weakens as Stocks Decline on Aversion to Risk**  
Scope: `financial`  
Observation: Canadian dollar weakens on risk aversion over Spain.  
Cues — topics: fx; risk sentiment · geographies: canada; spain · sectors: — · structural themes: euro sovereign debt crisis

### 0677 · 2012-09-29 · raw_row_index 9862
**Samsung Can Seek to Lift Galaxy Tab Sales Ban, Court Says**  
Scope: `financial`  
Observation: Court says Samsung can seek to lift Galaxy Tab US sales ban.  
Cues — topics: patent litigation · geographies: united_states; south_korea · sectors: technology_hardware · structural themes: smartphone patent wars

### 0678 · 2012-10-01 · raw_row_index 122274
**Estonian Doctors Strike as Wage Row Triggers Emigration**  
Scope: `financial`  
Observation: Estonian doctors strike over wages as staff emigrate.  
Cues — topics: labour dispute; public sector wages · geographies: estonia · sectors: healthcare · structural themes: emigration

### 0679 · 2012-10-02 · raw_row_index 338672
**Market Computer Errors Manageable by Industry, Traders Say**  
Scope: `financial`  
Observation: Traders say market computer errors manageable with better testing and oversight.  
Cues — topics: market structure; trading technology · geographies: united_states · sectors: exchanges · structural themes: algorithmic trading risk

### 0680 · 2012-10-03 · raw_row_index 371141
**Foxconn Riot Shows Why Company Towns Often Grow Violent**  
Scope: `financial`  
Observation: Opinion: Foxconn riot shows why company towns turn violent; Chinese labour unrest.  
Cues — topics: labour unrest; manufacturing model · geographies: china; taiwan · sectors: technology_hardware (electronics manufacturing) · structural themes: rising chinese labour costs

### 0681 · 2012-10-03 · raw_row_index 371181
**China’s Slowdown Reverberates as ADB Cuts Forecasts**  
Scope: `financial`  
Observation: China services PMI weakest in a year; ADB cuts Asia growth forecast.  
Cues — topics: pmi; growth forecast · geographies: china; asia; australia · sectors: metals_mining (coal) · structural themes: china slowdown

### 0682 · 2012-10-04 · raw_row_index 374238
**EU Banks, Internet Firms Test Ability to Withstand Cyber Attacks**  
Scope: `financial`  
Observation: EU banks and internet firms run cyber-attack resilience test.  
Cues — topics: cybersecurity · geographies: european_union · sectors: banks; telecom · structural themes: cyber risk

### 0683 · 2012-10-04 · raw_row_index 374161
**Google Reaches Digital-Book Deal With Publishers Group**  
Scope: `financial`  
Observation: Google settles digital-book copyright suit with publishers.  
Cues — topics: copyright settlement · geographies: united_states · sectors: technology; media · structural themes: —

### 0684 · 2012-10-08 · raw_row_index 129740
**Solar Venture Funding Falls to Lowest Since 2008: Mercom**  
Scope: `financial`  
Observation: Solar venture funding falls 81% to lowest since 2008.  
Cues — topics: venture capital; sector funding · geographies: global · sectors: renewable_energy (solar) · structural themes: solar industry consolidation

### 0685 · 2012-10-10 · raw_row_index 146149
**U.S. Files Civil Mortgage Fraud Suit Against Wells Fargo**  
Scope: `financial`  
Observation: US files civil mortgage-fraud suit against Wells Fargo over FHA loans.  
Cues — topics: legal action; mortgage fraud · geographies: united_states · sectors: banks · structural themes: post-crisis litigation

### 0686 · 2012-10-10 · raw_row_index 302266
**Goldman Profit Will Be Biggest Bank Surprise, ISI Says**  
Scope: `financial`  
Observation: ISI expects Goldman to deliver the biggest positive earnings surprise among banks.  
Cues — topics: earnings preview · geographies: united_states · sectors: banks · structural themes: —

### 0687 · 2012-10-11 · raw_row_index 323890
**Concordia Wreckage, Burning Piano, Ceramics: NYC Hot Art**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: NYC art gallery highlights.  
Cues — topics: arts · geographies: united_states · sectors: — · structural themes: —

### 0688 · 2012-10-15 · raw_row_index 81628
**Roth, Shapley Win Nobel Economics Prize for Matching Theory**  
Scope: `financial`  
Observation: Roth and Shapley win Nobel economics prize for matching theory.  
Cues — topics: economics research · geographies: united_states · sectors: — · structural themes: —

### 0689 · 2012-10-16 · raw_row_index 324825
**Egypt Halts Gas Exports Amid Shortage, Plans Fuel-Subsidy Cut**  
Scope: `financial`  
Observation: Egypt halts gas exports amid shortages and plans fuel-subsidy cuts.  
Cues — topics: energy shortages; subsidies · geographies: egypt; jordan; spain · sectors: energy · structural themes: energy subsidy reform

### 0690 · 2012-10-18 · raw_row_index 331934
**Chelsea’s Terry Won’t Appeal Four-Match Racial-Abuse Ban**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: Chelsea's Terry won't appeal racial-abuse ban.  
Cues — topics: sports · geographies: united_kingdom · sectors: — · structural themes: —

### 0691 · 2012-10-19 · raw_row_index 295072
**Wheat Climbs Amid Indications Ukraine to Limit Shipments**  
Scope: `financial`  
Observation: Wheat climbs on signs Ukraine will limit exports and dry US Plains.  
Cues — topics: commodity prices (wheat); export restrictions · geographies: ukraine; united_states · sectors: agriculture · structural themes: —

### 0692 · 2012-10-22 · raw_row_index 56880
**Siemens Exits Solar, Desertec in Green Portfolio Setback**  
Scope: `financial`  
Observation: Siemens exits solar business and Desertec in green-portfolio setback.  
Cues — topics: divestiture; strategy · geographies: germany · sectors: industrials; renewable_energy (solar) · structural themes: solar industry consolidation

### 0693 · 2012-10-23 · raw_row_index 90414
**Serb State Deposits Drop in September, Central Bank Says**  
Scope: `financial`  
Observation: Serbian government deposits at central bank fall to two-year low before Eurobond.  
Cues — topics: public finance; liquidity · geographies: serbia · sectors: — · structural themes: —

### 0694 · 2012-10-24 · raw_row_index 88491
**Aflac Adds U.S. Corporates in Yield Hunt, Shuns Japan Bonds**  
Scope: `financial`  
Observation: Aflac shifts Japanese cash flow to US corporate bonds in yield hunt.  
Cues — topics: insurer asset allocation · geographies: united_states; japan · sectors: insurance · structural themes: low-yield environment

### 0695 · 2012-10-28 · raw_row_index 302178
**Notre Dame Wins Eighth With Victory Over Oklahoma; Rutgers Loses**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: College football results.  
Cues — topics: sports · geographies: united_states · sectors: — · structural themes: —

### 0696 · 2012-10-29 · raw_row_index 326086
**How Not to Campaign During a Depression**  
Scope: `non_financial`  
Observation: History column on 1932 presidential campaign.  
Cues — topics: history; politics · geographies: united_states · sectors: — · structural themes: —

### 0697 · 2012-10-29 · raw_row_index 302133
**CEOs Seeking Global Range Tilts Market to 8,000-Mile Jets**  
Scope: `financial`  
Observation: Honeywell study: corporate jet demand tilts toward large long-range models.  
Cues — topics: industry demand forecast · geographies: global; united_states · sectors: aerospace_defense · structural themes: —

### 0698 · 2012-10-30 · raw_row_index 129311
**Italian Bonds Rise as Debt Sale Meets Maximum Target; Bunds Fall**  
Scope: `financial`  
Observation: Italian bonds rise as auction meets maximum target.  
Cues — topics: sovereign bonds; auction · geographies: italy; spain; germany; euro_area · sectors: — · structural themes: euro sovereign debt crisis

### 0699 · 2012-11-02 · raw_row_index 422581
**South Africa Vehicle Sales Gain at Fastest Pace in Three Months**  
Scope: `financial`  
Observation: South Africa vehicle sales rise 10.5% y/y in October.  
Cues — topics: auto sales data · geographies: south_africa · sectors: autos · structural themes: —

### 0700 · 2012-11-02 · raw_row_index 422362
**Caspian CPC Crude November Exports to Rise 18%, Final Plan Shows**  
Scope: `financial`  
Observation: CPC crude exports to rise 18% in November.  
Cues — topics: oil exports; pipeline loadings · geographies: russia; kazakhstan · sectors: energy · structural themes: —

### 0701 · 2012-11-05 · raw_row_index 418767
**If You Want to Save Greece, Stop Lending It Money**  
Scope: `financial`  
Observation: Opinion: stop lending to Greece; rescue program derailed and economy shrinking.  
Cues — topics: sovereign bailout; opinion · geographies: greece; euro_area · sectors: — · structural themes: euro sovereign debt crisis

### 0702 · 2012-11-06 · raw_row_index 209993
**Romania’s Leu Gains to Month-High After Tighter Funding Extended**  
Scope: `financial`  
Observation: Romanian leu at month-high as central bank extends tighter funding.  
Cues — topics: fx; monetary policy operations · geographies: romania · sectors: — · structural themes: —

### 0703 · 2012-11-07 · raw_row_index 181165
**Asian Stocks Advance as Obama Wins U.S. Presidency**  
Scope: `financial`  
Observation: Asian stocks rise as Obama wins re-election; News Corp, Nissan lift index.  
Cues — topics: equity market move; elections · geographies: asia; united_states · sectors: media; autos · structural themes: —

### 0704 · 2012-11-07 · raw_row_index 181524
**Japanese Bought Net 56 Billion Yen Overseas Debt Last Week**  
Scope: `financial`  
Observation: Japanese investors net buyers of foreign bonds last week (MoF data).  
Cues — topics: portfolio flows · geographies: japan · sectors: — · structural themes: —

### 0705 · 2012-11-08 · raw_row_index 215062
**Metso Plans Biomass Plants in China, India as Europe Scales Back**  
Scope: `financial`  
Observation: Metso plans biomass plants in China and India as Europe scales back support.  
Cues — topics: corporate expansion; clean energy · geographies: finland; china; india; europe · sectors: industrials; renewable_energy · structural themes: energy transition; urbanization

### 0706 · 2012-11-13 · raw_row_index 34025
**Yuan Gains to 19-Year High, Testing Top Band, on Growth Optimism**  
Scope: `financial`  
Observation: Yuan at 19-year high, hits top of band for seventh day on growth optimism.  
Cues — topics: fx · geographies: china · sectors: — · structural themes: renminbi internationalization

### 0707 · 2012-11-14 · raw_row_index 37651
**Putin Backs Russian Pension Revamp Opposed by Finance Ministry**  
Scope: `financial`  
Observation: Putin backs pension revamp opposed by finance ministry and asset managers.  
Cues — topics: pension reform; fiscal · geographies: russia · sectors: asset management · structural themes: pension reform

### 0708 · 2012-11-14 · raw_row_index 37709
**Telekom Austria Rises After Net Income Beats Estimates**  
Scope: `financial`  
Observation: Telekom Austria jumps after Q3 profit beats estimates.  
Cues — topics: earnings; stock move · geographies: austria; mexico · sectors: telecom · structural themes: —

### 0709 · 2012-11-14 · raw_row_index 37642
**Rays’ Price Wins American League Cy Young Award as Top Pitcher**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: David Price wins AL Cy Young Award.  
Cues — topics: sports · geographies: united_states · sectors: — · structural themes: —

### 0710 · 2012-11-16 · raw_row_index 242065
**Rangers Join Flyers in Atlantic City Hockey Benefit After Sandy**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: NHL players hold charity game for Hurricane Sandy victims.  
Cues — topics: sports; charity · geographies: united_states · sectors: — · structural themes: —

### 0711 · 2012-11-19 · raw_row_index 266284
**Treasury Yields Rise From Two-Month Low on Budget Views**  
Scope: `financial`  
Observation: Treasury yields rise from two-month low on hopes the US avoids the fiscal cliff; home sales up.  
Cues — topics: sovereign bonds; fiscal policy · geographies: united_states · sectors: — · structural themes: fiscal cliff

### 0712 · 2012-11-20 · raw_row_index 244806
**Canadian Dollar Falls Versus Most Currencies as Crude Oil Drops**  
Scope: `financial`  
Observation: Canadian dollar falls as crude drops on Middle East cease-fire hopes.  
Cues — topics: fx; oil prices · geographies: canada; middle_east · sectors: energy · structural themes: —

### 0713 · 2012-11-21 · raw_row_index 268660
**Organic Holiday Fare to Face Pesticide Test Purists Call Flawed**  
Scope: `financial`  
Observation: New organic food pesticide-testing rule criticised as too weak.  
Cues — topics: food regulation · geographies: united_states · sectors: agriculture; food_beverage · structural themes: —

### 0714 · 2012-11-23 · raw_row_index 7957
**EU Solvency II Split, HP Probe, CFTC-Pensions: Compliance**  
Scope: `financial`  
Observation: Compliance roundup: EU Solvency II may be applied piecemeal; HP probe; CFTC and pensions.  
Cues — topics: insurance regulation; compliance · geographies: european_union; united_states · sectors: insurance · structural themes: post-crisis financial reform

### 0715 · 2012-11-28 · raw_row_index 273091
**Brazil Beating U.S. in Soybean Exports Is Boon for ALL: Freight**  
Scope: `financial`  
Observation: Brazil poised to overtake US in soybean exports; ALL rail operator benefits.  
Cues — topics: agricultural trade; logistics · geographies: brazil; united_states · sectors: agriculture; transport (rail) · structural themes: —

### 0716 · 2012-11-28 · raw_row_index 273069
**Czechs Won’t Sell Carbon Credits Until February, Lidove Reports**  
Scope: `financial`  
Observation: Czech Republic delays sales of new carbon credits until February.  
Cues — topics: carbon markets · geographies: czech_republic · sectors: energy · structural themes: climate policy

### 0717 · 2012-11-29 · raw_row_index 272858
**Brazil Signals Key Rate to Stay at Minimum for Record Period**  
Scope: `financial`  
Observation: Brazil signals Selic will stay at 7.25% record low for long period.  
Cues — topics: monetary policy decision; forward guidance · geographies: brazil · sectors: — · structural themes: —

### 0718 · 2012-11-29 · raw_row_index 243843
**KBW to Pay Special $2 Dividend Linked to Acquisition by Stifel**  
Scope: `financial`  
Observation: KBW to pay $2 special dividend linked to Stifel acquisition.  
Cues — topics: dividend; m&a · geographies: united_states · sectors: banks (investment banking) · structural themes: —

### 0719 · 2012-11-29 · raw_row_index 243598
**Natural Gas Futures Tumble After Inventories Advance**  
Scope: `financial`  
Observation: US natural gas tumbles after unexpected storage gain.  
Cues — topics: commodity prices (natural gas); inventories · geographies: united_states · sectors: energy · structural themes: —

### 0720 · 2012-11-29 · raw_row_index 243852
**Major League Soccer to Present New York City Stadium Plan**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: MLS presents plan for New York City stadium.  
Cues — topics: sports; local development · geographies: united_states · sectors: — · structural themes: —

### 0721 · 2012-11-30 · raw_row_index 214617
**Slovak Premier Wants SPP Buyer to Accept Tighter Regulation**  
Scope: `financial`  
Observation: Slovak PM wants buyer of SPP stake to accept tighter price regulation.  
Cues — topics: utility regulation; m&a · geographies: slovakia; germany; france; czech_republic · sectors: utilities (gas) · structural themes: —

### 0722 · 2012-12-04 · raw_row_index 8704
**SBA’s Mills Says Small Businesses Eyeing Fiscal Cliff (Audio)**  
Scope: `financial` (v0.1: `out_of_scope`)  
Observation: Audio blurb: SBA head on small businesses and the fiscal cliff; description only.  
Cues — topics: audio blurb · geographies: united_states · sectors: — · structural themes: fiscal cliff

### 0723 · 2012-12-05 · raw_row_index 28441
**Spanish Industrial Output Falls for 14th Month as Slump Deepens**  
Scope: `financial`  
Observation: Spanish industrial output falls for 14th month; unemployment above 25%.  
Cues — topics: industrial production; recession · geographies: spain; euro_area · sectors: — · structural themes: euro sovereign debt crisis

### 0724 · 2012-12-07 · raw_row_index 245259
**Miles Driven Seen as Fair Way to Pay for Highways: Taxes**  
Scope: `financial`  
Observation: Miles-driven tax gains traction as a way to fund highways.  
Cues — topics: tax policy; infrastructure funding · geographies: united_states · sectors: transport · structural themes: —

### 0725 · 2012-12-14 · raw_row_index 427553
**California Carbon Rises to Eight-Week High After Quebec Votes**  
Scope: `financial`  
Observation: California carbon futures at eight-week high after Quebec approves linkage.  
Cues — topics: carbon markets · geographies: united_states; canada · sectors: energy · structural themes: climate policy

### 0726 · 2012-12-18 · raw_row_index 183777
**Newcastle Poised to Sign Remy for $16.2 Million: Soccer Roundup**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: Soccer transfer roundup.  
Cues — topics: sports · geographies: united_kingdom; france · sectors: — · structural themes: —

### 0727 · 2012-12-18 · raw_row_index 183910
**EU Urges Spain to Rein in Pension Costs to Protect Budget**  
Scope: `financial`  
Observation: EU urges Spain to curb pension cost growth.  
Cues — topics: pension reform; fiscal · geographies: spain; european_union · sectors: — · structural themes: ageing population; fiscal austerity

### 0728 · 2012-12-18 · raw_row_index 184059
**Brazil Sees Current Account Gap Widening to Record Next Year**  
Scope: `financial`  
Observation: Brazil central bank forecasts record current-account deficit in 2013.  
Cues — topics: balance of payments · geographies: brazil · sectors: — · structural themes: —

### 0729 · 2012-12-19 · raw_row_index 204708
**Chelsea Will Sell Sturridge to Liverpool in January: Roundup**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: Soccer transfer roundup.  
Cues — topics: sports · geographies: united_kingdom · sectors: — · structural themes: —

### 0730 · 2012-12-19 · raw_row_index 204928
**Gold, Rubber, Wheat Rise; Palm Oil Falls: Commodities at Close**  
Scope: `financial`  
Observation: Commodities-at-close: gold, rubber, wheat up; palm oil down; oil near two-week high.  
Cues — topics: commodity market wrap · geographies: global · sectors: energy; agriculture; metals_mining · structural themes: —

### 0731 · 2012-12-19 · raw_row_index 205159
**Corporate Credit Swaps in U.S. Hold at Lowest in Three Months**  
Scope: `financial`  
Observation: US investment-grade CDS index near three-month low.  
Cues — topics: credit derivatives · geographies: united_states; germany · sectors: — · structural themes: —

### 0732 · 2012-12-19 · raw_row_index 204768
**Icahn Seen Completing First Takeover Since 2010: Real M&A**  
Scope: `financial`  
Observation: Icahn near first full takeover since 2010 with Greenbrier bid (Real M&A).  
Cues — topics: activist investor; takeover · geographies: united_states · sectors: industrials (railcars) · structural themes: —

### 0733 · 2012-12-20 · raw_row_index 182959
**VTB Capital Venture to Invest $2.3 Billion in Road Construction**  
Scope: `financial`  
Observation: VTB Capital venture to invest $2.3bn in St. Petersburg highway (PPP).  
Cues — topics: infrastructure investment; ppp · geographies: russia · sectors: construction; banks · structural themes: —

### 0734 · 2012-12-20 · raw_row_index 183114
**Harvey Pitt Says ICE May Not Want NYSE Stock Business (Audio)**  
Scope: `financial` (v0.1: `out_of_scope`)  
Observation: Audio blurb: Harvey Pitt on ICE and NYSE equities business; description only.  
Cues — topics: audio blurb · geographies: united_states · sectors: exchanges · structural themes: —

### 0735 · 2012-12-24 · raw_row_index 394923
**Radian Advances as Freddie Mac Extends Insurer’s Approval**  
Scope: `financial`  
Observation: Radian rises as Freddie Mac extends approval of its insurance unit.  
Cues — topics: stock move; regulatory approval · geographies: united_states · sectors: insurance (mortgage) · structural themes: —

### 0736 · 2012-12-27 · raw_row_index 185737
**Philippine Peso Touches Five-Week Low on Currency Forward Curbs**  
Scope: `financial`  
Observation: Philippine peso at five-week low after central bank caps currency forwards.  
Cues — topics: fx; macroprudential measures · geographies: philippines · sectors: — · structural themes: capital flows to emerging markets

### 0737 · 2013-01-02 · raw_row_index 297222
**Aquarius Reaches 6-Month High on Metal Pinch: Johannesburg Mover**  
Scope: `financial`  
Observation: Aquarius Platinum at six-month high on expected supply cuts and Zimbabwe asset sale.  
Cues — topics: stock move; supply · geographies: south_africa; zimbabwe · sectors: metals_mining (platinum) · structural themes: —

### 0738 · 2013-01-02 · raw_row_index 296991
**Corn Futures Rise on U.S. Budget Accord; Soybeans Drop**  
Scope: `financial`  
Observation: Corn rises after US budget accord averts fiscal cliff.  
Cues — topics: commodity prices (agriculture); fiscal policy · geographies: united_states · sectors: agriculture · structural themes: fiscal cliff

### 0739 · 2013-01-02 · raw_row_index 297195
**Madison Dearborn Returns Record $3.3 Billion to Clients**  
Scope: `financial`  
Observation: Madison Dearborn returns record $3.3bn to clients as exits benefit from Fed bond buying.  
Cues — topics: private equity distributions · geographies: united_states · sectors: private equity · structural themes: quantitative easing

### 0740 · 2013-01-04 · raw_row_index 331313
**Kazakhstan Suspends Assaubayev’s Bank License on Capital Concern**  
Scope: `financial`  
Observation: Kazakhstan suspends Credit Altyn Bank licence over capital shortfall.  
Cues — topics: bank supervision · geographies: kazakhstan · sectors: banks · structural themes: —

### 0741 · 2013-01-07 · raw_row_index 87972
**Emirates Chief Says 30 More A380s Needed for New Routes**  
Scope: `financial`  
Observation: Emirates says it needs 30 more A380s for new routes.  
Cues — topics: aircraft orders · geographies: uae; europe · sectors: airlines; aerospace_defense · structural themes: —

### 0742 · 2013-01-09 · raw_row_index 67553
**Gardner Denver, Private-Equity Firms Said to Renew Talks**  
Scope: `financial`  
Observation: KKR and Advent renew talks to buy Gardner Denver.  
Cues — topics: private equity; m&a · geographies: united_states · sectors: industrials · structural themes: —

### 0743 · 2013-01-09 · raw_row_index 67584
**AMR Sees ‘Reasonable Possibility’ of Shareholder Value**  
Scope: `financial`  
Observation: Bankrupt AMR says shareholders may get recovery; merger with US Airways considered.  
Cues — topics: bankruptcy; m&a · geographies: united_states · sectors: airlines · structural themes: airline consolidation

### 0744 · 2013-01-15 · raw_row_index 147171
**Spanish Hydro Reserves Fall Last Week; Power Output Rises**  
Scope: `financial`  
Observation: Spanish hydro reserves fall; hydro output rises.  
Cues — topics: power supply data · geographies: spain · sectors: utilities · structural themes: —

### 0745 · 2013-01-15 · raw_row_index 130878
**Morgan Stanley Said to Pare Asia Investment Bank Jobs by 15%**  
Scope: `financial`  
Observation: Morgan Stanley to cut ~15% of Asia investment-banking jobs.  
Cues — topics: job cuts · geographies: asia; united_states · sectors: banks (investment banking) · structural themes: —

### 0746 · 2013-01-17 · raw_row_index 341759
**Iamgold Sees ‘Peak Gold’ Forging $2,500 Price**  
Scope: `financial`  
Observation: Iamgold says 'peak gold' will drive prices to $2,500.  
Cues — topics: commodity price outlook (gold) · geographies: canada; mali; global · sectors: metals_mining (gold) · structural themes: resource depletion

### 0747 · 2013-01-17 · raw_row_index 341346
**Chile Keeps 5% Rate as Inflation Slowdown Defies GDP Growth**  
Scope: `financial`  
Observation: Chile holds rate at 5% as inflation slows despite growth.  
Cues — topics: monetary policy decision · geographies: chile · sectors: — · structural themes: —

### 0748 · 2013-01-18 · raw_row_index 372035
**Templeton Cuts Apple Holdings on Emerging-Markets Phone Strategy**  
Scope: `financial`  
Observation: Templeton cuts Apple holdings over lack of emerging-market phone strategy.  
Cues — topics: fund positioning · geographies: united_states; china; india · sectors: technology_hardware · structural themes: —

### 0749 · 2013-01-18 · raw_row_index 371904
**Russia Responds to U.S. Blacklist With ‘Guantanamo List’**  
Scope: `non_financial`  
Observation: Russia retaliates for US Magnitsky blacklist with its own list.  
Cues — topics: diplomacy; sanctions · geographies: russia; united_states · sectors: — · structural themes: —

### 0750 · 2013-01-22 · raw_row_index 121377
**Booking.com Challenging Parent Priceline in U.S. Travel**  
Scope: `financial`  
Observation: Booking.com launches US advertising push, challenging parent Priceline's brand.  
Cues — topics: corporate strategy; marketing · geographies: netherlands; united_states · sectors: travel (online) · structural themes: —

### 0751 · 2013-01-25 · raw_row_index 125413
**ECB to Give First Indication of Three-Year Loan Repayment**  
Scope: `financial`  
Observation: ECB to give first indication of early LTRO repayments.  
Cues — topics: central bank liquidity · geographies: euro_area · sectors: banks · structural themes: euro sovereign debt crisis

### 0752 · 2013-01-25 · raw_row_index 125435
**London’s West End Beats Hong Kong as Costliest Office Space**  
Scope: `financial`  
Observation: London West End overtakes Hong Kong as costliest office space per worker.  
Cues — topics: commercial real estate costs · geographies: united_kingdom; hong_kong · sectors: real_estate · structural themes: —

### 0753 · 2013-01-28 · raw_row_index 340372
**Wells Fargo Pay Links Mortgage Quality to 5-Day Turnaround**  
Scope: `financial`  
Observation: Wells Fargo ties mortgage-sales pay to quick, complete applications.  
Cues — topics: compensation practices; mortgage lending · geographies: united_states · sectors: banks · structural themes: —

### 0754 · 2013-01-29 · raw_row_index 366290
**St. Petersburg Port Handled 4% Less Cargo Last Year**  
Scope: `financial`  
Observation: St. Petersburg port cargo volume falls 4% in 2012.  
Cues — topics: port traffic data · geographies: russia · sectors: transport (ports) · structural themes: —

### 0755 · 2013-01-30 · raw_row_index 62996
**Indian Refinery Exports Seen Lifting Demand for Biggest Tankers**  
Scope: `financial`  
Observation: Clarkson expects 15% rise in demand for largest product tankers on India exports.  
Cues — topics: freight demand outlook · geographies: india; united_states; middle_east · sectors: shipping; energy · structural themes: —

### 0756 · 2013-02-01 · raw_row_index 334636
**Europe Bank Dollar Funding Costs Drop on U.S. Investor Appetite**  
Scope: `financial`  
Observation: European banks' dollar funding costs fall as US investors return.  
Cues — topics: bank funding; money markets · geographies: euro_area; united_states · sectors: banks · structural themes: euro sovereign debt crisis

### 0757 · 2013-02-05 · raw_row_index 123277
**U.S. Corporate Credit Swaps Decline Before Service-Industry Data**  
Scope: `financial`  
Observation: US investment-grade CDS index declines before services data.  
Cues — topics: credit derivatives · geographies: united_states · sectors: — · structural themes: —

### 0758 · 2013-02-05 · raw_row_index 123523
**Avoid the Envy Trap**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: Career-advice column on avoiding envy.  
Cues — topics: management advice · geographies: — · sectors: — · structural themes: —

### 0759 · 2013-02-05 · raw_row_index 123342
**Bovespa Declines as Petrobras Plunge Outweighs Itau Stock Rally**  
Scope: `financial`  
Observation: Bovespa falls as Petrobras earnings miss outweighs Itau rally.  
Cues — topics: equity market move; earnings · geographies: brazil · sectors: energy; banks · structural themes: —

### 0760 · 2013-02-07 · raw_row_index 370023
**McGraw-Hill Defense Seen as Diversion Against U.S. Fraud Claims**  
Scope: `financial`  
Observation: Analysis: S&P's defence against US mortgage-ratings fraud suit seen as diversion.  
Cues — topics: legal action; credit ratings · geographies: united_states · sectors: financial_services (ratings) · structural themes: post-crisis litigation

### 0761 · 2013-02-07 · raw_row_index 370061
**Higher Oil Taxes Would Lift the Economy**  
Scope: `financial`  
Observation: Editorial argues higher oil taxes would help the US economy and deficit.  
Cues — topics: tax policy; energy policy; opinion · geographies: united_states · sectors: energy · structural themes: —

### 0762 · 2013-02-10 · raw_row_index 65967
**Obama to Propose Spending to Boost Jobs in State of Union**  
Scope: `financial`  
Observation: Obama to propose infrastructure, clean-energy and education spending in State of the Union.  
Cues — topics: fiscal policy; jobs · geographies: united_states · sectors: — · structural themes: —

### 0763 · 2013-02-12 · raw_row_index 325672
**ECB’s Draghi Rebukes Euro Chatter as Inappropriate and Fruitless**  
Scope: `financial`  
Observation: Draghi says politicians' calls for euro intervention are inappropriate.  
Cues — topics: fx; central bank communication · geographies: euro_area · sectors: — · structural themes: currency wars

### 0764 · 2013-02-12 · raw_row_index 325723
**European Carbon Rises to Three-Week High Before Vote on Glut Fix**  
Scope: `financial`  
Observation: EU carbon at three-week high before vote on supply cut.  
Cues — topics: carbon markets; regulation · geographies: european_union · sectors: energy · structural themes: climate policy

### 0765 · 2013-02-13 · raw_row_index 299377
**EU Carbon Rises to Most in Almost Three Weeks on Auction Results**  
Scope: `financial`  
Observation: EU carbon rises on above-market auction results before emissions vote.  
Cues — topics: carbon markets · geographies: european_union · sectors: energy · structural themes: climate policy

### 0766 · 2013-02-13 · raw_row_index 299614
**Portugal’s Problems Resulted From Lack of Discipline, Costa Says**  
Scope: `financial`  
Observation: ECB's Costa says Portugal's problems stem from lack of discipline in monetary union.  
Cues — topics: euro crisis; policy commentary · geographies: portugal; euro_area · sectors: — · structural themes: euro sovereign debt crisis

### 0767 · 2013-02-13 · raw_row_index 299262
**Republican Appropriator Seeks Budget With More Defense**  
Scope: `financial`  
Observation: House appropriations chairman proposes funding with more defense money.  
Cues — topics: federal budget · geographies: united_states · sectors: aerospace_defense · structural themes: —

### 0768 · 2013-02-14 · raw_row_index 304427
**BOJ Will Strengthen Easing Stance, Toyota Asset Says**  
Scope: `financial`  
Observation: Toyota Asset strategist expects BoJ easing to strengthen under new leadership.  
Cues — topics: monetary policy expectations · geographies: japan · sectors: — · structural themes: —

### 0769 · 2013-02-15 · raw_row_index 304206
**J&J Warns of Safety Risk for 7,500 Non-U.S. Hip Implants**  
Scope: `financial`  
Observation: J&J warns doctors outside US to stop using Adept hip implant.  
Cues — topics: product safety; recall · geographies: united_states; united_kingdom · sectors: medical_devices · structural themes: —

### 0770 · 2013-02-15 · raw_row_index 322667
**Abe Election Is Steinhardt Win as WisdomTree ETF Triples**  
Scope: `financial`  
Observation: Abe's election triples assets of WisdomTree's Japan hedged equity ETF.  
Cues — topics: fund flows; etfs · geographies: japan; united_states · sectors: asset management · structural themes: abenomics

### 0771 · 2013-02-16 · raw_row_index 322868
**Ex-HSBC Client Chon Gets Year in Prison for Tax Evasion**  
Scope: `financial`  
Observation: Ex-HSBC client sentenced for tax evasion with offshore accounts.  
Cues — topics: tax evasion; enforcement · geographies: united_states · sectors: banks (private banking) · structural themes: crackdown on offshore tax evasion

### 0772 · 2013-02-16 · raw_row_index 83926
**Brazil’s Santos Port Workers to Strike for 6 Hours, Union Says**  
Scope: `financial`  
Observation: Santos port workers plan strike over government port plans.  
Cues — topics: labour dispute; port policy · geographies: brazil · sectors: transport (ports) · structural themes: —

### 0773 · 2013-02-19 · raw_row_index 58957
**Italian 10-Year Bonds Fall; Yield Rises 3 Basis Points to 4.43%**  
Scope: `financial`  
Observation: Italian 10-year yield rises to 4.43% (brief).  
Cues — topics: sovereign bonds · geographies: italy; spain; euro_area · sectors: — · structural themes: euro sovereign debt crisis

### 0774 · 2013-02-19 · raw_row_index 58978
**Egypt Plans to Pay Foreign Oil Firms Partially in Pounds: Watan**  
Scope: `financial`  
Observation: Egypt plans to pay a quarter of foreign oil-firm arrears in pounds.  
Cues — topics: government arrears; energy · geographies: egypt · sectors: energy · structural themes: —

### 0775 · 2013-02-19 · raw_row_index 58798
**Allergan’s Botox Put Boy on Respirator, Lawyer Tells Jury**  
Scope: `financial`  
Observation: Trial: lawyer says Allergan's Botox put a boy on a respirator.  
Cues — topics: product liability litigation · geographies: united_states · sectors: pharma_biotech · structural themes: —

### 0776 · 2013-02-20 · raw_row_index 87614
**Colombia’s Imports Fell 0.5% in December From Year Earlier**  
Scope: `financial`  
Observation: Colombia December imports fall 0.5%; trade surplus wider than forecast.  
Cues — topics: trade data · geographies: colombia · sectors: — · structural themes: —

### 0777 · 2013-02-21 · raw_row_index 60951
**Citigroup’s Man Goes to the Treasury Department**  
Scope: `financial`  
Observation: Opinion on Jack Lew's Citigroup bonus and Treasury nomination.  
Cues — topics: opinion; government personnel · geographies: united_states · sectors: banks · structural themes: post-crisis bailout unwinding

### 0778 · 2013-02-22 · raw_row_index 294550
**Fuchs to Raise Dividend About 30% After Profit Beat Estimates**  
Scope: `financial`  
Observation: Fuchs Petrolub to raise dividend ~30% after earnings beat.  
Cues — topics: dividend; earnings · geographies: germany · sectors: chemicals (lubricants) · structural themes: —

### 0779 · 2013-02-22 · raw_row_index 61326
**J&J Jury Reaches No Verdict After Fourth Day in Mesh Case**  
Scope: `financial`  
Observation: J&J mesh-implant jury reaches no verdict after four days.  
Cues — topics: product liability litigation · geographies: united_states · sectors: medical_devices · structural themes: —

### 0780 · 2013-02-25 · raw_row_index 296145
**Asia Stocks Rise, Led by Japan Shares, on BOJ Head Report**  
Scope: `financial`  
Observation: Asian stocks rise led by Japan on reports of aggressive BoJ head; HK property tax doubled.  
Cues — topics: equity market move; monetary policy expectations; property tax · geographies: japan; hong_kong · sectors: real_estate; steel · structural themes: abenomics

### 0781 · 2013-02-26 · raw_row_index 295742
**C. Everett Koop, Surgeon General Who Took on Tobacco, Dies at 96**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: Obituary of former US surgeon general C. Everett Koop.  
Cues — topics: obituary; public health · geographies: united_states · sectors: — · structural themes: —

### 0782 · 2013-02-26 · raw_row_index 296020
**Singapore to Raise Property Tax Rates for Luxury Homeowners**  
Scope: `financial`  
Observation: Singapore raises property tax for luxury and investment homes to curb speculation.  
Cues — topics: property tax; housing cooling measures · geographies: singapore · sectors: real_estate · structural themes: asset bubbles

### 0783 · 2013-02-26 · raw_row_index 54751
**Branson’s Virgin Gyms Signs Deal with Tennis Star Robson**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: Virgin Active signs tennis star Laura Robson as ambassador.  
Cues — topics: sports sponsorship · geographies: united_kingdom · sectors: leisure · structural themes: —

### 0784 · 2013-02-26 · raw_row_index 54792
**Canada Stocks Rise as Rally in Gold, Banks Offsets Italy**  
Scope: `financial`  
Observation: Canadian stocks rise on gold miners and banks despite Italy's election stalemate.  
Cues — topics: equity market move; earnings · geographies: canada; italy · sectors: metals_mining (gold); banks · structural themes: euro sovereign debt crisis

### 0785 · 2013-02-28 · raw_row_index 65215
**Bonus Cuts Leave Less Cash for London Luxury-Home Purchases**  
Scope: `financial`  
Observation: Bonus cuts reduce cash purchases of London luxury homes.  
Cues — topics: housing market; banker pay · geographies: united_kingdom · sectors: real_estate; banks · structural themes: —

### 0786 · 2013-03-01 · raw_row_index 417847
**Dollar Index to Rally After Bullish Close: Technical Analysis**  
Scope: `financial`  
Observation: Technical analysis: Dollar Index may rally after bullish monthly close.  
Cues — topics: fx; technical analysis · geographies: united_states · sectors: — · structural themes: —

### 0787 · 2013-03-01 · raw_row_index 418015
**Lockheed F-35 Flights Permitted to Resume, Pentagon Says**  
Scope: `financial`  
Observation: Pentagon lets F-35 flights resume after engine-blade crack review.  
Cues — topics: defense program; operational issue · geographies: united_states · sectors: aerospace_defense · structural themes: —

### 0788 · 2013-03-01 · raw_row_index 417958
**Rio, Mongolia Extend Oyu Tolgoi Funding as Talks Continue**  
Scope: `financial`  
Observation: Rio Tinto's Oyu Tolgoi funding extended while disputes with Mongolia continue.  
Cues — topics: project finance; resource dispute · geographies: mongolia; canada; united_kingdom · sectors: metals_mining (copper) · structural themes: resource nationalism

### 0789 · 2013-03-01 · raw_row_index 418000
**EasyJet to Join FTSE 100 as Founder Stelios’s Ire Falls F**  
Scope: `financial`  
Observation: EasyJet set to join FTSE 100 despite founder's opposition to expansion.  
Cues — topics: index inclusion; shareholder dispute · geographies: united_kingdom · sectors: airlines · structural themes: —

### 0790 · 2013-03-05 · raw_row_index 207987
**Xstrata 2012 Profit Slumps 37% on Costs, Weaker Coal Prices**  
Scope: `financial`  
Observation: Xstrata 2012 profit falls 37% on costs and weaker coal prices ahead of Glencore takeover.  
Cues — topics: earnings; m&a · geographies: switzerland; united_kingdom · sectors: metals_mining · structural themes: —

### 0791 · 2013-03-06 · raw_row_index 422828
**Falklanders Vote 170 Years After Argentina Offer**  
Scope: `non_financial`  
Observation: Falklands referendum; historical records show 1843 Argentine offer.  
Cues — topics: sovereignty dispute; history · geographies: united_kingdom; argentina · sectors: — · structural themes: —

### 0792 · 2013-03-06 · raw_row_index 208010
**Market Opening Seen Capping Yield Rise on Deficit**  
Scope: `financial`  
Observation: Brokerages expect China to cap yield rises via bond-market opening as deficit widens.  
Cues — topics: sovereign bonds; capital market opening · geographies: china · sectors: — · structural themes: renminbi internationalization

### 0793 · 2013-03-08 · raw_row_index 426410
**IBM CEO Says ‘Big Data’ Is Company’s Top Priority This Year**  
Scope: `financial`  
Observation: IBM CEO says big data and analytics are the top priority.  
Cues — topics: corporate strategy · geographies: united_states · sectors: technology (it services) · structural themes: big data

### 0794 · 2013-03-11 · raw_row_index 1955
**Italy’s Grillo Says He Quits If Members Back PD Government**  
Scope: `non_financial`  
Observation: Grillo says he'll quit if his party backs a PD government.  
Cues — topics: politics; government formation · geographies: italy · sectors: — · structural themes: —

### 0795 · 2013-03-12 · raw_row_index 243075
**Ferrari 458 Lets CEO Hit Le Mans Like Steve McQueen**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: Lifestyle feature on driving a Ferrari 458 at Le Mans.  
Cues — topics: lifestyle; autos · geographies: france · sectors: autos · structural themes: —

### 0796 · 2013-03-12 · raw_row_index 243079
**H&M Falls After Nordea Cuts Rating to Sell: Stockholm Mover**  
Scope: `financial`  
Observation: H&M falls after Nordea cuts rating to sell.  
Cues — topics: analyst rating; stock move · geographies: sweden · sectors: retail (apparel) · structural themes: —

### 0797 · 2013-03-12 · raw_row_index 243264
**Shire Buys Premacure for Blindness-Preventing Drug in Infants**  
Scope: `financial`  
Observation: Shire buys Premacure for experimental infant-blindness drug.  
Cues — topics: m&a; drug pipeline · geographies: united_kingdom; sweden · sectors: pharma_biotech · structural themes: —

### 0798 · 2013-03-13 · raw_row_index 243031
**Merging T-Mobile With MetroPCS Wins Approval From U.S.**  
Scope: `financial`  
Observation: US regulators approve T-Mobile USA merger with MetroPCS.  
Cues — topics: m&a; regulatory approval · geographies: united_states; germany · sectors: telecom · structural themes: —

### 0799 · 2013-03-13 · raw_row_index 269617
**White Testimony, Basel Leverage, Money Funds: Compliance**  
Scope: `financial`  
Observation: Compliance roundup: Mary Jo White SEC hearing, Basel leverage ratio, money-fund rules.  
Cues — topics: financial regulation · geographies: united_states; global · sectors: banks; asset management · structural themes: post-crisis financial reform

### 0800 · 2013-03-14 · raw_row_index 275200
**South African Mines May Be Charged Over Acidic Water, Times Says**  
Scope: `financial`  
Observation: South African miners may face charges over acid mine water pollution.  
Cues — topics: environmental liability · geographies: south_africa · sectors: metals_mining · structural themes: environmental liabilities of mining

### 0801 · 2013-03-15 · raw_row_index 275403
**More U.S. Drivers Distracted by Phone Talk Than Europeans**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: Survey: more US drivers use phones while driving than Europeans.  
Cues — topics: public health; road safety · geographies: united_states; europe · sectors: — · structural themes: —

### 0802 · 2013-03-18 · raw_row_index 10699
**What Losing My Job Taught Me About Leading**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: Leadership essay on losing a job.  
Cues — topics: management advice · geographies: united_states · sectors: — · structural themes: —

### 0803 · 2013-03-18 · raw_row_index 11089
**SNB Should Use Negative Rates If Franc Rises, IMF says**  
Scope: `financial`  
Observation: IMF says SNB should use negative rates on excess reserves if franc rises.  
Cues — topics: monetary policy; fx · geographies: switzerland · sectors: — · structural themes: negative interest rates

### 0804 · 2013-03-19 · raw_row_index 29694
**Scene Last Night: Giving Touted at New Manager Awards**  
Scope: `financial`  
Observation: Society report from hedge-fund emerging-manager awards.  
Cues — topics: industry event · geographies: united_states · sectors: hedge_funds · structural themes: —

### 0805 · 2013-03-20 · raw_row_index 5492
**ECB Said Likely to Delay Vote on Emergency Cyprus Bank Lending**  
Scope: `financial`  
Observation: ECB likely to delay vote on emergency liquidity for Cypriot banks pending bailout.  
Cues — topics: central bank liquidity (ELA); bank crisis · geographies: cyprus; euro_area · sectors: banks · structural themes: euro sovereign debt crisis

### 0806 · 2013-03-21 · raw_row_index 5398
**Korean Equities Extend Losses as Cyber Attack Probed**  
Scope: `financial`  
Observation: Korean stocks extend losses after cyberattack shuts bank and broadcaster networks.  
Cues — topics: equity market move; cyber attack · geographies: south_korea · sectors: banks; telecom; media · structural themes: cyber risk

### 0807 · 2013-03-22 · raw_row_index 265893
**Qatar World Cup Organizers Say They Can Host in Summer or Winter**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: Qatar World Cup organisers say they can host in summer or winter.  
Cues — topics: sports · geographies: qatar · sectors: — · structural themes: —

### 0808 · 2013-03-26 · raw_row_index 267628
**Somali Man Admits Aiding Terror Groups, U.S. Says**  
Scope: `non_financial`  
Observation: Somali man admits aiding terror groups.  
Cues — topics: terrorism; justice · geographies: somalia; united_states · sectors: — · structural themes: —

### 0809 · 2013-03-28 · raw_row_index 36073
**Oxbridge Race, Ice-Age Nude, Suede Rocks: London Weekend**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: London weekend arts and leisure picks.  
Cues — topics: arts; leisure · geographies: united_kingdom · sectors: — · structural themes: —

### 0810 · 2013-03-31 · raw_row_index 392042
**Di Canio to Meet With Sunderland After O’Neill Firing, Sky Says**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: Di Canio to meet Sunderland after O'Neill firing.  
Cues — topics: sports · geographies: united_kingdom · sectors: — · structural themes: —

### 0811 · 2013-04-01 · raw_row_index 2443
**VA Probes $42 Million in Awards Questioned by Congress**  
Scope: `financial`  
Observation: VA probes $42m in contract awards structured below disclosure threshold.  
Cues — topics: public procurement; oversight · geographies: united_states · sectors: healthcare · structural themes: —

### 0812 · 2013-04-01 · raw_row_index 2424
**Fortress Hires Goldman Sachs’ Shell to Start Growth Equity Unit**  
Scope: `financial`  
Observation: Fortress hires Goldman's David Shell to start growth-equity unit.  
Cues — topics: asset management hiring; private equity · geographies: united_states · sectors: asset management · structural themes: —

### 0813 · 2013-04-02 · raw_row_index 239212
**Colts Add Receiver Darrius Heyward-Bey as Target for Andrew Luck**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: NFL free-agent signing.  
Cues — topics: sports · geographies: united_states · sectors: — · structural themes: —

### 0814 · 2013-04-02 · raw_row_index 238952
**The Big Risk of Fannie & Freddie's Big Profit**  
Scope: `financial`  
Observation: Opinion: Fannie and Freddie's record profit carries risk of delaying housing-finance reform.  
Cues — topics: housing finance; opinion · geographies: united_states · sectors: housing finance (GSE) · structural themes: housing finance reform

### 0815 · 2013-04-02 · raw_row_index 239387
**Canada Dollar Reaches 5-Week High as China Growth Boosts Demand**  
Scope: `financial`  
Observation: Canadian dollar at five-week high on Chinese growth data.  
Cues — topics: fx; growth data · geographies: canada; china · sectors: — · structural themes: —

### 0816 · 2013-04-03 · raw_row_index 275004
**Zloty Set for Two-Week Low as Europe Woes Eclipse Moody’s Praise**  
Scope: `financial`  
Observation: Zloty heads for two-week low as European worries outweigh Moody's praise.  
Cues — topics: fx; sovereign credit · geographies: poland; euro_area · sectors: — · structural themes: euro sovereign debt crisis

### 0817 · 2013-04-03 · raw_row_index 275014
**Total Buys More North Sea Forties; Surgut Sells Urals Crude**  
Scope: `financial`  
Observation: Total buys North Sea Forties cargoes; Surgut sells Urals via tender.  
Cues — topics: physical oil trade · geographies: united_kingdom; russia; france; china · sectors: energy · structural themes: —

### 0818 · 2013-04-05 · raw_row_index 242480
**Goldman Boosts U.S. Gas Price Forecast After Temperatures Drop**  
Scope: `financial`  
Observation: Goldman raises US natural gas price forecast after cold weather.  
Cues — topics: commodity price forecast (natural gas) · geographies: united_states · sectors: energy · structural themes: —

### 0819 · 2013-04-08 · raw_row_index 7032
**Manila Water Supplies Sufficient Even With El Nino, Mirror Says**  
Scope: `financial`  
Observation: Manila water supply sufficient despite El Nino, providers say.  
Cues — topics: water supply; climate · geographies: philippines · sectors: utilities (water) · structural themes: —

### 0820 · 2013-04-09 · raw_row_index 32341
**Wells Fargo Sells Servicing on Fannie Mae Loans to Walter**  
Scope: `financial`  
Observation: Wells Fargo sells servicing on $12.2bn Fannie reverse mortgages to Walter.  
Cues — topics: asset sale; mortgage servicing · geographies: united_states · sectors: banks · structural themes: —

### 0821 · 2013-04-11 · raw_row_index 423784
**Corn Declines on Improving Global Supply Outlook; Soybeans Drop**  
Scope: `financial`  
Observation: Corn falls on better global supply; soybeans drop as bird flu curbs Chinese feed demand.  
Cues — topics: commodity prices (agriculture) · geographies: united_states; china · sectors: agriculture · structural themes: —

### 0822 · 2013-04-11 · raw_row_index 423574
**Praet Urges Banks to Repair Balance Sheets to Aid Lending**  
Scope: `financial`  
Observation: ECB's Praet urges banks to repair balance sheets to support lending.  
Cues — topics: bank balance sheets; monetary policy transmission · geographies: euro_area · sectors: banks · structural themes: euro sovereign debt crisis

### 0823 · 2013-04-11 · raw_row_index 423501
**Sunderland to Announce New African Jersey Sponsor, Official Says**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: Sunderland to announce new jersey sponsor.  
Cues — topics: sports sponsorship · geographies: united_kingdom · sectors: — · structural themes: —

### 0824 · 2013-04-11 · raw_row_index 423418
**Merkel’s Coalition to Gain Majority in Cyprus Vote, Barthle Says**  
Scope: `financial`  
Observation: Merkel's coalition expected to back Cyprus rescue loans in Bundestag vote.  
Cues — topics: sovereign bailout; politics · geographies: germany; cyprus; euro_area · sectors: — · structural themes: euro sovereign debt crisis

### 0825 · 2013-04-15 · raw_row_index 209415
**Zoomlion Slumps After Forecasting Lower Profit: Hong Kong Mover**  
Scope: `financial`  
Observation: Zoomlion slumps after forecasting up to 80% profit drop.  
Cues — topics: profit warning; stock move · geographies: china; hong_kong · sectors: industrials (construction equipment) · structural themes: china slowdown

### 0826 · 2013-04-15 · raw_row_index 209281
**Nomura Said to Ask Senior Traders El Khoury, Slezack to Leave**  
Scope: `financial`  
Observation: Nomura asks two senior equity traders to leave.  
Cues — topics: job cuts; personnel · geographies: japan; asia · sectors: banks (securities) · structural themes: —

### 0827 · 2013-04-17 · raw_row_index 417582
**Podesta, We Are Golf Tee Off Congress Lobby: D.C. Scene**  
Scope: `non_financial`  
Observation: Washington lobbying social scene report.  
Cues — topics: lobbying; society · geographies: united_states · sectors: — · structural themes: —

### 0828 · 2013-04-17 · raw_row_index 399750
**New York Jet Fuel Hits All-Time Low as Inventories Build**  
Scope: `financial`  
Observation: New York jet fuel hits record low vs futures as inventories build.  
Cues — topics: commodity prices (jet fuel); inventories · geographies: united_states · sectors: energy · structural themes: —

### 0829 · 2013-04-18 · raw_row_index 425092
**Akzo First-Quarter Profit Drops on European Paint Volume**  
Scope: `financial`  
Observation: Akzo Nobel Q1 profit drops on weak European paint volumes; more cost cuts.  
Cues — topics: earnings; cost cutting · geographies: netherlands; europe · sectors: chemicals · structural themes: —

### 0830 · 2013-04-18 · raw_row_index 425234
**NextEra Downsizes California Solar Project From World’s Largest**  
Scope: `financial`  
Observation: NextEra downsizes Blythe solar project to less than half its planned size.  
Cues — topics: project scaling; renewable investment · geographies: united_states · sectors: utilities; renewable_energy (solar) · structural themes: —

### 0831 · 2013-04-19 · raw_row_index 390538
**Safeway’s Blackhawk Rises After Raising $230 Million in IPO**  
Scope: `financial`  
Observation: Safeway's Blackhawk rises after $230m IPO priced above range.  
Cues — topics: ipo · geographies: united_states · sectors: financial_services (payments) · structural themes: —

### 0832 · 2013-04-22 · raw_row_index 180430
**Ivory Coast Sets Minimum Investment Level for Prospect Licenses**  
Scope: `financial`  
Observation: Ivory Coast sets minimum investment for mining exploration licences.  
Cues — topics: mining regulation · geographies: ivory_coast · sectors: metals_mining · structural themes: —

### 0833 · 2013-04-23 · raw_row_index 180312
**Forint Heads for Longest Slide Since January Before Rate Meeting**  
Scope: `financial`  
Observation: Forint heads for longest slide since January before expected ninth rate cut.  
Cues — topics: fx; monetary policy expectations · geographies: hungary · sectors: — · structural themes: —

### 0834 · 2013-04-23 · raw_row_index 213463
**Baucus's Retirement Could Help Democrats**  
Scope: `non_financial`  
Observation: Analysis: Baucus retirement could help Democrats.  
Cues — topics: politics · geographies: united_states · sectors: — · structural themes: —

### 0835 · 2013-04-23 · raw_row_index 213253
**Salesforce Unveils Software for Marketing on Facebook, Twitter**  
Scope: `financial`  
Observation: Salesforce unveils social-media marketing software.  
Cues — topics: product launch · geographies: united_states · sectors: software · structural themes: —

### 0836 · 2013-04-24 · raw_row_index 213152
**Philippine Stock Trading Drops as Valuations Surge to Record**  
Scope: `financial`  
Observation: Philippine stock trading drops as valuations hit record.  
Cues — topics: equity valuations; liquidity · geographies: philippines · sectors: — · structural themes: —

### 0837 · 2013-04-24 · raw_row_index 217006
**Slovenia Companies Avoid Banks in Test of Investor Debt Appetite**  
Scope: `financial`  
Observation: Slovenian companies sell commercial paper as banks choke on bad loans.  
Cues — topics: corporate funding; bank distress · geographies: slovenia; euro_area · sectors: banks; retail; energy · structural themes: euro sovereign debt crisis

### 0838 · 2013-04-30 · raw_row_index 9637
**Nuance Plunges After Profit, Sales Miss Estimates**  
Scope: `financial`  
Observation: Nuance plunges 18% after profit and sales miss.  
Cues — topics: earnings miss; stock move · geographies: united_states · sectors: software · structural themes: —

### 0839 · 2013-04-30 · raw_row_index 9435
**Euro Lessons Unlearned as Blunders Mar Cyprus Rescue**  
Scope: `financial`  
Observation: Analysis: blunders in the Cyprus rescue show euro lessons unlearned.  
Cues — topics: bank resolution; bailout · geographies: cyprus; greece; euro_area · sectors: banks · structural themes: euro sovereign debt crisis

### 0840 · 2013-05-02 · raw_row_index 321104
**Sanofi First-Quarter Profit Plunges 34%, Hurt by Generics**  
Scope: `financial`  
Observation: Sanofi Q1 profit falls 34% on US generic competition.  
Cues — topics: earnings; generic competition · geographies: france; united_states · sectors: pharma_biotech · structural themes: patent cliff

### 0841 · 2013-05-03 · raw_row_index 304807
**RBS Leaders Push Share Sale Amid Unexpected Profit Drop**  
Scope: `financial`  
Observation: RBS says government may start selling its 81% stake next year despite profit drop.  
Cues — topics: earnings; privatization of bailed-out bank · geographies: united_kingdom · sectors: banks · structural themes: post-crisis bailout unwinding

### 0842 · 2013-05-05 · raw_row_index 416894
**NHL Stanley Cup Playoffs First-Round Schedule, Results**  
Scope: `out_of_scope`  
Observation: NHL playoff schedule template with no results in text.  
Cues — topics: schedule template · geographies: united_states · sectors: — · structural themes: —

### 0843 · 2013-05-07 · raw_row_index 66113
**China Said to Tighten Approvals for Local Government Bond Sales**  
Scope: `financial`  
Observation: China tightens approvals for bond sales by indebted local-government financing vehicles.  
Cues — topics: local government debt; bond issuance regulation · geographies: china · sectors: — · structural themes: local government debt

### 0844 · 2013-05-07 · raw_row_index 66063
**Einhorn Says Gains From Bet Against Yen Cushion Gold’s Decline**  
Scope: `financial`  
Observation: Einhorn says short-yen gains cushioned gold losses.  
Cues — topics: hedge fund performance; fx; gold · geographies: united_states; japan · sectors: hedge_funds · structural themes: abenomics

### 0845 · 2013-05-07 · raw_row_index 66287
**IMF Won’t Discuss New Loan With Serbia in May, Lissovolik Says**  
Scope: `financial`  
Observation: IMF won't discuss a new loan with Serbia in May; Article IV review.  
Cues — topics: imf program · geographies: serbia · sectors: — · structural themes: —

### 0846 · 2013-05-08 · raw_row_index 89110
**Cameroon Average Cocoa Farmgate Price Drops 0.2% in Wk to May 7**  
Scope: `financial`  
Observation: Cameroon cocoa farmgate price table.  
Cues — topics: agricultural prices · geographies: cameroon · sectors: agriculture · structural themes: —

### 0847 · 2013-05-08 · raw_row_index 89105
**Europe-U.S. Gasoline Cargoes Seen Surging in Broker Survey**  
Scope: `financial`  
Observation: Broker survey shows surge in Europe-US gasoline tanker bookings.  
Cues — topics: commodity trade flows; freight · geographies: europe; united_states · sectors: energy; shipping · structural themes: —

### 0848 · 2013-05-09 · raw_row_index 62102
**Feds Want to Spy on Tomorrow’s Technology**  
Scope: `non_financial`  
Observation: Opinion on FBI wanting wiretap capability built into new tech.  
Cues — topics: surveillance; privacy policy · geographies: united_states · sectors: technology · structural themes: —

### 0849 · 2013-05-09 · raw_row_index 62291
**Treasuries Extend Gains as 30-Year Auction Yield Below Forecast**  
Scope: `financial`  
Observation: Treasuries extend gains after 30-year auction yields below forecast.  
Cues — topics: sovereign bonds; auction · geographies: united_states · sectors: — · structural themes: —

### 0850 · 2013-05-09 · raw_row_index 62313
**Baseball Says Umpires’ Error on Home-Run Call Won’t Change Score**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: MLB says umpire error won't change score.  
Cues — topics: sports · geographies: united_states · sectors: — · structural themes: —

### 0851 · 2013-05-10 · raw_row_index 370696
**N.Z. Exporters Defy Record Kiwi as Wheeler Intervenes: Economy**  
Scope: `financial`  
Observation: Record kiwi prompts RBNZ's first confirmed FX intervention in six years; exporters adapt.  
Cues — topics: fx intervention; exporters · geographies: new_zealand · sectors: agriculture (exports) · structural themes: —

### 0852 · 2013-05-10 · raw_row_index 370774
**Galaxy Entertainment Added to Hang Seng Index, Esprit Removed**  
Scope: `financial`  
Observation: Galaxy Entertainment added to Hang Seng Index, Esprit removed.  
Cues — topics: index changes · geographies: hong_kong; macau · sectors: gaming; retail · structural themes: —

### 0853 · 2013-05-10 · raw_row_index 370960
**Manchester United Fans Can’t Buy Seats to Ferguson’s Final Match**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: West Brom blocks Manchester United fans' tickets for Ferguson's final game.  
Cues — topics: sports · geographies: united_kingdom · sectors: — · structural themes: —

### 0854 · 2013-05-13 · raw_row_index 156701
**EU Leaders to Seek Household, Industry Energy-Cost Study**  
Scope: `financial`  
Observation: EU leaders to commission study of energy costs for households and industry.  
Cues — topics: energy prices policy · geographies: european_union · sectors: energy; utilities · structural themes: energy competitiveness

### 0855 · 2013-05-15 · raw_row_index 125114
**IRS Scandal Rooted in Money, Power and Washington**  
Scope: `non_financial`  
Observation: Opinion on IRS targeting scandal and political nonprofit rules.  
Cues — topics: politics; tax administration · geographies: united_states · sectors: — · structural themes: —

### 0856 · 2013-05-17 · raw_row_index 375074
**California City Bond Defaults Are Unlikely, Study Says**  
Scope: `financial`  
Observation: Study says California city bond defaults are unlikely.  
Cues — topics: municipal credit · geographies: united_states · sectors: public finance · structural themes: municipal fiscal stress

### 0857 · 2013-05-17 · raw_row_index 375194
**Borealis Considering Import of U.S. Ethane in Ineos-Style Move**  
Scope: `financial`  
Observation: Borealis may import cheap US ethane for its crackers.  
Cues — topics: feedstock sourcing; shale gas · geographies: austria; uae; united_states; europe · sectors: chemicals · structural themes: us shale gas revolution

### 0858 · 2013-05-17 · raw_row_index 375166
**Kansas City Southern on Track for Takeover: Real M&A**  
Scope: `financial`  
Observation: Kansas City Southern seen as takeover target thanks to Mexico rail growth (Real M&A).  
Cues — topics: m&a speculation; valuation · geographies: united_states; mexico · sectors: transport (rail) · structural themes: —

### 0859 · 2013-05-17 · raw_row_index 375147
**Europe’s Welfare States Can Teach U.S. How to Be Pro-Market**  
Scope: `financial`  
Observation: Opinion: European welfare states show how to be pro-market.  
Cues — topics: fiscal policy; welfare state; opinion · geographies: united_states; europe · sectors: — · structural themes: —

### 0860 · 2013-05-20 · raw_row_index 344899
**Indian Stocks Retreat From Two-Year High on Valuation Concern**  
Scope: `financial`  
Observation: Indian stocks retreat from two-year high on valuation concerns despite foreign inflows.  
Cues — topics: equity market move; valuations · geographies: india · sectors: — · structural themes: —

### 0861 · 2013-05-21 · raw_row_index 364741
**Ghana May Hold Key Rate as Inflation Climbs to Three-Year High**  
Scope: `financial`  
Observation: Ghana expected to hold rate at 15% as inflation hits three-year high.  
Cues — topics: monetary policy expectations; inflation · geographies: ghana · sectors: — · structural themes: —

### 0862 · 2013-05-22 · raw_row_index 152736
**Fed Funds Projected to Open at 0.12% to 0.14%, ICAP Says**  
Scope: `financial`  
Observation: ICAP projects fed funds opening range.  
Cues — topics: money markets · geographies: united_states · sectors: — · structural themes: —

### 0863 · 2013-05-24 · raw_row_index 131855
**Romanian Utility Awards Water Upgrade Contract to Builder Coral**  
Scope: `financial`  
Observation: Romanian water utility awards 39m-lei treatment-plant contract to Coral.  
Cues — topics: public procurement · geographies: romania · sectors: utilities (water); construction · structural themes: —

### 0864 · 2013-05-25 · raw_row_index 146540
**Maryland to Meet North Carolina in NCAA Women’s Lacrosse Final**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: NCAA women's lacrosse semifinals.  
Cues — topics: sports · geographies: united_states · sectors: — · structural themes: —

### 0865 · 2013-05-26 · raw_row_index 366675
**U.K. House Prices Rise Most in Six Years on London Demand Surge**  
Scope: `financial`  
Observation: UK house prices rise most in six years on London demand.  
Cues — topics: housing market data · geographies: united_kingdom · sectors: real_estate · structural themes: —

### 0866 · 2013-05-28 · raw_row_index 373634
**Mexican Bonds Slump on Reduced Economic Prospects; Peso Declines**  
Scope: `financial`  
Observation: Mexican bonds slump on Fed tapering speculation; peso declines.  
Cues — topics: sovereign bonds; fed tapering · geographies: mexico; united_states · sectors: — · structural themes: fed tapering

### 0867 · 2013-05-29 · raw_row_index 332731
**Sharp Completes 84-Megawatt Solar Station in Thailand for NED**  
Scope: `financial`  
Observation: Sharp completes 84MW solar station in Thailand.  
Cues — topics: project completion · geographies: japan; thailand · sectors: renewable_energy (solar) · structural themes: energy transition

### 0868 · 2013-05-29 · raw_row_index 373549
**Siemens Lending Division Poised to Meet Target Early on Asia**  
Scope: `financial`  
Observation: Siemens Financial Services on track to meet target early on Asian infrastructure demand.  
Cues — topics: project finance; corporate lending · geographies: germany; asia · sectors: financial_services; industrials · structural themes: —

### 0869 · 2013-05-31 · raw_row_index 55202
**Obama Says Next NATO Summit to Focus on Postwar Afghanistan**  
Scope: `non_financial`  
Observation: Obama says next NATO summit to focus on postwar Afghanistan.  
Cues — topics: geopolitics; defense · geographies: united_states; afghanistan · sectors: — · structural themes: —

### 0870 · 2013-06-02 · raw_row_index 147080
**Labour Suspends Peers Accused of Breaching U.K. Parliament Rules**  
Scope: `non_financial`  
Observation: Labour suspends peers accused of cash-for-influence.  
Cues — topics: political ethics · geographies: united_kingdom · sectors: — · structural themes: —

### 0871 · 2013-06-03 · raw_row_index 131430
**GSW Chief Boosts Acquisition Plan on Berlin Home Boom Hopes**  
Scope: `financial`  
Observation: GSW plans to buy up to 7,000 Berlin apartments on housing boom.  
Cues — topics: real estate acquisitions · geographies: germany · sectors: real_estate · structural themes: —

### 0872 · 2013-06-04 · raw_row_index 128988
**Neuberger Berman’s Dyal Buys 20% Stake in Capstone**  
Scope: `financial`  
Observation: Neuberger Berman's Dyal buys 20% stake in hedge fund Capstone for $60m.  
Cues — topics: gp stake investment · geographies: united_states · sectors: hedge_funds; asset management · structural themes: —

### 0873 · 2013-06-06 · raw_row_index 363168
**Kasparov Flees Russia on Detention Fears Amid Putin Crackdown**  
Scope: `non_financial`  
Observation: Kasparov leaves Russia citing fear of detention.  
Cues — topics: politics; dissent · geographies: russia · sectors: — · structural themes: —

### 0874 · 2013-06-08 · raw_row_index 369542
**England Routs Argentina in Rugby Test; All Blacks Beat France**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: Rugby test results.  
Cues — topics: sports · geographies: argentina; united_kingdom; new_zealand; france · sectors: — · structural themes: —

### 0875 · 2013-06-11 · raw_row_index 59883
**Canacol Rallies as Drilling Begins at Shared Well: Bogota Mover**  
Scope: `financial`  
Observation: Canacol rallies after starting shale oil well shared with ConocoPhillips.  
Cues — topics: stock move; exploration · geographies: colombia; canada · sectors: energy · structural themes: —

### 0876 · 2013-06-12 · raw_row_index 60041
**Turkish Police Retake Square Amid Clashes**  
Scope: `non_financial`  
Observation: Turkish police retake Taksim Square amid protests.  
Cues — topics: protests · geographies: turkey · sectors: — · structural themes: —

### 0877 · 2013-06-12 · raw_row_index 293005
**Budget Deficit in U.S. Widened in May as Spending Increases 10%**  
Scope: `financial`  
Observation: US budget deficit widens in May on 10% spending rise.  
Cues — topics: fiscal data · geographies: united_states · sectors: — · structural themes: —

### 0878 · 2013-06-17 · raw_row_index 90307
**Huaan’s China Gold ETF Seeks $400 Million After Bullion Slumps**  
Scope: `financial`  
Observation: Huaan seeks $400m for one of China's first gold ETFs after price slump.  
Cues — topics: fund launch; gold demand · geographies: china · sectors: asset management; metals_mining (gold) · structural themes: —

### 0879 · 2013-06-17 · raw_row_index 90224
**Sri Lanka’s May Tourist Arrivals: By Country**  
Scope: `financial`  
Observation: Sri Lanka May tourist arrivals up 21.8% (table).  
Cues — topics: tourism data · geographies: sri_lanka · sectors: tourism · structural themes: —

### 0880 · 2013-06-17 · raw_row_index 90331
**Supreme Court Must Remember What Deference Means**  
Scope: `non_financial`  
Observation: Opinion on Supreme Court deference in race and marriage cases.  
Cues — topics: law; opinion · geographies: united_states · sectors: — · structural themes: —

### 0881 · 2013-06-18 · raw_row_index 64189
**EU Leaders to Affirm Bank Union Strategy to Break Crisis Cycle**  
Scope: `financial`  
Observation: EU leaders to affirm banking-union strategy to break bank-sovereign loop.  
Cues — topics: banking union; euro governance · geographies: euro_area; germany · sectors: banks · structural themes: euro sovereign debt crisis; banking union

### 0882 · 2013-06-18 · raw_row_index 90095
**IRS Couldn’t Handle Political Cases Quickly, Manager Says**  
Scope: `non_financial`  
Observation: IRS manager tells investigators political cases couldn't be handled quickly.  
Cues — topics: politics; tax administration · geographies: united_states · sectors: — · structural themes: —

### 0883 · 2013-06-18 · raw_row_index 64183
**French Schools Show Pitfalls for U.S. Common Core**  
Scope: `non_financial`  
Observation: Opinion on French exams and US Common Core.  
Cues — topics: education · geographies: france; united_states · sectors: — · structural themes: —

### 0884 · 2013-06-19 · raw_row_index 86923
**Formosa Said to Buy July Naphtha at Discount to Japan Prices**  
Scope: `financial`  
Observation: Formosa Petrochemical buys July naphtha at discount to Japan prices.  
Cues — topics: physical commodity trade · geographies: taiwan; japan · sectors: energy; chemicals · structural themes: —

### 0885 · 2013-06-19 · raw_row_index 86746
**Vietnam Leader in China Seeks Export Gains Amid Sea Tension**  
Scope: `financial`  
Observation: Vietnam's president visits China seeking export gains amid sea dispute.  
Cues — topics: trade relations; geopolitics · geographies: vietnam; china · sectors: — · structural themes: —

### 0886 · 2013-06-21 · raw_row_index 81353
**China Fuel Oil Imports Climb to Five-Year High on Iran Supplies**  
Scope: `financial`  
Observation: China fuel oil imports at five-year high on Iranian supplies.  
Cues — topics: commodity trade (fuel oil); sanctions context · geographies: china; iran · sectors: energy · structural themes: —

### 0887 · 2013-06-26 · raw_row_index 85795
**Treasuries Extend Gains After U.S. Growth Slower Than Estimated**  
Scope: `financial`  
Observation: Treasuries extend gains after Q1 GDP revised lower (headline-only brief).  
Cues — topics: sovereign bonds; gdp revision · geographies: united_states · sectors: — · structural themes: —

### 0888 · 2013-06-27 · raw_row_index 62521
**Russia Scales Down Asset Sales as Medvedev Bemonas Delays**  
Scope: `financial`  
Observation: Russia scales down privatization revenue plan as Medvedev criticises delays.  
Cues — topics: privatization; fiscal revenue · geographies: russia · sectors: — · structural themes: —

### 0889 · 2013-06-27 · raw_row_index 62604
**Cyprus to Swap 1 Billion Euros of Bonds to Meet Aid Conditions**  
Scope: `financial`  
Observation: Cyprus offers to swap EUR1bn of bonds to meet bailout conditions.  
Cues — topics: sovereign debt exchange; bailout · geographies: cyprus; euro_area · sectors: — · structural themes: euro sovereign debt crisis

### 0890 · 2013-06-27 · raw_row_index 62463
**Ranieri’s Shellpoint Sells Restructured Mortgage-Bond Deal**  
Scope: `financial`  
Observation: Ranieri's Shellpoint sells restructured non-agency mortgage-bond deal.  
Cues — topics: securitization (non-agency RMBS) · geographies: united_states · sectors: banks (mortgage) · structural themes: private-label securitization revival

### 0891 · 2013-06-28 · raw_row_index 62541
**Mocking Germans Adds Irish Insult to Banking Injury**  
Scope: `financial`  
Observation: Leaked Anglo Irish tapes mocking Germans undermine Irish bid for bank-debt relief.  
Cues — topics: bank rescue costs; politics · geographies: ireland; germany; euro_area · sectors: banks · structural themes: euro sovereign debt crisis

### 0892 · 2013-07-01 · raw_row_index 392634
**Onyx Seeks Suitors After Rejecting $120-a-Share Amgen Bid**  
Scope: `financial`  
Observation: Onyx seeks other suitors after rejecting Amgen's $120/share bid.  
Cues — topics: m&a; hostile bid · geographies: united_states · sectors: pharma_biotech · structural themes: —

### 0893 · 2013-07-03 · raw_row_index 177347
**Terra Firma’s Deutsche Annington Postpones $1.4 Billion IPO**  
Scope: `financial`  
Observation: Deutsche Annington postpones $1.4bn IPO citing market conditions.  
Cues — topics: ipo postponed · geographies: germany; united_kingdom · sectors: real_estate · structural themes: —

### 0894 · 2013-07-08 · raw_row_index 393459
**Tropical Storm May Form in Atlantic Within Two Days, U.S. Says**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: Tropical storm may form in the Atlantic.  
Cues — topics: weather · geographies: atlantic · sectors: — · structural themes: —

### 0895 · 2013-07-09 · raw_row_index 420165
**Dodgers’ Kemp Back on Disabled List Due to Shoulder Inflammation**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: Dodgers' Kemp back on disabled list.  
Cues — topics: sports · geographies: united_states · sectors: — · structural themes: —

### 0896 · 2013-07-10 · raw_row_index 6216
**Brazil Raises Rate to 8.5% as Inflation Undermines Growth**  
Scope: `financial`  
Observation: Brazil raises Selic to 8.5% as inflation undermines growth.  
Cues — topics: monetary policy decision; inflation · geographies: brazil · sectors: — · structural themes: —

### 0897 · 2013-07-11 · raw_row_index 31346
**McGraw Hill Financial Names Peterson CEO, Succeeding McGraw**  
Scope: `financial`  
Observation: McGraw Hill Financial names Douglas Peterson CEO.  
Cues — topics: leadership change · geographies: united_states · sectors: financial_services (ratings) · structural themes: —

### 0898 · 2013-07-12 · raw_row_index 265206
**Renault First-Half Vehicle Sales Fall 1.9% on Europe Drop**  
Scope: `financial`  
Observation: Renault first-half sales fall 1.9% on European market contraction.  
Cues — topics: sales data · geographies: france; europe · sectors: autos · structural themes: —

### 0899 · 2013-07-12 · raw_row_index 264970
**BlackBerry Said to Prepare for Departures as Goals Set**  
Scope: `financial`  
Observation: BlackBerry prepares for executive departures as retention bonuses expire.  
Cues — topics: management turnover; restructuring · geographies: canada · sectors: technology_hardware · structural themes: —

### 0900 · 2013-07-15 · raw_row_index 268725
**Transparency Suffers as State Department Fails to Report**  
Scope: `non_financial`  
Observation: State Department fails to report travel costs (transparency).  
Cues — topics: government transparency · geographies: united_states · sectors: — · structural themes: —

### 0901 · 2013-07-15 · raw_row_index 269060
**AT&T Bid for Leap Seen Winning Approval of U.S. Agencies**  
Scope: `financial`  
Observation: AT&T's $1.2bn Leap Wireless deal seen winning approval with spectrum divestitures.  
Cues — topics: m&a; antitrust review · geographies: united_states · sectors: telecom · structural themes: —

### 0902 · 2013-07-16 · raw_row_index 28964
**How to Make Voting Easy, Efficient and Fair**  
Scope: `non_financial`  
Observation: Editorial on making voting easier.  
Cues — topics: elections; voting · geographies: united_states · sectors: — · structural themes: —

### 0903 · 2013-07-17 · raw_row_index 8011
**Iluka Says 2013 Zircon Sales to Top Production on China Demand**  
Scope: `financial`  
Observation: Iluka expects zircon sales to exceed production on China demand.  
Cues — topics: commodity demand; sales outlook · geographies: australia; china · sectors: metals_mining · structural themes: —

### 0904 · 2013-07-22 · raw_row_index 241797
**Cerberus Buys German Shopping-Mall Portfolio From Wells Fargo**  
Scope: `financial`  
Observation: Cerberus buys German mall portfolio from Wells Fargo.  
Cues — topics: real estate transaction; private equity · geographies: germany; united_states · sectors: real_estate · structural themes: —

### 0905 · 2013-07-22 · raw_row_index 241703
**Bull Market Confirmed Through 2013 by 23 Years of Rallies**  
Scope: `financial`  
Observation: Broad rally signals S&P 500 bull market to last through 2013.  
Cues — topics: equity market outlook; breadth · geographies: united_states · sectors: — · structural themes: —

### 0906 · 2013-07-24 · raw_row_index 273496
**Telefonica Czech Says Second-Quarter Oibda Fell on Lower Spend**  
Scope: `financial`  
Observation: Telefonica Czech Q2 OIBDA falls on termination rates and price pressure.  
Cues — topics: earnings · geographies: czech_republic · sectors: telecom · structural themes: —

### 0907 · 2013-07-26 · raw_row_index 3281
**Consumer Sentiment in U.S. Increases to Six-Year High July**  
Scope: `financial`  
Observation: US consumer sentiment rises to six-year high in July.  
Cues — topics: consumer confidence · geographies: united_states · sectors: — · structural themes: —

### 0908 · 2013-07-26 · raw_row_index 3505
**Christie Denounces Political Shift Toward Libertarianism**  
Scope: `non_financial`  
Observation: Christie attacks libertarian strain in Republican party.  
Cues — topics: politics · geographies: united_states · sectors: — · structural themes: —

### 0909 · 2013-07-30 · raw_row_index 397799
**Man. United Eyes Modric After Missing Out on Targets: Roundup**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: Soccer transfer roundup.  
Cues — topics: sports · geographies: united_kingdom; spain · sectors: — · structural themes: —

### 0910 · 2013-07-30 · raw_row_index 397408
**UBS Posts Higher Net, Plans to Buy Back Fund From SNB**  
Scope: `financial`  
Observation: UBS profit rises; plans to buy back SNB stabilisation fund holding its toxic assets.  
Cues — topics: earnings; bailout exit · geographies: switzerland · sectors: banks · structural themes: post-crisis bailout unwinding

### 0911 · 2013-07-31 · raw_row_index 418319
**JSW Steel Turns to Loss After One-Time Charge on Dollar Debt**  
Scope: `financial`  
Observation: JSW Steel swings to loss on charge for dollar debt as rupee falls.  
Cues — topics: earnings; fx losses · geographies: india · sectors: steel · structural themes: —

### 0912 · 2013-07-31 · raw_row_index 418321
**Delta CEO Seeks More Flights to Close-In Tokyo Airport**  
Scope: `financial`  
Observation: Delta CEO seeks more Haneda slots, criticising favouritism to Japanese carriers.  
Cues — topics: aviation regulation; market access · geographies: united_states; japan · sectors: airlines · structural themes: —

### 0913 · 2013-08-01 · raw_row_index 230160
**Kevin Landry, Former CEO of TA Associates, Dies of Cancer at 69**  
Scope: `financial`  
Observation: Obituary of TA Associates' former CEO Kevin Landry.  
Cues — topics: obituary; private equity industry · geographies: united_states · sectors: private equity · structural themes: —

### 0914 · 2013-08-02 · raw_row_index 230226
**Li Ka-Shing Goes Shopping in Europe as H.K. Sales Slump**  
Scope: `financial`  
Observation: Li Ka-shing to expand European telecoms as Hong Kong property sales slump.  
Cues — topics: corporate strategy; m&a · geographies: hong_kong; europe · sectors: telecom; real_estate · structural themes: —

### 0915 · 2013-08-02 · raw_row_index 24715
**Baum's Views on Money**  
Scope: `financial`  
Observation: Reading-list column on Fed chair candidates Summers and Yellen.  
Cues — topics: central bank leadership · geographies: united_states · sectors: — · structural themes: —

### 0916 · 2013-08-05 · raw_row_index 41640
**Alacer Sees Gold Output Falling in Australia as It Exits**  
Scope: `financial`  
Observation: Alacer expects Australian gold output to fall as miners mothball mines.  
Cues — topics: mining supply; gold prices · geographies: australia; united_states · sectors: metals_mining (gold) · structural themes: —

### 0917 · 2013-08-06 · raw_row_index 234620
**Why Student Loans and Mortgages Don't Mix**  
Scope: `financial`  
Observation: Personal finance post warns against rolling student loans into mortgages.  
Cues — topics: personal finance; consumer debt · geographies: united_states · sectors: — · structural themes: student debt

### 0918 · 2013-08-08 · raw_row_index 225848
**Gold Advances Most in Two Weeks as Dollar Decline Spurs Demand**  
Scope: `financial`  
Observation: Gold gains most in two weeks as dollar falls.  
Cues — topics: commodity prices (gold); fx · geographies: global; united_states · sectors: metals_mining (gold) · structural themes: —

### 0919 · 2013-08-12 · raw_row_index 446182
**Ex-Fernandez Ally Massa Wins Argentina Primary Election**  
Scope: `non_financial`  
Observation: Massa wins Argentine primary over Fernandez's candidate.  
Cues — topics: elections · geographies: argentina · sectors: — · structural themes: —

### 0920 · 2013-08-13 · raw_row_index 403718
**Iraq Exports Less Kirkuk Crude From Ceyhan Than Planned in 2013**  
Scope: `financial`  
Observation: Iraq exported 29% less Kirkuk crude via Ceyhan than planned.  
Cues — topics: oil exports; supply disruption · geographies: iraq; turkey · sectors: energy · structural themes: —

### 0921 · 2013-08-13 · raw_row_index 403968
**Indian Oil Posts Smaller-Than-Expected Loss on Fuel Compensation**  
Scope: `financial`  
Observation: Indian Oil posts smaller loss after fuel-subsidy compensation.  
Cues — topics: earnings; fuel subsidies · geographies: india · sectors: energy · structural themes: energy subsidy reform

### 0922 · 2013-08-14 · raw_row_index 408479
**Apple Shares Top $500 as New Products Seen Bolstering Growth**  
Scope: `financial`  
Observation: Apple tops $500 after Icahn discloses stake; product optimism.  
Cues — topics: stock move; activist investor · geographies: united_states · sectors: technology_hardware · structural themes: —

### 0923 · 2013-08-15 · raw_row_index 408624
**UPS Jet Crash in Alabama is Latest Fatal Cargo Accident**  
Scope: `financial`  
Observation: UPS cargo jet crash highlights air-cargo safety record.  
Cues — topics: accident; aviation safety · geographies: united_states · sectors: transport (air cargo) · structural themes: —

### 0924 · 2013-08-15 · raw_row_index 442263
**Kohl’s Climbs After Sales Forecast Exceeds Some Estimates**  
Scope: `financial`  
Observation: Kohl's climbs after sales forecast beats some estimates.  
Cues — topics: guidance; stock move · geographies: united_states · sectors: retail · structural themes: —

### 0925 · 2013-08-16 · raw_row_index 203691
**Bhangui Joins Byron, Morgan Stanley Hires Tom Halton, Vlaad Says**  
Scope: `financial`  
Observation: Canadian financial-industry hiring moves roundup.  
Cues — topics: personnel moves · geographies: canada · sectors: banks (brokerage) · structural themes: —

### 0926 · 2013-08-20 · raw_row_index 191525
**J.C. Penney Posts Slower Sales Slide as Bass Bets on Revi**  
Scope: `financial`  
Observation: J.C. Penney's sales decline slows; hedge funds bet on turnaround.  
Cues — topics: sales results; turnaround · geographies: united_states · sectors: retail · structural themes: —

### 0927 · 2013-08-22 · raw_row_index 412090
**Penn West Cuts 25 Percent of Jobs, Expects C$25 Million Expense**  
Scope: `financial`  
Observation: Penn West cuts 25% of jobs with C$25m expense.  
Cues — topics: restructuring; job cuts · geographies: canada · sectors: energy · structural themes: —

### 0928 · 2013-08-23 · raw_row_index 438204
**Evonik Refinances as German Companies Get Lower Rates on Loans**  
Scope: `financial`  
Observation: Evonik syndicates EUR1.75bn loan as German firms refinance at lower rates.  
Cues — topics: syndicated loan; refinancing · geographies: germany · sectors: chemicals; banks · structural themes: low-yield environment

### 0929 · 2013-08-26 · raw_row_index 169866
**Karzai Arrives in Pakistan for Talks on Getting Taliban to Table**  
Scope: `non_financial`  
Observation: Karzai visits Pakistan to seek help with Taliban talks.  
Cues — topics: geopolitics; conflict · geographies: afghanistan; pakistan · sectors: — · structural themes: —

### 0930 · 2013-08-27 · raw_row_index 195579
**Nordic Investment Bank Funds Sydvatten’s Swedish Water Pipeline**  
Scope: `financial`  
Observation: Nordic Investment Bank lends SEK67m for Swedish water pipeline.  
Cues — topics: infrastructure lending · geographies: sweden · sectors: utilities (water) · structural themes: —

### 0931 · 2013-08-27 · raw_row_index 195723
**One Hyde Park Developer Candy Wins OK for London Mansion**  
Scope: `financial`  
Observation: Developer Candy wins approval to convert London office into a giant mansion.  
Cues — topics: luxury real estate; planning approval · geographies: united_kingdom · sectors: real_estate · structural themes: —

### 0932 · 2013-09-02 · raw_row_index 103785
**MORE: JPMorgan Sees Japan Revising Up 2Q GDP Growth to 3.6% Q/Q**  
Scope: `financial`  
Observation: JPMorgan expects Japan Q2 GDP revised up to 3.6% annualised on capex data.  
Cues — topics: gdp forecast · geographies: japan · sectors: — · structural themes: abenomics

### 0933 · 2013-09-02 · raw_row_index 103784
**European Stocks Advance on Chinese Manufacturing Report**  
Scope: `financial`  
Observation: European stocks rise most in eight weeks on stronger Chinese manufacturing.  
Cues — topics: equity market move; pmi · geographies: europe; china; spain · sectors: metals_mining; banks · structural themes: —

### 0934 · 2013-09-03 · raw_row_index 68536
**Beijing to Issue Fewer Car Licenses From Next Year, Xinhua Says**  
Scope: `financial`  
Observation: Beijing to cut car-licence quota to ease pollution and congestion.  
Cues — topics: vehicle quota policy; pollution · geographies: china · sectors: autos · structural themes: air pollution

### 0935 · 2013-09-03 · raw_row_index 68764
**Four Areas Where Senior Leaders Should Focus Their Attention**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: Management advice on where senior leaders should focus.  
Cues — topics: management advice · geographies: — · sectors: — · structural themes: —

### 0936 · 2013-09-03 · raw_row_index 68526
**Euro’s Strength Reflects Japanification, SocGen’s Juckes Says**  
Scope: `financial`  
Observation: SocGen strategist says the strong euro reflects 'Japanification' risk.  
Cues — topics: fx; macro analysis · geographies: euro_area; japan · sectors: — · structural themes: secular stagnation

### 0937 · 2013-09-04 · raw_row_index 71620
**Malaysia’s Affin Starts Exclusive Talks for Hwang-DBS Assets**  
Scope: `financial`  
Observation: Affin starts exclusive talks to buy Hwang-DBS investment-banking assets.  
Cues — topics: bank m&a · geographies: malaysia · sectors: banks (investment banking) · structural themes: —

### 0938 · 2013-09-05 · raw_row_index 101134
**American Auto Earnings Show Signs of Beating Best of 90s**  
Scope: `financial`  
Observation: US auto sales and Detroit profits approach 1990s boom levels.  
Cues — topics: sector earnings; sales data · geographies: united_states · sectors: autos · structural themes: —

### 0939 · 2013-09-08 · raw_row_index 310085
**To Ease Pakistan Violence, Turn on the Lights**  
Scope: `financial`  
Observation: Editorial: easing Pakistan's power shortages would reduce violence.  
Cues — topics: energy shortages; opinion · geographies: pakistan · sectors: utilities · structural themes: —

### 0940 · 2013-09-09 · raw_row_index 277544
**Tokyo’s Olympic Win Seen Adding to Abenomics as Stocks Advance**  
Scope: `financial`  
Observation: Tokyo's 2020 Olympic win lifts stocks and supports Abenomics.  
Cues — topics: equity market move; event impact · geographies: japan · sectors: construction; real_estate · structural themes: abenomics

### 0941 · 2013-09-10 · raw_row_index 138414
**U.K. May Resist European Union Measures to Reform Defense Market**  
Scope: `financial`  
Observation: UK may resist EU defense-market reforms.  
Cues — topics: defense procurement regulation · geographies: united_kingdom; european_union · sectors: aerospace_defense · structural themes: —

### 0942 · 2013-09-10 · raw_row_index 138458
**Commercial Papers Reported: India Money Markets**  
Scope: `financial`  
Observation: India commercial paper table (automated).  
Cues — topics: money markets data (automated) · geographies: india · sectors: — · structural themes: —

### 0943 · 2013-09-10 · raw_row_index 138229
**Natural Gas Futures Decline on Outlook for U.S. Stockpiles**  
Scope: `financial`  
Observation: US natural gas futures fall on expected larger stock build.  
Cues — topics: commodity prices (natural gas); inventories · geographies: united_states · sectors: energy · structural themes: —

### 0944 · 2013-09-11 · raw_row_index 116426
**NIH Seeking Baby Boomers Helps Buck Trend of Unemployment**  
Scope: `financial`  
Observation: NIH hiring of older workers bucks unemployment trend for baby boomers.  
Cues — topics: labour market; ageing workforce · geographies: united_states · sectors: healthcare · structural themes: ageing population

### 0945 · 2013-09-12 · raw_row_index 360552
**Authentic Restaurants in Paris Where You Can Eat Like a Local**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: Guide to authentic Paris restaurants.  
Cues — topics: travel; lifestyle · geographies: france · sectors: — · structural themes: —

### 0946 · 2013-09-12 · raw_row_index 360458
**Mandatory Payroll Card Use Prompts U.S. Consumer Bureau Warning**  
Scope: `financial`  
Observation: CFPB warns employers on payroll-card fees.  
Cues — topics: consumer financial protection · geographies: united_states · sectors: banks; consumer finance · structural themes: —

### 0947 · 2013-09-13 · raw_row_index 377193
**Russell Says More Off Broadway Theaters Are Needed (Audio)**  
Scope: `out_of_scope`  
Observation: Audio blurb: producer on building off-Broadway theatres; description only.  
Cues — topics: audio blurb · geographies: united_states · sectors: — · structural themes: —

### 0948 · 2013-09-13 · raw_row_index 377154
**United Will Honor Free Tickets Sold by Mistake**  
Scope: `financial`  
Observation: United will honour tickets mistakenly sold for free.  
Cues — topics: operational error; customer policy · geographies: united_states · sectors: airlines · structural themes: —

### 0949 · 2013-09-16 · raw_row_index 118533
**Taiwan Bond Yield Drops Most in Two Years, Local Dollar Gains**  
Scope: `financial`  
Observation: Taiwan bond yield drops most in two years after Summers withdraws from Fed chair race.  
Cues — topics: sovereign bonds; fed leadership; fx · geographies: taiwan; united_states · sectors: — · structural themes: fed tapering

### 0950 · 2013-09-17 · raw_row_index 134753
**Clos Fourtet ’09 Saint-Emilion Climbs to Record $3,080 on Liv-Ex**  
Scope: `financial`  
Observation: Clos Fourtet 2009 case hits record on Liv-ex wine exchange.  
Cues — topics: alternative investments (wine) · geographies: united_kingdom; france · sectors: wine · structural themes: —

### 0951 · 2013-09-17 · raw_row_index 134567
**Turkey Bank Keeps Rates Unchanged With ‘Cautious Stance’**  
Scope: `financial`  
Observation: Turkey's central bank keeps rates unchanged.  
Cues — topics: monetary policy decision · geographies: turkey · sectors: — · structural themes: —

### 0952 · 2013-09-18 · raw_row_index 134420
**Jefferies Profit Tumbles 83% on Plunge in Bond Trading**  
Scope: `financial`  
Observation: Jefferies profit falls 83% on plunge in bond trading.  
Cues — topics: earnings · geographies: united_states · sectors: banks (investment banking) · structural themes: —

### 0953 · 2013-09-18 · raw_row_index 110874
**Vale Sells $1.2 Billion Cargo Stakes to Mitsui and Brazil Fund**  
Scope: `financial`  
Observation: Vale sells $1.2bn of cargo-unit stakes to Mitsui and a Brazilian fund.  
Cues — topics: divestiture · geographies: brazil; japan · sectors: metals_mining; transport (logistics) · structural themes: —

### 0954 · 2013-09-19 · raw_row_index 139724
**Assad on Instagram Vies With Rebel Videos to Seek Support**  
Scope: `non_financial`  
Observation: Assad uses Instagram for propaganda amid civil war.  
Cues — topics: conflict; media · geographies: syria · sectors: — · structural themes: —

### 0955 · 2013-09-19 · raw_row_index 139951
**IATA July Premium Air Traffic Share by Region**  
Scope: `financial` (v0.1: `out_of_scope`)  
Observation: IATA premium traffic share table; headline and template only.  
Cues — topics: data table without text · geographies: global · sectors: airlines · structural themes: —

### 0956 · 2013-09-23 · raw_row_index 354640
**How Republicans Justify Cutting Food Stamps While Boosting Farm Subsidies**  
Scope: `non_financial`  
Observation: Opinion on Republicans cutting food stamps while backing farm subsidies.  
Cues — topics: social policy; opinion · geographies: united_states · sectors: agriculture · structural themes: —

### 0957 · 2013-09-24 · raw_row_index 350855
**Michael Downey Named Chief of Britain’s Lawn Tennis Association**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: Lawn Tennis Association names new CEO.  
Cues — topics: sports administration · geographies: united_kingdom; canada · sectors: — · structural themes: —

### 0958 · 2013-09-24 · raw_row_index 350814
**Has the Fed Been Fooled by Phony Jobs Numbers?**  
Scope: `financial`  
Observation: Opinion questions whether the Fed was misled by weak payroll data before delaying taper.  
Cues — topics: labour data; monetary policy · geographies: united_states · sectors: — · structural themes: fed tapering

### 0959 · 2013-09-24 · raw_row_index 350759
**Twitter Seen as Tool Helping Companies Manage Disasters**  
Scope: `financial`  
Observation: Former DHS official says social media helps companies manage disasters.  
Cues — topics: business continuity; technology · geographies: united_states · sectors: technology · structural themes: —

### 0960 · 2013-09-25 · raw_row_index 350827
**Chinese Cities Hooked on Land Revenue Fuel Housing Costs**  
Scope: `financial`  
Observation: Chinese cities' land-sale revenue dependence fuels housing costs.  
Cues — topics: land finance; housing prices · geographies: china · sectors: real_estate · structural themes: local government debt

### 0961 · 2013-09-26 · raw_row_index 142200
**Market Favors Sexton Vision With NYU Best Since ‘10: Muni Credit**  
Scope: `financial`  
Observation: NYU gets lowest borrowing costs since 2010 despite campus-expansion controversy.  
Cues — topics: municipal bonds (higher education) · geographies: united_states · sectors: education · structural themes: —

### 0962 · 2013-09-28 · raw_row_index 134245
**Falcone’s Funds Sell Harbinger Group Shares to Leucadia**  
Scope: `financial`  
Observation: Falcone's funds sell Harbinger Group shares to Leucadia to meet redemptions.  
Cues — topics: hedge fund redemptions; stake sale · geographies: united_states · sectors: hedge_funds · structural themes: —

### 0963 · 2013-10-01 · raw_row_index 52889
**German VDMA Machine Orders Rise Amid Euro-Area Deman**  
Scope: `financial`  
Observation: German VDMA machinery orders rise 6% on euro-area demand.  
Cues — topics: industrial orders · geographies: germany; euro_area · sectors: industrials (machinery) · structural themes: —

### 0964 · 2013-10-01 · raw_row_index 53041
**Indonesian Bonds Rally on CPI as Trade Surplus Boosts Rupiah**  
Scope: `financial`  
Observation: Indonesian bonds rally and rupiah gains on slower inflation and trade surplus.  
Cues — topics: sovereign bonds; fx; trade data · geographies: indonesia · sectors: — · structural themes: —

### 0965 · 2013-10-01 · raw_row_index 53010
**Gazprom Gas Exports Jump in September as Europe Refills Storage**  
Scope: `financial`  
Observation: Gazprom exports to Europe jump 25% in September as storage is refilled.  
Cues — topics: gas exports · geographies: russia; europe; turkey · sectors: energy · structural themes: energy security

### 0966 · 2013-10-03 · raw_row_index 229702
**Japan’s Housing Market to Weather First Sales-Tax Rise Since ’97**  
Scope: `financial`  
Observation: Brokers expect Japan's housing market to weather the sales-tax increase.  
Cues — topics: consumption tax; housing market · geographies: japan · sectors: real_estate · structural themes: abenomics

### 0967 · 2013-10-03 · raw_row_index 229465
**Herbalife Drops as Short Squeeze Risk Recedes With Ackman Puts**  
Scope: `financial`  
Observation: Herbalife falls as Ackman replaces short stake with put options.  
Cues — topics: activist short; stock move · geographies: united_states · sectors: consumer goods · structural themes: —

### 0968 · 2013-10-04 · raw_row_index 220261
**Ibovespa Futures Fluctuate on Commodities Gain, Petrobras Rating**  
Scope: `financial`  
Observation: Ibovespa futures fluctuate; Moody's cuts Petrobras rating.  
Cues — topics: equity futures; rating action · geographies: brazil · sectors: energy · structural themes: —

### 0969 · 2013-10-07 · raw_row_index 16684
**U.K. Tory Lawmaker Pushes to Advance EU Referendum to 2014**  
Scope: `non_financial`  
Observation: Tory MP pushes to bring forward EU referendum to 2014.  
Cues — topics: politics; eu membership · geographies: united_kingdom; european_union · sectors: — · structural themes: —

### 0970 · 2013-10-07 · raw_row_index 48690
**APEC Leaders Urge Vigilance on Protectionism to Spur Growth**  
Scope: `financial`  
Observation: APEC leaders urge vigilance against protectionism as growth slows.  
Cues — topics: trade policy · geographies: asia; global · sectors: — · structural themes: —

### 0971 · 2013-10-07 · raw_row_index 16609
**Replacing Food Stamps With Cash Is a Terrible Idea**  
Scope: `non_financial`  
Observation: Opinion: replacing food stamps with cash is a bad idea.  
Cues — topics: social policy; opinion · geographies: united_states · sectors: — · structural themes: —

### 0972 · 2013-10-08 · raw_row_index 38504
**Rubber Extends Gain From Two-Month Low as Glut Seen Shrinking**  
Scope: `financial`  
Observation: Rubber extends gain as supply glut expected to shrink.  
Cues — topics: commodity prices (rubber) · geographies: japan; asia · sectors: agriculture (rubber); autos · structural themes: —

### 0973 · 2013-10-08 · raw_row_index 38410
**Certificate of Deposits Reported: India Money Markets**  
Scope: `financial`  
Observation: India certificate-of-deposit table (automated).  
Cues — topics: money markets data (automated) · geographies: india · sectors: banks · structural themes: —

### 0974 · 2013-10-10 · raw_row_index 429683
**India’s Rupee Weakens as U.S. Debt-Deal Optimism Boosts Dollar**  
Scope: `financial`  
Observation: Rupee weakens as US debt-deal optimism lifts the dollar.  
Cues — topics: fx; us fiscal politics · geographies: india; united_states · sectors: — · structural themes: us debt ceiling

### 0975 · 2013-10-10 · raw_row_index 429688
**S. Africa Manufacturing Rises at Slowest Pace in 5 Months**  
Scope: `financial`  
Observation: South African manufacturing growth slows as strikes curb output.  
Cues — topics: manufacturing data; labour unrest · geographies: south_africa · sectors: industrials · structural themes: —

### 0976 · 2013-10-10 · raw_row_index 429582
**URS Furloughs 3,000 Workers on U.S. Government Shutdown**  
Scope: `financial`  
Observation: URS furloughs 3,000 workers due to US government shutdown.  
Cues — topics: government shutdown impact · geographies: united_states · sectors: industrials (engineering services) · structural themes: us fiscal standoff

### 0977 · 2013-10-16 · raw_row_index 410148
**Rand’s Fall Stokes Best EM Stocks Rally: Riskless Return**  
Scope: `financial`  
Observation: Rand's fall boosts hedged returns of South African stocks (risk-adjusted).  
Cues — topics: equity returns; fx · geographies: south_africa · sectors: — · structural themes: —

### 0978 · 2013-10-16 · raw_row_index 410247
**Northern Trust Profit Rises 15% as Rally Boosts Assets**  
Scope: `financial`  
Observation: Northern Trust Q3 profit up 15% as market rally boosts assets.  
Cues — topics: earnings · geographies: united_states · sectors: banks (custody) · structural themes: —

### 0979 · 2013-10-22 · raw_row_index 202817
**Novatek Signs 15-Year Deal With CNPC on LNG Supplies From Yamal**  
Scope: `financial`  
Observation: Novatek signs 15-year LNG supply deal with CNPC from Yamal.  
Cues — topics: lng supply contract · geographies: russia; china · sectors: energy (lng) · structural themes: asian energy demand

### 0980 · 2013-10-25 · raw_row_index 197462
**Glencore, Sumitomo to Spend $1 Billion on Australian Coal**  
Scope: `financial`  
Observation: Glencore and Sumitomo pay $1.02bn for stake in Rio's Clermont coal mine.  
Cues — topics: m&a; asset sale · geographies: australia; switzerland; japan; united_kingdom · sectors: metals_mining (coal) · structural themes: —

### 0981 · 2013-10-30 · raw_row_index 44643
**Big Banks Can't Hide Their Taxpayer Subsidy**  
Scope: `financial`  
Observation: Opinion: big banks enjoy an implicit taxpayer subsidy (too big to fail).  
Cues — topics: bank regulation; opinion · geographies: united_states · sectors: banks · structural themes: too big to fail

### 0982 · 2013-10-31 · raw_row_index 23186
**Belgian Pleads Not Guilty to Shipping Tubes to Iran Front**  
Scope: `financial`  
Observation: Belgian pleads not guilty to exporting tubes to Iran in breach of US export controls.  
Cues — topics: export controls; sanctions · geographies: belgium; iran; united_states · sectors: — · structural themes: —

### 0983 · 2013-10-31 · raw_row_index 23064
**Weight Watchers Has Record Drop After Suspending Dividend**  
Scope: `financial`  
Observation: Weight Watchers suffers record drop after suspending dividend.  
Cues — topics: dividend suspension; stock move · geographies: united_states · sectors: consumer services · structural themes: —

### 0984 · 2013-11-01 · raw_row_index 78867
**Air Liquide Said to Seek Extension of 1 Billion-Euro Credit Line**  
Scope: `financial`  
Observation: Air Liquide seeks extension of EUR1bn credit line.  
Cues — topics: corporate credit facility · geographies: france · sectors: chemicals (industrial gases); banks · structural themes: —

### 0985 · 2013-11-04 · raw_row_index 307614
**Gold Futures Pare Gains; Platinum Rises on Labor Turmoil**  
Scope: `financial`  
Observation: Gold futures pare gains; platinum rises on South African labour turmoil.  
Cues — topics: commodity prices (precious metals); labour unrest · geographies: united_states; south_africa · sectors: metals_mining · structural themes: —

### 0986 · 2013-11-08 · raw_row_index 67902
**Baht Touches Three-Week Low on Concern Protests Will Hurt Growth**  
Scope: `financial`  
Observation: Baht at three-week low on fears protests will hurt growth; bond outflows.  
Cues — topics: fx; political risk; capital flows · geographies: thailand · sectors: — · structural themes: —

### 0987 · 2013-11-11 · raw_row_index 385614
**Obama Stocks Among Best After Re-Election as Rally Tested**  
Scope: `financial`  
Observation: S&P 500 rally among best for a re-elected president, but signs of strain.  
Cues — topics: equity market performance · geographies: united_states · sectors: — · structural themes: —

### 0988 · 2013-11-11 · raw_row_index 385655
**Manulife to Expand Third-Party Asset Management**  
Scope: `financial`  
Observation: Manulife expands third-party institutional asset management.  
Cues — topics: asset management strategy · geographies: canada · sectors: insurance; asset management · structural themes: —

### 0989 · 2013-11-12 · raw_row_index 140799
**Malaysian Bonds, Ringgit Drop on Fed Stimulus Tapering Concern**  
Scope: `financial`  
Observation: Malaysian bonds and ringgit fall on Fed tapering concern.  
Cues — topics: sovereign bonds; fx; fed tapering · geographies: malaysia; united_states · sectors: — · structural themes: fed tapering

### 0990 · 2013-11-12 · raw_row_index 140904
**Venezuela Bonds Plunge as Military Takes Over Electronics Store**  
Scope: `financial`  
Observation: Venezuela bonds plunge after military takes over retail chain to fight inflation.  
Cues — topics: sovereign bonds; expropriation; inflation · geographies: venezuela · sectors: retail · structural themes: resource/economic nationalism

### 0991 · 2013-11-12 · raw_row_index 140779
**Pittsburgh Pirates’ Hurdle Voted National League Manager of Year**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: Pirates' Hurdle named NL Manager of the Year.  
Cues — topics: sports · geographies: united_states · sectors: — · structural themes: —

### 0992 · 2013-11-13 · raw_row_index 109994
**Batista’s Two Bankruptcy Petitions Said to Be Analyzed Together**  
Scope: `financial`  
Observation: Batista's two companies' bankruptcy petitions to be analysed jointly.  
Cues — topics: bankruptcy · geographies: brazil · sectors: energy; shipbuilding · structural themes: —

### 0993 · 2013-11-13 · raw_row_index 109791
**New York’s MTA Says Subway Fares Will Rise Less Than Forecast**  
Scope: `financial`  
Observation: MTA says subway fare increases will be smaller than forecast.  
Cues — topics: public transport finance · geographies: united_states · sectors: transport · structural themes: —

### 0994 · 2013-11-17 · raw_row_index 354349
**London Heathrow Airport to Open First Electronic Cigarette Zone**  
Scope: `out_of_scope` (v0.1: `non_financial`)  
Observation: Heathrow to open first airport e-cigarette zone.  
Cues — topics: consumer products; lifestyle · geographies: united_kingdom · sectors: tobacco · structural themes: —

### 0995 · 2013-11-18 · raw_row_index 377964
**Rubber Declines From Two-Week High as Stockpiles in China Expand**  
Scope: `financial`  
Observation: Rubber falls as Chinese stockpiles hit nine-year high.  
Cues — topics: commodity prices (rubber); inventories · geographies: china; japan · sectors: agriculture (rubber) · structural themes: —

### 0996 · 2013-11-18 · raw_row_index 377913
**India’s Rupee Strengthens as Yellen Spurs Inflow Optimism**  
Scope: `financial`  
Observation: Rupee strengthens as Yellen signals continued stimulus.  
Cues — topics: fx; monetary policy · geographies: india; united_states · sectors: — · structural themes: quantitative easing

### 0997 · 2013-11-18 · raw_row_index 377930
**Are Bitcoins the Criminal's Best Friend? **  
Scope: `financial`  
Observation: Opinion asks whether bitcoin is a criminal's best friend after Silk Road closure.  
Cues — topics: digital currencies; crime · geographies: united_states · sectors: financial_services (payments) · structural themes: digital currencies

### 0998 · 2013-11-21 · raw_row_index 355476
**WPP CEO Says Revenue Growth Rate Next Year Will Beat 2013 Figure**  
Scope: `financial`  
Observation: WPP CEO expects 2014 organic revenue growth to beat 2013.  
Cues — topics: corporate outlook · geographies: united_kingdom; global · sectors: media (advertising) · structural themes: —

### 0999 · 2013-11-22 · raw_row_index 117489
**Disney’s Doc McStuffins Challenges Dora on Holiday Lists**  
Scope: `financial`  
Observation: Disney's Doc McStuffins challenges Dora in holiday toy demand.  
Cues — topics: consumer demand; merchandising · geographies: united_states · sectors: media; toys · structural themes: —

### 1000 · 2013-11-23 · raw_row_index 132485
**NSA Sought Expanded Powers Last Year, New York Times Says**  
Scope: `non_financial`  
Observation: NYT: NSA sought expanded powers (Snowden document).  
Cues — topics: surveillance; politics · geographies: united_states · sectors: — · structural themes: —
