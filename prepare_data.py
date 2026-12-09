"""Almaty Airport passport control: real arrival schedule + simulated passenger waits.

Real part:      arrivals_board_raw.csv, the airport's public arrivals board
                (https://alaport.com/en/arrival-flights), read 10 Dec 2026.
Simulated part: passengers, counters, Q-Gate use and waiting times.
Passenger-level records are NOT measured airport data.
"""
from pathlib import Path
import heapq
import numpy as np
import pandas as pd

SEED = 20261209
OUT = Path('.')

# ---- Real-data parameters (see sources.csv) --------------------------------
# Origins inside Kazakhstan = domestic flights (arrive at terminal T1, no passport control).
KZ_CITIES = {'ATYRAU', 'ASTANA', 'KARAGANDA', 'AKTOBE', 'AKTAU', 'SHYMKENT', 'KYZYL-ORDA',
             'KOKSHETAU', 'URALSK', 'UST-KAMENOGORSK', 'SEMEY', 'PAVLODAR', 'TURKESTAN',
             'KOSTANAY', 'TARAZ', 'PETROPAVLOVSK'}
# Board read at 00:40 on 10 Dec: 10 Dec is complete, 11 Dec only up to 18:20,
# so 11 Dec hour 18 and later are incomplete and dropped.
LAST_COMPLETE = pd.Timestamp('2026-12-11 17:00')
# gov.kz (Almaty akimat), Jan-May 2026: 2.2 mln international passengers / 20.6 thousand
# international flights = about 107 passengers per flight -> integers 70..144 (mean 107).
PAX_LOW, PAX_HIGH = 70, 145
# Forbes.kz / Kazinform 2019: a 10-15 minute deviation from schedule can stack flights
# at passport control -> landing time = schedule + U(-15, +15) minutes.
DEVIATION_MIN = 15
# CAA 24 Aug 2026: Q-Gate check 15-50 s, 4-5 times faster than a manual booth.
# NUR.KZ / Kapital.kz 2024: 23% of passengers in the new terminal used e-gates.
ELIGIBLE_SHARE = 0.40      # assumption: Kazakh citizens aged 16+ (no public figure)
QGATE_USE = 0.575          # 0.40 * 0.575 = 0.23, matches the reported 23% e-gate use
# Assumptions (no public open-counter counts): 10-18 staffed booths out of 32 installed
# (Tengrinews 2024), 3-6 working Q-Gates.
WINDOW_DATES = pd.date_range('2026-10-26', '2026-12-09', freq='D')  # IATA winter schedule


def load_slots(path='arrivals_board_raw.csv'):
    """Clean the real board: international, not cancelled, complete hours only."""
    b = pd.read_csv(path)
    b['scheduled'] = pd.to_datetime(b.board_date + ' ' + b.scheduled_time, format='%d.%m.%Y %H:%M')
    b['international'] = ~b.origin.str.upper().isin(KZ_CITIES)
    keep = b.international & b.cancelled.eq('No') & (b.scheduled < LAST_COMPLETE + pd.Timedelta(hours=1))
    intl = b.loc[keep].copy()
    intl['slot'] = intl.scheduled.dt.floor('h')
    intl['minute'] = intl.scheduled.dt.minute
    return b, intl


def hourly_counts(intl):
    hours = pd.date_range('2026-12-10 00:00', LAST_COMPLETE, freq='h')
    return intl.groupby('slot').size().reindex(hours, fill_value=0).rename('international_arrivals')


