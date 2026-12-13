# Where is the Nash equilibrium when workers are also consumers?

A salary is a cost to the firm that pays it and purchasing power for the household that receives it. The household can spend that money at a different firm. The employer therefore bears the full cost of a pay rise but may recover only a fraction of it through extra sales. Pay can also change hiring, worker effort and retention. A firm’s incentive to reduce wages depends on which effects dominate.

**The overlap between workers and consumers creates a feedback loop. It does not determine a unique consumer price.** For two identical unconstrained firms competing on price at a given wage, the benchmark is unit labor cost. When firms also choose pay and employment, the result depends on households’ budgets, sales rules and the choices available to firms.

All examples below are synthetic. Each model answers a separate question. The notebooks can be run independently.

| Question | Method | What the result establishes |
|---|---|---|
| What can a salary buy? | [01 · Income and spending](../notebooks/01_wages_and_spending.ipynb) | The budget required to purchase all production |
| Can a firm gain by switching alone? | [02 · Strategic games](../notebooks/02_strategic_games.ipynb) | Pure Nash equilibria for specified actions and payoffs |
| Which wages and employment rates are mutually consistent? | [03 · Wage and price setting](../notebooks/03_wage_and_price_setting.ipynb) | An intersection of two aggregate schedules |
| What if payroll funds the customers’ purchases? | [04 · Worker-consumer economy](../notebooks/04_worker_consumer_economy.ipynb) | A current-period game with income-dependent demand, plus a cash-flow experiment |
| Can firms sustain high pay over time? | [05 · Repetition and learning](../notebooks/05_repeated_learning.ipynb) | Incentives under punishment and best responses to learned policies |
| What does a higher wage buy when trade is closed? | [06 · Trade isolation](../notebooks/06_trade_isolation.ipynb) | Domestic Nash equilibria, household expenses and the cost of the same basket in two illustrative economies |
| Do firms reach those offers over time? | [07 · Trade isolation over time](../notebooks/07_trade_isolation_dynamics.ipynb) | Simultaneous best responses, changing cash balances and the effect of retaining profits |
| Does free trade give a unique global equilibrium? | [08 · Free trade](../notebooks/08_free_trade.ipynb) | A four-firm market, international purchases and the conditions for a unique pure equilibrium |
| Do wages and prices converge after trade opens? | [09 · Free trade over time](../notebooks/09_free_trade_dynamics.ipynb) | Convergence and cycles across all 625 starting profiles as households and firms carry cash forward |
| What happens if Europe restricts imports halfway through free trade? | [10 · From free trade to a tariff war](../notebooks/10_trade_war.ipynb) | How tariffs, quotas and retaliation affect jobs, consumption, trade flows and firm equilibria |

## 1. The circular flow of income

```mermaid
flowchart TD
    H["Worker households"] -->|"Labor"| F["Firms"]
    F -->|"Wages"| H
    H -->|"Spending"| M["Goods market"]
    F -->|"Output and posted prices"| M
    M -->|"Purchases"| H
    M -->|"Revenue"| F
    F -->|"Profits distributed"| O["Owners"]
    O -->|"Consumption"| M
    O -.->|"Ownership may overlap"| H
```

Workers generally care about what their wages buy. Households may also own firms, save, borrow or receive transfers. Those distinctions matter because a salary is one component of disposable income.

Consider a single consumption good and a common monthly period. Let $W$ be salary per employed worker, $P$ the unit price, $A$ productivity in units per worker, $N$ employment, $Q$ output, $C$ units sold and $\Pi$ profit. Assume labor is the sole cost, with no taxes, fixed costs or resale value for unsold output.

$$
Q=AN,\qquad Y_w=WN,\qquad \Pi=PC-WN.
$$

Only when $C=Q$ does profit equal $\Pi_{\rm full}=PAN-WN$. This distinction prevents a circular argument where sellers count profits on unsold goods as the income that will finance those sales.

## 2. Real wages, markups and spending

A markup $m$ **on unit cost** gives

$$
P=(1+m)\frac{W}{A},\qquad
\frac{W}{P}=\frac{A}{1+m},\qquad
\theta=\frac{WN}{PQ}=\frac{W}{PA}=\frac{1}{1+m}.
$$

