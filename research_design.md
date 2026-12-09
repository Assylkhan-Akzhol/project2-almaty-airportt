# Research design: Almaty International Airport

## Problem and what we want to find
**Problem:** passengers on international flights at Almaty Airport complain about passport-control queues at arrivals. The akim raised multi-hour queues in August 2023, and a passenger reported almost an hour in the queue after five flights landed together. International traffic is growing: 2.2 mln international passengers in Jan–May 2026, +10% vs 2025.

**What we want to find:** whether international arrivals wait longer at passport control in hours with 4–5 international arrivals than in hours with 1–2 (Almaty winter schedule, 26 Oct–9 Dec 2026), and how many minutes Q-Gates save for eligible citizens. The result should tell the airport and the border service whether to plan booth staffing by the flight schedule.

## Evidence (full list with URLs in `sources.csv`)
1. **Forbes.kz (Kazinform), 13 Apr 2019.** The airport named crowding at passport control when flights overlap. It said a 10–15 minute deviation from schedule can put passengers of several flights in the queue at once. This is the mechanism behind H1.
2. **NUR.KZ, 16 Aug 2023.** Akim Dosayev raised multi-hour queues, long baggage waits and the parking shortage. TAV linked the queues to more flights.
3. **BES.media, 16 Aug 2023.** A passenger complaint: five flights landed at once, and people waited almost an hour at passport control.
4. **BES.media, 21 Oct 2024.** A passport-control system failure in the new terminal caused crowding. This was an outage, not routine overload.
5. **gov.kz (Almaty akimat), 2026.** 2.2 mln international passengers and 20.6 thousand international flights in Jan–May 2026.
6. **Airport arrivals board (real data), 10–11 Dec 2026.** In 10 of the 34 hours with international arrivals, 4–5 flights are scheduled in the same hour.
7. **CAA, 24 Aug 2026; NUR.KZ, 25 Jun 2024.** Q-Gates work at Almaty and are 4–5 times faster, but only for citizens aged 16+. About 23% of passengers used automatic gates. The arrivals hall has 32 booths.

**Boundary:** the new terminal (June 2024) added capacity. We found no public 2025–26 report of routine arrival queues, only the 2024 outage. What the real 2026 schedule does show is that flights still bunch into the same hours. Whether queues are still long today must be confirmed with real timestamps; that is what the pilot below is for.

## Process map
```mermaid
flowchart TD
 A[International aircraft lands] --> B[Taxi, disembark, walk 5-20 min]
 B --> C[Passport control queue: BOTTLENECK]
 C --> D{Citizen 16+ and uses a Q-Gate?}
 D -->|Yes| E[Q-Gate 15-50 s]
 D -->|No| F[Manual booth, 4-5 times slower]
 E --> G[Baggage claim]
 F --> G
 G --> H[Customs and exit]
```
Passport control is the only step that every international passenger must pass one by one, and it has a fixed number of staffed booths. When several flights land in the same hour, demand jumps while capacity stays the same. The model covers this stage only.

## Possible causes (they do not overlap, and together they cover the stage)
1. **Demand peaks:** several international flights arrive in the same hour (tested first, H1 of test 1).
2. **Staffed capacity:** too few of the 32 booths are open compared with demand.
3. **Processing mix:** too many passengers go through slow manual booths because Q-Gates are limited to citizens aged 16+ (test 2).
4. **Disruptions:** system outages or extra document checks (not modelled; needs real incident data).

## Hypotheses (fixed before running the tests)
- **Test 1.** H0: mean waiting time is the same in hours with 1–2 and with 4–5 international arrivals. H1: it is longer in hours with 4–5. One-sided Welch t-test on window means; 3-flight hours are descriptive only.
- **Test 2.** H0: eligible passengers wait the same at manual booths and at Q-Gates. H1: manual waits are longer. One-sided paired t-test on window means, in windows that have both groups.
- Alpha = 0.05. Results describe the queue model built on the real schedule, not measured waits.

## Theory of Constraints: what to do
- **Identify:** confirm the passport queue as the constraint by recording real queue-entry and service times in busy and quiet hours.
- **Exploit:** open the booths you already have according to the flight schedule (hours with 4+ arrivals), not by the clock, and guide eligible citizens to Q-Gates.
- **Subordinate:** share landing times and aircraft size with the border service, so that staffing follows the next hour's arrivals.
- **Elevate:** add Q-Gates, or extend them to foreigners, only if the pilot shows the gap remains.
- **Repeat:** check whether baggage claim becomes the next bottleneck; it was also named in the 2023 complaints.
