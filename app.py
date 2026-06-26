# app.py - Streamlit dashboard: ThingSpeak + RF model leak detection
import streamlit as st
import requests, joblib, time, numpy as np
from datetime import datetime
import plotly.graph_objects as go
from pathlib import Path

# ---- CONFIG (edit these) ----
CHANNEL_ID = "3156271"
READ_API_KEY = "155ANMFQYCTUKX6U"
MODEL_PATH = "rf_flow_model.joblib"   # put your trained model here
# ------------------------------

THINGSPEAK_URL = f"https://api.thingspeak.com/channels/{CHANNEL_ID}/feeds.json?results=1&api_key={READ_API_KEY}"

st.set_page_config(page_title="Water Leak Management", layout="wide")

# ---- helper functions ----
def safe_float(x, default=0.0):
    try:
        return float(x)
    except:
        return default

@st.experimental_singleton
def load_model_bundle(path=MODEL_PATH):
    p = Path(path)
    if not p.exists():
        return None
    return joblib.load(path)

def build_features_from_feed(feed, features_list):
    flow1 = safe_float(feed.get("field2"))
    total1 = safe_float(feed.get("field3"))
    flow2 = safe_float(feed.get("field4"))
    total2 = safe_float(feed.get("field5"))
    diff = (safe_float(feed.get("field6")) if feed.get("field6") not in (None,"") else abs(flow1-flow2))
    flow_diff = flow1 - flow2
    abs_diff = abs(flow_diff)
    flow_ratio = (flow1 / flow2) if flow2 != 0 else flow1
    hour = datetime.utcnow().hour
    dow = datetime.utcnow().weekday()
    # build vector in same order as training
    x = []
    for f in features_list:
        if f == "flow1_L_min": x.append(flow1)
        elif f == "flow2_L_min": x.append(flow2)
        elif f == "diff_flow_L_min": x.append(diff)
        elif f == "total1_L": x.append(total1)
        elif f == "total2_L": x.append(total2)
        elif f == "flow_diff": x.append(flow_diff)
        elif f == "abs_diff": x.append(abs_diff)
        elif f == "flow_ratio": x.append(flow_ratio)
        elif f == "hour": x.append(hour)
        elif f == "dow": x.append(dow)
        else: x.append(0.0)
    return np.array([x], dtype=float), {
        "flow1": flow1, "flow2": flow2, "total1": total1, "total2": total2, "diff": diff,
        "created_at": feed.get("created_at")
    }

def fetch_latest_from_thingspeak():
    try:
        r = requests.get(THINGSPEAK_URL, timeout=6)
        r.raise_for_status()
    except Exception as e:
        return None, str(e)
    j = r.json()
    feeds = j.get("feeds")
    if not feeds:
        return None, "no_feeds"
    return feeds[0], None

def plot_gauge(value, title, max_value):
    # value in L/min; convert to percent of max_value for gauge
    percent = max(0, min(100, (value / max_value) * 100))
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=value,
        number={'suffix': " L/min", 'font': {'size': 20}},
        gauge={
            'axis': {'range': [0, max_value]},
            'bar': {'color': "#00bcd4"},
            'steps': [
                {'range': [0, max_value*0.6], 'color': "rgba(0,188,212,0.15)"},
                {'range': [max_value*0.6, max_value*0.9], 'color': "rgba(255,193,7,0.12)"},
                {'range': [max_value*0.9, max_value], 'color': "rgba(244,67,54,0.12)"}
            ],
            'threshold': {'line': {'color': "red", 'width': 4}, 'thickness': 0.75, 'value': max_value}
        },
        title={'text': title}
    ))
    fig.update_layout(margin=dict(l=10, r=10, t=30, b=10), height=260, paper_bgcolor="rgba(0,0,0,0)")
    return fig

# ---- UI ----
st.title("💧 Water Leak Detection Dashboard (Streamlit)")
st.caption("Reads ThingSpeak (fields 1..7). Model runs server-side from rf_flow_model.joblib")

col1, col2 = st.columns([2,1])
with col2:
    st.markdown("**Settings**")
    max_flow = st.number_input("Max gauge (L/min)", min_value=1.0, value=50.0, step=1.0)
    thresh = st.number_input("Leak threshold (L/min)", min_value=0.0, value=1.0, step=0.1)
    poll = st.number_input("Poll interval (s)", min_value=5, value=15, step=5)
    refresh = st.button("Refresh now")

with col1:
    st.markdown("### Live gauges")
    gcol1, gcol2 = st.columns(2)
    g1_slot = gcol1.empty()
    g2_slot = gcol2.empty()

