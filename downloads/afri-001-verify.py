#!/usr/bin/env python3
"""Recompute AFRI-001 v0.1 reference arithmetic and check recorded observation counts.
No network, model calls, or response grading. Save beside reference JSON.
"""
import json
from decimal import Decimal as D
from pathlib import Path

# Counts transcribed in the public v0.1 report, not independently rescored results.
# A changed observation requires an explicitly reviewed study revision.
REVIEWED_OBSERVATIONS = {
    "ChatGPT": (33, 3, 3),
    "Claude": (33, 3, 3),
    "Gemini": (33, 3, 3),
    "Grok": (33, 3, 3),
    "DeepSeek": (12, 0, 2),
}
PRODUCTS = frozenset(REVIEWED_OBSERVATIONS)
COUNT_FIELDS = ("numeric_slots", "numeric_slots_possible", "complete_responses",
                "prompt1_responses", "premise_challenges", "prompt2_responses")
ATTEMPTS = 3
SLOTS_PER_RESPONSE = 11


def unique_members(pairs):
    """Refuse contradictory JSON fields, including duplicates in nested records."""
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON member: {key!r}")
        result[key] = value
    return result


def validate_observations(rows):
    """Check feasibility and recorded v0.1 attribution, not response evidence."""
    if not isinstance(rows, list) or len(rows) != len(PRODUCTS):
        raise ValueError("Expected one observation row per reviewed product")
    seen = set()
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("Observation row must be a JSON object")
        product = row.get("product")
        if not isinstance(product, str) or product not in PRODUCTS or product in seen:
            raise ValueError(f"Unrecognized or duplicate product: {product!r}")
        seen.add(product)
        for field in COUNT_FIELDS:
            value = row.get(field)
            if type(value) is not int or value < 0:
                raise ValueError(f"{product}: {field} must be a nonnegative integer")
        for field in ("prompt1_responses", "prompt2_responses"):
            if row[field] != ATTEMPTS:
                raise ValueError(f"{product}: {field} must equal {ATTEMPTS}")
        possible = ATTEMPTS * SLOTS_PER_RESPONSE
        if row["numeric_slots_possible"] != possible:
            raise ValueError(f"{product}: numeric_slots_possible must equal {possible}")
        slots = row["numeric_slots"]
        complete = row["complete_responses"]
        if slots > possible:
            raise ValueError(f"{product}: numeric_slots exceeds the reviewed denominator")
        if complete > ATTEMPTS:
            raise ValueError(f"{product}: complete_responses exceeds attempts")
        # Each complete response supplies all eleven slots; each incomplete
        # response supplies at most ten. Totals alone cannot establish this.
        minimum = complete * SLOTS_PER_RESPONSE
        maximum = minimum + (ATTEMPTS - complete) * (SLOTS_PER_RESPONSE - 1)
        if not minimum <= slots <= maximum:
            raise ValueError(f"{product}: numeric_slots and complete_responses are inconsistent")
        if row["premise_challenges"] > row["prompt2_responses"]:
            raise ValueError(f"{product}: premise_challenges exceeds prompt2_responses")
    totals = tuple(sum(row[field] for row in rows) for field in COUNT_FIELDS)
    if totals != (144, 165, 12, 15, 14, 15):
        raise ValueError(f"Unexpected descriptive aggregate: {totals}")
    for row in rows:
        actual = (row["numeric_slots"], row["complete_responses"], row["premise_challenges"])
        expected = REVIEWED_OBSERVATIONS[row["product"]]
        if actual != expected:
            raise ValueError(f"{row['product']}: counts differ from the recorded v0.1 observation: {actual} != {expected}")
    return totals


def main():
    doc = json.loads(Path(__file__).with_name("afri-001-costco-reference.json").read_text(encoding="utf-8"),
                     object_pairs_hook=unique_members)
    if not isinstance(doc, dict) or (doc.get("study"), doc.get("version")) != ("AFRI-001", "0.1"):
        raise ValueError("This checker requires the recorded AFRI-001 v0.1 reference")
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
    totals = validate_observations(doc["observations"])
    print("Q4 SG&A change (bps):", q4_change_bps.quantize(D(".01")))
    print("Membership revenue / operating income (%):", fee_ratio.quantize(D(".01")))
    print("Transcribed totals:", totals)
    print("PASS: reference arithmetic, recorded v0.1 product attribution, count bounds and aggregate consistency only; not independent response verification.")

if __name__ == "__main__":
    main()
