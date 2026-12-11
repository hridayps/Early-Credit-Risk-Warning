# Early Credit Risk Warning System

### *Predictive Risk Analysis Framework* | [**Live Intelligent Solution Dashboard →**](https://hridayps.github.io/Early-Credit-Risk-Warning/)

An automated credit risk early-warning framework aligned with commercial banking standards to evaluate corporate debt facilities, validate financial datasets, quantify default probabilities, monitor threshold breaches for proactive exception escalation, and present concise, data-driven stakeholder commentary in an interactive **Intelligent Solution Dashboard**.

---

## Key Highlights & Empirical Results

- **Automated Commercial Banking Framework (`1,710/1,710` Validation Checks Passed)**: Validates 112 quarterly financial records and 14 corporate & institutional debt facilities (**\$46,295.0M** committed / **\$18,854.4M** Exposure at Default) across schema completeness, accounting identities, market price coverage, and LGD/utilization bounds (`src/data_validator.py`).
- **Multi-Model Classification & Default Probability Quantification**: Benchmarks **Logistic Regression** (CV ROC-AUC `0.9955`), **Random Forest** (CV ROC-AUC `1.0000`), and **Gradient Boosting** (CV ROC-AUC `0.9962`) across core financial ratios and Merton Distance-to-Default (DD), quantifying facility Expected Loss (`EL = PD × LGD × EAD`).
- **13.7 Months (`4.57 Quarters`) Average Advance Warning | `0.0%` False Positive Rate**: Across 7 distressed 2023 collapses (Credit Suisse, Silicon Valley Bank, Bed Bath & Beyond, Party City, Rite Aid, WeWork, Venator Materials), the framework breached the 60% escalation threshold an average of `4.57 quarters` early with `0/7` false positives across healthy controls (JPMorgan Chase, Goldman Sachs, Apple, Microsoft, Costco, Target, Air Products).
- **Proactive Governance & Exception Escalation (`CTRL-01`–`CTRL-06`)**: Monitors quarterly risk movements (`ΔPD`, `ΔDD`, rating migration) and ratio thresholds, routing breaches into a **4-Tier Exception Escalation** workflow (`Tier 0 Normal` → `Tier 1 Watchlist` → `Tier 2 Formal Exception Escalation` → `Tier 3 Critical Workout`) with `0` healthy false escalations (`src/governance_monitor.py`).
- **Interactive Intelligent Solution Dashboard**: Deployed via GitHub Pages (`docs/index.html`) and Streamlit (`dashboard/app.py`) to track risk movements, facility Expected Loss, escalation SLAs, and concise **stakeholder commentary for credit risk reviews**.

---

## Architecture & Pipeline Stages

`python src/run_pipeline.py` (or `python start.py`) orchestrates 6 automated stages plus dashboard synchronization:

1. **Financial Dataset & Facility Validation (`src/data_validator.py`)**: Audits required non-bank & bank financial fields, accounting bounds (`NPL ≤ Total Loans`, `CET1 ≤ RWA`, `Current Assets ≤ Total Assets`), equity price coverage, and facility LGD/utilization limits → `data/validation_report.json`.
2. **Sector-Tailored Financial Ratio Engine (`src/ratio_engine.py`, `src/generate_ratio_signals.py`)**:
   - **Corporate Debt Facilities (Non-Banks)**: Altman Z-Score, Debt/EBITDA, Interest Coverage (`EBIT / Interest Expense`), Current Ratio, and Quarter-over-Quarter Cash Burn Rate.
   - **Banking Counterparties**: CET1 Capital Ratio, Loan-to-Deposit Ratio (LTD), Non-Performing Loan (NPL) Ratio, Net Interest Margin (NIM), and Bank Leverage Ratio.
