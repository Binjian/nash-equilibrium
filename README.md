# Prices, wages and worker-consumers

How much of their own output can workers afford, and which prices would firms keep if they were free to change them? This Python project uses small, inspectable games to explore both questions. The numbers are illustrative and require no data downloads.

**Start with [the analysis](docs/analysis.md)** or open [the two-firm economy](notebooks/04_worker_consumer_economy.ipynb) to see the same households earn wages, spend cash and receive dividends. All ten notebooks include saved outputs.

## Run with uv

From the unpacked project directory, with [uv](https://docs.astral.sh/uv/) installed, run

```sh
uv sync --locked
uv run --locked pytest -q
uv run --locked jupyter lab
```

Open the `notebooks` directory in JupyterLab and choose the project’s Python kernel. In VS Code, select the interpreter under `.venv`. The project requests Python 3.12 and supports Python 3.11 or newer. The first sync may download Python and packages. The economic models use only the standard library. The default development group supplies the notebook and test tools.

### Notebook guide

| Notebook | Experiment | Main module |
|---|---|---|
| [01 · Wages and spending](notebooks/01_wages_and_spending.ipynb) | Trace ¥10,000 through prices, purchasing power, dividends and welfare. | [accounting.py](src/economic_nash/accounting.py) |
| [02 · Strategic games](notebooks/02_strategic_games.ipynb) | Find pure Nash equilibria, refine a price grid and inspect a salary dilemma. | [games.py](src/economic_nash/games.py) |
| [03 · Wage and price setting](notebooks/03_wage_and_price_setting.ipynb) | Solve for real wages and employment, including infeasible cases. | [labor.py](src/economic_nash/labor.py) |
| [04 · Worker-consumer economy](notebooks/04_worker_consumer_economy.ipynb) | Choose pay, prices and jobs jointly, then follow household cash across periods. | [economy.py](src/economic_nash/economy.py) |
| [05 · Repeated learning](notebooks/05_repeated_learning.ipynb) | Derive a cooperation threshold and test two independent Q-learners against best responses. | [learning.py](src/economic_nash/learning.py) |
| [06 · Trade isolation](notebooks/06_trade_isolation.ipynb) | Compare Nash wages, prices, household expenses and purchasing power in illustrative European and Chinese economies. | [economy.py](src/economic_nash/economy.py) |
| [07 · Trade isolation over time](notebooks/07_trade_isolation_dynamics.ipynb) | Test whether the two economies reach their Nash offers as firms adjust, households carry cash forward and dividend payouts change. | [dynamics.py](src/economic_nash/dynamics.py) |
| [08 · Free trade](notebooks/08_free_trade.ipynb) | Open the goods market to all four firms and check when a common price supports a unique pure Nash equilibrium. | [trade.py](src/economic_nash/trade.py) |
| [09 · Free trade over time](notebooks/09_free_trade_dynamics.ipynb) | Track exports, wages and expenses over 120 periods and test convergence from all 625 starting offers. | [trade.py](src/economic_nash/trade.py) |
| [10 · From free trade to a tariff war](notebooks/10_trade_war.ipynb) | Compare continued free trade with a European duty on cheaper Chinese goods, a shrinking quota and Chinese retaliation. | [trade_policy.py](src/economic_nash/trade_policy.py) |

### Use the models directly

```python
from economic_nash.accounting import account
from economic_nash.games import WAGE_GAME, deviation_gains, pure_nash
from economic_nash.labor import equilibrium

a = account(wage=10_000, productivity=100, markup=0.25)
print(a.price, a.wage_units, a.spending_gap())  # 125.0, 80.0, 2500.0
print(pure_nash(WAGE_GAME))                    # [(1, 1)] means Low, Low
print(deviation_gains(WAGE_GAME, 0, 0))        # (2, 2) at High, High
print(equilibrium(100, 0.25, 48, 50))          # employment 0.8, real wage 80
```

### Reproduce the notebook outputs

```sh
uv run --locked python scripts/run_notebooks.py
```

The [runner](scripts/run_notebooks.py) starts each notebook in a fresh process using an in-process IPython kernel, executes its cells in order, and rewrites the outputs on success. To refresh just one, append its path to the command. The [tests](tests/) check accounting identities, best-response gains, schedule boundaries, conservation of cash and reproducibility.

The household experiments cover fixed offers and firms that adjust to last period's rival offers. The learning experiment uses the separate salary matrix. All examples are illustrative. Firms in notebooks 07, 09 and 10 maximize current profit, so the simulations leave forward-looking equilibrium open.