The real wage $W/P$ is measured in goods. The labor share $\theta$ measures the fraction of production at posted prices that the wage bill can buy. With full sales it also equals the labor share of revenue. A 25% markup on cost corresponds to a 20% profit margin on revenue. If both $W$ and $P$ double, purchasing power is unchanged. Nominal contracts, cash balances or a monetary rule can supply a monetary scale.

With $W=¥10{,}000$ and $A=100$ units per worker, the monthly account is as follows.

| Markup on cost | Unit price | Units per salary | Profit per worker if all units sell | Labor share |
|---:|---:|---:|---:|---:|
| 0% | ¥100 | 100.00 | ¥0 | 100.0% |
| 10% | ¥110 | 90.91 | ¥1,000 | 90.9% |
| 25% | ¥125 | 80.00 | ¥2,500 | 80.0% |
| 50% | ¥150 | 66.67 | ¥5,000 | 66.7% |
| 100% | ¥200 | 50.00 | ¥10,000 | 50.0% |

### Who buys the remaining 20 units?

At ¥125, wage spending buys 80 units. If these are the only sales, revenue is ¥10,000 and realized profit is zero. Selling the other 20 units requires ¥2,500 of spending. If workers also own the firms and can spend the full distributed surplus, their combined income can cover the value of output. Whether they have cash **when they shop** is a separate question.

Let $s_w$ and $s_\pi$ denote the fractions of wages and full-sales profits spent on this good. Let $D$ denote additional expenditure in money units. A consistency check for full sales is

$$
G=PQ-s_w WN-s_\pi\Pi_{\rm full}-D
=(1-s_w)WN+(1-s_\pi)\Pi_{\rm full}-D.
$$

Positive $G$ is a shortfall, zero is exact coverage, and negative $G$ signals excess planned spending at the posted price. In a broader model, other demand could come from savings, credit, investment purchases, government or foreign buyers. Each requires a corresponding source of finance. The [accounting module](../src/economic_nash/accounting.py) treats $G$ as a scenario calculation. Section 5 tracks actual balances.

## 3. What makes a price a Nash equilibrium?

For an action profile $a$ and player payoff $u_i$, define the largest gain available by switching alone.

$$
g_i(a)=\max_{a'_i}u_i(a'_i,a_{-i})-u_i(a).
$$

The current action is available, so $g_i\ge 0$. A pure Nash equilibrium has $g_i=0$ for every player. [The game solver](../src/economic_nash/games.py) checks all unilateral changes on a finite menu, including ties. An empty result rules out pure equilibria on that menu. The solver does not search for mixed strategies.

### Two firms selling identical goods

