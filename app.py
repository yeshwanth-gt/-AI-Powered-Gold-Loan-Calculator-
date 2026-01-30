import streamlit as st
import pandas as pd
import plotly.express as px

# -------------------------------
# Loan Calculation at Annual Interest
# -------------------------------
def calculate_loan(principal, tenure_months, annual_rate):
    # Convert annual rate to monthly rate
    monthly_rate = annual_rate / 12 / 100
    monthly_interest = principal * monthly_rate
    total_interest = monthly_interest * tenure_months
    total_payment = principal + total_interest
    monthly_payment = total_payment / tenure_months
    return monthly_payment, total_payment, total_interest, monthly_interest

# -------------------------------
# Repayment Schedule
# -------------------------------
def repayment_schedule(principal, tenure_months, annual_rate):
    monthly_payment, total_payment, total_interest, monthly_interest = calculate_loan(principal, tenure_months, annual_rate)
    balance = principal
    schedule = []
    for i in range(1, tenure_months + 1):
        balance -= (monthly_payment - monthly_interest)
        schedule.append({
            "Month": i,
            "Monthly Payment": round(monthly_payment, 2),
            "Interest": round(monthly_interest, 2),
            "Principal": round(monthly_payment - monthly_interest, 2),
            "Balance": round(balance if balance > 0 else 0, 2)
        })
    return pd.DataFrame(schedule)

# -------------------------------
# Streamlit UI
# -------------------------------
st.set_page_config(page_title="🏦 Advanced Gold Loan Calculator", layout="wide")

st.title("🏦 Advanced Multi-Bank Gold Loan Calculator Dashboard")
st.write("This calculator applies each bank's annual interest rate to your loan amount and shows total interest, repayment schedule, and comparisons.")

# Sidebar Inputs
st.sidebar.header("⚙️ Loan Settings")
principal = st.sidebar.number_input("Loan Amount (₹)", min_value=1000, step=1000, value=100000)
tenure = st.sidebar.slider("Tenure (months)", 1, 60, 12)

# Bank Interest Rates (Annual %)
st.sidebar.header("🏦 Bank Annual Interest Rates")
banks = {
    "SBI": st.sidebar.number_input("SBI Rate (%)", min_value=5.0, max_value=20.0, value=9.0, step=0.1),
    "HDFC": st.sidebar.number_input("HDFC Rate (%)", min_value=5.0, max_value=20.0, value=10.0, step=0.1),
    "ICICI": st.sidebar.number_input("ICICI Rate (%)", min_value=5.0, max_value=20.0, value=11.0, step=0.1),
    "Axis": st.sidebar.number_input("Axis Rate (%)", min_value=5.0, max_value=20.0, value=8.5, step=0.1),
    "Kotak": st.sidebar.number_input("Kotak Rate (%)", min_value=5.0, max_value=20.0, value=9.5, step=0.1),
    "PNB": st.sidebar.number_input("PNB Rate (%)", min_value=5.0, max_value=20.0, value=9.25, step=0.1)
}

if st.sidebar.button("Calculate & Compare"):
    results = []
    schedules = {}

    for bank, annual_rate in banks.items():
        monthly_payment, total_payment, total_interest, monthly_interest = calculate_loan(principal, tenure, annual_rate)
        results.append({
            "Bank": bank,
            "Annual Rate (%)": annual_rate,
            "Monthly Interest (₹)": round(monthly_interest, 2),
            "Total Interest (₹)": round(total_interest, 2),
            "Monthly Payment (₹)": round(monthly_payment, 2),
            "Total Payment (₹)": round(total_payment, 2)
        })
        schedules[bank] = repayment_schedule(principal, tenure, annual_rate)

    # Results Table
    st.subheader("📊 Bank Comparison Results")
    df_results = pd.DataFrame(results)
    st.dataframe(df_results)

    # EMI Comparison Chart
    fig_emi = px.bar(df_results, x="Bank", y="Monthly Payment (₹)", color="Bank", title="Monthly Payment Comparison")
    st.plotly_chart(fig_emi, use_container_width=True)

    # Interest Comparison Chart
    fig_interest = px.bar(df_results, x="Bank", y="Total Interest (₹)", color="Bank", title="Total Interest Comparison")
    st.plotly_chart(fig_interest, use_container_width=True)

    # Repayment Schedule Tabs
    st.subheader("📅 Repayment Schedules")
    tabs = st.tabs(list(banks.keys()))
    for i, bank in enumerate(banks.keys()):
        with tabs[i]:
            st.write(f"### {bank} Repayment Schedule")
            st.dataframe(schedules[bank])

            fig_balance = px.line(schedules[bank], x="Month", y="Balance", title=f"{bank} Outstanding Balance Over Time")
            st.plotly_chart(fig_balance, use_container_width=True)

            # Export CSV
            st.download_button(
                f"Download {bank} Schedule CSV",
                schedules[bank].to_csv(index=False),
                f"{bank.lower()}_repayment_schedule.csv",
                "text/csv"
            )