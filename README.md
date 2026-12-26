# Limit Order Book Simulator
An event-driven Python simulator that reconstructs historical Level 2 (L2) order book data and investigates how queue position and cancellation dynamics affect order execution probability.

The project processes over one million historical market data records to explore market microstructure, order matching, and statistical uncertainty.

## Research Question
**How does an order's position in a price-level queue affect its probability of being fully executed within 60 seconds?**

## Project Overview
Financial exchanges maintain an order book containing outstanding buy and sell orders at different price levels. Under a first-in, first-out (FIFO) matching system, orders placed earlier at the same price generally receive execution priority.

This project reconstructs historical order book activity and simulates hypothetical orders at different queue positions to measure how execution probabilities vary.

Because Level 2 data provides aggregated quantities rather than individual orders, three different cancellation models are implemented to evaluate how sensitive the results are to assumptions about queue dynamics.

## Research Objectives
- Reconstruct a historical limit order book from incremental market data.
- Simulate order execution at multiple queue positions.
- Measure fill probabilities across different time horizons.
- Investigate the effect of cancellation assumptions on estimated execution probabilities.
- Quantify statistical uncertainty using bootstrap resampling.
- Examine the limitations of aggregated market data.

## Dataset Overview

| Metric | Value |
|---|---:|
| Exchange | Bitstamp |
| Trading pair | BTC/USD |
| Observation date | January 1, 2024 |
| Order book records | 1,051,061 |
| Trade records | 9,294 |
| Complete observation windows | 1,436 |
| Simulated orders | 43,080 |
| Queue positions | 5 |
| Cancellation models | 3 |
| Bootstrap iterations per model | 3,000 |
| Simulation duration per order | 60 seconds |

## Technologies and Concepts

| Technology or Concept | Application |
|---|---|
| Python | Core simulation and data processing |
| Event-driven programming | Sequential processing of market events |
| Data structures | Order book reconstruction and price-level management |
| Decimal arithmetic | Precise price representation |
| Statistical analysis | Execution probability estimation |
| Bootstrap resampling | Confidence interval estimation |
| SVG | Programmatic data visualization |
| Unittest | Automated software testing |
| Git and GitHub | Version control and documentation |

## Key Findings
Under the proportional cancellation model, hypothetical orders positioned at the front of the queue experienced an estimated **44.05% probability of full execution within 60 seconds**, compared with **37.88% at the back of the queue**.

This represents a difference of approximately **6.16 percentage points**.

![Full fill rates by queue position](results/queue.svg)

### Execution Probability by Queue Position
The following table presents estimated full-fill probabilities under the proportional cancellation model.

| Queue Position | Quantity Ahead | 5 Seconds | 15 Seconds | 30 Seconds | 60 Seconds |
|---|---:|---:|---:|---:|---:|
| Front | 0% | 9.16% | 19.67% | 31.23% | 44.05% |
| First quarter | 25% | 5.71% | 14.62% | 25.49% | 39.87% |
| Middle | 50% | 5.47% | 14.42% | 25.49% | 39.45% |
| Third quarter | 75% | 5.22% | 14.03% | 25.00% | 38.96% |
| Back | 100% | 4.32% | 12.47% | 23.50% | 37.88% |

*See [summary.csv](results/summary.csv) for the complete results and full numerical precision.*

### Key Observations
- Orders positioned closer to the front of the queue experienced higher estimated execution probabilities.
- The largest difference between adjacent queue positions occurred between the front and the first quarter of the queue.
- Estimated full-fill probabilities increased with longer observation periods.
- Cancellation assumptions influenced the magnitude of the estimated queue position effect.
- The relationship between queue position and execution probability remained consistent across all three cancellation models.

These findings represent simulated historical outcomes. They do not represent actual customer order executions.

## Cancellation Model Comparison
Since Level 2 market data does not reveal the exact location of canceled orders within a queue, three different cancellation allocation models were evaluated.

