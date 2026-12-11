"""
Companies & Corporate Debt Facility Dataset for Credit Risk Analysis.

Contains metadata for 14 corporate & banking borrowers across Group A (distressed)
and Group B (healthy controls), aligned with commercial banking facility standards
(facility type, commitment, utilization/EAD, seniority/collateral, LGD, and internal
regulatory grade mapping).
"""

COMPANIES = [
    # Group A: Distressed Companies
    {
        "name": "Bed Bath & Beyond",
        "ticker": "BBBY",
        "sector": "retail",
        "group": "A",
        "facility_id": "FAC-BBBY-ABL01",
        "facility_type": "Asset-Based Revolving Credit Facility (ABL)",
        "commitment_M": 1130.0,
        "utilization_pct": 0.88,
        "lgd": 0.35,
        "seniority": "First-Lien Secured",
        "covenant_threshold": "Min Fixed Charge Coverage >= 1.00x",
    },
    {
        "name": "Party City",
        "ticker": "PRTY",
        "sector": "retail",
        "group": "A",
        "facility_id": "FAC-PRTY-TLB01",
        "facility_type": "Senior Secured Term Loan B & Revolver",
        "commitment_M": 640.0,
        "utilization_pct": 0.85,
        "lgd": 0.45,
        "seniority": "First-Lien Secured",
        "covenant_threshold": "Max Net Leverage <= 5.50x",
    },
    {
        "name": "Rite Aid",
        "ticker": "RAD",
        "sector": "retail",
        "group": "A",
        "facility_id": "FAC-RAD-FILO01",
        "facility_type": "Senior Secured ABL & FILO Term Loan",
        "commitment_M": 2850.0,
        "utilization_pct": 0.91,
        "lgd": 0.40,
        "seniority": "First-Lien / FILO",
        "covenant_threshold": "Min Excess Availability >= $175M",
    },
    {
        "name": "WeWork",
        "ticker": "WE",
        "sector": "baseline",
        "group": "A",
        "facility_id": "FAC-WE-LC01",
        "facility_type": "Senior Secured Letter of Credit & Notes Facility",
        "commitment_M": 1750.0,
        "utilization_pct": 0.92,
        "lgd": 0.55,
        "seniority": "Senior Secured / Junior Priority",
        "covenant_threshold": "Min Liquidity >= $500M",
    },
    {
        "name": "Credit Suisse",
        "ticker": "CS",
        "sector": "bank",
        "group": "A",
        "facility_id": "FAC-CS-IBL01",
        "facility_type": "Syndicated Interbank Liquidity & Counterparty Line",
        "commitment_M": 5000.0,
        "utilization_pct": 0.78,
        "lgd": 0.45,
        "seniority": "Senior Unsecured Counterparty",
        "covenant_threshold": "CET1 >= 10.0% & LTD <= 110%",
    },
    {
        "name": "Silicon Valley Bank",
        "ticker": "SIVB",
        "sector": "bank",
        "group": "A",
        "facility_id": "FAC-SIVB-FED01",
        "facility_type": "Wholesale Funding & Institutional Credit Line",
        "commitment_M": 3200.0,
        "utilization_pct": 0.82,
        "lgd": 0.45,
        "seniority": "Senior Unsecured",
        "covenant_threshold": "CET1 >= 10.5% & Deposit Stability",
    },
    {
        "name": "Venator Materials",
        "ticker": "VNTR",
        "sector": "chemical",
        "group": "A",
        "facility_id": "FAC-VNTR-TLB01",
        "facility_type": "Senior Secured Term Loan B & Revolving Credit",
        "commitment_M": 725.0,
        "utilization_pct": 0.86,
        "lgd": 0.45,
        "seniority": "First-Lien Secured",
        "covenant_threshold": "Min Interest Coverage >= 2.00x",
    },
    # Group B: Healthy Companies
    {
        "name": "Target",
        "ticker": "TGT",
        "sector": "retail",
        "group": "B",
        "facility_id": "FAC-TGT-RCF01",
        "facility_type": "Syndicated Multi-Year Revolving Credit Facility",
        "commitment_M": 3500.0,
        "utilization_pct": 0.18,
        "lgd": 0.35,
        "seniority": "Senior Unsecured",
        "covenant_threshold": "Max Debt/EBITDA <= 3.50x",
    },
    {
        "name": "Costco",
        "ticker": "COST",
        "sector": "retail",
        "group": "B",
        "facility_id": "FAC-COST-RCF01",
        "facility_type": "Syndicated Revolving Credit & Commercial Paper Backstop",
        "commitment_M": 1500.0,
        "utilization_pct": 0.12,
        "lgd": 0.30,
        "seniority": "Senior Unsecured",
        "covenant_threshold": "Min Interest Coverage >= 5.00x",
    },
    {
        "name": "JPMorgan Chase",
        "ticker": "JPM",
        "sector": "bank",
        "group": "B",
        "facility_id": "FAC-JPM-IBL01",
        "facility_type": "Institutional Repo & Interbank Credit Line",
        "commitment_M": 7500.0,
        "utilization_pct": 0.25,
        "lgd": 0.35,
        "seniority": "Senior Unsecured Counterparty",
        "covenant_threshold": "CET1 >= 11.5% & NPL <= 2.0%",
    },
    {
        "name": "Goldman Sachs",
        "ticker": "GS",
        "sector": "bank",
        "group": "B",
        "facility_id": "FAC-GS-IBL01",
        "facility_type": "Global Markets Liquidity & Counterparty Facility",
        "commitment_M": 6000.0,
        "utilization_pct": 0.28,
        "lgd": 0.35,
        "seniority": "Senior Unsecured Counterparty",
        "covenant_threshold": "CET1 >= 11.5% & NPL <= 2.5%",
    },
    {
        "name": "Air Products and Chemicals",
        "ticker": "APD",
        "sector": "chemical",
        "group": "B",
        "facility_id": "FAC-APD-RCF01",
        "facility_type": "Senior Unsecured Syndicated Revolving Facility",
        "commitment_M": 2500.0,
        "utilization_pct": 0.20,
        "lgd": 0.35,
        "seniority": "Senior Unsecured",
        "covenant_threshold": "Max Leverage <= 3.75x",
    },
    {
        "name": "Microsoft",
        "ticker": "MSFT",
        "sector": "baseline",
        "group": "B",
        "facility_id": "FAC-MSFT-RCF01",
        "facility_type": "Investment-Grade Revolving Credit Facility",
        "commitment_M": 5000.0,
        "utilization_pct": 0.10,
        "lgd": 0.25,
        "seniority": "Senior Unsecured",
        "covenant_threshold": "Min Interest Coverage >= 8.00x",
    },
    {
        "name": "Apple",
        "ticker": "AAPL",
        "sector": "baseline",
        "group": "B",
        "facility_id": "FAC-AAPL-RCF01",
        "facility_type": "Commercial Paper Backup & Liquidity Facility",
        "commitment_M": 5000.0,
        "utilization_pct": 0.12,
        "lgd": 0.25,
        "seniority": "Senior Unsecured",
        "covenant_threshold": "Min Liquidity Buffer >= 0.90x",
    },
]


def get_distressed_companies():
    """Returns list of distressed companies (Group A)."""
    return [c for c in COMPANIES if c["group"] == "A"]


def get_healthy_companies():
    """Returns list of healthy companies (Group B)."""
    return [c for c in COMPANIES if c["group"] == "B"]


def get_companies_by_sector(sector: str):
    """Returns list of companies matching the given sector."""
    return [c for c in COMPANIES if c["sector"] == sector.lower()]


def get_facility_profile(ticker: str):
    """Returns corporate debt facility profile and Exposure at Default (EAD) for a ticker."""
    for c in COMPANIES:
        if c["ticker"] == ticker:
            ead = round(c["commitment_M"] * c["utilization_pct"], 2)
            return {
                "facility_id": c["facility_id"],
                "facility_type": c["facility_type"],
                "commitment_M": c["commitment_M"],
                "utilization_pct": c["utilization_pct"],
                "ead_M": ead,
                "lgd": c["lgd"],
                "seniority": c["seniority"],
                "covenant_threshold": c["covenant_threshold"],
            }
    return None

