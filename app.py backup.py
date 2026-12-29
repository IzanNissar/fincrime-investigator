import streamlit as st
import pandas as pd
import sqlite3
from datetime import datetime, date

st.set_page_config(
    page_title="FinCrime Investigator",
    page_icon="🔎",
    layout="wide"
)

DB = "fincrime.db"


# ---------------- DATABASE ----------------

def connect():
    return sqlite3.connect(DB, check_same_thread=False)


def initialize():
    with connect() as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS customers (
                id INTEGER PRIMARY KEY,
                name TEXT,
                country TEXT,
                occupation TEXT,
                kyc_complete INTEGER,
                pep INTEGER
            )
        """)

        con.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY,
                customer_id INTEGER,
                amount REAL,
                transaction_type TEXT,
                counterparty TEXT,
                date TEXT
            )
        """)

        con.execute("""
            CREATE TABLE IF NOT EXISTS cases (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id INTEGER,
                risk_level TEXT,
                findings TEXT,
                recommendation TEXT,
                status TEXT,
                created_at TEXT
            )
        """)

        count = con.execute(
            "SELECT COUNT(*) FROM customers"
        ).fetchone()[0]

        if count == 0:
            customers = [
                (1, "Alex Morgan", "United Kingdom",
                 "Business Owner", 1, 0),
                (2, "Sarah Khan", "India",
                 "Consultant", 0, 0),
                (3, "David Smith", "United States",
                 "Government Official", 1, 1),
                (4, "Emma Wilson", "Germany",
                 "Software Engineer", 1, 0),
                (5, "James Brown", "France",
                 "Trader", 0, 0)
            ]

            con.executemany("""
                INSERT INTO customers VALUES (?,?,?,?,?,?)
            """, customers)

            transactions = [
                (1, 1, 15000, "Incoming", "Account A", "2026-12-20"),
                (2, 1, 18000, "Incoming", "Account B", "2026-12-20"),
                (3, 1, 32000, "Outgoing", "Account C", "2026-12-20"),
                (4, 2, 95000, "Incoming", "Account D", "2026-12-21"),
                (5, 2, 90000, "Outgoing", "Account E", "2026-12-21"),
                (6, 3, 12000, "Incoming", "Account F", "2026-12-22"),
                (7, 3, 14000, "Outgoing", "Account G", "2026-12-22"),
                (8, 4, 2500, "Incoming", "Account H", "2026-12-23"),
                (9, 4, 1800, "Outgoing", "Account I", "2026-12-23"),
                (10, 5, 75000, "Incoming", "Account J", "2026-12-24"),
                (11, 5, 70000, "Outgoing", "Account K", "2026-12-24")
            ]

            con.executemany("""
                INSERT INTO transactions VALUES (?,?,?,?,?,?)
            """, transactions)


initialize()


# ---------------- DATA FUNCTIONS ----------------

def get_data(table):
    with connect() as con:
        return pd.read_sql_query(
            f"SELECT * FROM {table}", con
        )


def calculate_risk(customer_id):
    customers = get_data("customers")
    transactions = get_data("transactions")

    customer = customers[
        customers["id"] == customer_id
    ].iloc[0]

    tx = transactions[
        transactions["customer_id"] == customer_id
    ]

    score = 0
    reasons = []

    if customer["kyc_complete"] == 0:
        score += 30
        reasons.append("Incomplete KYC verification")

    if customer["pep"] == 1:
        score += 30
        reasons.append("PEP indicator requires enhanced review")

    if not tx.empty:
        incoming = tx[
            tx["transaction_type"] == "Incoming"
        ]["amount"].sum()

        outgoing = tx[
            tx["transaction_type"] == "Outgoing"
        ]["amount"].sum()

        if tx["amount"].max() >= 50000:
            score += 20
            reasons.append("Transaction exceeds simulated threshold")

        if incoming > 0 and outgoing >= incoming * 0.8:
            score += 20
            reasons.append("High proportion of incoming funds transferred out")

        if len(tx) >= 3:
            reasons.append("Multiple transactions observed")

    score = min(score, 100)

    if score >= 60:
        level = "High"
    elif score >= 30:
        level = "Medium"
    else:
        level = "Low"

    return score, level, reasons


# ---------------- SIDEBAR ----------------

st.sidebar.title("🔎 FinCrime Investigator")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Customer Profiles",
        "Transaction Monitoring",
        "Case Investigations"
    ]
)

st.sidebar.divider()
st.sidebar.caption("Academic simulation | Fictional data")


# ---------------- DASHBOARD ----------------

customers = get_data("customers")
transactions = get_data("transactions")
cases = get_data("cases")

