"""TX-ELE-03 - Smart EV Charging Load Coordination System
Apartment-society prototype: EVs share one transformer with the flats' household load.

Run:
    pip install streamlit pandas numpy altair
    streamlit run app.py
"""
import math
import random
from datetime import date, timedelta

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st


def show_chart(c):
    """Works on old and new Streamlit versions."""
    try:
        st.altair_chart(c, width="stretch")
    except TypeError:
        st.altair_chart(c, use_container_width=True)

# Dark theme + teal accent (same as a .streamlit/config.toml, kept in one file)
for _k, _v in {"theme.base": "dark", "theme.primaryColor": "#009c9c", "theme.backgroundColor": "#0b0b24",
               "theme.secondaryBackgroundColor": "#12122e", "theme.textColor": "#ffffff"}.items():
    try:
        st._config.set_option(_k, _v)
    except Exception:
        pass

st.set_page_config(page_title="Voltwise · EV Load Coordinator", page_icon="⚡", layout="wide")

# =============================== THEME ===============================
BG, NAV, CARD, LINE = "#0b0b24", "#0b0b24", "#23233f", "#34345a"
TEAL, GREEN, BLUE, LBLUE, GREY = "#009c9c", "#00b388", "#0063a8", "#6fa8d6", "#8a8aa8"
RED, YELLOW = "#ff6b6b", "#ffd166"
STATE_COLORS = {"Available": GREEN, "Charging": BLUE, "SuspendedEV": LBLUE, "Finishing": GREY}

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Titillium+Web:wght@400;600;700&display=swap');
html, body, [class*="css"], .stApp, .stMarkdown, input, button, select {{font-family:'Titillium Web',sans-serif !important}}
.stApp {{background:{BG}; color:#fff}}
header[data-testid="stHeader"] {{background:transparent; height:0}}
footer, #MainMenu, [data-testid="stToolbar"], [data-testid="stDecoration"] {{display:none !important}}
.block-container {{padding-top:0 !important; padding-left:1rem; padding-right:1rem; max-width:100% !important}}
[data-testid="stSidebar"] {{background:#12122e}}
[data-testid="stSidebar"] * {{color:#e6e6f0}}
h1,h2,h3,h4,p,label,span {{color:#fff}}

/* ---- top nav ---- */
.nav {{display:flex; align-items:center; justify-content:space-between; background:{NAV};
       border-bottom:1px solid {LINE}; padding:12px 8px; margin:0 -1rem 6px -1rem}}
.logo {{display:flex; align-items:center; gap:10px; font-size:1.6rem; letter-spacing:2px; color:#fff; padding-left:16px}}
.logo .dot {{width:30px; height:30px; border-radius:50%; background:#fff; color:{BG};
            display:flex; align-items:center; justify-content:center; font-size:1rem}}
.navr {{display:flex; align-items:center; gap:26px; font-size:.92rem; padding-right:16px}}
.navr b {{font-weight:700}} .navr .ic {{color:{TEAL}; font-size:1.1rem}}
.avatar {{width:26px; height:26px; border-radius:50%; background:#fff; color:{BG}; font-weight:700;
         font-size:.7rem; display:flex; align-items:center; justify-content:center}}
.title {{font-size:1.75rem; font-weight:700; margin:10px 0 6px}}

/* ---- dark card containers (st.container with key starting c_) ---- */
[class*="st-key-c_"] {{background:{CARD}; border-radius:4px; padding:18px 22px}}
.cardtitle {{font-weight:700; font-size:1.12rem; margin-bottom:6px; display:flex; justify-content:space-between}}
.cardtitle .def {{color:{TEAL}; font-size:.85rem}}
.kpi {{white-space:nowrap; text-align:center; font-size:1.12rem; font-weight:700; padding:22px 0}}

/* ---- inputs ---- */
[data-baseweb="input"], [data-baseweb="base-input"], [data-baseweb="input"] input,
[data-baseweb="select"] > div, [data-testid="stNumberInput"] button {{
    background:{BG} !important; color:#fff !important; border-color:#5b5b80 !important}}
[data-baseweb="input"] svg, [data-baseweb="select"] svg {{fill:{TEAL} !important; color:{TEAL} !important}}
input::placeholder {{color:#9a9ab8 !important}}
[data-baseweb="input"] div, [data-baseweb="base-input"],
[data-testid="stSelectbox"] div[data-baseweb="select"] div, [data-testid="stDateInput"] input,
[data-testid="stTextInput"] input, [data-testid="stNumberInput"] input {{
    background-color:{BG} !important; color:#fff !important}}
[data-testid="stDateInput"] [data-baseweb="input"], [data-testid="stTextInput"] [data-baseweb="input"],
[data-testid="stSelectbox"] [data-baseweb="select"] > div {{border:1px solid #5b5b80 !important; border-radius:4px}}
[data-testid="stSlider"] [role="slider"] {{background:{TEAL} !important; box-shadow:none !important}}
[data-testid="stSlider"] [data-testid="stSliderThumbValue"] {{color:{TEAL} !important}}
.stDateInput label, .stTextInput label, .stSelectbox label {{font-size:.85rem !important}}

/* ---- section headers ---- */
.section {{font-size:1.45rem; font-weight:700; margin:22px 0 8px}}
.legend {{color:#bbb; font-size:.82rem; margin-top:-6px}}

/* ---- KPI tiles ---- */
.tile {{background:{CARD}; border-radius:4px; padding:14px 16px; height:100%}}
.tile .l {{color:#b9b9d0; font-size:.82rem}} .tile .v {{font-size:1.55rem; font-weight:700}}
.tile .d {{font-size:.82rem; font-weight:600}} .good {{color:{GREEN}}} .bad {{color:{RED}}} .neu {{color:#b9b9d0}}

/* ---- charger cards ---- */
.ch {{background:{CARD}; border-radius:4px; padding:16px 18px; margin-bottom:16px}}
.ch .top {{display:flex; justify-content:space-between; align-items:center}}
.ch h4 {{margin:0; font-size:1.35rem; font-weight:700}} .star {{color:{TEAL}; font-size:1.1rem}}
.ch .row {{display:flex; justify-content:space-between; align-items:center; font-size:.85rem; margin:6px 0}}
.mask {{display:inline-block; width:90px; height:12px; background:#3a3a5c; border-radius:2px; margin-right:10px; vertical-align:middle}}
.online {{color:{GREEN}; font-weight:700; font-size:.95rem}} .bay {{font-weight:700; font-size:1rem}}
.ch .bottom {{display:flex; align-items:center; gap:14px; margin-top:14px}}
.plug {{font-size:1.2rem}} .pill {{flex:1; text-align:center; padding:8px 10px; border:2px solid; border-radius:2px; font-weight:700}}
.Available {{background:#14705f; border-color:{GREEN}}} .Charging {{background:#0b4f86; border-color:{BLUE}}}
.SuspendedEV {{background:{BLUE}; border-color:{LBLUE}}} .Finishing {{background:#4a4a68; border-color:{GREY}}}
.plate {{font-size:.72rem; color:#ccc; text-align:center}} .plate {{flex-shrink:0}} .plate div {{width:48px; height:12px; background:#3a3a5c; margin-top:3px}}
.bar {{height:6px; background:#3a3a5c; border-radius:3px; margin-top:12px; overflow:hidden}}
.bar > div {{height:100%; background:{GREEN}}}
.meta {{font-size:.78rem; color:#b9b9d0; margin-top:10px; display:flex; justify-content:space-between; gap:8px; white-space:nowrap}}
</style>
""", unsafe_allow_html=True)

# ============================ SIMULATION ============================
SLOTS, DT = 96, 0.25                         # 15-min slots, window 16:00 -> 16:00 next day
START_H = 16
def hhmm(t): h = (START_H + t * DT) % 24; return f"{int(h):02d}:{int(round(h % 1 * 60)):02d}"
TIMES = [hhmm(t) for t in range(SLOTS)]
HOURS = np.array([(START_H + t * DT) % 24 for t in range(SLOTS)])

# Example Indian Time-of-Day tariff (₹/kWh) - edit to match your DISCOM
PRICE = np.where((HOURS >= 18) & (HOURS < 22), 9.5, np.where((HOURS >= 22) | (HOURS < 6), 5.5, 7.5))
PEAK_PRICE = PRICE.max()

def base_profile(peak_kw):
    """Household load of the society (ACs, kitchens, lifts) - evening peak ~20:00, night trough."""
    h = HOURS
    shape = (0.35
             + 0.65 * np.exp(-((h - 20.5) ** 2) / (2 * 1.8 ** 2))          # evening peak
             + 0.30 * np.exp(-((h - 8.0) ** 2) / (2 * 1.2 ** 2))           # morning geysers
             + 0.10 * ((h >= 10) & (h < 17)))                              # daytime
    return peak_kw * shape / shape.max()

def gen_evs(n, seed):
    r = random.Random(seed)
    evs = []
    for i in range(n):
        a = int(min(max(r.gauss(10, 6), 0), 44))                          # arrival ~18:30
        dep_h = r.choice([7, 7.5, 8, 8.5, 9, 9.5, 10])                    # leaves next morning
        d = int(((dep_h + 24 - START_H) % 24) / DT)
        d = max(min(d, SLOTS - 1), a + 8)
        cap = r.choice([30, 40, 50, 60])                                  # Indian car packs (kWh)
        soc, tgt = r.uniform(.15, .5), r.choice([.8, .85, .9, 1.0])
        evs.append(dict(id=i, a=a, d=d, p=r.choice([3.3, 7.4, 7.4, 11]), cap=cap, soc=soc, tgt=tgt,
                        need=(tgt - soc) * cap, bay=f"P{r.randint(1, 3)}{r.randint(10, 99)}",
                        flat=f"{r.choice('ABCD')}-{r.randint(1, 14)}{r.randint(1, 4):02d}"))
    return evs

def simulate(evs, limit, base, mode, tou):
    """mode: 'smart' = EDF (least-laxity-first) inside transformer headroom; 'naive' = everyone at full power."""
    rem = [e["need"] for e in evs]
    S = np.zeros((len(evs), SLOTS))
    for t in range(SLOTS):
        act = [i for i, e in enumerate(evs) if e["a"] <= t < e["d"] and rem[i] > 1e-6]
        lax = lambda i: (evs[i]["d"] - t) - math.ceil(rem[i] / (evs[i]["p"] * DT) - 1e-9)
        budget = max(limit - base[t], 0) if mode == "smart" else 1e9
        if mode == "smart":
            act.sort(key=lax)
        for i in act:
            if budget <= 1e-6:
                break
            if mode == "smart" and tou and PRICE[t] == PEAK_PRICE and lax(i) > 4:
                continue                                                  # non-urgent: wait for cheaper slots
            p = min(evs[i]["p"], rem[i] / DT, budget)
            S[i, t] = p; rem[i] -= p * DT; budget -= p
    ev_load = S.sum(0)
    total = ev_load + base
    met = [r < 0.5 for r in rem]
    return dict(S=S, ev=ev_load, total=total, rem=rem, peak=total.max(), energy=ev_load.sum() * DT,
                cost=(ev_load * DT * PRICE).sum(), ok=100 * np.mean(met) if met else 100,
                over_slots=int((total > limit + 1e-6).sum()))

# ============================== SIDEBAR ==============================
with st.sidebar:
    st.header("⚡ Simulation controls")
    limit = st.slider("Transformer / sanctioned limit (kW)", 60, 400, 160, 10)
    base_peak = st.slider("Household peak load (kW)", 0, 300, 110, 10)
    n = st.slider("EVs in society", 4, 60, 24)
    mode_label = st.radio("Scheduler", ["Smart (EDF + headroom cap)", "Naive (plug & charge)"])
    tou = st.toggle("Time-of-Day tariff aware", True)
    seed = st.number_input("Scenario seed", 0, 999, 7)
    now_label = st.select_slider("Current time", TIMES, "23:00")
    now = TIMES.index(now_label)
    st.caption("Tariff (example): ₹9.5 peak 18-22 · ₹5.5 night 22-06 · ₹7.5 otherwise")

mode = "smart" if mode_label.startswith("Smart") else "naive"
base = base_profile(base_peak)
evs = gen_evs(n, seed)
smart = simulate(evs, limit, base, "smart", tou)
naive = simulate(evs, limit, base, "naive", False)
cur = smart if mode == "smart" else naive

# =============================== NAV ===============================
st.markdown(f"""
<div class="nav">
  <div class="logo"><div class="dot">⚡</div>Voltwise</div>
  <div class="navr">
    <span>🌐 <b>English</b></span>
    <span>Green Meadows CHS &nbsp;⌄</span>
    <span>EV Coordinator</span>
    <span class="ic">📣</span><span class="ic">🔔</span>
    <div class="avatar">TX</div>
  </div>
</div>
<div class="title">Dashboard</div>
""", unsafe_allow_html=True)

# =============================== ROW 1 ===============================
c1, c2, c3 = st.columns([3.3, 1.65, 1.65], gap="small")

with c2:
    with st.container(key="c_period"):
        st.markdown("<div class='cardtitle'>Time period <span class='def'>▦ Default</span></div>", unsafe_allow_html=True)
        d_from = st.date_input("From", date.today() - timedelta(days=6), format="DD.MM.YYYY")
        d_to = st.date_input("To", date.today(), format="DD.MM.YYYY")
    if d_to < d_from:
        d_from, d_to = d_to, d_from
    days = [d_from + timedelta(k) for k in range(min((d_to - d_from).days + 1, 14))]
    daily = []
    for d in days:
        n_day = max(2, int(n * (0.45 if d.weekday() >= 5 else 1.0)))
        r = simulate(gen_evs(n_day, seed + d.toordinal()), limit, base, mode, tou)
        daily.append(dict(Date=d.strftime("%b %d"), kWh=round(r["energy"], 2)))
    daily = pd.DataFrame(daily)
    with st.container(key="c_cons"):
        st.markdown(f"<div class='kpi'>Consumption: {daily.kWh.sum():,.2f} kWh</div>", unsafe_allow_html=True)
    with st.container(key="c_power"):
        st.markdown(f"<div class='kpi'>Current power: {cur['ev'][now]:.2f} kW</div>", unsafe_allow_html=True)

with c1:
    with st.container(key="c_chart"):
        chart = alt.Chart(daily).mark_bar(color=TEAL, size=56).encode(
            x=alt.X("Date:N", sort=None, title="Timeline", axis=alt.Axis(labelAngle=0)),
            y=alt.Y("kWh:Q", title="Consumption [kWh]"),
            tooltip=["Date", alt.Tooltip("kWh:Q", format=".1f")],
        ).properties(height=330).configure(background="transparent").configure_view(stroke=None).configure_axis(
            labelColor="#ccc", titleColor="#ddd", gridColor="#666", domainColor="#666", tickColor="#666")
        show_chart(chart)

# connector status at "now"
def status(i):
    e = evs[i]
    plugged = e["a"] <= now < e["d"]
    if not plugged:
        return "Available"
    if cur["S"][i, now] > 0:
        return "Charging"
    # remaining energy at this moment
    delivered = cur["S"][i, :now + 1].sum() * DT
    return "Finishing" if e["need"] - delivered < 0.5 else "SuspendedEV"

states = [status(i) for i in range(n)]
order = ["Available", "Charging", "SuspendedEV", "Finishing"]
sdf = pd.Series(states).value_counts().reindex(order, fill_value=0).reset_index()
sdf.columns = ["State", "Count"]
sdf = sdf[sdf.Count > 0]
sdf["o"] = sdf.State.map(order.index)
sdf["Pct"] = (100 * sdf.Count / sdf.Count.sum()).round(1).astype(str) + "%"

with c3:
    with st.container(key="c_status"):
        st.markdown("<div class='cardtitle'>Charger connector status</div>", unsafe_allow_html=True)
        base_arc = alt.Chart(sdf).encode(
            theta=alt.Theta("Count:Q", stack=True), order=alt.Order("o:Q"),
            color=alt.Color("State:N", sort=order,
                            scale=alt.Scale(domain=order, range=[STATE_COLORS[s] for s in order]),
                            legend=alt.Legend(orient="top", labelColor="#ddd", title=None, columns=2, symbolType="square", labelLimit=120)),
            tooltip=["State", "Count", "Pct"])
        donut = base_arc.mark_arc(innerRadius=62, outerRadius=112)
        labels = base_arc.mark_text(radius=88, size=11, color="#ffffff", fontWeight="bold").encode(text="Pct:N", color=alt.value("#ffffff"))
        show_chart((donut + labels).properties(height=320).configure(background="transparent")
                        .configure_view(stroke=None))

# ========================= LOAD COORDINATION =========================
st.markdown("<div class='section'>Load coordination</div>", unsafe_allow_html=True)

def tile(col, label, value, delta="", cls="neu"):
    col.markdown(f"<div class='tile'><div class='l'>{label}</div><div class='v'>{value}</div>"
                 f"<div class='d {cls}'>{delta}</div></div>", unsafe_allow_html=True)

k = st.columns(5, gap="small")
tile(k[0], "Peak transformer load · naive", f"{naive['peak']:.0f} kW",
     f"{naive['over_slots'] * 15} min above limit" if naive["over_slots"] else "within limit",
     "bad" if naive["over_slots"] else "good")
tile(k[1], "Peak transformer load · smart", f"{smart['peak']:.0f} kW",
     f"{smart['peak'] - naive['peak']:+.0f} kW vs naive", "good" if smart["peak"] <= naive["peak"] else "bad")
saving = 100 * (1 - smart["cost"] / naive["cost"]) if naive["cost"] else 0
tile(k[2], "EV charging cost · smart", f"₹{smart['cost']:,.0f}", f"{saving:.0f}% cheaper than naive" if saving >= 0
     else f"{-saving:.0f}% costlier", "good" if saving >= 0 else "bad")
tile(k[3], "EVs at target SoC by departure", f"{smart['ok']:.0f}%",
     f"naive: {naive['ok']:.0f}%", "good" if smart["ok"] >= naive["ok"] - 1e-6 else "bad")
headroom = limit - base[now]
tile(k[4], f"EV headroom now ({now_label})", f"{max(headroom, 0):.0f} kW",
     f"household using {base[now]:.0f} of {limit} kW", "bad" if headroom < 10 else "neu")

st.write("")
with st.container(key="c_load"):
    st.markdown("<div class='cardtitle'>Transformer load over 24 h [kW]</div>", unsafe_allow_html=True)
    ld = pd.DataFrame({
        "Time": TIMES * 3,
        "kW": list(base) + list(naive["total"]) + list(smart["total"]),
        "Series": ["Household only"] * SLOTS + ["Naive (household + EV)"] * SLOTS + ["Smart (household + EV)"] * SLOTS,
    })
    dom = ["Household only", "Naive (household + EV)", "Smart (household + EV)"]
    x = alt.X("Time:O", sort=TIMES, title=None, axis=alt.Axis(values=TIMES[::8], labelAngle=0))
    area = alt.Chart(ld[ld.Series == dom[0]]).mark_area(color="#3c3c66", opacity=.8, interpolate="step-after").encode(
        x=x, y=alt.Y("kW:Q", title="Load [kW]"))
    lines = alt.Chart(ld[ld.Series != dom[0]]).mark_line(interpolate="step-after", strokeWidth=2.5).encode(
        x=x, y="kW:Q",
        color=alt.Color("Series:N", scale=alt.Scale(domain=dom, range=["#3c3c66", RED, GREEN]),
                        legend=alt.Legend(orient="top", labelColor="#ddd", title=None)),
        tooltip=["Time", "Series", alt.Tooltip("kW:Q", format=".1f")])
    lim = alt.Chart(pd.DataFrame({"y": [limit]})).mark_rule(color=YELLOW, strokeDash=[6, 4], size=2).encode(y="y:Q")
    nowl = alt.Chart(pd.DataFrame({"Time": [now_label]})).mark_rule(color="#fff", opacity=.5).encode(x=alt.X("Time:O", sort=TIMES))
    show_chart((area + lines + lim + nowl).properties(height=320).configure(background="transparent")
                    .configure_view(stroke=None).configure_axis(labelColor="#ccc", titleColor="#ddd", gridColor="#444",
                                                                domainColor="#666"))
    st.markdown(f"<div class='legend'>Grey area = household load · yellow dashed = transformer limit ({limit} kW) · "
                f"white line = current time ({now_label})</div>", unsafe_allow_html=True)

# ========================== CHARGER OVERVIEW ==========================
h1, _, f1, f2 = st.columns([2, 2.2, 1.1, 1.1])
h1.markdown("<div class='section'>Charger overview</div>", unsafe_allow_html=True)
with f1:
    st.write("")
    name_f = st.text_input("Filter by Name", label_visibility="collapsed", placeholder="Filter by Name")
with f2:
    st.write("")
    state_f = st.selectbox("Filter by State", ["Filter by State"] + order, label_visibility="collapsed")

today_s = date.today().strftime("%d.%m.%Y")
rows = [(i, s) for i, s in enumerate(states)
        if name_f.lower() in f"versi{i + 1:02d}".lower() and state_f in ("Filter by State", s)]
if not rows:
    st.info("No chargers match these filters.")
for r0 in range(0, len(rows), 4):
    cols = st.columns(4, gap="small")
    for col, (i, s) in zip(cols, rows[r0:r0 + 4]):
        e = evs[i]
        kw = cur["S"][i, now]
        delivered = cur["S"][i, :now + 1].sum() * DT if e["a"] <= now else 0
        soc_now = min(e["soc"] + delivered / e["cap"], e["tgt"]) if e["a"] <= now else e["soc"]
        fill = 100 * soc_now
        plate = "<div class='plate'>Plate nr.:<div></div></div>" if s != "Available" else ""
        meta = (f"<div class='meta'><span>Flat {e['flat']} · leaves {hhmm(e['d'])}</span><span>{kw:.1f} kW</span></div>"
                f"<div class='meta'><span>SoC {fill:.0f}%</span><span>target {100 * e['tgt']:.0f}%</span></div>"
                f"<div class='bar'><div style='width:{fill:.0f}%'></div></div>") if s != "Available" else \
               f"<div class='meta'><span>Free bay</span><span>{e['p']} kW charger</span></div><div class='bar'><div style='width:0'></div></div>"
        col.markdown(f"""
        <div class='ch'>
          <div class='top'><h4>Versi{i + 1:02d}</h4><span class='star'>☆</span></div>
          <div class='row'><span><span class='mask'></span><span class='online'>Online</span></span></div>
          <div class='row'><span>{today_s} {now_label}</span><span class='bay'>{e['bay']}</span></div>
          <div class='bottom'><span class='plug'>🔌</span><span>1</span><span class='pill {s}'>{s}</span>{plate}</div>
          {meta}
        </div>""", unsafe_allow_html=True)