def simulate(intl):
    rng = np.random.default_rng(SEED)
    slots = sorted(intl.slot.unique())          # real hours with at least one arrival
    used, rows = set(), []
    for w in range(1, 202):
        slot = pd.Timestamp(slots[rng.integers(len(slots))])
        while True:                              # distinct simulated date-hour
            day = pd.Timestamp(WINDOW_DATES[rng.integers(len(WINDOW_DATES))])
            stamp = day + pd.Timedelta(hours=slot.hour)
            if stamp not in used:
                used.add(stamp); break
        flights = intl.loc[intl.slot.eq(slot)].sort_values('minute')
        sizes = rng.integers(PAX_LOW, PAX_HIGH, size=len(flights))
        manual = int(rng.integers(10, 19)); gates = int(rng.integers(3, 7))
        entries = []
        for f, (fl, size) in enumerate(zip(flights.itertuples(), sizes), 1):
            landing = fl.minute + rng.uniform(-DEVIATION_MIN, DEVIATION_MIN)
            for _ in range(int(size)):
                arrival = landing + rng.uniform(5, 20)          # taxi + walk to passport control
                eligible = rng.random() < ELIGIBLE_SHARE
                mode = 'Q-Gate' if eligible and rng.random() < QGATE_USE else 'Manual'
                base = rng.uniform(15, 50)
                service = base if mode == 'Q-Gate' else base * rng.uniform(4, 5)
                entries.append((arrival, eligible, mode, service, f, fl.flight_no))
        # First-come-first-served parallel servers per queue; queues start empty.
        heaps = {'Manual': [-1e9] * manual, 'Q-Gate': [-1e9] * gates}
        processed = []
        for arrival, eligible, mode, service, f, no in sorted(entries):
            free = heapq.heappop(heaps[mode]); begin = max(arrival, free)
            heapq.heappush(heaps[mode], begin + service / 60)
            processed.append((eligible, mode, service, begin - arrival, f, no))
        for j in rng.choice(len(processed), size=10, replace=False):
            eligible, mode, service, wait, f, no = processed[j]
            n = len(flights)
            rows.append(dict(
                observation_id=f'SIM{len(rows)+1:04d}', window_id=f'W{w:03d}',
                arrival_window=stamp.strftime('%Y-%m-%d %H:%M'), flights_per_hour=n,
                flight_batch=f, flight_no=no, schedule_slot=slot.strftime('%Y-%m-%d %H:%M'),
                arriving_passengers=int(sizes.sum()), manual_counters=manual, qgate_units=gates,
                eligible_qgate='Yes' if eligible else 'No', control_method=mode,
                service_time_sec=round(service, 2), waiting_time_min=round(wait, 2),
                traffic_group='Low' if n <= 2 else 'High' if n >= 4 else 'Medium',
                data_origin='Real schedule + simulated passenger'))
    return pd.DataFrame(rows)


def make_raw(intl):
    rng = np.random.default_rng(SEED + 1)
    d = simulate(intl).astype(object)
    ix = rng.choice(len(d), size=58, replace=False)
    # Deliberately introduced quality issues (practice cleaning), not airport system errors.
    d.loc[ix[:5], 'waiting_time_min'] = ''
    d.loc[ix[5:10], 'waiting_time_min'] = -99
    d.loc[ix[10:22], 'control_method'] = d.loc[ix[10:22], 'control_method'].map({'Manual': ' manual ', 'Q-Gate': ' q-gate '})
    d.loc[ix[22:34], 'service_time_sec'] = d.loc[ix[22:34], 'service_time_sec'].map(lambda v: f'{v/60:.8f} min')
    d.loc[ix[34:46], 'arrival_window'] = pd.to_datetime(d.loc[ix[34:46], 'arrival_window']).dt.strftime('%d.%m.%Y %H:%M')
    d.loc[ix[46:58], 'traffic_group'] = ''
    return pd.concat([d, d.sample(20, random_state=SEED)], ignore_index=True).sample(frac=1, random_state=SEED).reset_index(drop=True)


