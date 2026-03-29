"""
Spice Garden Restaurant — Sales Analytics Dashboard
Sector: Restaurant / Cafe
Built with: Python + Streamlit + Plotly + Pandas

HOW TO RUN LOCALLY:
    pip install streamlit pandas plotly openpyxl
    streamlit run restaurant_dashboard.py

HOW TO DEPLOY FREE (Streamlit Cloud):
    1. Push this file + requirements.txt to GitHub
    2. Go to share.streamlit.io → New app → Select your repo
    3. Done. Share the URL with client.

AUTHOR: [Your Name] | [Your Startup] | Pune
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import calendar

# ── Page config ───────────────────────────────────────────────────
st.set_page_config(
    page_title="Spice Garden Dashboard",
    page_icon="🍽️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
div[data-testid="stMetricValue"]       { font-size: 26px; font-weight: 700; }
div[data-testid="metric-container"]    { background:#f8faf9; border-radius:10px; padding:14px; border-left:3px solid #1D9E75; }
.block-container                        { padding-top: 1.2rem; }
h2, h3                                  { color: #0F1B35; }
</style>
""", unsafe_allow_html=True)

# ── Constants ─────────────────────────────────────────────────────
TEAL      = "#1D9E75"
TEAL_DARK = "#085041"
PURPLE    = "#534AB7"
AMBER     = "#BA7517"
CORAL     = "#D85A30"
GRAY      = "#64748B"
CHART_COLORS = [TEAL, PURPLE, AMBER, CORAL, "#E24B4A", "#1D9E75", GRAY]

CATEGORIES = [
    "Starters",
    "Main Course - Veg",
    "Main Course - Non Veg",
    "Breads",
    "Biryani & Rice",
    "Desserts",
    "Beverages",
]
CHANNELS = ["Dine-in", "Zomato / Swiggy", "Takeaway"]

# ── Data loading ──────────────────────────────────────────────────
@st.cache_data(show_spinner=False)
def load_excel(file) -> pd.DataFrame:
    df = pd.read_excel(file, sheet_name="Sales Data - March 2026", header=3)
    df.columns = df.columns.str.strip()
    df = df.dropna(subset=["Date"])
    df["Date"] = pd.to_datetime(df["Date"], dayfirst=True, errors="coerce")
    df = df.dropna(subset=["Date"])
    df["Day"]            = df["Date"].dt.day_name()
    df["Week"]           = df["Date"].dt.isocalendar().week.astype(int)
    df["Total Amount"]   = pd.to_numeric(df["Total Amount (₹)"], errors="coerce").fillna(0)
    df["Qty"]            = pd.to_numeric(df["Qty"],              errors="coerce").fillna(0)
    df["Unit Price"]     = pd.to_numeric(df["Unit Price (₹)"],   errors="coerce").fillna(0)
    df["Category"]       = df["Category"].fillna("Other")
    df["Channel"]        = df["Channel"].fillna("Unknown")
    df["Item Name"]      = df["Item Name"].fillna("—")
    return df


# ── Sidebar ───────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🍽️ Spice Garden")
    st.markdown("**Sales Analytics Dashboard**")
    st.markdown("---")

    uploaded = st.file_uploader(
        "Upload Sales Excel",
        type=["xlsx"],
        help="Export from your billing software (Tally / Petpooja / manual Excel)",
    )

    st.markdown("---")
    st.markdown("### Filters")

    if uploaded:
        df_full = load_excel(uploaded)
    else:
        st.info("Using demo data — upload your Excel to see real numbers")
        try:
            df_full = load_excel("Spice_Garden_Sales_March2026.xlsx")
        except Exception:
            st.error("Demo file not found. Please upload your Excel.")
            st.stop()

    # Category filter
    cat_opts = ["All Categories"] + CATEGORIES
    sel_cat = st.multiselect("Category", cat_opts, default=["All Categories"])
    if "All Categories" in sel_cat or not sel_cat:
        df = df_full.copy()
    else:
        df = df_full[df_full["Category"].isin(sel_cat)].copy()

    # Channel filter
    ch_opts = ["All Channels"] + CHANNELS
    sel_ch = st.selectbox("Channel", ch_opts)
    if sel_ch != "All Channels":
        df = df[df["Channel"] == sel_ch].copy()

    # Day of week filter
    days = ["All Days", "Monday", "Tuesday", "Wednesday",
            "Thursday", "Friday", "Saturday", "Sunday"]
    sel_day = st.selectbox("Day of week", days)
    if sel_day != "All Days":
        df = df[df["Day"] == sel_day].copy()

    st.markdown("---")
    st.caption("Dashboard by [Your Startup] · Nagpur")


