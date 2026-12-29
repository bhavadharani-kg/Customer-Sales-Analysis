
# ============================================================
# CUSTOMER SALES ANALYSIS PROJECT
# ============================================================

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path


# ============================================================
# 1. PROJECT SETUP
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data"
REPORTS_DIR = BASE_DIR / "reports"
FIGURES_DIR = BASE_DIR / "figures"

DATA_DIR.mkdir(exist_ok=True)
REPORTS_DIR.mkdir(exist_ok=True)
FIGURES_DIR.mkdir(exist_ok=True)

np.random.seed(42)

print("CUSTOMER SALES ANALYSIS PROJECT")
print("--------------------------------")


# ============================================================
# 2. GENERATE SALES DATASET
# ============================================================

number_of_orders = 2000
number_of_customers = 300

start_date = "2025-01-01"
end_date = "2025-12-31"

date_range = pd.date_range(start=start_date, end=end_date)

orders = pd.DataFrame({
    "order_date": np.random.choice(
        date_range,
        number_of_orders
    ),
    "customer_id": np.random.randint(
        1,
        number_of_customers + 1,
        number_of_orders
    ),
    "category": np.random.choice(
        ["Electronics", "Fashion", "Home", "Books"],
        number_of_orders,
        p=[0.30, 0.35, 0.20, 0.15]
    ),
    "amount": np.random.gamma(
        shape=2.0,
        scale=600,
        size=number_of_orders
    ).round(2)
})

orders = orders.sort_values("order_date").reset_index(drop=True)

orders.to_csv(DATA_DIR / "orders.csv", index=False)

print("\nDataset created successfully!")
print("Total orders:", len(orders))
print("Total customers:", orders["customer_id"].nunique())


# ============================================================
# 3. DATA INSPECTION
# ============================================================

print("\nFIRST FIVE RECORDS")
print("------------------")
print(orders.head().to_string(index=False))

print("\nDATASET INFORMATION")
print("-------------------")
print("Dataset shape:", orders.shape)

print("\nMISSING VALUES")
print("--------------")
print(orders.isnull().sum())

print("\nDUPLICATE RECORDS")
print("-----------------")
print("Duplicate rows:", orders.duplicated().sum())

print("\nSTATISTICAL SUMMARY")
print("-------------------")
print(orders.describe().round(2))


# ============================================================
# 4. DATA CLEANING
# ============================================================

orders["order_date"] = pd.to_datetime(
    orders["order_date"],
    errors="coerce"
)

orders["amount"] = pd.to_numeric(
    orders["amount"],
    errors="coerce"
)

orders = orders.dropna(
    subset=["order_date", "customer_id", "category", "amount"]
)

orders = orders.drop_duplicates()

orders = orders[orders["amount"] >= 0].copy()

print("\nDATA CLEANING COMPLETED")
print("-----------------------")
print("Remaining records:", len(orders))


# ============================================================
# 5. DATE FEATURE ENGINEERING
# ============================================================

orders["year"] = orders["order_date"].dt.year

orders["month"] = orders["order_date"].dt.month_name()

orders["month_number"] = orders["order_date"].dt.month

orders["weekday"] = orders["order_date"].dt.day_name()

orders["quarter"] = orders["order_date"].dt.quarter

orders.to_csv(
    DATA_DIR / "analysed_orders.csv",
    index=False
)

print("\nDATE FEATURE ENGINEERING")
print("------------------------")
print(orders[
    ["order_date", "year", "month", "month_number",
     "weekday", "quarter"]
].head().to_string(index=False))

print("\nAnalysed dataset saved successfully!")


# Month order for all monthly analyses
month_names = [
    "January", "February", "March", "April",
    "May", "June", "July", "August",
    "September", "October", "November", "December"
]


# ============================================================
# 6. MONTHLY REVENUE AND GROWTH ANALYSIS
# ============================================================

