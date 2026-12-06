# codebook.md — taxonomy for Bloomberg News articles

**Status:** draft v0.2, 2026-12-05. AI-generated. It must be reviewed by a
person before it is used to annotate data (see rule 9). The user's decisions
on the draft are recorded in section 10.

## Where this comes from

- **Source:** the classes were derived from the 1,000 observations in
  `osservazioni.md`. Those are random articles from
  `data/raw/bloomberg_financial_data.parquet.gzip`, after de-duplicating on
  `Link`, drawn with seed 42.
- **Method:** I read every observation and its free-text cues. I grouped
  cues that meant the same thing, and kept a class when the observations
  showed it recurring, or when it was needed to complete a hierarchy. Each
  class cites example observation ids (`#0001`–`#1000`) that you can check
  in `osservazioni.md`.
- **Model log:**
  - model: `claude-opus-5-5`, Claude Code session, 2026-12-05;
  - input: `osservazioni.md`;
  - instruction (from the user): "Le classi decidile tu in base a queste
    mille osservazioni", plus the 10 general rules below.

---

## 1. What one annotation looks like

Each article gets **one** `financial_scope` and **zero or more** labels in each
of four independent dimensions. A dimension left empty must have a reason
(rule 8).

```json
{
  "link": "http://www.bloomberg.com/news/...",
  "financial_scope": "financial",
  "topics": ["corporate.earnings_and_guidance"],
  "geographies": ["US"],
  "sectors": ["energy.oil_gas"],
  "structural_themes": [],
  "empty_reasons": {"structural_themes": "no_evidence"}
}
```

Labels use the ids defined in sections 3–6. Hierarchical ids are written
`parent.child`.

---

## 2. General rules

### 2.1 The rules given by the user (verbatim)

1. **Multi-label classification.** An article can receive multiple labels
   across four independent dimensions: topics, geographies, sectors, and
   structural_themes. A dimension may also have no labels.
2. **Financial scope.** Each article must be classified as exactly one of
   `financial`, `non_financial`, `out_of_scope`. This classification is
   separate from relevance to a user's request.
3. **Textual evidence.** Assign a label only when supported by the article's
   text. Headlines can provide sufficient evidence for short news alerts. Do
   not infer labels from external knowledge or incidental keywords.
4. **Specificity and hierarchy.** Always assign the most specific category
   supported by the article. Use a broader parent category only when no more
   specific child applies. Do not assign both parent and child redundantly.
5. **Geographical classification.** Assign countries based on the main event
   or entity, not incidental mentions. Use `global` only when no geography
   dominates. `euro_area` may coexist with a country when both are
   independently relevant.
6. **Sector classification.** Assign a sector only when the industry is
   materially relevant to the article. Do not assign a sector merely because
   a company is mentioned. Central banks and sovereign issuers are not
   sectors.
7. **Structural themes.** Assign a structural theme only when the article
   explicitly discusses a long-term trend or persistent mechanism. A single
   event does not automatically qualify.
8. **No forced classification.** If the evidence is insufficient, leave the
   dimension empty and record the reason. Never invent or force labels.
9. **Independent human verification.** AI-generated classifications are not
   automatically correct. Human annotations must remain independent of model
   predictions, especially for the held-out test set.
10. **Query relevance is separate.** The taxonomy describes what an article
    is about, not how relevant it is to a particular user request. Ranking
    must be evaluated separately.

### 2.2 How I apply the rules (my choices, to confirm)

These are my readings of the rules above. They are not part of the user's
rules.

- **A. Topics are not limited to financial articles.** `non_financial`
  articles also get topics, from the `general.*` branch. An `out_of_scope`
  article gets no labels in any dimension.
