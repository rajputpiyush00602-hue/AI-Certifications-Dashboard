
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="AI Certifications Dashboard",
    page_icon="🎓",
    layout="wide"
)

st.title("🎓 AI Certifications Dashboard")
st.markdown("### AI Certification Data Analysis")

df = pd.read_csv("credentials_cleaned.csv")
prices = pd.read_csv("credential_prices.csv")
delivery = pd.read_csv("credential_delivery_modes.csv")
languages = pd.read_csv("credential_languages.csv")

# Sidebar Filters
st.sidebar.header("Filters")

issuer = st.sidebar.multiselect(
    "Select Issuer",
    sorted(df["issuer"].dropna().unique()),
    default=sorted(df["issuer"].dropna().unique())
)

kind = st.sidebar.multiselect(
    "Select Credential Kind",
    sorted(df["kind"].dropna().unique()),
    default=sorted(df["kind"].dropna().unique())
)

status = st.sidebar.multiselect(
    "Select Status",
    sorted(df["status"].dropna().unique()),
    default=sorted(df["status"].dropna().unique())
)

filtered = df[
    df["issuer"].isin(issuer) &
    df["kind"].isin(kind) &
    df["status"].isin(status)
]

# KPI Cards
c1, c2, c3, c4 = st.columns(4)

c1.metric("Total Credentials", len(filtered))
c2.metric("Total Issuers", filtered["issuer"].nunique())
c3.metric("Credential Types", filtered["kind"].nunique())
c4.metric("Statuses", filtered["status"].nunique())

st.divider()

# Executive Overview
st.header("1. Executive Overview")

col1, col2 = st.columns(2)

with col1:
    kind_counts = filtered["kind"].value_counts().rename_axis(
        "kind"
    ).reset_index(name="count")

    fig = px.bar(
        kind_counts,
        x="kind",
        y="count",
        title="Credentials by Type"
    )
    st.plotly_chart(fig, use_container_width=True)

with col2:
    status_counts = filtered["status"].value_counts().rename_axis(
        "status"
    ).reset_index(name="count")

    fig = px.pie(
        status_counts,
        names="status",
        values="count",
        title="Credential Status Distribution"
    )
    st.plotly_chart(fig, use_container_width=True)

# Issuer Analysis
st.header("2. Issuer Analysis")

issuer_counts = filtered["issuer"].value_counts().rename_axis(
    "issuer"
).reset_index(name="count")

fig = px.bar(
    issuer_counts,
    x="issuer",
    y="count",
    title="Credentials by Issuer"
)
st.plotly_chart(fig, use_container_width=True)

# Pricing Analysis
st.header("3. Pricing Analysis")

if "currency" in prices.columns and "amount" in prices.columns:
    currency = st.selectbox(
        "Select Currency",
        sorted(prices["currency"].dropna().unique())
    )

    price_data = prices[
        (prices["currency"] == currency) &
        (prices["amount"].notna())
    ]

    if not price_data.empty:
        c1, c2 = st.columns(2)

        c1.metric(
            "Average Price",
            round(price_data["amount"].mean(), 2)
        )

        c2.metric(
            "Median Price",
            round(price_data["amount"].median(), 2)
        )

        fig = px.histogram(
            price_data,
            x="amount",
            title=f"Price Distribution ({currency})"
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No price data available for this currency.")
else:
    st.info("Pricing columns are not available.")

# Exam Analysis
st.header("4. Exam Analysis")

if "exam_length_minutes" in filtered.columns:
    exam_data = filtered["exam_length_minutes"].dropna()

    if not exam_data.empty:
        c1, c2 = st.columns(2)

        c1.metric(
            "Average Exam Duration",
            f"{exam_data.mean():.1f} minutes"
        )

        c2.metric(
            "Maximum Exam Duration",
            f"{exam_data.max():.0f} minutes"
        )

        fig = px.histogram(
            filtered,
            x="exam_length_minutes",
            title="Exam Duration Distribution"
        )
        st.plotly_chart(fig, use_container_width=True)

# Credential Lifecycle
st.header("5. Credential Lifecycle")

col1, col2 = st.columns(2)

with col1:
    if "validity_months" in filtered.columns:
        validity = pd.to_numeric(
            filtered["validity_months"],
            errors="coerce"
        )

        st.metric(
            "Average Validity",
            f"{validity.mean():.1f} months"
            if validity.notna().any()
            else "Not available"
        )

with col2:
    if "no_expiry" in filtered.columns:
        no_expiry = filtered["no_expiry"].astype("string").str.lower()
        st.metric(
            "Declared No-Expiry Credentials",
            int(no_expiry.eq("true").sum())
        )

# Credential Explorer
st.header("6. Credential Explorer")

search = st.text_input("Search Credential Name")

if search:
    explorer = filtered[
        filtered["name"].astype(str).str.contains(
            search,
            case=False,
            na=False
        )
    ]
else:
    explorer = filtered

st.dataframe(explorer, use_container_width=True)

st.download_button(
    "Download Filtered Data",
    data=explorer.to_csv(index=False).encode("utf-8"),
    file_name="filtered_credentials.csv",
    mime="text/csv"
)

st.success("Dashboard loaded successfully!")
