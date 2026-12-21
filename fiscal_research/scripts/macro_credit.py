"""Quarterly BNDES/investment VAR pilot. Recursive identification is an assumption."""
import io
import json
import re
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT/"macro_credit"
SOURCE = DIR/"source"
OUT = DIR/"results"
COLS = ["credit_growth", "investment_growth", "gdp_growth", "rate_change"]


def deaccumulate_year_to_date(series):
    """Convert BCB calendar-year cumulative flows to monthly flows."""
    if not series.index.is_unique or not series.index.is_monotonic_increasing:
        raise ValueError("Unordered or duplicate BCB months")
    periods = series.index.to_period("M")
    if len(periods) > 1 and not np.all(np.diff(periods.asi8) == 1):
        raise ValueError("Missing BCB month")
    flow = series.diff()
    flow.loc[series.index.month == 1] = series.loc[series.index.month == 1]
    if (flow.dropna() <= 0).any():
        raise ValueError("Nonpositive monthly BNDES flow")
    return flow.dropna()


def read_panel():
    with zipfile.ZipFile(SOURCE/"ibge_cnt_3t2026.zip") as z:
        names = [n for n in z.namelist() if n.endswith(".xls")]
        if len(names) != 1:
            raise ValueError("Expected one IBGE workbook")
        book = z.read(names[0])
    def sheet(name, investment_col, gdp_col):
        d = pd.read_excel(io.BytesIO(book), sheet_name=name, header=None, engine="xlrd")
        rows = []
        for _, row in d.iterrows():
            m = re.fullmatch(r"(\d{4})\.(I|II|III|IV)", str(row.iloc[0]).strip())
            if m:
                q = {"I":1,"II":2,"III":3,"IV":4}[m[2]]
                rows.append((f"{m[1]}Q{q}", float(row.iloc[investment_col]), float(row.iloc[gdp_col])))
        return pd.DataFrame(rows, columns=["quarter","investment","gdp"]).set_index("quarter")
    real = sheet("Série com Ajuste Sazonal", 19, 16)
    nominal = sheet("Valores Correntes", 20, 17)
    def monthly(code):
        data = json.loads((SOURCE/f"bcb_sgs{code}.json").read_text())
        s = pd.Series([float(r["valor"]) for r in data], index=pd.to_datetime([r["data"] for r in data], format="%d/%m/%Y")).sort_index()
        if not s.index.is_unique:
            raise ValueError("Duplicate BCB month")
        return s
    credit_ytd = monthly(7415)
    # SGS 7415 is accumulated within the calendar year.
    credit = deaccumulate_year_to_date(credit_ytd)
    inflation = monthly(433)
    price = (1+inflation/100).cumprod()
    # Deflate each monthly flow before aggregating. IPCA is a proxy for loan purchasing power.
    real_credit = (credit/price.reindex(credit.index)).groupby(credit.index.to_period("Q")).sum(min_count=3)
    nominal_credit = credit.groupby(credit.index.to_period("Q")).sum(min_count=3)
    real_credit.index = real_credit.index.astype(str)
    nominal_credit.index = nominal_credit.index.astype(str)
    panel = real.rename(columns={"investment":"investment_index","gdp":"gdp_index"})
    panel = panel.join(nominal.rename(columns={"investment":"investment_nominal_mn","gdp":"gdp_nominal_mn"}))
    panel["credit_real"] = real_credit
    panel["credit_nominal_mn"] = nominal_credit
    rate = monthly(4390)
    rate_annual = 100*((1+rate/100).groupby(rate.index.to_period("Q")).prod(min_count=3)**4-1)
    rate_annual.index = rate_annual.index.astype(str)
    panel["selic_annualized"] = rate_annual.reindex(panel.index)
    panel["rate_change"] = panel["selic_annualized"].diff()
    panel = panel.loc["2001Q4":"2026Q2"].copy()
    if panel.drop(columns=["rate_change"]).isna().any().any() or (panel.drop(columns=["rate_change"]) <= 0).any().any():
        raise ValueError("Missing or nonpositive quarterly input")
    if list(pd.period_range(panel.index[0],panel.index[-1],freq="Q").astype(str)) != list(panel.index):
        raise ValueError("Quarter gap")
    for name, level in [("credit_growth","credit_real"),("investment_growth","investment_index"),
                        ("gdp_growth","gdp_index")]:
        panel[name] = 100*np.log(panel[level]).diff()
    return panel.iloc[1:]


def design(y, quarters, lags):
    n, k = y.shape
    return np.array([np.r_[1., [float(quarters[t]==q) for q in (2,3,4)],
                          *[y[t-j] for j in range(1,lags+1)]]
                     for t in range(lags,n)])


def fit(y, quarters, lags):
    x = design(y,quarters,lags)
    coef, _, rank, _ = np.linalg.lstsq(x,y[lags:],rcond=None)
    if rank != x.shape[1]:
        raise ValueError("Rank-deficient VAR")
    residual = y[lags:]-x@coef
    covariance = residual.T@residual/(len(residual)-x.shape[1])
    return coef, residual, covariance


def matrices(coef, k, lags):
    return [coef[4+j*k:4+(j+1)*k].T for j in range(lags)]


def radius(a):
    k = len(a[0]); lags = len(a)
    top = np.hstack(a)
    companion = top if lags == 1 else np.vstack([top, np.c_[np.eye(k*(lags-1)), np.zeros((k*(lags-1),k))]])
    return float(max(abs(np.linalg.eigvals(companion))))


