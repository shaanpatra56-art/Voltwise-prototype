# ⚡ GridSync – Smart EV Charging Load Coordination (TX-ELE-03)

A Streamlit prototype that schedules EV charging in an **apartment society** so that cars plugged in
at the evening peak **never overload the shared transformer**, while still reaching their target
charge by the time each resident leaves in the morning.

![Dashboard](docs/dashboard.png)

---

## The problem

In a housing society, every flat and every EV charger sits behind **one transformer and one sanctioned load**.
Residents come home around 7–9 PM, which is also when ACs, kitchens and lifts push household demand to its peak.
If every car starts charging at full power the moment it is plugged in ("naive" charging), the combined load
crosses the transformer limit, and the result is tripping, outages and arguments over the shared electricity bill.

## Our solution

GridSync treats charging as a scheduling problem:

1. **Headroom, not a fixed cap.** In each 15-minute slot, the power available for EVs is
   `transformer limit − household load`.
2. **Earliest-deadline / least-laxity first.** Cars with the least slack (time left before departure minus
   time needed to finish) get power first, so nobody leaves under-charged.
3. **Tariff-aware.** Non-urgent cars wait out the peak Time-of-Day tariff and charge in cheaper night slots.
4. **Side-by-side proof.** Every scenario is simulated with both the smart and the naive scheduler, so the
   dashboard shows the peak that was avoided, the money saved, and how many cars hit their target.

On the default scenario (24 EVs, 160 kW limit, 110 kW household peak), naive charging peaks at **234 kW** and
spends **4 hours above the limit**. Smart charging holds the load at **160 kW**, costs **31% less**,
and every car still reaches its target SoC.

## Features

- Dashboard styled after a commercial charge-point operator console (dark theme)
- Daily consumption chart for any date range
- Live connector status donut: Available · Charging · SuspendedEV · Finishing
- Load-coordination KPIs: peak load (naive vs smart), cost in ₹, % of EVs at target, current EV headroom
- 24-hour transformer load chart: household load, naive vs smart, limit line, current-time marker
- Charger cards per bay: flat, departure time, live kW, SoC progress toward target, name and state filters
- Sidebar controls: transformer limit, household peak, number of EVs, scheduler, tariff awareness, scenario seed, current time

## Run locally

```bash
git clone https://github.com/<your-username>/<repo-name>.git
cd <repo-name>
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Then open http://localhost:8501.

## Deploy (free) on Streamlit Community Cloud

1. Push this repo to GitHub.
2. Go to https://share.streamlit.io → **New app** → pick the repo, branch `main`, file `app.py`.
3. Click **Deploy**. You'll get a public link to share with the judges.

## Project structure

```
.
├── app.py                 # Streamlit app: simulation, scheduler, dashboard UI
├── requirements.txt       # Python dependencies
├── .streamlit/
│   └── config.toml        # Dark theme + teal accent
├── docs/
│   └── dashboard.png      # Screenshot used in this README
├── .gitignore
└── LICENSE
```

## How the model works

| Piece | Where in `app.py` | Notes |
|---|---|---|
| Time grid | `SLOTS, DT` | 96 slots × 15 min, 16:00 → 16:00 next day |
| Household load | `base_profile()` | Evening peak ~20:30, morning bump ~08:00, low at night |
| Tariff | `PRICE` | **Example** ToD rates (₹9.5 / ₹7.5 / ₹5.5 per kWh). Replace with your DISCOM's tariff |
| EV arrivals | `gen_evs()` | Random arrival, departure 07:00–10:00, 30–60 kWh packs, 3.3/7.4/11 kW chargers |
| Scheduler | `simulate()` | `smart` = least-laxity-first inside headroom, `naive` = full power on plug-in |

All data is simulated. Change the **Scenario seed** for a different set of cars.

## Roadmap

- [ ] Real charger control over OCPP 1.6 / 2.0.1 (`SetChargingProfile`)
- [ ] Live transformer and meter readings instead of the synthetic household profile
- [ ] Resident app: "I leave at 8 AM and need 120 km"
- [ ] Fair-share billing per flat
- [ ] Rooftop solar and DISCOM demand-response signals

## Team

Built in 24 hours for the **TX-ELE-03** hackathon problem statement.

| Name | Role |
|---|---|
| _Your name_ | _Role_ |

## License

MIT, see [LICENSE](LICENSE).