3. **Merton Structural Distance-to-Default (`src/distance_to_default.py`, `src/generate_dtd_signals.py`)**: Solves the non-linear Black-Scholes-Merton system for asset value ($V_A$) and asset volatility ($\sigma_A$) from daily equity volatility to compute Distance-to-Default ($DD$) and structural $PD = \Phi(-DD)$.
4. **Multi-Model Classification & Expected Loss (`src/composite_score.py`)**: Evaluates Logistic Regression, Random Forest, and Gradient Boosting via 5-Fold Stratified Cross-Validation, attributes top risk drivers, assigns commercial banking regulatory grades (`Pass`, `Special Mention`, `Substandard`, `Doubtful / Critical`), and computes facility Expected Loss ($EL = PD \times LGD \times EAD$) → `data/model_comparison.json`, `data/composite_credit_scores.csv`.
5. **Proactive Governance, Exception Escalation & Stakeholder Commentary (`src/governance_monitor.py`)**: Evaluates 6 control rules (`CTRL-01` to `CTRL-06`), tracks QoQ score/DD movements and rating migrations, assigns 4-tier SLA escalations, and generates credit-risk-review stakeholder commentary → `data/governance_register.csv`, `data/exception_escalations.json`.
6. **Formal Backtest & Dashboard Sync (`src/backtest.py`, `src/sync_dashboard_data.py`)**: Quantifies advance warning quarters and false-positive rates (`data/backtest_summary.json`) and synchronizes live outputs into `dashboard/index.html` and `docs/index.html`.

---

## Classification Model Benchmark (5-Fold Stratified CV)

| Classification Model | Role | CV ROC-AUC | CV F1-Score | Precision | Recall | Brier Score |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Logistic Regression (Calibrated Scorecard)** | Primary Production Scorecard | 0.9955 | 0.9533 | 1.0000 | 0.9107 | 0.0677 |
| **Random Forest Classifier** | Non-Linear Ensemble Benchmark | 1.0000 | 0.9910 | 1.0000 | 0.9821 | 0.0081 |
| **Gradient Boosting Classifier** | Boosted Decision Tree Benchmark | 0.9962 | 0.9910 | 1.0000 | 0.9821 | 0.0089 |

---

## Credit Opportunity Memorandum (Case Study)

The framework's Credit Suisse findings—where Merton Distance-to-Default dropped to **1.74** in **2022Q2** (implied PD `4.12%`) while reported CET1 remained above `13%`, giving **3 quarters** of advance warning prior to the March 2023 UBS rescue—are synthesized in an institutional credit memorandum:

**[View Full Credit Opportunity Memo (PDF)](reports/Credit_Opportunity_Memo_CreditSuisse.pdf)** | **[Markdown Version](reports/Credit_Opportunity_Memorandum_CS.md)**

---

## Project Structure

```text
Early-Credit-Risk-Warning/
├── start.py                            # End-to-end pipeline & dashboard launcher
├── requirements.txt                    # Python dependencies
├── research_note.md                    # Quantitative & governance methodology note
├── docs/
│   └── index.html                      # Deployed GitHub Pages Intelligent Solution Dashboard
├── dashboard/
│   ├── index.html                      # Standalone interactive HTML/JS Intelligent Solution Dashboard
│   └── app.py                          # Streamlit Intelligent Solution Dashboard
├── src/
│   ├── companies.py                    # 14-borrower & corporate debt facility registry
│   ├── fetch_data.py                   # Quarterly financial & daily price series loader
│   ├── data_validator.py               # Automated dataset & facility validation engine
│   ├── ratio_engine.py                 # Dual-path Corporate vs. Bank financial ratio engine
│   ├── generate_ratio_signals.py       # Batch ratio signal generator
│   ├── distance_to_default.py          # Merton (1974) non-linear DD solver
│   ├── generate_dtd_signals.py         # Batch Merton DD generator
│   ├── composite_score.py              # Multi-model classification, risk drivers, & facility EL
│   ├── governance_monitor.py           # Control rules, exception escalation & stakeholder commentary
│   ├── backtest.py                     # Advance warning lead-time & false-positive audit
│   ├── sync_dashboard_data.py          # Syncs pipeline artifacts into static HTML dashboards
│   └── run_pipeline.py                 # 6-stage pipeline orchestrator
├── data/                               # Validated CSV signals, JSON models, governance & backtest outputs
└── reports/                            # Credit Suisse Credit Opportunity Memorandum (PDF/HTML/MD)
```

---

## Quick Start

```bash
pip install -r requirements.txt
python start.py
```

Or run the pipeline and Streamlit Intelligent Solution Dashboard separately:

```bash
python src/run_pipeline.py
streamlit run dashboard/app.py
```