# ── Header ────────────────────────────────────────────────────────
c_left, c_right = st.columns([3, 1])
with c_left:
    st.markdown("## 🍽️ Spice Garden Restaurant — March 2026")
    st.caption(f"Nagpur  ·  {len(df)} transactions shown  ·  Updated {datetime.now().strftime('%d %b %Y')}")
with c_right:
    if uploaded:
        st.success("✅ Live client data")
    else:
        st.warning("📊 Demo data")

st.markdown("---")

# Guard: empty state
if df.empty:
    st.warning("No data matches the selected filters. Try changing your filter selections.")
    st.stop()


# ── KPI cards ─────────────────────────────────────────────────────
total_rev    = df["Total Amount"].sum()
total_orders = len(df)
total_items  = df["Qty"].sum()
avg_order    = total_rev / total_orders if total_orders else 0

# Best selling item
best_item_row = (
    df.groupby("Item Name")["Qty"].sum().reset_index()
      .sort_values("Qty", ascending=False).iloc[0]
)
best_item     = best_item_row["Item Name"]
best_item_qty = int(best_item_row["Qty"])

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total Revenue",    f"₹{total_rev:,.0f}")
k2.metric("Total Orders",     f"{total_orders:,}")
k3.metric("Items Sold",       f"{int(total_items):,}")
k4.metric("Avg Order Value",  f"₹{avg_order:,.0f}")
k5.metric("Top Item",         best_item, f"{best_item_qty} plates")

st.markdown("---")


# ── Row 1: Revenue by Category + Channel pie ───────────────────────
col1, col2 = st.columns([1.7, 1])

with col1:
    st.markdown("### Revenue by category")
    cat_rev = (
        df.groupby("Category")["Total Amount"].sum()
          .reset_index()
          .sort_values("Total Amount")
    )
    cat_rev.columns = ["Category", "Revenue"]
    fig_cat = px.bar(
        cat_rev, x="Revenue", y="Category", orientation="h",
        color="Revenue",
        color_continuous_scale=["#9FE1CB", TEAL],
        text=cat_rev["Revenue"].apply(lambda x: f"₹{x:,.0f}"),
    )
    fig_cat.update_traces(textposition="outside", textfont_size=11)
    fig_cat.update_layout(
        coloraxis_showscale=False,
        plot_bgcolor="white", paper_bgcolor="white",
        margin=dict(l=0, r=80, t=10, b=0), height=300,
        xaxis=dict(showgrid=True, gridcolor="#f0f0f0", title=""),
        yaxis=dict(showgrid=False, title=""),
    )
    st.plotly_chart(fig_cat, use_container_width=True)

with col2:
    st.markdown("### Orders by channel")
    ch_rev = df.groupby("Channel")["Total Amount"].sum().reset_index()
    ch_rev.columns = ["Channel", "Revenue"]
    fig_ch = px.pie(
        ch_rev, values="Revenue", names="Channel",
        color_discrete_sequence=CHART_COLORS,
        hole=0.45,
    )
    fig_ch.update_traces(
        textposition="outside",
        textinfo="label+percent",
        textfont_size=11,
    )
    fig_ch.update_layout(
        showlegend=False,
        margin=dict(l=20, r=20, t=20, b=20),
        height=300,
        paper_bgcolor="white",
    )
    st.plotly_chart(fig_ch, use_container_width=True)


# ── Row 2: Daily revenue trend ─────────────────────────────────────
st.markdown("### Daily revenue trend")
daily = (
    df.groupby(df["Date"].dt.date)["Total Amount"].sum()
      .reset_index()
)
daily.columns = ["Date", "Revenue"]
daily["7-day avg"] = daily["Revenue"].rolling(7, min_periods=1).mean()

fig_trend = go.Figure()
fig_trend.add_trace(go.Bar(
    x=daily["Date"], y=daily["Revenue"],
    name="Daily revenue",
    marker_color=TEAL,
    opacity=0.55,
))
fig_trend.add_trace(go.Scatter(
    x=daily["Date"], y=daily["7-day avg"],
    name="7-day average",
    line=dict(color=TEAL_DARK, width=2.5),
    mode="lines",
))
fig_trend.update_layout(
    plot_bgcolor="white", paper_bgcolor="white",
    margin=dict(l=0, r=0, t=10, b=0), height=230,
    legend=dict(orientation="h", y=1.12, x=0),
    xaxis=dict(showgrid=False),
    yaxis=dict(showgrid=True, gridcolor="#f0f0f0",
               tickprefix="₹", tickformat=","),
)
st.plotly_chart(fig_trend, use_container_width=True)


# ── Row 3: Day-of-week heatmap + Top items ─────────────────────────
col3, col4 = st.columns([1, 1.4])