| Cancellation Model | Front | 25% Ahead | 50% Ahead | 75% Ahead | Back |
|---|---:|---:|---:|---:|---:|
| Back-first | 44.05% | 39.21% | 38.65% | 38.20% | 36.91% |
| Proportional | 44.05% | 39.87% | 39.45% | 38.96% | 37.88% |
| Front-first | 44.05% | 41.68% | 40.88% | 40.36% | 39.00% |

### Estimated Queue Position Effect
The queue position effect is defined as the difference in full-fill probability between the front and back of the queue.

| Cancellation Model | Difference | Approximate 95% Confidence Interval |
|---|---:|---:|
| Back-first | 7.14 pp | 5.85–8.61 pp |
| Proportional | 6.16 pp | 4.98–7.49 pp |
| Front-first | 5.05 pp | 4.08–6.01 pp |

*pp = percentage points.*

The estimated effect ranged from 5.05 to 7.14 percentage points, demonstrating the sensitivity of execution simulations to assumptions about cancellation behavior.

### Incremental Order Book Data

Contains historical changes in the quantity available at individual price levels.

- [Bitstamp Level 2 Order Book Dataset](https://datasets.tardis.dev/v1/bitstamp/incremental_book_L2/2024/01/01/btcusd.csv.gz)

### Historical Trade Data

Contains recorded transactions, including transaction prices, quantities, timestamps, and trade direction.

- [Bitstamp Historical Trades Dataset](https://datasets.tardis.dev/v1/bitstamp/trades/2024/01/01/btcusd.csv.gz)

### Documentation

- [Tardis.dev](https://tardis.dev/)
- [Historical Market Data Documentation](https://docs.tardis.dev/faq/data)

The original compressed datasets are excluded from the repository and can be retrieved using the included download script.

## System Architecture
The project follows an event-driven processing pipeline.

```text
Historical Market Data
          │
          ▼
┌──────────────────────────┐
│       download.py        │
│    Data Acquisition      │
└──────────────────────────┘
          │
          ▼
┌──────────────────────────┐
│       simulator.py       │
│    Order Book Replay     │
│    Queue Simulation      │
│    Execution Tracking    │
└──────────────────────────┘
          │
          ▼
┌──────────────────────────┐
│       analysis.py        │
│    Statistical Analysis  │
│    Bootstrap Estimation  │
│    Data Visualization    │
└──────────────────────────┘
          │
          ▼
    Research Results
```

### Event-Driven Design
The simulator processes historical market events sequentially instead of loading an entire trading day into memory at once.

Two chronological data streams are merged:

- Incremental order book updates.
- Historical trade executions.

The implementation uses Python generators and the `heapq` module to process events in chronological receipt order.

## Methodology
### 1. Order Book Reconstruction

The historical order book is reconstructed using snapshots and incremental updates from the Level 2 data feed.

Each side of the order book is represented using a dictionary mapping prices to available quantities.

The reconstruction process includes:

- Initializing the order book from a complete snapshot.
- Updating quantities at existing price levels.
- Adding newly observed price levels.
- Removing price levels with zero available quantity.
- Rebuilding the order book when a new snapshot is encountered.
- Identifying the best bid and best ask at observation boundaries.

Prices are represented using decimal arithmetic, while quantities are represented as integer satoshis to reduce floating-point precision issues.

One Bitcoin is equivalent to 100,000,000 satoshis.

### 2. Data Validation
Several validation checks are performed during historical replay.

- Verification of exchange and instrument identifiers.
- Validation of chronological receipt timestamps.
- Detection of duplicate trade identifiers.
- Verification of nonnegative quantities.
- Validation of quantity precision.
- Exclusion of incomplete observation windows.
- Exclusion of invalid bid-ask spreads at observation boundaries.

An independent sequence-gap verification mechanism is not implemented.

### 3. Observation Windows
Hypothetical orders are introduced at one-minute intervals throughout the observation period.

| Observation Metric | Count |
|---|---:|
| Potential observation windows | 1,440 |
| Windows with eligible quotes | 1,439 |
| Windows interrupted by snapshot resets | 2 |
| Incomplete final window | 1 |
| Complete observation windows | 1,436 |

Each complete observation window contains one simulated bid-side experiment and one simulated ask-side experiment.

This produces 2,872 paired side observations for each queue position and cancellation model.

### 4. Simulation Parameters
| Parameter | Value |
|---|---|
| Order size | 0.001 BTC |
| Order size in satoshis | 100,000 |
| Observation frequency | 60 seconds |
| Maximum observation duration | 60 seconds |
| Queue position assumptions | 5 |
| Cancellation models | 3 |
| Market sides | Bid and ask |
| Matching assumption | FIFO |
| Repricing | Disabled |
| Market impact | Excluded |

The total number of hypothetical simulation scenarios is calculated as follows.

$$
1,436 \times 2 \times 5 \times 3 = 43,080
$$

Each hypothetical order is evaluated independently against the same historical market activity.

### 5. Queue Position Modeling
Five hypothetical queue positions are evaluated at the beginning of each observation window.

| Position | Proportion of Displayed Quantity Ahead |
|---|---:|
| Front | 0% |
| First quarter | 25% |
| Middle | 50% |
| Third quarter | 75% |
| Back | 100% |

The initial quantity ahead of a hypothetical order is calculated using:

$$
Q_{\text{ahead}} = Q_{\text{displayed}} \times p
$$

Where:

- $Q_{\text{ahead}}$ represents the estimated quantity ahead of the hypothetical order.
- $Q_{\text{displayed}}$ represents the total visible quantity at the price level.
- $p$ represents the assumed queue position as a proportion between zero and one.

Only the back-of-queue scenario approximates a newly arriving order under standard FIFO assumptions. The remaining positions represent hypothetical priority scenarios.

### 6. Cancellation Modeling
One of the primary challenges of using Level 2 market data is that decreases in displayed quantity do not reveal the exact queue position of canceled orders.

Three cancellation models are implemented to account for this uncertainty.

#### Back-First Cancellation

Canceled quantity is assumed to be removed from the back of the queue before affecting quantity ahead of the hypothetical order.

#### Proportional Cancellation

Canceled quantity is allocated proportionally according to the estimated quantity ahead relative to the remaining displayed quantity.

#### Front-First Cancellation

Canceled quantity is assumed to be removed from the front of the queue before affecting quantity behind the hypothetical order.

Comparing these models provides a sensitivity analysis of the assumptions required to estimate queue dynamics.

### 7. Execution Simulation

Historical trades are used to estimate hypothetical execution outcomes.

The simulator tracks:

- Remaining quantity ahead.
- Partial execution quantity.
- Full execution status.
- Time until full execution.
- Changes in displayed market depth.

Incoming trades at the simulated price consume estimated quantity ahead before contributing to a hypothetical fill.

A transaction occurring strictly through the simulated price is assumed to complete the remaining hypothetical order.

Cancellations may reduce estimated queue depth but cannot independently generate a fill.

Trade events are processed before order book updates when their local receipt timestamps are identical.

### 8. Fill Probability Estimation
Full-fill probability is estimated as the proportion of hypothetical orders fully executed within a specified observation period.

$$
P(\text{Full Fill Within } t) =
\frac{N_{\text{fully filled by } t}}{N_{\text{total observations}}}
$$

Execution probabilities are evaluated across four time horizons:

- 5 seconds
- 15 seconds
- 30 seconds
- 60 seconds

The analysis also calculates partial execution rates and median time to full execution among fully executed orders.

### 9. Statistical Uncertainty
A paired block bootstrap procedure is used to estimate uncertainty in the difference between front-of-queue and back-of-queue execution probabilities.

Observations are grouped into 24 hourly blocks to preserve some of the temporal dependence present in historical market activity.

The bootstrap procedure consists of:

1. Dividing observations into hourly blocks.
2. Sampling hourly blocks with replacement.
3. Preserving corresponding queue positions and market sides within each sampled block.
4. Calculating the difference in estimated fill probabilities.
5. Repeating the procedure 3,000 times for each cancellation model.
6. Extracting approximate 95% percentile confidence intervals.

The queue position effect is calculated as:

$$
\Delta P = P_{\text{front}} - P_{\text{back}}
$$

These intervals quantify sampling variation within the observed trading day under the specified simulation assumptions. They do not capture all sources of modeling uncertainty.

---

## Repository Structure

```text
order-book-simulator/
├── results/
│   ├── audit.json
│   ├── effects.md
│   ├── queue.svg
│   ├── quotes.csv
│   ├── summary.csv
│   └── trials.csv
├── analysis.py
├── download.py
├── simulator.py
├── test_simulator.py
├── requirements.txt
├── .gitignore
└── README.md
```

## File Documentation

| File | Description |
|---|---|
| `download.py` | Downloads historical order book and trade datasets |
| `simulator.py` | Reconstructs the order book and performs queue simulations |
| `analysis.py` | Calculates execution probabilities and statistical confidence intervals |
| `test_simulator.py` | Contains automated tests for simulation behavior |
| `.gitignore` | Excludes raw datasets and temporary Python files |

## Results and Outputs

| File | Description |
|---|---|
| [audit.json](results/audit.json) | Data processing and observation statistics |
| [effects.md](results/effects.md) | Queue position effects and confidence intervals |
| [queue.svg](results/queue.svg) | Visualization of execution probabilities |
| [quotes.csv](results/quotes.csv) | Historical best bid and ask observations |
| [summary.csv](results/summary.csv) | Aggregated execution probabilities and timing statistics |
| [trials.csv](results/trials.csv) | Individual hypothetical simulation outcomes |

## Limitations

Several limitations should be considered when interpreting the results.

### Aggregated Market Data

Level 2 data provides total displayed quantity at each price level but does not identify individual orders or their exact queue positions.

### Cancellation Uncertainty

The precise location of canceled orders cannot be observed directly. Estimated execution probabilities depend on the selected cancellation model.

### Limited Observation Period

The analysis covers a single trading day and may not represent different volatility conditions, trading volumes, or market environments.

### Market Data Synchronization

Order book updates and trade messages may arrive at different times. Receipt-time differences can introduce uncertainty when reconstructing market activity.

### Hidden Liquidity

The simulator does not account for undisclosed liquidity or exchange-specific order priority mechanisms.

### Market Impact

Hypothetical orders do not modify the historical order book or influence subsequent market activity.

### Execution Assumptions

The simulation excludes order submission latency, transaction costs, exchange-specific matching exceptions, and independent sequence-gap verification.

### Interpretation of Results

Higher execution probability does not necessarily imply profitability. The analysis does not evaluate investment performance, trading returns, or adverse selection.

## Conclusion

The simulation found that hypothetical orders positioned closer to the front of the queue experienced higher estimated execution probabilities across all three cancellation models.

Under the proportional cancellation model, the estimated difference between front-of-queue and back-of-queue execution probabilities was 6.16 percentage points.

The magnitude of this relationship varied depending on assumptions about cancellation behavior, demonstrating the importance of sensitivity analysis when working with aggregated market data.

The project also illustrates how event-driven programming, data structures, statistical inference, and historical simulation can be combined to investigate market microstructure.

Further research would be required to determine whether these findings generalize across different observation periods and market conditions.

## Future Research
Potential extensions include:

- Expanding the historical observation period.
- Comparing results across multiple independent datasets.
- Validating simulated queue behavior against individual order-level data.
- Investigating the relationship between market activity and execution probability.
- Improving historical data synchronization and validation.
- Developing additional statistical visualizations.
- Evaluating the robustness of confidence interval estimates.

## Author
**Adin Cuenca-Wertheimer**
- [Portfolio](https://adincuencaw.com)
- [GitHub](https://github.com/AdinCuencaWertheimer)
- [LinkedIn](https://www.linkedin.com/in/adin-cuenca-wertheimer-889ab03b3/)

## Acknowledgments
Historical market data was provided by Tardis.dev for the Bitstamp BTC/USD market.