def clean(raw):
    d = raw.copy(); log = []
    def add(problem, count, decision):
        log.append({'problem': problem, 'rows_affected': int(count), 'decision': decision})
    dup = d.duplicated(); add('Exact duplicate rows', dup.sum(), 'Drop repeated copies'); d = d.loc[~dup].copy()
    bad_date = ~d.arrival_window.str.match(r'^\d{4}-')
    add('Mixed date formats', bad_date.sum(), 'Parse explicit ISO or DD.MM.YYYY; output ISO local time')
    d.loc[bad_date, 'arrival_window'] = pd.to_datetime(d.loc[bad_date, 'arrival_window'], format='%d.%m.%Y %H:%M').dt.strftime('%Y-%m-%d %H:%M')
    labels = {'manual': 'Manual', 'q-gate': 'Q-Gate'}
    changed = d.control_method.ne(d.control_method.str.strip().str.lower().map(labels))
    add('Control method spelling/whitespace', changed.sum(), 'Strip whitespace and normalize labels')
    d['control_method'] = d.control_method.str.strip().str.lower().map(labels)
    s = d.service_time_sec.astype(str); minute = s.str.endswith(' min')
    add('Service time in mixed units', minute.sum(), 'Convert minutes to seconds, round to 2 decimals')
    d['service_time_sec'] = pd.to_numeric(s.str.replace(' min', '', regex=False)); d.loc[minute, 'service_time_sec'] *= 60
    d.service_time_sec = d.service_time_sec.round(2)
    for c in ['flights_per_hour', 'flight_batch', 'arriving_passengers', 'manual_counters', 'qgate_units']:
        d[c] = pd.to_numeric(d[c]).astype(int)
    miss = d.traffic_group.isna() | d.traffic_group.eq('')
    add('Missing derived traffic group', miss.sum(), 'Rebuild group from flights_per_hour (1–2 low, 3 medium, 4–5 high)')
    d['traffic_group'] = np.select([d.flights_per_hour <= 2, d.flights_per_hour >= 4], ['Low', 'High'], default='Medium')
    d.waiting_time_min = pd.to_numeric(d.waiting_time_min, errors='coerce')
    missing = d.waiting_time_min.isna(); negative = d.waiting_time_min.lt(0)
    add('Missing target waiting time', missing.sum(), 'Exclude; do not impute outcome')
    add('Impossible negative waiting time', negative.sum(), 'Exclude; true value cannot be recovered from raw record')
    d = d.loc[~(missing | negative)].copy()
    q1, q3 = d.waiting_time_min.quantile([.25, .75]); upper = q3 + 1.5 * (q3 - q1)
    add('High waiting times (IQR flag)', (d.waiting_time_min > upper).sum(), 'Retain valid simulated queue observations; high waits are plausible under congestion')
    d = d.sort_values('observation_id').reset_index(drop=True)
    assert len(d) == 2000 and not d.isna().any().any() and d.observation_id.is_unique and not d.duplicated().any()
    assert d.control_method.isin(['Manual', 'Q-Gate']).all()
    assert (d.loc[d.control_method.eq('Q-Gate'), 'eligible_qgate'] == 'Yes').all()
    assert d.waiting_time_min.ge(0).all() and d.service_time_sec.between(15, 250).all()
    assert d.arrival_window.str.match(r'^\d{4}-\d{2}-\d{2} \d{2}:00$').all()
    return d, pd.DataFrame(log)


if __name__ == '__main__':
    board, intl = load_slots()
    counts = hourly_counts(intl); counts.rename_axis('hour').to_csv(OUT / 'arrivals_hourly.csv')
    print(f'Board rows {len(board)}; international, not cancelled, complete hours {len(intl)}')
    print('Hours by international arrivals:', counts.value_counts().sort_index().to_dict())
    raw = make_raw(intl); raw.to_csv(OUT / 'data_raw.csv', index=False)
    cleaned, log = clean(pd.read_csv(OUT / 'data_raw.csv')); cleaned.to_csv(OUT / 'data_clean.csv', index=False)
    log.to_csv(OUT / 'cleaning_log.csv', index=False)
    print(f'Raw {raw.shape}; clean {cleaned.shape}; windows {cleaned.window_id.nunique()}')
    print(log.to_string(index=False)); print(cleaned.groupby(['traffic_group', 'control_method']).size())