with col3:
    st.markdown("### Revenue by day of week")
    day_order = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
    day_rev = df.groupby("Day")["Total Amount"].sum().reindex(day_order).fillna(0).reset_index()
    day_rev.columns = ["Day", "Revenue"]
    fig_day = px.bar(
        day_rev, x="Day", y="Revenue",
        color="Revenue",
        color_continuous_scale=["#9FE1CB", TEAL],
        text=day_rev["Revenue"].apply(lambda x: f"₹{x/1000:.0f}K"),
    )
    fig_day.update_traces(textposition="outside", textfont_size=10)
    fig_day.update_layout(
        coloraxis_showscale=False,
        plot_bgcolor="white", paper_bgcolor="white",
        margin=dict(l=0, r=0, t=10, b=0), height=280,
        xaxis=dict(showgrid=False, title=""),
        yaxis=dict(showgrid=True, gridcolor="#f0f0f0",
                   tickprefix="₹", tickformat=",", title=""),
    )
    st.plotly_chart(fig_day, use_container_width=True)

with col4:
    st.markdown("### Top 10 best-selling dishes")
    top_items = (
        df.groupby(["Item Name", "Category"])
          .agg(Orders=("Qty", "sum"), Revenue=("Total Amount", "sum"))
          .reset_index()
          .sort_values("Revenue", ascending=False)
          .head(10)
    )
    top_items["Revenue"] = top_items["Revenue"].apply(lambda x: f"₹{x:,.0f}")
    top_items["Orders"]  = top_items["Orders"].astype(int)
    st.dataframe(
        top_items.rename(columns={"Item Name": "Dish"}),
        use_container_width=True,
        hide_index=True,
        height=280,
    )


# ── Row 4: Slow movers + Category breakdown table ──────────────────
st.markdown("---")
col5, col6 = st.columns([1, 1])

with col5:
    st.markdown("### ⚠️ Slow-moving items")
    st.caption("Dishes ordered fewer than 5 times this month — consider removing or promoting")
    item_orders = (
        df.groupby(["Item Name", "Category"])["Qty"].sum()
          .reset_index()
          .rename(columns={"Qty": "Total Ordered"})
    )
    slow = item_orders[item_orders["Total Ordered"] < 5].sort_values("Total Ordered")
    if slow.empty:
        st.success("No slow-moving items — great menu performance!")
    else:
        slow["Action"] = slow["Total Ordered"].apply(
            lambda x: "🔴 Remove or discount" if x <= 2 else "🟡 Promote / bundle"
        )
        st.dataframe(slow, use_container_width=True, hide_index=True)

with col6:
    st.markdown("### Category performance summary")
    cat_summary = (
        df.groupby("Category")
          .agg(
              Orders=("Qty", "sum"),
              Revenue=("Total Amount", "sum"),
              Avg_Price=("Unit Price", "mean"),
          )
          .reset_index()
          .sort_values("Revenue", ascending=False)
    )
    cat_summary["Revenue"]   = cat_summary["Revenue"].apply(lambda x: f"₹{x:,.0f}")
    cat_summary["Avg Price"] = cat_summary["Avg_Price"].apply(lambda x: f"₹{x:.0f}")
    cat_summary["Orders"]    = cat_summary["Orders"].astype(int)
    cat_summary["Share"] = (
        df.groupby("Category")["Total Amount"].sum()
          .reset_index()
          .sort_values("Total Amount", ascending=False)["Total Amount"]
          .transform(lambda x: x / x.sum() * 100)
          .apply(lambda x: f"{x:.1f}%")
          .values
    )
    st.dataframe(
        cat_summary[["Category","Orders","Revenue","Avg Price","Share"]],
        use_container_width=True,
        hide_index=True,
    )


# ── Row 5: AI Insights ─────────────────────────────────────────────
st.markdown("---")
st.markdown("### 💡 AI Insights for this month")

i1, i2, i3 = st.columns(3)

# Best day
best_day_row = day_rev.sort_values("Revenue", ascending=False).iloc[0]
with i1:
    st.success(
        f"**Best day:** {best_day_row['Day']} drives the highest revenue "
        f"(₹{best_day_row['Revenue']:,.0f}). Consider staff upselling training on this day."
    )

# Top channel
top_ch = ch_rev.sort_values("Revenue", ascending=False).iloc[0]
ch_pct = top_ch["Revenue"] / ch_rev["Revenue"].sum() * 100
with i2:
    msg = (
        f"**{top_ch['Channel']}** generates {ch_pct:.0f}% of revenue. "
        + ("Reduce dependency — grow takeaway or delivery." if ch_pct > 60 else "Healthy channel mix!")
    )
    st.info(msg)

# Low margin category
low_cat = cat_summary.iloc[-1]
with i3:
    st.warning(
        f"**Lowest revenue category:** {low_cat['Category']} — "
        "consider bundling with popular items or adding higher-margin specials."
    )

st.markdown("---")
st.caption("Built by [Your Startup Name] · Nagpur · Data is confidential and private to this client")