if page == "Dashboard":

    st.title("Financial Crime Investigation Dashboard")
    st.write("Customer risk profiling and AML case monitoring")

    high = 0
    medium = 0
    low = 0

    for cid in customers["id"]:
        _, level, _ = calculate_risk(cid)

        if level == "High":
            high += 1
        elif level == "Medium":
            medium += 1
        else:
            low += 1

    a, b, c, d = st.columns(4)

    a.metric("Total Customers", len(customers))
    b.metric("High Risk", high)
    c.metric("Medium Risk", medium)
    d.metric("Investigation Cases", len(cases))

    st.subheader("Customer Risk Overview")

    risk_data = []

    for _, customer in customers.iterrows():
        score, level, reasons = calculate_risk(
            int(customer["id"])
        )

        risk_data.append({
            "Customer": customer["name"],
            "Risk Score": score,
            "Risk Level": level,
            "Risk Indicators": ", ".join(reasons)
        })

    risk_df = pd.DataFrame(risk_data)

    st.dataframe(risk_df, use_container_width=True)

    st.subheader("Risk Distribution")

    st.bar_chart(
        risk_df["Risk Level"].value_counts()
    )

    st.caption(
        "Risk scores are illustrative rule-based indicators, "
        "not proof of financial crime."
    )


# ---------------- CUSTOMER PROFILES ----------------

elif page == "Customer Profiles":

    st.title("Customer Risk Profiling")

    st.dataframe(customers, use_container_width=True)

    st.subheader("Individual Customer Assessment")

    selected = st.selectbox(
        "Select Customer",
        customers["id"].tolist(),
        format_func=lambda x: customers.loc[
            customers["id"] == x, "name"
        ].iloc[0]
    )

    customer = customers[
        customers["id"] == selected
    ].iloc[0]

    score, level, reasons = calculate_risk(selected)

    x, y, z = st.columns(3)

    x.metric("Risk Score", f"{score}/100")
    y.metric("Risk Level", level)
    z.metric(
        "KYC Status",
        "Complete" if customer["kyc_complete"] else "Incomplete"
    )

    st.write("**Customer details**")
    st.write("Country:", customer["country"])
    st.write("Occupation:", customer["occupation"])
    st.write(
        "PEP Indicator:",
        "Yes – requires appropriate review"
        if customer["pep"] else "No"
    )

    st.subheader("Risk Indicators")

    if reasons:
        for reason in reasons:
            st.warning(reason)
    else:
        st.success("No configured risk indicators identified.")


# ---------------- TRANSACTION MONITORING ----------------

elif page == "Transaction Monitoring":

    st.title("Transaction Monitoring")

    st.dataframe(
        transactions,
        use_container_width=True
    )

    st.subheader("Review Customer Transactions")

    selected = st.selectbox(
        "Choose Customer",
        customers["id"].tolist(),
        format_func=lambda x: customers.loc[
            customers["id"] == x, "name"
        ].iloc[0]
    )

    tx = transactions[
        transactions["customer_id"] == selected
    ]

    st.write("Customer Transaction History")

    st.dataframe(tx, use_container_width=True)

    if not tx.empty:
        st.metric(
            "Total Transaction Value",
            f"{tx['amount'].sum():,.2f}"
        )

        st.bar_chart(
            tx.set_index("id")["amount"]
        )


# ---------------- CASE INVESTIGATIONS ----------------

elif page == "Case Investigations":

    st.title("Financial Crime Case Investigations")

    st.subheader("Create New Investigation")

    selected = st.selectbox(
        "Select Customer",
        customers["id"].tolist(),
        format_func=lambda x: customers.loc[
            customers["id"] == x, "name"
        ].iloc[0],
        key="case_customer"
    )

    score, level, reasons = calculate_risk(selected)

    st.metric("Calculated Risk Score", f"{score}/100")
    st.write("Risk classification:", level)

    findings = st.text_area(
        "Investigation Findings",
        placeholder="Describe the transaction patterns and evidence reviewed..."
    )

    recommendation = st.selectbox(
        "Investigation Recommendation",
        [
            "Request additional customer information",
            "Conduct enhanced due diligence",
            "Escalate for further review",
            "No further action based on available evidence"
        ]
    )

    if st.button("Create Investigation Case"):

        if not findings.strip():
            st.error("Please enter investigation findings.")
        else:
            with connect() as con:
                con.execute("""
                    INSERT INTO cases
                    (customer_id, risk_level, findings,
                     recommendation, status, created_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    selected,
                    level,
                    findings,
                    recommendation,
                    "Open",
                    datetime.now().strftime("%Y-%m-%d %H:%M")
                ))

            st.success("Investigation case created successfully!")
            st.rerun()

    st.divider()

    st.subheader("Investigation Register")

    cases = get_data("cases")

    if cases.empty:
        st.info("No investigation cases created yet.")
    else:
        st.dataframe(cases, use_container_width=True)

        case_id = st.selectbox(
            "Select Case to Update",
            cases["id"].tolist()
        )

        new_status = st.selectbox(
            "Update Case Status",
            ["Open", "Under Review", "Closed", "Escalated"]
        )

        if st.button("Update Case Status"):
            with connect() as con:
                con.execute(
                    "UPDATE cases SET status = ? WHERE id = ?",
                    (new_status, case_id)
                )

            st.success("Case status updated!")
            st.rerun()


# ---------------- FOOTER ----------------

st.divider()

st.caption(
    "FinCrime Investigator | Educational Portfolio Project | "
    "All customers and transactions are fictional."
)
