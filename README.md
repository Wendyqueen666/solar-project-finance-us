# Financing the Energy Transition
**Cost of capital and the viability of a 100 MW U.S. solar project**

Increasing the real discount rate from 4% to 8% raises the modeled break-even power price by **43.5%**, from $76.72 to $110.07/MWh. At a fixed $80/MWh, the project moves from a $9.46 million positive NPV to a $54.10 million loss in present value.

![break even](results/break_even.png)

## What comes from the data?

U.S. Energy Information Administration data put 2024 photovoltaic construction costs at $1,865/kW. State fleet output factors divide annual solar generation by average beginning and ending capacity times calendar hours. The benchmark combines thermal and photovoltaic generation. Requiring at least 100 MW at the start of each year and factors between 5% and 40% throughout 2023–2025 leaves 37 states. The median of their three-year means is 20.15%.

## What is modeled?

A 30-year unlevered model starts with $186.5 million of capital spending. Assumptions include 8,760 hours per year, 0.5% annual output degradation, $2 million annual operating expense and constant real prices of $60, $80 or $100/MWh. It excludes taxes, incentives, debt and salvage proceeds. Break-even price equals discounted costs divided by discounted generation.

At $80/MWh the modeled IRR is **4.43%** and NPV at 6% is **−$29.34 million**. Holding costs constant, state output benchmarks imply break-even prices from $63.02 to $126.35/MWh at 6%. Fleet averages cannot capture site-specific resource, construction or interconnection risk. These are scenarios, not realized investment returns.

[Discount sensitivity](results/discount_sensitivity.csv) · [State benchmarks](results/state_benchmarks.csv)

## Further evidence

![npv](results/npv.png)

![cash](results/cash.png)

![capacity](results/capacity.png)

![states](results/states.png)

![matrix](results/matrix.png)

## Reproduce the analysis

Use Python 3.12 from the repository root. The archived inputs allow an offline run after installation.

```bash
python -m pip install -r requirements.txt
python analysis.py
```

[Source URLs and SHA-256 hashes](sources.csv) identify the input versions. Optional `python download.py` restores matching files only. Publishers may update their downloads. See [results](results/) for machine-readable tables and figures. Source data remain subject to their providers' terms.
