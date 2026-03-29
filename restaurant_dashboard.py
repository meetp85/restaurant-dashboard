"""
Spice Garden Restaurant — Sales Analytics Dashboard
Mobile-friendly version
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta

st.set_page_config(
    page_title="Spice Garden Dashboard",
    page_icon="🍽️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
* { box-sizing: border-box; }

.block-container {
    padding: 0.8rem 0.8rem 2rem !important;
    max-width: 100% !important;
}

div[data-testid="stMetricValue"] {
    font-size: 22px !important;
    font-weight: 700 !important;
}
div[data-testid="stMetricLabel"] {
    font-size: 12px !important;
}
div[data-testid="metric-container"] {
    background: #f0faf5;
    border-radius: 10px;
    padding: 10px 12px !important;
    border-left: 3px solid #1D9E75;
    margin-bottom: 8px;
}

h1 { font-size: 20px !important; line-height: 1.3 !important; }
h2 { font-size: 17px !important; }
h3 { font-size: 15px !important; margin-top: 0.8rem !important; }

div[data-testid="stDataFrame"] {
    overflow-x: auto !important;
    font-size: 12px !important;
}

div[data-testid="stAlert"] {
    font-size: 13px !important;
    padding: 8px 12px !important;
}

@media (min-width: 768px) {
    .block-container { padding: 1.5rem 2rem 3rem !important; }
    div[data-testid="stMetricValue"] { font-size: 26px !important; }
    h1 { font-size: 26px !important; }
    h3 { font-size: 17px !important; }
}
</style>
""", unsafe_allow_html=True)

TEAL        = "#1D9E75"
TEAL_DARK   = "#085041"
PURPLE      = "#534AB7"
AMBER       = "#BA7517"
CORAL       = "#D85A30"
GRAY        = "#64748B"
CHART_COLORS = [TEAL, PURPLE, AMBER, CORAL, "#E24B4A", GRAY]

CATEGORIES = [
    "Starters", "Main Course - Veg", "Main Course - Non Veg",
    "Breads", "Biryani & Rice", "Desserts", "Beverages",
]
CHANNELS = ["Dine-in", "Zomato / Swiggy", "Takeaway"]


@st.cache_data(show_spinner=False)
def load_excel(file) -> pd.DataFrame:
    df = pd.read_excel(file, sheet_name="Sales Data - March 2026", header=3)
    df.columns = df.columns.str.strip()
    df = df.dropna(subset=["Date"])
    df["Date"]         = pd.to_datetime(df["Date"], dayfirst=True, errors="coerce")
    df                 = df.dropna(subset=["Date"])
    df["Day"]          = df["Date"].dt.day_name()
    df["Total Amount"] = pd.to_numeric(df["Total Amount (₹)"],  errors="coerce").fillna(0)
    df["Qty"]          = pd.to_numeric(df["Qty"],               errors="coerce").fillna(0)
    df["Unit Price"]   = pd.to_numeric(df["Unit Price (₹)"],    errors="coerce").fillna(0)
    df["Category"]     = df["Category"].fillna("Other")
    df["Channel"]      = df["Channel"].fillna("Unknown")
    df["Item Name"]    = df["Item Name"].fillna("—")
    return df


with st.sidebar:
    st.markdown("## Spice Garden")
    st.markdown("---")
    uploaded = st.file_uploader("Upload Sales Excel", type=["xlsx"])
    st.markdown("---")
    st.markdown("### Filters")

if uploaded:
    df_full = load_excel(uploaded)
else:
    try:
        df_full = load_excel("Spice_Garden_Sales_March2026.xlsx")
    except Exception:
        st.error("Demo file not found. Upload your Excel using the sidebar.")
        st.stop()