- **A2. Items with no article body** (video or audio blurbs, data-release
  headers, templates) are classified on their headline and description, as
  rule 3 allows. Their scope follows their subject. Example: a video about
  the US economy (#0368) is `financial`.
- **B. Many children of one parent → the parent.** If an article covers three
  or more children of the same parent and none of them dominates, assign the
  parent instead of listing all of them. This applies, for example, to a
  commodities wrap covering energy, metals and grains. It is how I apply
  rule 4 to multi-topic roundups.
- **C. Data vs. decisions.** A data release (GDP, CPI, trade) is a `macro.*`
  topic. A decision, statement or expectation of a policy maker is a
  `policy.*` topic. An article can have both.
- **D. Market moves vs. the event that caused them.** If an article reports a
  market move and its cause, label both when the cause is discussed in its
  own right, not just named. For example, "Treasuries rise as jobless claims
  jump" gets the sovereign-bond topic. It gets `macro.labour_market` only if
  the claims data are actually discussed.
- **E. Automated items** (company sales tables, bond-issue and redemption
  notices, money-market tables, EPS lists) are classified like any other
  article, on the text they contain. There is no separate "format" dimension
  in this taxonomy (decision D3, section 10).
- **F. Geography of a company story.** Use the country where the event
  happens. If the story is about the company as a whole (earnings, CEO, M&A
  of the whole firm), use the country of the headquarters, but only when the
  text states it.
- **G. Number of countries.** List up to three countries. If more countries
  of one region are equally central (for example a Gulf equity preview),
  use the region instead. If they span several regions with none
  dominating, use `global`.
- **H. Sector evidence must be in the text.** A company name alone (for
  example "LITEMAX ELECTRON") is not evidence of its industry. If the text
  does not state what the company does, leave `sectors` empty with reason
  `no_evidence`.

### 2.3 Reasons for an empty dimension (rule 8)

| Code | Use when |
|---|---|
| `not_applicable` | The dimension does not apply to this kind of article. Examples: no sector in an article about a central bank decision; no structural theme in a single earnings report. |
| `no_evidence` | The dimension could apply, but the text does not support any label. Example: a company with no stated industry. |
| `ambiguous` | The text supports more than one label and none can be chosen with confidence. Add a short note. |
| `out_of_scope_article` | The article is `out_of_scope` (every dimension is empty). |

---

## 3. `financial_scope` (exactly one)

| Label | Definition | Include | Exclude / boundary | Examples |
|---|---|---|---|---|
| `financial` | The main subject is an economic, financial, market, corporate or economic-policy matter. | Market moves, company news, macro data, central banks, fiscal and trade policy, financial regulation and crime, commodities, industry trends. Also automated financial items and blurbs whose headline or description is economic (choices E, A2). | Politics where economic content is only context is `non_financial` (decision D1). Example: a coalition talk that mentions spending cuts once. | #0002, #0046, #0160, #0368, #0008 (mining tax politics) |
| `non_financial` | News close to economic affairs but not about the economy itself: public affairs. | Politics and elections, government and legislation, public policy (social, health, education, justice), geopolitics, diplomacy, war, terrorism and security, political corruption trials. | If an economic matter is the main subject (a budget, a sanctions package, a tax), the article is `financial`. | #0009, #0031, #0123, #0399, #0574 |
| `out_of_scope` | Everything outside economic and public affairs (decision D2). | Sports, arts, culture and entertainment, lifestyle, travel and food, ordinary crime and accidents, weather and natural disasters, science and health news not about policy, management and career advice. | Sports or culture items whose subject is a financial transaction are `financial`. Example: #0277, a baseball team's bankruptcy loan. Items about a law or public policy are `non_financial`. Example: #0574, a public smoking ban. | #0018, #0199, #0465, #0842, #0945, #0010 (college sports and TV payouts) |

The `Scope:` lines in `osservazioni.md` were re-coded to these v0.2
definitions on 2026-12-05. 78 lines changed, and each shows its old value.
The result is 850 `financial`, 77 `non_financial` and 73 `out_of_scope`,
counted from that file's `Scope:` lines; these counts are not stored in
`results/`.

---

## 4. `topics` (zero or more; hierarchical)

### 4.1 `markets.*` — prices, trading and investors

| Id | Definition | Examples |
|---|---|---|
| `markets.equities` | Stock-index or single-stock price moves, previews, "movers" lists, equity futures, valuation calls. | #0006, #0027, #0049, #0099, #0796 |
| `markets.fixed_income.sovereign` | Government bond yields, prices and auctions, seen from the market side. | #0002, #0086, #0165, #0698 |
| `markets.fixed_income.credit` | Corporate and bank bond markets, high yield, CDS indexes, loan-market pricing. | #0125, #0454, #0731, #0757 |
| `markets.fixed_income.municipal` | US municipal and sub-national bond markets. | #0019, #0119, #0627, #0961 |
| `markets.money_markets` | Interbank and overnight rates (Libor, fed funds), commercial paper, certificates of deposit. | #0032, #0360, #0668, #0354 |
| `markets.fx` | Exchange-rate moves and FX volatility. (Official FX action goes under `policy.fx_and_capital_flows`.) | #0067, #0214, #0428, #0483 |
| `markets.commodities.energy` | Oil, refined products, natural gas, LNG, ethanol. Prices, inventories, physical trade. | #0064, #0095, #0134, #0719 |
| `markets.commodities.metals` | Base and precious metals, coal, iron ore. | #0001, #0303, #0425, #0918 |
| `markets.commodities.agriculture` | Grains, oilseeds, softs (coffee, cocoa, cotton, sugar), rubber, livestock. | #0153, #0179, #0181, #0286 |
| `markets.commodities.carbon` | Emission-allowance markets. | #0725, #0764, #0765 |
| `markets.cross_asset` | Wraps or day-books covering several asset classes (stocks, bonds, FX, commodities) with none dominant. | #0012, #0079 |
| `markets.structure_and_infrastructure` | Exchanges, clearing and trade repositories, index composition, trading technology, market liquidity, short-selling data. | #0232, #0293, #0413, #0679, #0852 |
| `markets.ratings_and_research` | Credit-rating actions on any issuer; broker recommendations, target prices, strategy calls. | #0005, #0135, #0796, #0968 |
| `markets.investors_and_funds` | Funds, hedge funds and private equity as investors: holdings disclosures, flows, performance, fund launches, distributions. | #0138, #0739, #0770, #0844, #0878 |

Use the parent `markets.commodities` (or `markets.fixed_income`) for an
article that covers three or more of its children with none dominant (choice
B). Example: #0580, a commodities wrap.

### 4.2 `macro.*` — economic data and conditions

| Id | Definition | Examples |
|---|---|---|
| `macro.growth_and_activity` | GDP, PMIs, industrial production, orders, business confidence, recession or recovery outlook. | #0082, #0653, #0723, #0963 |
| `macro.inflation` | Price indices and inflation outlook. | #0051, #0062, #0171, #0545 |
| `macro.labour_market` | Jobs, unemployment, wages, labour-market structure. | #0296, #0616, #0944 |
| `macro.consumer` | Consumer confidence, retail sales, household spending. | #0197, #0268, #0907 |
| `macro.housing` | House prices, sales, construction, foreclosures, housing supply. | #0003, #0090, #0244, #0865 |
| `macro.external_sector` | Trade balance, current account, FX reserves, portfolio flows. | #0362, #0448, #0704, #0728, #0776 |

### 4.3 `policy.*` — public economic policy

| Id | Definition | Examples |
|---|---|---|
| `policy.monetary` | Central-bank rate decisions, expectations, communication, asset purchases, liquidity operations. | #0007, #0516, #0717, #0803, #0896 |
| `policy.fx_and_capital_flows` | Official FX action: fixings, interventions, pegs or ceilings, capital controls, convertibility. | #0070, #0144, #0355, #0736, #0851 |
| `policy.fiscal` | Budgets, deficits, taxation, public spending, public pensions. | #0119, #0553, #0727, #0877 |
| `policy.sovereign_debt_and_official_support` | Sovereign issuance and debt management, bailouts, IMF, EU and World Bank programmes, sovereign debt exchanges. | #0069, #0308, #0427, #0493, #0889 |
| `policy.trade_and_sanctions` | Tariffs, export bans and quotas, sanctions, export controls. | #0056, #0060, #0383, #0508, #0982 |
| `policy.state_ownership` | Privatisation, state stake sales, nationalisation and expropriation, state-owned enterprise reform. | #0035, #0038, #0568, #0888, #0990 |
| `policy.structural_reform` | Labour-market, pension-system, energy-subsidy or regulatory-regime reforms aimed at the economy's structure. | #0671, #0689, #0707 |

### 4.4 `financial_system.*` — regulation and health of the financial sector

| Id | Definition | Examples |
|---|---|---|
| `financial_system.regulation_and_supervision` | Rules and supervision for banks, insurers and markets: capital rules, pay rules, consumer-finance rules, supervisory actions. | #0011, #0122, #0270, #0289, #0946 |
| `financial_system.bank_health_and_resolution` | Bank solvency, bad loans, capital raising by banks, bank rescues and resolution, emergency liquidity for specific banks. | #0143, #0207, #0398, #0805, #0839 |

### 4.5 `legal.*` — law enforcement and litigation with economic content

| Id | Definition | Examples |
|---|---|---|
| `legal.financial_crime_and_market_abuse` | Insider trading, investment fraud, Ponzi schemes, money laundering, tax evasion. Criminal or civil enforcement. | #0037, #0140, #0211, #0592, #0771 |
| `legal.litigation_and_investigations` | Civil suits and government probes involving companies: patents and IP, antitrust cases, product liability, shareholder suits, mortgage-related suits. | #0148, #0265, #0623, #0685, #0775 |

### 4.6 `corporate.*` — company events

| Id | Definition | Examples |
|---|---|---|
| `corporate.earnings_and_guidance` | Reported results, profit warnings, forecasts. | #0046, #0047, #0210, #0636 |
| `corporate.operating_data` | Sales, volumes, output or traffic figures without full results (including automated monthly sales tables). | #0039, #0160, #0534, #0898 |
| `corporate.m_and_a` | Bids, takeovers, mergers, stake building, divestitures, spin-offs, buyouts, and antitrust review of a deal. | #0044, #0102, #0208, #0307, #0798 |
| `corporate.financing` | IPOs, equity raises, bond and loan issuance by a named company or bank, refinancing, credit lines. | #0109, #0173, #0374, #0437, #0492 |
| `corporate.shareholder_returns` | Dividends, special dividends, buybacks, dividend cuts. | #0092, #0112, #0650, #0983 |
| `corporate.distress_and_restructuring` | Bankruptcy, debt restructuring, creditor disputes over a distressed issuer. | #0014, #0118, #0319, #0357, #0564 |
| `corporate.strategy_and_operations` | Expansion, products, contracts and orders, capex, job cuts, labour disputes at a company, operational incidents. | #0021, #0110, #0347, #0201, #0212 |
| `corporate.governance_and_leadership` | CEO and board changes, executive pay, shareholder votes, activism. | #0183, #0346, #0453, #0478 |

### 4.7 `general.*` — public affairs (mainly `non_financial` articles)

| Id | Definition | Examples |
|---|---|---|
| `general.politics_and_elections` | Government formation, elections, polls, parliamentary politics. | #0009, #0054, #0072, #0348 |
| `general.geopolitics_and_conflict` | International relations, war, unrest, diplomacy. | #0116, #0164, #0177, #0869 |
| `general.justice_and_security` | Terrorism, organised crime and security operations, political corruption, courts and trials not about financial crime. | #0130, #0224, #0399, #0808 |
| `general.public_policy_and_society` | Social, health, education and civil-rights policy and legislation without economic framing. | #0123, #0574, #0902 |

Topics for sports, culture, lifestyle, weather and similar subjects are not
defined, because those articles are `out_of_scope` and get no labels.

A `financial` article may also carry a `general.*` topic when the
non-economic subject is independently central. Example: #0150, a Saudi
stocks slump on regional unrest, gets `markets.equities` +
`general.geopolitics_and_conflict`.

---

## 5. `geographies` (zero or more)

**Countries:** use ISO 3166-1 alpha-2 codes in upper case (`US`, `GB`, `CN`,
`JP`, `DE`, `TW`, `HK`, …). The countries most often cued in the
observations were US, GB, CN, JP, DE, TW, RU, IN, CA, BR, FR.

**Regions:** use a region only under choice G (several equally central
countries in one region).

| Id | Covers |
|---|---|
| `north_america` | US, CA, MX |
| `latin_america` | Central and South America, Caribbean |
| `europe` | European countries when the article is about Europe in general, not the EU or euro area as institutions |
| `middle_east_north_africa` | Gulf, Levant, North Africa |
| `sub_saharan_africa` | Africa south of the Sahara |
| `asia_pacific` | East, South-East and South Asia, Oceania |

**Supranational:**

| Id | Use when | Examples |
|---|---|---|
| `euro_area` | The euro area as an economy or institution: ECB policy, euro-area data, euro crisis policy. It may coexist with a country (rule 5). | #0516, #0602, #0881 |
| `european_union` | EU institutions or EU-wide policy not specific to the euro area: EU budget, Solvency II, EU carbon market, EU competition policy. | #0204, #0475, #0764 |
| `global` | No geography dominates: global markets, OPEC, IEA, G-20 when no country is central. | #0120, #0371, #0457 |

**Not a geography:** a city or state without its country. Use the country:
New York → `US`, Shanghai → `CN`.

---

## 6. `sectors` (zero or more; hierarchical)

Assign a sector only when the industry is materially relevant (rule 6).
Leave sectors empty, with `not_applicable`, for central banks, sovereign or
municipal issuers, macro data and general news.

| Parent | Child id | Covers | Examples |
|---|---|---|---|
| `financials` | `financials.banks` | Commercial, investment and private banks, brokerages | #0291, #0398, #0952 |
| | `financials.insurance` | Life, P&C, reinsurance, mortgage insurance | #0047, #0173, #0694 |
| | `financials.asset_management` | Asset managers, hedge funds, private equity firms | #0443, #0872, #0962 |
| | `financials.market_infrastructure` | Exchanges, clearing, rating agencies, price reporters | #0096, #0232, #0584 |
| | `financials.specialty_finance` | Payments, consumer finance, mortgage GSEs and servicers | #0382, #0831, #0820 |
| `energy` | `energy.oil_gas` | Upstream, refining, pipelines, LNG, oil services | #0042, #0297, #0979 |
| | `energy.coal` | Coal mining and trade | #0178, #0607, #0980 |
| | `energy.renewables` | Solar, wind, biofuels, other renewables | #0319, #0418, #0497 |
| `materials` | `materials.metals_mining` | Metal ores, precious metals, steel, aluminium | #0039, #0494, #0790 |
| | `materials.chemicals` | Chemicals, fertilizers, industrial gases, lubricants | #0132, #0210, #0650 |
| | `materials.construction_materials` | Cement, building products, glass | #0092, #0094, #0659 |
| | `materials.paper_packaging` | Paper, pulp, packaging | #0028, #0208, #0414 |
| `industrials` | `industrials.aerospace_defense` | Aircraft, defence | #0041, #0512, #0787 |
| | `industrials.machinery_equipment` | Machinery, construction and electrical equipment, engineering conglomerates | #0131, #0175, #0825 |
| | `industrials.construction_engineering` | Builders, engineering services | #0667, #0863, #0976 |
| | `industrials.airlines` | Passenger and cargo airlines | #0021, #0743, #0948 |
| | `industrials.transportation` | Shipping, ports, rail, trucking, logistics, airports | #0093, #0534, #0858 |
| `consumer` | `consumer.autos` | Carmakers, parts, vehicle sales | #0050, #0336, #0898 |
| | `consumer.retail` | Retailers, e-commerce | #0326, #0628, #0924 |
| | `consumer.food_beverage_tobacco` | Food, beverages, brewers, tobacco | #0087, #0300, #0598 |
| | `consumer.luxury_apparel` | Luxury goods, jewellery, apparel | #0077, #0484, #0500 |
| | `consumer.leisure_travel_gaming` | Hotels, casinos, tourism, restaurants, sports franchises as businesses | #0151, #0238, #0277 |
| | `consumer.household_personal` | Appliances, personal care, toys, consumer services | #0022, #0983, #0999 |
| `health_care` | `health_care.pharma_biotech` | Drugmakers, biotech | #0044, #0401, #0840 |
| | `health_care.devices_services` | Medical devices, health services | #0114, #0769, #0779 |
| `technology` | `technology.semiconductors` | Chips, memory, LEDs, chip equipment | #0029, #0431, #0459 |
| | `technology.hardware` | Computers, phones, displays, telecom equipment, electronics | #0265, #0346, #0623 |
| | `technology.software_internet` | Software, internet platforms, IT services | #0269, #0605, #0793 |
| `communication` | `communication.telecom_services` | Fixed and mobile operators, spectrum | #0180, #0654, #0798 |
| | `communication.media_entertainment` | TV, publishing, advertising, entertainment | #0231, #0357, #0998 |
| `utilities` | `utilities.power` | Electricity generation and distribution, including nuclear operators | #0053, #0295, #0600 |
| | `utilities.gas_water` | Gas distribution, water | #0369, #0519, #0721 |
| `real_estate` | `real_estate.developers` | Developers, homebuilders, land | #0016, #0501, #0578 |
| | `real_estate.investment` | Landlords, REITs, commercial property investment | #0113, #0426, #0871 |
| `agriculture` | `agriculture.production_trade` | Farming, livestock, crop and soft-commodity production, agri-trading and handling | #0283, #0340, #0509 |

Following rule 4, use a parent (for example `financials`) only when the text
shows the industry but no child fits.

---

## 7. `structural_themes` (zero or more)

Assign a theme **only when the text explicitly frames the article as part of
a long-term trend or persistent mechanism** (rule 7). Naming a single event
that belongs to the trend is not enough. Example: a Greek bond auction is not
by itself the debt-crisis theme. A Greek bond auction "as the region's
sovereign-debt crisis spreads" is.

| Id | Definition | Explicit cues that qualify | Examples |
|---|---|---|---|
| `euro_area_sovereign_debt_crisis` | The euro-area debt crisis as a persistent process: contagion, bailouts, the bank–sovereign loop, banking union, austerity in member states. | "debt crisis", "contagion", "bailout", "break-up", "firewall" | #0024, #0266, #0427, #0558, #0839 |
| `post_crisis_financial_reform` | Regulatory overhaul after 2008: Dodd-Frank, Basel, Solvency II, bonus rules, too-big-to-fail, structural separation. | "overhaul", "response to the crisis", "too big to fail", named reforms | #0019, #0122, #0270, #0601, #0981 |
| `crisis_legacy_and_bailout_exit` | Working through the 2008 crisis: exits from bailouts, state bank stakes, foreclosure overhang, crisis-era litigation. | "TARP", "bailed out in 2008", "taxpayers", "foreclosure" | #0055, #0244, #0685, #0841, #0910 |
| `unconventional_monetary_policy` | QE, LTROs, negative rates, tapering, and their effects on asset prices and the search for yield. | "bond purchases", "quantitative easing", "tapering", "monetary printing" | #0086, #0088, #0739, #0803, #0866 |
| `fiscal_consolidation_and_public_debt` | Persistent public-debt burdens and austerity: fiscal cliff, debt ceiling, underfunded pensions, local-government debt. | "austerity", "fiscal cliff", "debt ceiling", "pension shortfall", "% of GDP" | #0299, #0475, #0627, #0711, #0843 |
| `currency_tensions_and_global_imbalances` | Competitive devaluation, global imbalances, and the reserve-currency system. | "currency war", "imbalances", "Plaza Accord", "reserve currency" | #0071, #0091, #0417, #0763 |
| `china_rebalancing_and_slowdown` | China's structural slowdown, its shift to consumption, rising labour costs, and reliance on land finance. | "slowest growth in", "rebalancing", "rising wages", "land revenue" | #0388, #0680, #0681, #0960 |
| `renminbi_internationalisation_and_china_opening` | Liberalisation of China's currency and capital markets. | "convertibility", "internationalisation", "opening its bond market" | #0144, #0706, #0792 |
| `emerging_market_growth_and_capital_flows` | Growth shifting to emerging markets, a rising middle class, surges or reversals of capital flows. | "demand shifts to Asia", "middle class", "capital inflows", "hot money" | #0052, #0070, #0121, #0347, #0736 |
| `energy_transition_and_climate_policy` | Shift to low-carbon energy, carbon pricing, climate disclosure. | "cut carbon emissions", "clean energy", "cap-and-trade", "carbon disclosure" | #0029, #0061, #0625, #0666, #0725 |
| `nuclear_policy_after_fukushima` | Reassessment of nuclear power after March 2011. | "reconsider atomic energy", "nuclear exit", "after Fukushima" | #0175, #0295, #0363, #0656 |
| `energy_security_and_market_reform` | Security of energy supply, unconventional supply (shale, oil sands), energy-subsidy reform. | "energy security", "shale", "oil sands", "fuel subsidies" | #0378, #0647, #0689 |
| `resource_nationalism` | States asserting control over resources or foreign-owned firms: expropriation, indigenisation, resource taxes. | "seizure", "expropriation", "51 percent to locals", "resource tax" | #0008, #0310, #0535, #0788, #0990 |
| `commodity_demand_and_scarcity` | Long-run commodity demand (especially China) or depletion of supply. | "consumption by 2015", "peak gold", "stockpiles shrinking the most" | #0085, #0179, #0746 |
| `middle_east_political_transition` | The 2011– Arab uprisings and their economic consequences. | "unrest spreading", "uprising", "anniversary of protests" | #0150, #0177, #0302, #0581 |
| `demographic_change` | Ageing, population decline, emigration, and their economic effects. | "aging population", "population decline", "exodus of staff" | #0187, #0678, #0727, #0944 |
| `digital_transformation_and_cyber_risk` | Digitalisation of business and finance, and persistent cyber threats. | "big data", "cloud computing", "cyber attacks", "virtual currency" | #0403, #0682, #0793, #0806, #0997 |
| `pharma_patent_cliff` | Drug revenue lost to patent expiries and generics. | "patent expirations", "generic competition", "copycat version" | #0044, #0110, #0253, #0364, #0840 |
| `industry_consolidation` | A sector consolidating through alliances, mergers or exits. | "consolidation", "alliances and joint ventures", "exiting" | #0021, #0743 (thin support: see section 9) |
| `housing_cycles_and_asset_bubbles` | Persistent housing booms, busts or bubbles, and policies against them. | "bubble", "curb speculation", "shortage of homes" | #0359, #0411, #0782, #0865 |
| `tax_transparency_and_offshore_evasion` | The crackdown on offshore accounts and bank secrecy. | "undeclared offshore accounts", "tax-evasion agreement" | #0137, #0288, #0771 |
| `islamic_finance_growth` | Growth of sharia-compliant finance. | "sukuk", "Islamic banks" | #0076, #0274 |

**Candidate themes I did not adopt** (too few observations, or overlapping
with a theme above): inequality, student debt, private-label securitisation
revival, smartphone patent wars, airline-specific consolidation (merged into
`industry_consolidation`), food-price inflation (merged into
`commodity_demand_and_scarcity`).

---

## 8. Worked examples

These follow the codebook strictly. They can **differ from the free-text
cues** in `osservazioni.md`, which were written before the codebook existed.

**#0046 — "Chevron Second-Quarter Profit Rises as Energy Demand Increases"**
```json
{"financial_scope":"financial","topics":["corporate.earnings_and_guidance"],
 "geographies":["US"],"sectors":["energy.oil_gas"],"structural_themes":[],
 "empty_reasons":{"structural_themes":"not_applicable"}}
```
A single earnings report, so no structural theme (rule 7).

**#0160 — "LITEMAX ELECTRON February Sales Rise 34.93% (Table) : 4995 TT"**
```json
{"financial_scope":"financial","topics":["corporate.operating_data"],
 "geographies":["TW"],"sectors":[],"structural_themes":[],
 "empty_reasons":{"sectors":"no_evidence","structural_themes":"not_applicable"}}
```
The text does not say what the company makes (choice H). The cue
"technology_hardware" in `osservazioni.md` came from the name alone, so it
is not used. `TW` comes from "Taiwan Stock Exchange" in the text.

**#0427 — "Portugal to Test Market With Longest Maturity Sale Since Financial Rescue"**
```json
{"financial_scope":"financial",
 "topics":["policy.sovereign_debt_and_official_support","markets.fixed_income.sovereign"],
 "geographies":["PT"],"sectors":[],
 "structural_themes":["euro_area_sovereign_debt_crisis"],
 "empty_reasons":{"sectors":"not_applicable"}}
```
A sovereign issuer is not a sector (rule 6). The text explicitly links the
sale to the EU/IMF rescue.

**#0516 — "ECB Keeps Rate at 1% as Economy Shrinks, Price Risks Grow"**
```json
{"financial_scope":"financial","topics":["policy.monetary"],
 "geographies":["euro_area"],"sectors":[],
 "structural_themes":["euro_area_sovereign_debt_crisis"],
 "empty_reasons":{"sectors":"not_applicable"}}
```

**#0009 — "Slovak Opposition Parties Seek to Form New Cabinet as President Taps Fico"**
```json
{"financial_scope":"non_financial","topics":["general.politics_and_elections"],
 "geographies":["SK"],"sectors":[],"structural_themes":[],
 "empty_reasons":{"sectors":"not_applicable","structural_themes":"not_applicable"}}
```
Spending cuts are mentioned only as context (decision D1).

**#0018 — "Serena Williams' Serve, Power Help Defeat Maria Sharapova at Wimbledon"**
```json
{"financial_scope":"out_of_scope","topics":[],"geographies":[],"sectors":[],
 "structural_themes":[],
 "empty_reasons":{"topics":"out_of_scope_article","geographies":"out_of_scope_article",
  "sectors":"out_of_scope_article","structural_themes":"out_of_scope_article"}}
```

**#0368 — video blurb, "Jerram Expects U.S. Economy Will Escape Double Dip"**
```json
{"financial_scope":"financial","topics":["macro.growth_and_activity"],
 "geographies":["US"],"sectors":[],"structural_themes":[],
 "empty_reasons":{"sectors":"not_applicable","structural_themes":"not_applicable"}}
```
The item has no article body. It is classified on its headline and
description (choice A2).

---

## 9. Limits of this draft

- **The observations were based on the headline and the first 320–700
  characters of each article,** not the full text. Some classes may be
  under-represented. Structural themes in particular are often discussed
  later in an article.
- **The sample covers 2009–2013 only** (2010–2013 in practice). The raw data
  before 2010 has few articles and was not seen.
- **The example ids** point to observations whose content fits the class.
  They have not been annotated by a person.
- **`industry_consolidation` has thin support** in the observations (two
  clear examples). Consider dropping it after review.
- **The boundary between classes** (for example `markets.fx` vs
  `policy.fx_and_capital_flows`, or `macro.*` vs `policy.*`) has not been
  tested for inter-annotator agreement.

## 10. Decisions by the user (2026-12-05)

| # | Question | Decision |
|---|---|---|
| D1 | Political articles that mention public finances in passing | `non_financial`: the main subject decides. |
| D2 | Meaning of `out_of_scope` | Everything outside economic and public affairs (sports, culture, lifestyle, ordinary crime, weather). `non_financial` is kept for public affairs such as politics. |
| D3 | Automated items (company sales tables, issue notices, money-market tables) | Classified like any other article; no extra field. |
| D4 | Country labels | ISO 3166-1 alpha-2 codes (`US`, `GB`, `CN`, `IT`). |
| D5 | Language | English for both text and labels. |
