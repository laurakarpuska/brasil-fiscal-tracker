"""Reproduce conditional 2026 event and 2027 budget bridges from archived inputs."""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def rows(path):
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main():
    data = rows(ROOT / "data/monthly_2026-10/official_monthly.csv")
    by_month = {r["month"]: r for r in data}
    windows = []
    for year in (2025, 2026):
        months = [f"{year-1}-{m:02d}" for m in (11, 12)]
        months += [f"{year}-{m:02d}" for m in range(1, 11)]
        balance = sum(float(by_month[m]["bcb_primary_brl_mn"]) for m in months)
        gdp = float(by_month[f"{year}-10"]["gdp_12m_brl_mn"])
        windows.append((balance, gdp))
    observed = -100 * (windows[1][0] / windows[1][1] - windows[0][0] / windows[0][1])
    print(f"October rolling observed impulse: {observed:+.4f} pp")
    for amount_bn in (12.8, 13.6):
        correction = 100 * amount_bn * 1000 / windows[1][1]
        print(f"Conditional removal R${amount_bn:.1f}bn: {correction:+.4f} pp; "
              f"adjusted comparison {observed + correction:+.4f} pp")
    baseline = rows(ROOT / "data/internal_baseline.csv")
    b26, b27 = baseline
    start = float(b26["primary_brl_bn"]) / float(b26["gdp_brl_bn"])
    gdp = float(b27["gdp_brl_bn"])
    for label, balance in (("PLOA", 18.6), ("Congress", 43.8),
                           ("Internal November", float(b27["primary_brl_bn"])),
                           ("IFI October", -86.1)):
        print(f"{label}: {-100 * (balance / gdp - start):+.4f} pp")
    assert abs((43.8 - float(b27["primary_brl_bn"])) - 116.467) < 0.001
    assert abs(18.6 + 31.5 - 6.3 - 43.8) < 1e-8
    assert abs(observed + 0.044) < 0.002


if __name__ == "__main__":
    main()
