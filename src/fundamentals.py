import pandas as pd

CONCEPTS = {
    "revenue": ["Revenues",
                "RevenueFromContractWithCustomerExcludingAssessedTax",
                "SalesRevenueNet"],          # SalesRevenueNet = pre-2018 (ASC 606)
    "operating_income": ['OperatingIncomeLoss'],
    "da": ["DepreciationDepletionAndAmortization",
       "DepreciationAndAmortization",
       "DepreciationAmortizationAndAccretionNet"],
    "debt": ["LongTermDebt"],
    "short_term_debt": ['ShortTermBorrowings'],
    "cash": ['CashAndCashEquivalentsAtCarryingValue',
 'CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents'],
    # your M&A signature features
    "acquisitions": ["PaymentsToAcquireBusinessesNetOfCashAcquired"],
    "goodwill": ["Goodwill"],
    "goodwill_impairment": ["GoodwillImpairmentLoss"],
}
def flatten_facts(facts):
    gaap = facts["facts"]["us-gaap"]
    rows = []
    for concept, tags in CONCEPTS.items():
        for tag in tags:
            if tag not in gaap:
                continue
            for fact in gaap[tag]["units"].get("USD", []):
                rows.append({"concept": concept, "tag": tag, **fact})
    df = pd.DataFrame(rows)
    return df[["concept", "tag", "start", "end", "val", "form", "filed"]]
def keep_annual(flat):
    df = flat.copy()

    # Dates arrive as text ("2025-03-31"); convert so we can do date math
    for col in ["start", "end", "filed"]:
        df[col] = pd.to_datetime(df[col])

    # Flow facts (revenue, D&A...) cover a period: keep ~1-year periods only
    days = (df["end"] - df["start"]).dt.days
    is_annual_flow = days.between(350, 380)

    # Balance-sheet facts (cash, debt, goodwill) are snapshots: no start date
    is_instant = df["start"].isna()

    # Annual reports only; 10-K/A (amendments) excluded for now -- journal why
    is_10k = df["form"] == "10-K"

    return df[(is_annual_flow | is_instant) & is_10k].reset_index(drop=True)