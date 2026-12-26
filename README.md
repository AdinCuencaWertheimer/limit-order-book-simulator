# Queue position and fills | Bitstamp BTC/USD

How does the amount of visible liquidity ahead of a hypothetical order change its chance of a full fill within one minute?

![Full fill rates by position](results/queue.svg)

**44.05% at the front versus 37.88% at the back** under proportional cancellation allocation. The paired difference was 6.16 percentage points (approximate 95% hour-block interval 4.98–7.49). Across three allocation rules the difference ranged from 5.05 to 7.14 points. These are historical simulations, not actual customer fills.

[Effect table](results/effects.md) · [Summary by horizon and side](results/summary.csv) · [Best quotes](results/quotes.csv) · [Individual simulations](results/trials.csv)

## Reproduction

Run from the extracted project folder with Python 3.10+ and the standard library. No external packages or exchange account required. The download uses the free first day of the month from Tardis. Raw feeds are excluded from Git.

~~~text
python download.py
python -m unittest
python simulator.py
python analysis.py
~~~

## Reconstruction

[Bitstamp L2](https://datasets.tardis.dev/v1/bitstamp/incremental_book_L2/2024/01/01/btcusd.csv.gz) and [matched trade feed](https://datasets.tardis.dev/v1/bitstamp/trades/2024/01/01/btcusd.csv.gz) for 1 January 2024 UTC. See [Tardis data conventions](https://docs.tardis.dev/faq/data). Replay preserves file ordering within each stream, merges on local receipt microseconds and applies prints first at ties. Consecutive snapshot rows rebuild both sides. A level update replaces the absolute quantity, zero deletes. Prices use decimal arithmetic and quantities use integer satoshis. Assertions check instrument, ordering, trade IDs and amount precision. There is no independent sequence-gap check.

We processed 1,051,061 depth rows and 9,294 prints. At UTC minute boundaries before processing that timestamp, we required a complete snapshot and positive spread. Of 1,440 potential starts, 1,439 had eligible quotes. Two windows encountered snapshot resets and one was truncated at file end. This left 1,436 complete minutes with one bid and one ask each. All horizons use that same sample.

## Queue experiment

Each probe represents 100,000 satoshis (0.001 BTC) at its initial best price, held for 60 seconds without repricing. Five counterfactual FIFO positions start behind 0%, 25%, 50%, 75% or 100% of displayed quantity. Only the back approximates a fresh arrival. The others represent hypothetical priority. No probe changes the historical book or competes with another.

Trade direction determines passive side. Same-price prints consume volume ahead before filling the probe. A trade strictly through the limit is assumed to fill the remainder. To avoid counting printed size twice, the simulated reference depth falls with prints. The next absolute size update adds at the tail or removes residual depletion. Back-first removes behind before ahead, front-first reverses that order and proportional allocates by remaining share. Deletions can clear priority without a fill. Quotes moving through an order without prints do not themselves count as executions.

The summary reports full fills at 5, 15, 30 and 60 seconds, any fill by 60 seconds and conditional median time among full fills. The 3,000 paired bootstrap draws resample UTC hours with both sides and all queue ranks together. Only 24 blocks exist. The intervals describe variation within one observed day, excluding model uncertainty.

## Limits

L2 cannot reveal individual order IDs, hidden liquidity or exact cancellation location. Batched replacements may net additions against removals. Receipt-time offsets can desynchronize prints and depth, and trade-through fills rely on historical price priority. The counterfactual omits feed gaps, impact, entry latency, exchange-specific priority exceptions, and costs. Higher fill probability alone says nothing about profitability or adverse selection. Generalization requires more dates and order-level validation.
