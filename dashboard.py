
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# Page configuration
st.set_page_config(
    page_title="Customer Sales Dashboard",
    page_icon="📊",
    layout="wide"
)

# Load dataset
@st.cache_data
def load_data():
    return pd.read_csv("data/analysed_orders.csv", parse_dates=["order_date"])

df = load_data()

# Dashboard title
st.title("📊 Customer Sales Analysis Dashboard")
st.markdown("### Business Performance Overview | 2025")
st.divider()

# Sidebar filters
st.sidebar.header("Dashboard Filters")

categories = ["All"] + sorted(df["category"].unique().tolist())

selected_category = st.sidebar.selectbox(
    "Select Category",
    categories
)

months = ["All"] + sorted(
    df["order_date"].dt.strftime("%B").unique().tolist(),
    key=lambda x: pd.to_datetime(x, format="%B").month if x != "All" else 0
)

selected_month = st.sidebar.selectbox("Select Month", months)

filtered_df = df.copy()

if selected_category != "All":
    filtered_df = filtered_df[
        filtered_df["category"] == selected_category
    ]

if selected_month != "All":
    filtered_df = filtered_df[
        filtered_df["order_date"].dt.strftime("%B") == selected_month
    ]

# Key performance indicators
total_revenue = filtered_df["amount"].sum()
total_orders = len(filtered_df)
total_customers = filtered_df["customer_id"].nunique()
average_order = (
    total_revenue / total_orders if total_orders else 0
)

st.subheader("Key Performance Indicators")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Revenue", f"₹{total_revenue:,.2f}")
col2.metric("Total Orders", f"{total_orders:,}")
col3.metric("Total Customers", f"{total_customers:,}")
col4.metric("Average Order Value", f"₹{average_order:,.2f}")

st.divider()

# Monthly revenue
st.subheader("📈 Monthly Revenue Analysis")

monthly = (
    filtered_df.groupby(filtered_df["order_date"].dt.month)
    ["amount"].sum()
    .sort_index()
)

monthly.index = [
    pd.Timestamp(2025, int(m), 1).strftime("%B")
    for m in monthly.index
]

st.bar_chart(monthly, x_label="Month", y_label="Revenue")

# Category analysis
st.subheader("🛍️ Category-Wise Sales")

category_sales = (
    filtered_df.groupby("category")["amount"]
    .sum()
    .sort_values(ascending=False)
)

col1, col2 = st.columns(2)

with col1:
    st.bar_chart(
        category_sales,
        x_label="Category",
        y_label="Revenue"
    )

with col2:
    st.dataframe(
        category_sales.reset_index().rename(
            columns={"amount": "Total Revenue"}
        ),
        use_container_width=True,
        hide_index=True
    )

st.divider()

# Customer spending
st.subheader("👥 Top 10 Customers")

customer_sales = (
    filtered_df.groupby("customer_id")["amount"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
)

st.bar_chart(
    customer_sales,
    x_label="Customer ID",
    y_label="Total Spending"
)

# Business insights
st.subheader("💡 Business Insights")

if not category_sales.empty:
    st.write(
        f"🏆 Highest revenue category: **{category_sales.idxmax()}**"
    )

if not monthly.empty:
    st.write(
        f"📅 Highest revenue month: **{monthly.idxmax()}**"
    )

st.write(
    f"💰 Total revenue from selected data: **₹{total_revenue:,.2f}**"
)

# Download filtered data
st.divider()
st.subheader("Download Sales Data")

csv = filtered_df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Filtered Sales CSV",
    data=csv,
    file_name="filtered_sales_data.csv",
    mime="text/csv"
)

st.success("Customer Sales Dashboard loaded successfully!")
