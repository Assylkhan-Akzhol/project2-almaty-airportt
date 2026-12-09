# Almaty International Airport: passport control queues at international arrivals
Data Analytics — Project 2, Task 2

## Problem
Arriving international passengers at Almaty Airport have complained about passport-control queues for years. In August 2023 the city akim raised multi-hour queues with the airport owner (NUR.KZ), and one passenger said they waited almost an hour after five flights landed at once (BES.media). The airport itself says a 10–15 minute schedule shift can put several flights in the passport queue together (Forbes.kz, 2019). Traffic keeps growing: 2.2 mln international passengers in Jan–May 2026, +10% year on year (gov.kz). The real schedule still stacks flights: on 10–11 Dec 2026, 10 of 34 hours with international arrivals had 4–5 flights (airport arrivals board).

**What we want to find:** do passengers on international flights wait longer at passport control in hours with 4–5 international arrivals than in hours with 1–2 (Almaty winter schedule, 26 Oct–9 Dec 2026)? And how much do Q-Gates cut the wait for eligible citizens?

## Data: real schedule + simulated passengers
- **Real:** `arrivals_board_raw.csv`, 189 scheduled arrivals read from the airport's public board ([alaport.com](https://alaport.com/en/arrival-flights)) on 10 Dec 2026. Cleaned to 95 international, not cancelled flights in 42 complete hours (`arrivals_hourly.csv`).
- **Simulated on top of it:** passengers per flight (mean 107, from gov.kz totals), landing deviation of ±15 min, booths, Q-Gate eligibility and use (calibrated to the reported 23%), service times (CAA: 15–50 s, manual 4–5 times slower) and waiting times. **Waiting times are not measured airport data.**

## Results (alpha = 0.05, tests fixed before running)
| Test | Means | Difference | p-value | Decision |
|---|---|---:|---:|---|
| 1. High (4–5 flights) vs low (1–2) traffic hours | 6.45 vs 1.95 min | +4.50 min | 3.0e-08 | H0 rejected |
| 2. Manual vs Q-Gate, eligible passengers | 4.91 vs 0.02 min | +4.89 min | 2.5e-16 | H0 rejected |

These results are conditional on the simulation. They are not measurements of real airport waits.

![Real international arrivals per hour](charts/00_real_arrivals_per_hour.png)
![Waiting by arrival frequency](charts/01_traffic_wait.png)
![Manual vs Q-Gate](charts/03_manual_vs_qgate.png)

## Project files
- [Business memo](memo.pdf): one page, from problem to advice.
- [Data note](data_note.pdf), [data dictionary](data_dictionary.csv), [sources with URLs and dates](sources.csv).
- [Research design](research_design.md): evidence, process map, four possible causes, hypotheses, Theory of Constraints.
- Real data: [arrivals_board_raw.csv](arrivals_board_raw.csv) → [arrivals_hourly.csv](arrivals_hourly.csv).
- Simulated data: [data_raw.csv](data_raw.csv) (2,030 rows with deliberately added quality problems) → [data_clean.csv](data_clean.csv) (2,000 rows, 16 columns). Steps are in [cleaning_log.csv](cleaning_log.csv).
- [analysis.ipynb](analysis.ipynb): cleaning, tests and charts. Outputs: [hypothesis_results.csv](hypothesis_results.csv), traffic_summary.csv, matched_windows.csv, five charts.

## Reproduce
Install `requirements.txt` and run `analysis.ipynb` from the repository root, or run `python prepare_data.py`. Seed: 20261209. Both produce identical files.

## Recommendation
Plan booth staffing by the flight schedule, not by the clock: open more booths in hours with 4+ international arrivals and steer eligible citizens to Q-Gates. Before investing, run a pilot that records real queue-entry and service timestamps.