# Load model bundle
bundle = load_model_bundle()
if bundle:
    model = bundle.get("model")
    scaler = bundle.get("scaler")
    features = bundle.get("features", [])
    label_map = bundle.get("label_map", {})
    inv_label_map = {v:k for k,v in label_map.items()}
else:
    model = scaler = features = label_map = inv_label_map = None
    st.warning("Model bundle not found at rf_flow_model.joblib. App will use rule-based detection only.")

# Area for status / alert
status_placeholder = st.empty()
alert_placeholder = st.empty()
meta_placeholder = st.empty()

# polling loop (Streamlit: use while+sleep + a stop button is possible)
last_run = None
auto_run = True

# single update function
def do_update():
    feed, err = fetch_latest_from_thingspeak()
    if err:
        status_placeholder.error(f"Fetch error: {err}")
        return
    # build features and meta
    if model and scaler and features:
        xvec, meta = build_features_from_feed(feed, features)
        try:
            x_s = scaler.transform(xvec)
            y = model.predict(x_s)[0]
            label = inv_label_map.get(int(y), "Unknown")
            conf = float(model.predict_proba(x_s).max()) if hasattr(model, "predict_proba") else None
        except Exception as e:
            label = "error"
            conf = None
            st.write("Model prediction error:", e)
    else:
        # fallback: no model
        meta_x, meta = build_features_from_feed(feed, ["flow1_L_min","flow2_L_min","diff_flow_L_min","total1_L","total2_L","flow_diff","abs_diff","flow_ratio","hour","dow"])
        # rule-based
        f1 = meta["flow1"]; f2 = meta["flow2"]; diff = meta["diff"]
        if (f1 - f2) > thresh:
            label = "Leak (sensor1>sensor2)"
        elif (f2 - f1) > thresh:
            label = "Balance (sensor2>sensor1)"
        else:
            label = "Normal"
        conf = None

    # update gauges
    flow1 = meta["flow1"]; flow2 = meta["flow2"]; diff_val = meta["diff"]
    fig1 = plot_gauge(flow1, "Sensor 1", max_flow)
    fig2 = plot_gauge(flow2, "Sensor 2", max_flow)
    g1_slot.plotly_chart(fig1, use_container_width=True)
    g2_slot.plotly_chart(fig2, use_container_width=True)

    # status and alert
    ts = meta.get("created_at") or datetime.utcnow().isoformat()
    meta_placeholder.markdown(f"**Last update:** {ts}  \n**Diff (f1 - f2):** {diff_val:.3f} L/min")
    if "leak" in label.lower():
        alert_placeholder.error(f"🚨 {label} — Zone: leakage detected between sensor 1 and sensor 2 (diff={diff_val:.3f} L/min)")
        status_placeholder.markdown(f"**Status:** <span style='color:red'>{label}</span>", unsafe_allow_html=True)
    elif "balance" in label.lower():
        alert_placeholder.info(f"⚖️ {label}")
        status_placeholder.markdown(f"**Status:** <span style='color:orange'>{label}</span>", unsafe_allow_html=True)
    else:
        alert_placeholder.success("✅ Normal")
        status_placeholder.markdown(f"**Status:** <span style='color:green'>Normal</span>", unsafe_allow_html=True)

# run initial update
do_update()

# auto refresh loop - use st.experimental_rerun with timer via st.experimental_memo expiration would be complex.
# Simple approach: provide an auto-refresh button that re-runs every `poll` seconds using st.experimental_singleton caching time
st.write("")  # spacing
col_refresh, col_stop = st.columns([1,1])
if col_refresh.button("Start auto-refresh"):
    st.info("Auto-refresh started (will refresh every poll interval). Click Stop to stop.")
    auto_run = True
if col_stop.button("Stop auto-refresh"):
    auto_run = False
    st.warning("Auto-refresh stopped.")

# Use st.experimental_get_query_params hack or simple loop with st.empty + time.sleep is possible in Streamlit but can block.
# We'll implement a non-blocking periodic refresh using Streamlit's "beta" autorefresh if available.
try:
    from streamlit_autorefresh import st_autorefresh
    # trigger every poll seconds
    count = st_autorefresh(interval=poll*1000, limit=None)
    if count:
        do_update()
except Exception:
    # no autorefresh installed: provide manual guidance
    st.info("If you want automatic refresh, install the streamlit-autorefresh package: pip install streamlit-autorefresh")
    st.write("Click 'Refresh now' to poll manually.")
    if refresh:
        do_update()