monthly_revenue = (
    orders.groupby("month_number")["amount"]
    .sum()
    .reindex(range(1, 13), fill_value=0)
)

monthly_revenue.index = month_names

monthly_growth = monthly_revenue.pct_change() * 100

monthly_analysis = pd.DataFrame({
    "Monthly Revenue": monthly_revenue,
    "Growth Percentage": monthly_growth
})

print("\nMONTHLY REVENUE ANALYSIS")
print("------------------------")
print(monthly_analysis.round(2).to_string())

print("\nHighest Revenue Month:",
      monthly_revenue.idxmax())

print("Lowest Revenue Month:",
      monthly_revenue.idxmin())

print("Total Revenue:",
      round(monthly_revenue.sum(), 2))

monthly_analysis.to_csv(
    REPORTS_DIR / "monthly_revenue_analysis.csv"
)

print("\nMonthly revenue analysis saved successfully!")


# ============================================================
# 7. MONTHLY REVENUE GRAPH
# ============================================================

plt.figure(figsize=(12, 6))

plt.plot(
    monthly_revenue.index,
    monthly_revenue.values,
    marker="o",
    linewidth=2
)

plt.title("Monthly Revenue Trend - 2025")
plt.xlabel("Month")
plt.ylabel("Revenue")

plt.xticks(rotation=45)
plt.grid(True)
plt.tight_layout()

