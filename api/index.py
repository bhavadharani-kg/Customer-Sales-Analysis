
from pathlib import Path

import pandas as pd
from fastapi import FastAPI, HTTPException

app = FastAPI(title="Customer Sales Analysis API")

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "analysed_orders.csv"


def load_data():
    if not DATA_FILE.exists():
        raise HTTPException(
            status_code=500,
            detail="Sales dataset not found."
        )

    df = pd.read_csv(DATA_FILE)
    df["order_date"] = pd.to_datetime(df["order_date"])
    return df


@app.get("/")
def home():
    return {
        "message": "Customer Sales Analysis API is running!",
        "status": "success"
    }


@app.get("/summary")
def summary():
    df = load_data()

    return {
        "total_revenue": round(float(df["amount"].sum()), 2),
        "total_orders": int(len(df)),
        "total_customers": int(df["customer_id"].nunique()),
        "average_order_value": round(float(df["amount"].mean()), 2)
    }


@app.get("/monthly")
def monthly():
    df = load_data()

    result = (
        df.groupby(df["order_date"].dt.month)["amount"]
        .sum()
        .reset_index()
    )

    result.columns = ["month_number", "revenue"]

    return result.to_dict(orient="records")


@app.get("/categories")
def categories():
    df = load_data()

    result = (
        df.groupby("category")["amount"]
        .sum()
        .reset_index()
        .sort_values("amount", ascending=False)
    )

    result.columns = ["category", "revenue"]

    return result.to_dict(orient="records")


@app.get("/customers")
def customers():
    df = load_data()

    result = (
        df.groupby("customer_id")["amount"]
        .sum()
        .reset_index()
        .sort_values("amount", ascending=False)
        .head(10)
    )

    result.columns = ["customer_id", "total_spending"]

    return result.to_dict(orient="records")
