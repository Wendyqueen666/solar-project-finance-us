from pathlib import Path
import pandas as pd, numpy as np, os
from scipy import stats
import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt

os.chdir(Path(__file__).parent)
P = Path("results")
P.mkdir(exist_ok=True)
N, T, G, R = "#122e47", "#007d79", "#d89a25", "#b34443"
mpl.rcParams.update(
    {
        "axes.spines.top": False,
        "axes.spines.right": False,
        "text.color": N,
        "axes.labelcolor": N,
        "axes.edgecolor": "#adbbc5",
        "font.size": 11,
        "axes.prop_cycle": mpl.cycler(color=[T, G, N, R]),
    }
)


def save(data, name):
    data.to_csv(P / (name + ".csv"), index=False)


def plot(title, note, h=5.4):
    f, ax = plt.subplots(figsize=(10, h))
    f.subplots_adjust(left=0.14, right=0.95, top=1 - 0.99 / h, bottom=0.78 / h)
    f.text(0.055, 1 - 0.37 / h, title, fontsize=17, weight="bold")
    f.text(0.055, 1 - 0.68 / h, note, fontsize=10, color="#476071")
    ax.set_axisbelow(True)
    ax.grid(axis="y", alpha=0.22)
    return ax


def end(name):
    plt.gcf().text(0.055, 0.025, source, fontsize=8, color="#476071")
    plt.savefig(P / (name + ".png"), dpi=150)
    plt.close()


states = "AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY".split()


def read(f):
    a = pd.read_excel(
        "raw/" + f + ".xlsx",
        header=int(f != "em"),
        usecols=[0, 1, 2, 3, 6 if f == "cap" else 4],
    )
    a.columns = ["year", "state", "type", "fuel", "v"]
    a = a[a.state.isin(states) & a.type.eq("Total Electric Power Industry")].copy()
    a.year = a.year.astype(int)
    a.v = pd.to_numeric(a.v, errors="coerce")
    return a.pivot(index=["state", "year"], columns="fuel", values="v")


gen = read("gen")
from scipy.optimize import brentq

source = "EIA state generation and capacity, 2010–2025   /   2024 PV cost benchmark   /   Illustrative real-dollar model"
cap = read("cap")
k = "Solar Thermal and Photovoltaic"
d = (
    pd.DataFrame({"MW": cap[k], "MWh": gen[k]})
    .reset_index()
    .sort_values(["state", "year"])
)
d["prior"] = d.groupby("state").MW.shift()
d = d.query("year>=2010 and MW>0").copy()
d["cf"] = d.MWh / ((d.prior + d.MW) / 2) / np.where(d.year % 4 == 0, 8784, 8760)
d["eligible"] = (d.prior >= 100) & d.cf.between(0.05, 0.4)
save(d, "production")
a = (
    d.query("eligible and year>=2023")
    .groupby("state")
    .cf.agg(["mean", "count"])
    .query("count==3")
    .sort_values("mean")
)
cf = a["mean"].median()
cost = pd.read_excel("raw/cost.xlsx", header=None)
assert cost.iloc[13, 0] == "Photovoltaic"
K = cost.iloc[13, 1] * 100000
t = np.arange(1, 31)


def pv(rate, output=cf):
    return (
        876000 * output * 0.995 ** (t - 1) / (1 + np.asarray(rate)[..., None]) ** t
    ).sum(axis=-1)


def expense(rate):
    return K + 2e6 * (1 - (1 + rate) ** -30) / rate


def price(rate, output=cf):
    return expense(rate) / pv(rate, output)


r = np.arange(3, 11) / 100
a["break_even_6"] = price(0.06, cf) * cf / a["mean"]
save(a.reset_index(), "state_benchmarks")
m = pd.DataFrame({"discount": r, "break_even": price(r)})
for p in [60, 80, 100]:
    m[str(p)] = (pv(r) * p - expense(r)) / 1e6
save(m, "discount_sensitivity")
flow = 876000 * cf * 0.995 ** (t - 1) * 80 - 2e6
irr = brentq(lambda x: pv(x) * 80 - expense(x), 0.00001, 0.3)
cash = np.r_[-K, flow / 1.06**t].cumsum() / 1e6
save(pd.DataFrame([dict(irr=irr, npv_million=cash[-1], factor=cf, capex=K)]), "metrics")
save(
    pd.DataFrame(
        {
            "year": range(31),
            "net_cash": np.r_[-K, flow],
            "cumulative_discounted_millions": cash,
        }
    ),
    "cash_flow",
)
print(len(a), cf, irr, K, m.round(2), a.iloc[[0, -1]])
ax = plot(
    "How much must a solar plant earn?",
    "Break-even real electricity price, $/MWh   /   100 MW, 30 operating years",
)
ax.plot(r * 100, m.break_even, "o-")
ax.set_xlabel("Real discount rate (%)")
end("break_even")
ax = plot(
    "Project value depends on the contracted price",
    "Net present value in millions of 2024 dollars",
)
for p in [60, 80, 100]:
    ax.plot(r * 100, m[str(p)], label=f"${p}/MWh")
ax.legend()
ax.axhline(0, c=N)
ax.set_xlabel("Real discount rate (%)")
end("npv")
ax = plot(
    "Discounted cash flow stays negative at 6%",
    "Cumulative discounted cash flow in millions of dollars   /   $80 per MWh, 6% real rate",
)
ax.plot(cash)
ax.axhline(0, c=N)
ax.set_xlabel("Year")
end("cash")
ax = plot(
    "State production benchmarks",
    "Mean implied capacity factor (%)   /   2023–2025 eligible fleets",
)
ax.bar(a.index, a["mean"] * 100)
ax.tick_params(axis="x", labelsize=8, rotation=90)
end("capacity")
ax = plot(
    "Output sensitivity at a common financing cost",
    "Break-even $/MWh by fleet productivity   /   6% real rate, uniform costs",
)
ax.bar(a.index, a.break_even_6, color=N)
ax.tick_params(axis="x", labelsize=8, rotation=90)
end("states")
ax = plot(
    "What changes when financing and output move together?",
    "Break-even $/MWh   /   lower values in teal",
)
v = np.arange(0.14, 0.31, 0.02)
grid = np.outer(cf / v, price(r))
im = ax.imshow(grid, aspect="auto", cmap="BrBG_r")
ax.grid(False)
ax.set(
    xticks=range(len(r)),
    xticklabels=np.round(r * 100).astype(int),
    yticks=range(len(v)),
    yticklabels=np.round(v * 100).astype(int),
    xlabel="Real discount rate (%)",
    ylabel="Capacity factor (%)",
)
for (i, j), x in np.ndenumerate(grid):
    ax.text(
        j,
        i,
        f"{x:.0f}",
        ha="center",
        va="center",
        color="white" if x < 60 or x > 135 else "black",
    )
end("matrix")