with st.sidebar:
    sel_cat = st.multiselect("Category", ["All"] + CATEGORIES, default=["All"])
    sel_ch  = st.selectbox("Channel", ["All Channels"] + CHANNELS)
    days    = ["All Days","Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
    sel_day = st.selectbox("Day", days)
    st.caption("Dashboard by [Meet] · Pune")

df = df_full.copy()
if "All" not in sel_cat and sel_cat:
    df = df[df["Category"].isin(sel_cat)]
if sel_ch != "All Channels":
    df = df[df["Channel"] == sel_ch]
if sel_day != "All Days":
    df = df[df["Day"] == sel_day]

if df.empty:
    st.warning("No data for selected filters.")
    st.stop()

st.markdown("## Spice Garden Restaurant")
st.caption(f"March 2026  ·  {len(df)} transactions  ·  {'Live data' if uploaded else 'Demo data'}")
st.markdown("---")

total_rev    = df["Total Amount"].sum()
total_orders = len(df)
total_items  = int(df["Qty"].sum())
avg_order    = total_rev / total_orders if total_orders else 0
best_item    = df.groupby("Item Name")["Qty"].sum().idxmax()
best_qty     = int(df.groupby("Item Name")["Qty"].sum().max())

c1, c2 = st.columns(2)
c1.metric("Total Revenue",   f"Rs.{total_rev:,.0f}")
c2.metric("Total Orders",    f"{total_orders:,}")

c3, c4 = st.columns(2)
c3.metric("Items Sold",      f"{total_items:,}")
c4.metric("Avg Order Value", f"Rs.{avg_order:,.0f}")

st.metric("Top Dish", best_item, f"{best_qty} orders")
st.markdown("---")

st.markdown("### Revenue by Category")
cat_rev = (
    df.groupby("Category")["Total Amount"].sum()
      .reset_index().sort_values("Total Amount")
      .rename(columns={"Total Amount": "Revenue"})
)
fig_cat = px.bar(
    cat_rev, x="Revenue", y="Category", orientation="h",
    color="Revenue", color_continuous_scale=["#9FE1CB", TEAL],
    text=cat_rev["Revenue"].apply(lambda x: f"Rs.{x/1000:.0f}K"),
)
fig_cat.update_traces(textposition="outside", textfont_size=10)
fig_cat.update_layout(
    coloraxis_showscale=False, plot_bgcolor="white", paper_bgcolor="white",
    margin=dict(l=0, r=60, t=10, b=0), height=280,
    xaxis=dict(showgrid=True, gridcolor="#f0f0f0", title=""),
    yaxis=dict(showgrid=False, title="", tickfont=dict(size=11)),
)
st.plotly_chart(fig_cat, use_container_width=True)

st.markdown("### Orders by Channel")
ch_rev = (
    df.groupby("Channel")["Total Amount"].sum()
      .reset_index().rename(columns={"Total Amount": "Revenue"})
)
fig_ch = px.pie(
    ch_rev, values="Revenue", names="Channel",
    color_discrete_sequence=CHART_COLORS, hole=0.45,
)
fig_ch.update_traces(textposition="outside", textinfo="label+percent", textfont_size=11)
fig_ch.update_layout(
    showlegend=False, margin=dict(l=10, r=10, t=10, b=10),
    height=280, paper_bgcolor="white",
)
st.plotly_chart(fig_ch, use_container_width=True)

st.markdown("### Daily Revenue Trend")
daily = (
    df.groupby(df["Date"].dt.date)["Total Amount"].sum()
      .reset_index().rename(columns={"Total Amount": "Revenue"})
)
daily["7-day avg"] = daily["Revenue"].rolling(7, min_periods=1).mean()
fig_trend = go.Figure()
fig_trend.add_trace(go.Bar(x=daily["Date"], y=daily["Revenue"],
    name="Daily", marker_color=TEAL, opacity=0.5))
fig_trend.add_trace(go.Scatter(x=daily["Date"], y=daily["7-day avg"],
    name="7-day avg", line=dict(color=TEAL_DARK, width=2.5)))
fig_trend.update_layout(
    plot_bgcolor="white", paper_bgcolor="white",
    margin=dict(l=0, r=0, t=10, b=0), height=220,
    legend=dict(orientation="h", y=1.15, x=0, font=dict(size=11)),
    xaxis=dict(showgrid=False, tickfont=dict(size=10)),
    yaxis=dict(showgrid=True, gridcolor="#f0f0f0", tickformat=",", tickfont=dict(size=10)),
)
st.plotly_chart(fig_trend, use_container_width=True)

st.markdown("### Best Days of the Week")
day_order = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
day_rev = (
    df.groupby("Day")["Total Amount"].sum()
      .reindex(day_order).fillna(0).reset_index()
      .rename(columns={"Total Amount": "Revenue"})
)
fig_day = px.bar(
    day_rev, x="Day", y="Revenue",
    color="Revenue", color_continuous_scale=["#9FE1CB", TEAL],
    text=day_rev["Revenue"].apply(lambda x: f"Rs.{x/1000:.0f}K"),
)
fig_day.update_traces(textposition="outside", textfont_size=10)
fig_day.update_layout(
    coloraxis_showscale=False, plot_bgcolor="white", paper_bgcolor="white",
    margin=dict(l=0, r=0, t=10, b=0), height=250,
    xaxis=dict(showgrid=False, title="", tickfont=dict(size=10)),
    yaxis=dict(showgrid=True, gridcolor="#f0f0f0", title="", tickfont=dict(size=10)),
)
st.plotly_chart(fig_day, use_container_width=True)

st.markdown("### Top 10 Dishes")
top_items = (
    df.groupby(["Item Name","Category"])
      .agg(Orders=("Qty","sum"), Revenue=("Total Amount","sum"))
      .reset_index().sort_values("Revenue", ascending=False).head(10)
)
top_items["Revenue"] = top_items["Revenue"].apply(lambda x: f"Rs.{x:,.0f}")
top_items["Orders"]  = top_items["Orders"].astype(int)
st.dataframe(
    top_items.rename(columns={"Item Name": "Dish"}),
    use_container_width=True, hide_index=True,
)

st.markdown("### Slow-Moving Items")
st.caption("Dishes ordered fewer than 5 times — remove or promote")
item_orders = (
    df.groupby(["Item Name","Category"])["Qty"].sum()
      .reset_index().rename(columns={"Qty":"Total Ordered"})
)
slow = item_orders[item_orders["Total Ordered"] < 5].sort_values("Total Ordered")
if slow.empty:
    st.success("No slow-moving items this month!")
else:
    slow["Action"] = slow["Total Ordered"].apply(
        lambda x: "Remove / discount" if x <= 2 else "Bundle / promote"
    )
    st.dataframe(slow, use_container_width=True, hide_index=True)

st.markdown("---")
st.markdown("### AI Insights")

best_day = day_rev.sort_values("Revenue", ascending=False).iloc[0]
st.success(f"Best day: {best_day['Day']} earns Rs.{best_day['Revenue']:,.0f}. Schedule extra staff this day.")

top_ch  = ch_rev.sort_values("Revenue", ascending=False).iloc[0]
ch_pct  = top_ch["Revenue"] / ch_rev["Revenue"].sum() * 100
st.info(f"Top channel: {top_ch['Channel']} brings {ch_pct:.0f}% of revenue. "
        + ("Grow other channels too." if ch_pct > 60 else "Good channel balance!"))

low_cat = cat_rev.sort_values("Revenue").iloc[0]
st.warning(f"Lowest category: {low_cat['Category']} — bundle with popular items to boost sales.")

st.markdown("---")
st.caption("Built by [Meet] · Pune")