In the [Bertrand benchmark](https://assets.press.princeton.edu/chapters/s5-10001.pdf), firms choose prices simultaneously. Here either can supply all 100 units demanded at a constant unit cost $c=W/A$. The cheaper seller gets all demand, with equal sales at a tie. The wage and total quantity demanded are fixed in this example.

$$
\boxed{p_1^*=p_2^*=\frac{W}{A}}
$$

At cost, undercutting loses money and a higher quote loses every customer. At a common price above cost, a sufficiently small cut more than compensates for the smaller unit margin by doubling sales. With the example salaries and productivity, the continuous benchmark is ¥100.

The price menu matters. On a ¥10 grid, both firms can also charge ¥110 or ¥120. At ¥120, splitting demand yields ¥1,000 each. Cutting to ¥110 earns exactly the same amount. Allowing ¥119 gives the deviator ¥1,900. A coarse simulation can create additional equilibria.

### A salary dilemma

Suppose firms now choose pay. The entries are **assumed profit pairs** for firms A and B. These values illustrate a possible spillover from payroll to demand. They are independent of the pricing calculation.

| A’s choice / B’s choice | High | Low |
|---|---:|---:|
| High | (8, 8) | (3, 10) |
| Low | (10, 3) | (5, 5) |

Low beats High by two profit units against either action. **Low–Low** is the unique stage equilibrium, even though both firms earn more at High–High. This is the prisoner’s dilemma. Its payoff ranking could change with productivity, retention, market concentration or where workers shop. Section 5 calculates profits directly from trades.

## 4. Wage setting and price setting

The [CORE Econ framework](https://books.core-econ.org/the-economy-v1/book/text/09.html) relates real wages and employment to wage-setting incentives and price setting. The [labor module](../src/economic_nash/labor.py) adopts a simple illustrative wage schedule. Let $e$ be the employed fraction of the labor force, $b$ baseline real pay and $\beta>0$ the increase in required real pay between zero and full employment.

$$
w_{WS}=b+\beta e^2,\qquad w_{PS}=\frac{A}{1+m}.
$$

Equating the two gives

$$
e^*=\sqrt{\frac{A/(1+m)-b}{\beta}},\qquad
w^*=\frac{A}{1+m}.
$$

A solution exists exactly when $b\le w_{PS}\le b+\beta$. The solver returns `None` outside this interval. With $A=100$, $b=48$, $\beta=50$ and $m=0.25$, the implied employment rate is 80% and the real wage is 80 units. Raising $m$ to 0.50 gives 61.1% employment and 66.67 units. The negative employment effect follows from these schedules. Establishing a strategic Nash outcome would require deriving the wage schedule from a specific labor game.

## 5. A game where payroll funds purchases

The [two-firm economy](../src/economic_nash/economy.py) connects wages, employment, prices, expenditure and ownership in one calculation. Each firm has a local household with two potential workers. Both households own equal shares of both firms. Managers maximize their own firm’s current profit. A cooperative jointly managed by worker-owners could choose a different objective.

Each period follows five steps.

1. **Offers.** Each firm chooses a salary, price and number of openings. It can remain idle, offer one job at 6, or offer two at 8. Active firms may quote 1.00 or 1.25.
2. **Production.** Workers accept salaries at least as high as their nominal reservation wages of 6 and 8, subject to vacancies. Each hire produces 10 units. The firms pay wages before shopping begins.
3. **Spending.** Household $h$ budgets $B_h=s_h X_h$, where $X_h$ is opening cash plus wages. The two spending fractions are 0.90 and 0.75. This rule also solves a one-period allocation problem with utility $s_h\log(B_h/p)+(1-s_h)\log(X_h-B_h)$ for positive cash, an expected price taken as given and interior spending weights. The household values cash reserves and ignores any later dividends when choosing its budget.
4. **Sales.** Customers buy from the cheaper firm first and then from its rival. With equal prices, firms sell the same fraction of their respective outputs. Each household gets the same mix of goods per unit of budget. Unfilled orders leave cash unspent. Unsold goods perish.
5. **Settlement.** Profit equals sales receipts less payroll. Each firm distributes a fraction of positive profit after trade. Both households receive half of the total dividends. The remaining money carries forward.

For household balances $H_h$, firm balances $F_i$, household spending $E_h$, firm payroll $L_i$, revenue $R_i$ and dividends $D_i$,

$$
H_h'=H_h+L_h-E_h+\frac{D_1+D_2}{2},\qquad
F_i'=F_i+R_i-L_i-D_i.
$$

Because $\sum_h E_h=\sum_i R_i$, combined net cash is conserved. Firms can run negative balances, interpreted as overdrafts. The model has no interest, credit limits, default, investment or inventory. This limits the interpretation of long runs.

### An equilibrium with shared ownership

With 10 in opening cash per household, the five available offers per firm generate 25 profiles. Only one survives every unilateral change on that menu.

| Outcome | Firm A or its workers | Firm B or its workers |
|---|---:|---:|
| Price | 1.25 | 1.25 |
| Salary per hire | 8 | 6 |
| Jobs filled | 2 | 1 |
| Payroll | 16.00 | 6.00 |
| Household spending | 23.40 | 12.00 |
| Units sold by the firm | 18.88 | 9.44 |
| Firm profit | 7.60 | 5.80 |
| Household closing cash at full payout | 9.30 | 10.70 |

Both firms charge the same price, yet wages differ. Household A spends more of each additional unit of payroll. Total spending of 35.40 buys 28.32 of the 30 units produced. The equilibrium includes 1.68 units of waste because deviating to another available offer does not raise either firm’s profit.

Two changes help explain this result.

- **Allow a quote of 1.24 at either operating scale.** Against the old profile, A can gain 1.20 and B can gain 3.00 by changing their own offers separately. B’s strongest deviation includes hiring a second worker. At the new equilibrium both quote 1.24, A fills two jobs and B fills one.
- **Start with no household cash.** Whenever anyone is hired, total spending falls short of payroll because both households save. At least one firm loses money and can gain by going idle. Both firms remain idle in the pure equilibrium. This result relies on the timing of wages, savings and dividends, and on the absence of other buyers.

### What happens in later periods?

A separate experiment holds both firms at two jobs, a salary of 8 and a price of 1.25 for 16 periods. Each household starts with 10. Full payout and zero payout both sell 34.32 units initially. By month 16, full payout sells about 34.04 units versus 25.60 with zero payout. Retained funds stay idle here. If firms reinvested them, future demand and productive capacity could change.

These are fixed-policy simulations. A forward-looking firm would also consider how its current actions affect future balances, prices and responses.

## 6. Repetition, incentives and learning

Return to the simple salary matrix. In an [infinitely repeated game](https://eml.berkeley.edu/~fechenique/lecture_notes/game_theory.pdf), an observed cut in pay can trigger permanent Low play. Suppose each firm pays High until either has chosen Low and pays Low forever after that. Low–Low is a stage equilibrium, so carrying out the punishment is credible.

With discount factor $0\le\delta<1$, cooperation is sustainable under this grim-trigger strategy when

$$
\frac{8}{1-\delta}\ge 10+\frac{5\delta}{1-\delta}
\quad\Longleftrightarrow\quad \delta\ge 0.4.
$$

Always choosing Low also remains an equilibrium. Repetition permits several possible outcomes.

### How to check what the agents learned

The [learning module](../src/economic_nash/learning.py) trains two independent tabular Q-learners. The public state is the previous action pair in order HH, HL, LH, LL, starting from HH. Each firm observes its own reward and uses a separate table. The update follows [Watkins and Dayan](https://www.gatsby.ucl.ac.uk/~dayan/papers/cjch.pdf).

$$
Q_i(s,a_i)\leftarrow Q_i(s,a_i)+\alpha
\left[r_i+\delta\max_{a'}Q_i(s',a')-Q_i(s,a_i)\right].
$$

The other learner keeps changing, and the learning rate is constant. Equilibrium therefore requires a separate test. Freeze the two greedy policies. Each pair follows a finite path into a cycle, so its normalized discounted value $(1-\delta)\sum_{t\ge0}\delta^t r_{it}$ can be computed without truncation. Against a fixed rival there exists a [deterministic stationary best response](https://katselis.web.engr.illinois.edu/ECE586/Lecture9.pdf). Testing all 16 policies per player is sufficient.

In the included run, 5 of 12 seed pairs pass the unilateral gain test from HH at discount 0.9, using 20,000 steps, learning rate 0.1 and exploration probability 0.1. Some pass with Low pay and others with High. This small experiment describes these runs only. A test from HH leaves incentives in unreachable states unchecked. A memory-one policy can also forget a defection, whereas grim trigger has permanent memory.

## 7. Accounting, equilibrium and welfare

| Criterion | Test |
|---|---|
| Accounting consistency | Every payment has a recipient. Full sales additionally require sufficient spending at posted prices. |
| Nash equilibrium | Each decision maker has zero gain from an admissible unilateral change. |
| Social optimum | A specified welfare function is maximized over feasible allocations. |

For a simple welfare comparison, suppose workers and owners are separate groups, consume all income and share a fixed output. A planner gives workers weight $\omega\in(0,1)$ and maximizes $\omega\log\theta+(1-\omega)\log(1-\theta)$. Setting the derivative to zero gives $\theta^*=\omega$. Different welfare weights select different labor shares. When every worker also owns an equal portion of all firms and all income is pooled, this distributional split no longer describes separate people.

**What remains open?** A dynamic general-equilibrium game would need forward-looking households choosing labor, consumption and saving, firms optimizing future as well as current profits, and specified rules for capital, credit and market clearing. The examples here isolate parts of that question and supply checks for cash conservation and profitable deviations. They provide no universal target for the price level, wage share or markup.
