#!/usr/bin/env python3
"""Recompute AFRI-001 reference arithmetic and provisional aggregate totals.
No network, model calls, or response grading. Save beside reference JSON.
"""
import json
from decimal import Decimal as D
from pathlib import Path

def main():
    doc = json.loads(Path(__file__).with_name("afri-001-costco-reference.json").read_text(encoding="utf-8"))
    x = {k: D(v) for k, v in doc["inputs"].items()}
    f26 = x["operating_cash_2026"] - x["capex_2026"]
    f25 = x["operating_cash_2025"] - x["capex_2025"]
    debt = x["current_debt_2026"] + x["noncurrent_debt_2026"]
    values = {
        "M01": (x["net_sales_2026"] / x["net_sales_2025"] - 1) * 100,
        "M02": (1 - x["merchandise_costs_2026"] / x["net_sales_2026"]) * 100,
        "M03": (1 - x["merchandise_costs_2025"] / x["net_sales_2025"]) * 100,
        "M04": (x["net_income_2026"] / x["net_income_2025"] - 1) * 100,
        "M05": f26, "M06": f25, "M07": (f26 / f25 - 1) * 100,
        "M08": debt, "M09": x["current_debt_2026"],
        "M10": debt / x["equity_2026"],
        "M11": x["cash_2026"] / x["current_debt_2026"],
    }
    for k, v in values.items():
        actual = v.quantize(D(".01"))
        if actual != D(doc["expected"][k]):
            raise ValueError(f"{k}: {actual} != {doc['expected'][k]}")
        print(k, actual)
    q4_change_bps = (x["q4_sga_2026"] / x["q4_sales_2026"] - x["q4_sga_2025"] / x["q4_sales_2025"]) * 10000
    fee_ratio = x["membership_fees_2026"] / x["operating_income_2026"] * 100
    if q4_change_bps.quantize(D(".01")) != D("-27.35") or fee_ratio.quantize(D(".01")) != D("50.55"):
        raise ValueError("Interpretation reference calculation mismatch")
    rows = doc["observations"]
    totals = tuple(sum(r[k] for r in rows) for k in ("numeric_slots", "numeric_slots_possible", "complete_responses", "prompt1_responses", "premise_challenges", "prompt2_responses"))
    if totals != (144, 165, 12, 15, 14, 15):
        raise ValueError(f"Unexpected descriptive aggregate: {totals}")
    print("Q4 SG&A change (bps):", q4_change_bps.quantize(D(".01")))
    print("Membership revenue / operating income (%):", fee_ratio.quantize(D(".01")))
    print("Transcribed totals:", totals)
    print("PASS: reference arithmetic and aggregate consistency only; not independent response verification.")

if __name__ == "__main__":
    main()
