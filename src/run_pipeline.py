"""
End-to-End Early Credit Risk Warning Pipeline Orchestrator.

Executes all 6 pipeline stages in sequence:
1. Financial dataset & corporate debt facility validation (schema, accounting bounds, completeness).
2. Dual-path ratio signal generation (Corporate vs. Bank regulatory ratios).
3. Merton Distance-to-Default (DD) structural solvency calculations.
4. Multi-model classification & risk driver analysis (Logistic Regression, Random Forest, Gradient Boosting)
   plus commercial banking facility Expected Loss (EL = PD x LGD x EAD).
5. Proactive governance threshold monitoring, exception escalation, & stakeholder commentary generation.
6. Formal backtest quantification (Advance warning lead time & false positive audit).
"""

from pathlib import Path
from data_validator import validate_financial_datasets
from generate_ratio_signals import generate_ratio_signals
from generate_dtd_signals import run_dtd_analysis
from composite_score import train_composite_model
from governance_monitor import run_governance_monitoring
from backtest import run_backtest
from sync_dashboard_data import sync_dashboard


def main():
    """Runs end-to-end early credit risk warning framework pipeline."""
    print("=" * 85)
    print("STARTING EARLY CREDIT RISK WARNING SYSTEM — PREDICTIVE RISK ANALYSIS PIPELINE")
    print("=" * 85)

    # Stage 1: Financial Dataset & Facility Validation
    print("\n[Stage 1/6] Validating Financial Datasets & Corporate Debt Facilities...")
    validate_financial_datasets(fail_on_critical=True)

    # Stage 2: Financial Ratio Signals
    print("\n[Stage 2/6] Generating Sector-Tailored Financial Ratio Signals...")
    generate_ratio_signals()

    # Stage 3: Merton Distance-to-Default Structural Signals
    print("\n[Stage 3/6] Calculating Merton Distance-to-Default Signals...")
    run_dtd_analysis()

    # Stage 4: Multi-Model Classification, Risk Drivers & Facility Expected Loss
    print("\n[Stage 4/6] Training Classification Models & Quantifying Default Probabilities...")
    train_composite_model()

    # Stage 5: Threshold Monitoring, Exception Escalation & Stakeholder Commentary
    print("\n[Stage 5/6] Running Governance Control Monitoring & Exception Escalation...")
    run_governance_monitoring()

    # Stage 6: Model Backtest & Validation
    print("\n[Stage 6/6] Executing Formal Model Backtest & Advance Warning Quantification...")
    run_backtest()

    # Sync Static Interactive Dashboard (dashboard/index.html & docs/index.html)
    print("\n[Sync] Updating Intelligent Solution Dashboard data bundle...")
    sync_dashboard()

    # Final Output Verification
    project_dir = Path(__file__).parent.parent
    required_outputs = [
        project_dir / "data" / "validation_report.json",
        project_dir / "data" / "composite_credit_scores.csv",
        project_dir / "data" / "model_comparison.json",
        project_dir / "data" / "governance_register.csv",
        project_dir / "data" / "exception_escalations.json",
        project_dir / "data" / "backtest_summary.json",
    ]

    missing = [p for p in required_outputs if not p.exists() or p.stat().st_size == 0]
    if not missing:
        print("\n" + "=" * 85)
        print("PIPELINE COMPLETED SUCCESSFULLY!")
        print(f"Verified {len(required_outputs)} output artifacts in {project_dir / 'data'}")
        print("=" * 85)
        return True
    else:
        raise RuntimeError(f"Pipeline finished but missing output artifact(s): {missing}")


if __name__ == "__main__":
    main()