plt.savefig(
    FIGURES_DIR / "monthly_revenue.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

print("\nMonthly revenue graph saved successfully!")


# ============================================================
# 8. CATEGORY-WISE SALES ANALYSIS
# ============================================================

category_analysis = (
    orders.groupby("category")
    .agg(
        Total_Revenue=("amount", "sum"),
        Average_Order_Value=("amount", "mean"),
        Number_of_Orders=("amount", "count")
    )
    .sort_values(
        by="Total_Revenue",
        ascending=False
    )
)

print("\nCATEGORY-WISE SALES ANALYSIS")
print("----------------------------")

print(category_analysis.round(2).to_string())

print("\nHighest Revenue Category:",
      category_analysis["Total_Revenue"].idxmax())

print("Lowest Revenue Category:",
      category_analysis["Total_Revenue"].idxmin())

category_analysis.to_csv(
    REPORTS_DIR / "category_sales_analysis.csv"
)

print("\nCategory sales analysis saved successfully!")


# ============================================================
# 9. CATEGORY-WISE REVENUE GRAPH
# ============================================================

plt.figure(figsize=(10, 6))

category_analysis["Total_Revenue"].plot(
    kind="bar"
)

plt.title("Category-wise Revenue Analysis - 2025")
plt.xlabel("Product Category")
plt.ylabel("Total Revenue")

plt.xticks(rotation=0)
plt.tight_layout()

plt.savefig(
    FIGURES_DIR / "category_revenue.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

print("\nCategory revenue graph saved successfully!")


# ============================================================
# 10. MONTHLY CATEGORY PIVOT TABLE
# ============================================================

monthly_category = pd.pivot_table(
    orders,
    values="amount",
    index="month",
    columns="category",
    aggfunc="sum",
    fill_value=0
)

monthly_category = monthly_category.reindex(month_names)

print("\nMONTHLY CATEGORY REVENUE PIVOT TABLE")
print("-----------------------------------")

print(monthly_category.round(2).to_string())

monthly_category.to_csv(
    DATA_DIR / "monthly_category_pivot.csv"
)

print("\nMonthly category pivot table saved successfully!")


# ============================================================
# 11. CUSTOMER SPENDING ANALYSIS
# ============================================================

customer_analysis = (
    orders.groupby("customer_id")
    .agg(
        Total_Spending=("amount", "sum"),
        Number_of_Orders=("amount", "count"),
        Average_Order_Value=("amount", "mean")
    )
    .sort_values(
        by="Total_Spending",
        ascending=False
    )
)

print("\nCUSTOMER SPENDING ANALYSIS")
print("--------------------------")

print("\nTOP 10 CUSTOMERS")

print(
    customer_analysis.head(10)
    .round(2)
    .to_string()
)


# ============================================================
# 12. TOP 10% CUSTOMER REVENUE CONTRIBUTION
# ============================================================

top_10_count = int(
    np.ceil(len(customer_analysis) * 0.10)
)

top_10_customers = customer_analysis.head(top_10_count)

top_10_revenue = top_10_customers["Total_Spending"].sum()

total_revenue = orders["amount"].sum()

revenue_share = (
    top_10_revenue / total_revenue
) * 100

print("\nTOP 10% CUSTOMER ANALYSIS")
print("-------------------------")

print("Total customers:", len(customer_analysis))

print("Top 10% customer count:", top_10_count)

print("Top 10% customer revenue:",
      round(top_10_revenue, 2))

print("Total revenue:",
      round(total_revenue, 2))

print("Revenue contribution of top 10% customers:",
      round(revenue_share, 2), "%")

print("\nHighest Spending Customer:",
      customer_analysis.index[0])

customer_analysis.to_csv(
    REPORTS_DIR / "customer_spending_analysis.csv"
)

print("\nCustomer spending analysis saved successfully!")


# ============================================================
# 13. TOP 10 CUSTOMERS GRAPH
# ============================================================

top_10_graph = customer_analysis.head(10)

plt.figure(figsize=(12, 6))

top_10_graph["Total_Spending"].plot(
    kind="bar"
)

plt.title("Top 10 Customers by Total Spending")
plt.xlabel("Customer ID")
plt.ylabel("Total Spending")

plt.xticks(rotation=45)
plt.tight_layout()

plt.savefig(
    FIGURES_DIR / "top_10_customers.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

print("\nTop 10 customers graph saved successfully!")


# ============================================================
# 14. BUSINESS RECOMMENDATIONS
# ============================================================

highest_category = category_analysis["Total_Revenue"].idxmax()

lowest_category = category_analysis["Total_Revenue"].idxmin()

highest_month = monthly_revenue.idxmax()

lowest_month = monthly_revenue.idxmin()

print("\nBUSINESS RECOMMENDATIONS")
print("------------------------")

print(
    "1. Focus marketing on the",
    highest_category,
    "category because it generates the highest revenue of",
    round(category_analysis.loc[highest_category, "Total_Revenue"], 2)
)

print(
    "2. Improve promotions for the",
    lowest_category,
    "category, which currently generates",
    round(category_analysis.loc[lowest_category, "Total_Revenue"], 2),
    "in revenue."
)

print(
    "3. Plan additional campaigns during",
    lowest_month,
    "to improve sales. Its revenue was",
    round(monthly_revenue.loc[lowest_month], 2),
    "compared with",
    highest_month,
    "at",
    round(monthly_revenue.loc[highest_month], 2)
)


# ============================================================
# 15. FINAL PROJECT SUMMARY
# ============================================================

print("\nFINAL PROJECT SUMMARY")
print("----------------------")

print("Total Orders:", len(orders))

print("Total Customers:", orders["customer_id"].nunique())

print("Total Revenue:", round(total_revenue, 2))

print("Highest Revenue Category:", highest_category)

print("Highest Revenue Month:", highest_month)

print("Top 10% Customer Revenue Share:",
      round(revenue_share, 2), "%")

print("\nALL ANALYSIS COMPLETED SUCCESSFULLY!")

print("\nGenerated project files:")
print("1. data/orders.csv")
print("2. data/analysed_orders.csv")
print("3. data/monthly_category_pivot.csv")
print("4. reports/monthly_revenue_analysis.csv")
print("5. reports/category_sales_analysis.csv")
print("6. reports/customer_spending_analysis.csv")
print("7. figures/monthly_revenue.png")
print("8. figures/category_revenue.png")
print("9. figures/top_10_customers.png")
