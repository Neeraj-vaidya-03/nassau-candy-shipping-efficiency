import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Nassau Candy Shipping Efficiency Dashboard",
    layout="wide",
)

st.title("Factory-to-Customer Shipping Route Efficiency Analysis")
st.markdown(
    "**Nassau Candy Distributor** — Interactive Logistics Intelligence Dashboard"
)

@st.cache_data
def load_data():
  df = pd.read_csv("Nassau_Candy_Enriched.csv")
  df["Order Date"] = pd.to_datetime(df["Order Date"])
  df["Ship Date"] = pd.to_datetime(df["Ship Date"])
  return df


df = load_data()

st.sidebar.header("Dashboard Filters")

regions = ["All"] + sorted(df["Region"].unique().tolist())
selected_region = st.sidebar.selectbox("Select Region", regions)

ship_modes = ["All"] + sorted(df["Ship Mode"].unique().tolist())
selected_ship_mode = st.sidebar.selectbox("Select Ship Mode", ship_modes)

max_lead = int(df["Shipping_Lead_Time_Days"].max())
lead_threshold = st.sidebar.slider(
    "Max Lead Time Filter (Days)", 0, max_lead, max_lead
)

filtered_df = df.copy()
if selected_region != "All":
  filtered_df = filtered_df[filtered_df["Region"] == selected_region]
if selected_ship_mode != "All":
  filtered_df = filtered_df[filtered_df["Ship Mode"] == selected_ship_mode]
filtered_df = filtered_df[
    filtered_df["Shipping_Lead_Time_Days"] <= lead_threshold
]

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Shipments", f"{len(filtered_df):,}")
col2.metric(
    "Avg Lead Time",
    f"{filtered_df['Shipping_Lead_Time_Days'].mean():.1f} Days",
)
col3.metric("Total Sales", f"${filtered_df['Sales'].sum():,.2f}")
col4.metric(
    "Total Gross Profit",
    f"${filtered_df['Gross Profit'].sum():,.2f}",
)

st.markdown("---")

tab1, tab2, tab3, tab4 = st.tabs([
    "Route Efficiency Overview",
    "Geographic Shipping Map",
    "Ship Mode Comparison",
    "Route Drill-Down",
])

with tab1:
  st.subheader("Route Efficiency Leaderboard")
  col_a, col_b = st.columns(2)

  route_perf = (
      filtered_df.groupby(["Factory", "State/Province"])
      .agg(
          Shipments=("Order ID", "count"),
          Avg_Lead_Time=("Shipping_Lead_Time_Days", "mean"),
      )
      .reset_index()
  )
  route_perf["Route"] = (
      route_perf["Factory"] + " ➔ " + route_perf["State/Province"]
  )
  route_perf["Avg_Lead_Time"] = route_perf["Avg_Lead_Time"].round(1)

  with col_a:
    st.markdown("### Top 10 Most Efficient Routes")
    top_fast = route_perf.sort_values(
        by="Avg_Lead_Time", ascending=True
    ).head(10)
    fig_top = px.bar(
        top_fast,
        x="Avg_Lead_Time",
        y="Route",
        orientation="h",
        color="Avg_Lead_Time",
        color_continuous_scale="Greens_r",
    )
    fig_top.update_layout(yaxis={"categoryorder": "total ascending"})
    st.plotly_chart(fig_top, use_container_width=True)

  with col_b:
    st.markdown("### Bottom 10 Least Efficient Routes")
    bottom_slow = route_perf.sort_values(
        by="Avg_Lead_Time", ascending=False
    ).head(10)
    fig_bot = px.bar(
        bottom_slow,
        x="Avg_Lead_Time",
        y="Route",
        orientation="h",
        color="Avg_Lead_Time",
        color_continuous_scale="Reds",
    )
    fig_bot.update_layout(yaxis={"categoryorder": "total descending"})
    st.plotly_chart(fig_bot, use_container_width=True)

with tab2:
  st.subheader("Geographic Shipping & Bottleneck Analysis")
  state_geo = (
      filtered_df.groupby("State/Province")
      .agg(
          Avg_Lead_Time=("Shipping_Lead_Time_Days", "mean"),
          Total_Orders=("Order ID", "count"),
          Sales=("Sales", "sum"),
      )
      .reset_index()
  )

  fig_map = px.scatter_geo(
      state_geo,
      locations="State/Province",
      locationmode="USA-states",
      color="Avg_Lead_Time",
      size="Total_Orders",
      hover_name="State/Province",
      scope="usa",
      color_continuous_scale="Viridis",
      title="Shipping Lead Time Heatmap across US States",
  )
  st.plotly_chart(fig_map, use_container_width=True)

with tab3:
  st.subheader("Ship Mode Performance & Cost-Time Tradeoffs")
  ship_summary = (
      filtered_df.groupby("Ship Mode")
      .agg(
          Total_Orders=("Order ID", "count"),
          Avg_Lead_Time=("Shipping_Lead_Time_Days", "mean"),
          Avg_Sales=("Sales", "mean"),
      )
      .reset_index()
  )

  fig_mode = px.bar(
      ship_summary,
      x="Ship Mode",
      y="Avg_Lead_Time",
      color="Ship Mode",
      text="Avg_Lead_Time",
      title="Average Lead Time by Shipping Method",
  )
  st.plotly_chart(fig_mode, use_container_width=True)

with tab4:
  st.subheader("Detailed Order-Level Shipment Timelines")
  st.dataframe(
      filtered_df[[
          "Order ID",
          "Order Date",
          "Ship Date",
          "Ship Mode",
          "Factory",
          "State/Province",
          "Product Name",
          "Shipping_Lead_Time_Days",
          "Sales",
      ]],
      use_container_width=True,
  )
  