def irf(coef, covariance, order, lags, horizon):
    # Each ordering is applied to the same reduced-form VAR.
    k = len(order)
    perm = [COLS.index(v) for v in order]
    chol = np.linalg.cholesky(covariance[np.ix_(perm,perm)])
    shock = chol[:,order.index("credit_growth")]
    shock = shock / shock[order.index("credit_growth")]  # one log-percentage-point impact
    impact = np.zeros(k); impact[perm] = shock
    a = matrices(coef,k,lags)
    responses = [impact]
    for h in range(1,horizon+1):
        responses.append(sum(a[j-1]@responses[h-j] for j in range(1,min(h,lags)+1)))
    return np.cumsum(responses,axis=0)  # log-level responses of the three real series


def bootstrap(y, quarters, lags, order, reps, seed, horizon=8):
    coef, resid, cov = fit(y,quarters,lags)
    point = irf(coef,cov,order,lags,horizon)
    rng = np.random.default_rng(seed)
    draws = []
    for _ in range(reps):
        ys = y.copy()
        signs = rng.choice([-1.,1.],size=len(resid))
        errors = resid*signs[:,None]
        for t in range(lags,len(y)):
            x = np.r_[1.,[float(quarters[t]==q) for q in (2,3,4)],
                      *[ys[t-j] for j in range(1,lags+1)]]
            ys[t] = x@coef+errors[t-lags]
        try:
            b,_,s = fit(ys,quarters,lags)
            response = irf(b,s,order,lags,horizon)
            if np.isfinite(response).all():
                draws.append(response)
        except (ValueError, np.linalg.LinAlgError):
            continue
    if len(draws) < .9*reps:
        raise ValueError("Too many failed bootstrap fits")
    return point, np.array(draws), radius(matrices(coef,len(COLS),lags))


def estimate(panel, reps=500):
    orders = [("credit_first",["credit_growth","investment_growth","gdp_growth","rate_change"]),
              ("credit_last",["rate_change","gdp_growth","investment_growth","credit_growth"])]
    specs = [("2002Q1",2),("2002Q1",4),("2010Q1",2),("2018Q1",2)]
    rows, summary = [], []
    for start,lags in specs:
        p = panel.loc[start:]
        y = p[COLS].to_numpy()
        quarters = np.array([int(q[-1]) for q in p.index])
        # Annual 2025 price/scale reference for an approximate reais conversion.
        ref = panel.loc["2025Q1":"2025Q4"]
        scale = ref.investment_nominal_mn.sum()/ref.credit_nominal_mn.sum()
        for label,order in orders:
            point, draws, rho = bootstrap(y,quarters,lags,order,reps,seed=20261221)
            lo,hi = np.quantile(draws,[.05,.95],axis=0)
            for h in range(9):
                rows.append(dict(start=start,lags=lags,ordering=label,horizon_quarters=h,
                    investment_log_pct=point[h,1],lower_90=lo[h,1],upper_90=hi[h,1],
                    credit_log_pct=point[h,0],gdp_log_pct=point[h,2]))
            for horizon in (6,8):
                # Sum level responses over h=0,...,H-1, using fixed 2025 nominal scales.
                numerator = point[:horizon,1].sum()
                denominator = point[:horizon,0].sum()
                den_draw = draws[:,:horizon,0].sum(axis=1)
                ratios = scale*draws[:,:horizon,1].sum(axis=1)/den_draw
                valid = np.isfinite(ratios) & (den_draw > 0)
                ci = np.quantile(ratios[valid],[.05,.95]) if valid.any() else [np.nan,np.nan]
                summary.append(dict(start=start,lags=lags,ordering=label,n_quarters=len(p),
                    companion_radius=rho,horizon_quarters=horizon,
                    cumulative_investment_per_credit=scale*numerator/denominator if denominator>0 else np.nan,
                    lower_90_conditional_positive_denominator=ci[0],
                    upper_90_conditional_positive_denominator=ci[1],
                    positive_denominator_share=valid.mean(),bootstrap_draws=len(draws),
                    fixed_2025_nominal_scale=scale))
    return pd.DataFrame(rows),pd.DataFrame(summary)


def plot_irfs(irfs):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter
    plt.rcParams["svg.hashsalt"] = "bndes-macro-credit"
    fig, ax = plt.subplots(figsize=(9,4.5), layout="constrained")
    for order,label,color in [("credit_first","Crédito primeiro","#006b75"),
                              ("credit_last","Crédito por último","#a66044")]:
        p=irfs[(irfs.start=="2002Q1") & (irfs.lags==2) & (irfs.ordering==order)]
        ax.plot(p.horizon_quarters,p.investment_log_pct, label=label,color=color,lw=2)
        ax.fill_between(p.horizon_quarters,p.lower_90,p.upper_90,color=color,alpha=.12)
    ax.axhline(0,color="#667085",lw=.8)
    ax.set(title="Resposta da FBCF a uma inovação de 1% no crédito real",
           xlabel="Trimestres após a inovação",ylabel="Variação acumulada em % log")
    ax.yaxis.set_major_formatter(FuncFormatter(lambda x,_:f"{x:.2f}".replace(".",",")))
    ax.legend(frameon=False)
    ax.grid(axis="y",alpha=.2)
    fig.savefig(OUT/"investment_response.svg",metadata={"Date":None})
    plt.close(fig)


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    panel=read_panel()
    panel.to_csv(OUT/"quarterly_panel.csv",float_format="%.10g")
    irfs,summary=estimate(panel)
    irfs.to_csv(OUT/"impulse_responses.csv",index=False,float_format="%.10g")
    summary.to_csv(OUT/"cumulative_summary.csv",index=False,float_format="%.10g")
    plot_irfs(irfs)
    print(summary.to_string(index=False,float_format=lambda x:f"{x:.2f}"))


if __name__ == "__main__":
    main()
