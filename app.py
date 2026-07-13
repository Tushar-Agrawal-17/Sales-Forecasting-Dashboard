# ==========================================================
# Sales Forecasting & Demand Intelligence Dashboard
# ==========================================================

import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# ----------------------------------------------------------
# Page Configuration
# ----------------------------------------------------------

st.set_page_config(
    page_title="Sales Forecasting Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ----------------------------------------------------------
# Custom CSS
# ----------------------------------------------------------

st.markdown("""
<style>

.main{
    background:#f7f9fc;
}

h1,h2,h3{
    color:#1f2937;
}

div[data-testid="metric-container"]{
    background:white;
    border-radius:12px;
    padding:15px;
    box-shadow:0px 2px 8px rgba(0,0,0,.08);
}

.sidebar .sidebar-content{
    background:#111827;
}

</style>
""",unsafe_allow_html=True)

# ----------------------------------------------------------
# Title
# ----------------------------------------------------------

st.title("📊 Sales Forecasting & Demand Intelligence Dashboard")

st.caption(
    "Interactive dashboard for sales forecasting, demand analysis and business insights."
)

# ----------------------------------------------------------
# Load Data
# ----------------------------------------------------------

BASE_DIR = Path(__file__).parent

DATA_DIR = BASE_DIR / "data"

@st.cache_data
def load_sales():

    df = pd.read_csv(DATA_DIR/"train.csv")

    df["Order Date"] = pd.to_datetime(
        df["Order Date"],
        dayfirst=True,
        errors="coerce"
    )

    df["Ship Date"] = pd.to_datetime(
        df["Ship Date"],
        dayfirst=True,
        errors="coerce"
    )

    df["Shipping Days"] = (
        df["Ship Date"]-
        df["Order Date"]
    ).dt.days

    df["Year"] = df["Order Date"].dt.year
    df["Month"] = df["Order Date"].dt.month_name()
    df["Quarter"] = "Q" + df["Order Date"].dt.quarter.astype(str)
    df["Week"] = df["Order Date"].dt.isocalendar().week.astype(int)
    df["Day"] = df["Order Date"].dt.day_name()
    
    return df


@st.cache_data
def load_games():

    return pd.read_csv(DATA_DIR/"vgsales.csv")


sales_df = load_sales()

games_df = load_games()

# ----------------------------------------------------------
# Sidebar
# ----------------------------------------------------------

st.sidebar.title("📂 Navigation")

page = st.sidebar.radio(

    "Go to",

    [

        "🏠 Home",

        "📊 Sales Dashboard",

        "📈 Forecast Dashboard",

        "🚨 Anomaly Detection",

        "🎯 Product Segmentation",

        "🎮 Video Game Dashboard",
        
        "ℹ About Project"

    ]

)

# ----------------------------------------------------------
# Filters
# ----------------------------------------------------------

st.sidebar.header("Filters")

region = st.sidebar.multiselect(

    "Region",

    sorted(sales_df["Region"].dropna().unique()),

    default=sorted(sales_df["Region"].dropna().unique())

)

category = st.sidebar.multiselect(

    "Category",

    sorted(sales_df["Category"].dropna().unique()),

    default=sorted(sales_df["Category"].dropna().unique())

)

segment = st.sidebar.multiselect(

    "Segment",

    sorted(sales_df["Segment"].dropna().unique()),

    default=sorted(sales_df["Segment"].dropna().unique())

)

filtered_df = sales_df[

    (sales_df["Region"].isin(region))

    &

    (sales_df["Category"].isin(category))

    &

    (sales_df["Segment"].isin(segment))

]

# ==========================================================
# HOME DASHBOARD
# ==========================================================

if page == "🏠 Home":

    st.header("🏠 Executive Dashboard")

    total_sales = filtered_df["Sales"].sum()

    total_orders = filtered_df["Order ID"].nunique()

    total_customers = filtered_df["Customer ID"].nunique()

    avg_shipping = filtered_df["Shipping Days"].mean()

    c1,c2,c3,c4 = st.columns(4)

    c1.metric(
        "💰 Total Sales",
        f"${total_sales:,.0f}"
    )

    c2.metric(
        "🛒 Orders",
        total_orders
    )

    c3.metric(
        "👥 Customers",
        total_customers
    )

    c4.metric(
        "🚚 Avg Shipping",
        f"{avg_shipping:.2f} Days"
    )

    st.markdown("---")

    left,right = st.columns([2,1])

    with left:

        monthly = (

            filtered_df

            .groupby(
                pd.Grouper(
                    key="Order Date",
                    freq="ME"
                )
            )["Sales"]

            .sum()

            .reset_index()

        )

        fig = px.line(

            monthly,

            x="Order Date",

            y="Sales",

            markers=True,

            title="Monthly Sales Trend"

        )

        fig.update_layout(
            height=420
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    with right:

        region = (

            filtered_df

            .groupby("Region")["Sales"]

            .sum()

            .reset_index()

        )

        fig = px.pie(

            region,

            names="Region",

            values="Sales",

            hole=.45,

            title="Sales by Region"

        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    st.markdown("---")

    col1,col2 = st.columns(2)

    with col1:

        category = (

            filtered_df

            .groupby("Category")["Sales"]

            .sum()

            .reset_index()

            .sort_values(
                "Sales",
                ascending=False
            )

        )

        fig = px.bar(

            category,

            x="Category",

            y="Sales",

            color="Category",

            text_auto=".2s",

            title="Sales by Category"

        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    with col2:

        segment_sales = (

            filtered_df

            .groupby("Segment")["Sales"]

            .sum()

            .reset_index()

        )

        fig = px.bar(

            segment_sales,

            x="Segment",

            y="Sales",

            color="Segment",

            text_auto=".2s",

            title="Sales by Segment"

        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    st.markdown("---")

    st.subheader("Top 10 Products")

    top_products = (

        filtered_df

        .groupby("Product Name")["Sales"]

        .sum()

        .reset_index()

        .sort_values(

            "Sales",

            ascending=False

        )

        .head(10)

    )

    fig = px.bar(

        top_products,

        x="Sales",

        y="Product Name",

        orientation="h",

        color="Sales",

        title="Highest Selling Products"

    )

    fig.update_layout(
        height=550
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.markdown("---")

    st.download_button(

        "📥 Download Filtered Dataset",

        filtered_df.to_csv(index=False),

        file_name="filtered_sales.csv",

        mime="text/csv"

    )

# ==========================================================
# SALES DASHBOARD
# ==========================================================

elif page == "📊 Sales Dashboard":

    st.header("📊 Sales Performance Dashboard")

    year = st.selectbox(

        "Select Year",

        sorted(filtered_df["Year"].unique())

    )

    year_df = filtered_df[
        filtered_df["Year"]==year
    ]

    tab1,tab2,tab3 = st.tabs(

        [

            "Monthly",

            "Customers",

            "Products"

        ]

    )

    # ------------------------------------------------------

    with tab1:

        monthly = (

            year_df

            .groupby("Month")["Sales"]

            .sum()

            .reset_index()

        )

        month_order=[

            "January","February","March","April",

            "May","June","July","August",

            "September","October","November","December"

        ]

        monthly["Month"]=pd.Categorical(

            monthly["Month"],

            categories=month_order,

            ordered=True

        )

        monthly=monthly.sort_values("Month")

        fig=px.bar(

            monthly,

            x="Month",

            y="Sales",

            color="Sales",

            title=f"Monthly Sales - {year}"

        )

        st.plotly_chart(

            fig,

            use_container_width=True

        )

        quarter=(

            year_df

            .groupby("Quarter")["Sales"]

            .sum()

            .reset_index()

        )

        fig=px.line(

            quarter,

            x="Quarter",

            y="Sales",

            markers=True,

            title="Quarterly Trend"

        )

        st.plotly_chart(

            fig,

            use_container_width=True

        )

    # ------------------------------------------------------

    with tab2:

        top_customer=(

            year_df

            .groupby("Customer Name")["Sales"]

            .sum()

            .reset_index()

            .sort_values(

                "Sales",

                ascending=False

            )

            .head(15)

        )

        fig=px.bar(

            top_customer,

            x="Sales",

            y="Customer Name",

            orientation="h",

            color="Sales",

            title="Top Customers"

        )

        st.plotly_chart(

            fig,

            use_container_width=True

        )

        customer_segment=(

            year_df

            .groupby("Segment")["Sales"]

            .sum()

            .reset_index()

        )

        fig=px.pie(

            customer_segment,

            names="Segment",

            values="Sales",

            hole=.5,

            title="Customer Segment Distribution"

        )

        st.plotly_chart(

            fig,

            use_container_width=True

        )

    # ------------------------------------------------------

    with tab3:

        subcategory=(

            year_df

            .groupby("Sub-Category")["Sales"]

            .sum()

            .reset_index()

            .sort_values(

                "Sales",

                ascending=False

            )

        )

        fig=px.bar(

            subcategory,

            x="Sub-Category",

            y="Sales",

            color="Sales",

            title="Sales by Sub Category"

        )

        fig.update_layout(

            xaxis_tickangle=-45

        )

        st.plotly_chart(

            fig,

            use_container_width=True

        )

        scatter=px.scatter(

            year_df,

            x="Shipping Days",

            y="Sales",

            color="Category",

            hover_data=[

                "Customer Name",

                "Product Name"

            ],

            title="Shipping Days vs Sales"

        )

        st.plotly_chart(

            scatter,

            use_container_width=True

        )

    st.markdown("---")

    st.subheader("State Wise Sales")

    state=(

        year_df

        .groupby("State")["Sales"]

        .sum()

        .reset_index()

        .sort_values(

            "Sales",

            ascending=False

        )

    )

    fig=px.bar(

        state,

        x="State",

        y="Sales",

        color="Sales"

    )

    fig.update_layout(

        xaxis_tickangle=-60,

        height=500

    )

    st.plotly_chart(

        fig,

        use_container_width=True

    )
    
# ==========================================================
# FORECAST DASHBOARD
# ==========================================================

elif page == "📈 Forecast Dashboard":

    st.header("📈 Sales Forecasting Dashboard")

    monthly = (
        filtered_df
        .groupby(
            pd.Grouper(
                key="Order Date",
                freq="ME"
            )
        )["Sales"]
        .sum()
        .reset_index()
    )

    monthly["Rolling Mean"] = (
        monthly["Sales"]
        .rolling(3)
        .mean()
    )

    monthly["Rolling Std"] = (
        monthly["Sales"]
        .rolling(3)
        .std()
    )

    fig = px.line(

        monthly,

        x="Order Date",

        y=["Sales","Rolling Mean"],

        title="Actual Sales vs Rolling Mean"

    )

    st.plotly_chart(

        fig,

        use_container_width=True

    )

    st.markdown("---")

    col1,col2,col3=st.columns(3)

    col1.metric(

        "Best Model",

        "SARIMA"

    )

    col2.metric(

        "RMSE",

        "13,843.49"

    )

    col3.metric(

        "Forecast Accuracy",

        "82%"

    )

    st.markdown("---")

    comparison=pd.DataFrame({

        "Model":[

            "SARIMA",

            "Prophet",

            "XGBoost"

        ],

        "MAE":[

            11532.90,

            10128.56,

            22902.48

        ],

        "RMSE":[

            13843.49,

            14561.39,

            26329.60

        ],

        "MAPE":[

            17.65,

            14.33,

            33.32

        ]

    })

    st.subheader("Model Comparison")

    st.dataframe(

        comparison,

        use_container_width=True

    )

    fig=px.bar(

        comparison,

        x="Model",

        y="RMSE",

        color="Model",

        text_auto=".2f",

        title="RMSE Comparison"

    )

    st.plotly_chart(

        fig,

        use_container_width=True

    )

    fig=px.bar(

        comparison,

        x="Model",

        y="MAPE",

        color="Model",

        text_auto=".2f",

        title="MAPE Comparison"

    )

    st.plotly_chart(

        fig,

        use_container_width=True

    )

    st.markdown("---")

    st.subheader("Forecast Summary")

    st.success("""

     SARIMA achieved the lowest RMSE.

     Prophet also produced competitive forecasting results.

     XGBoost showed comparatively higher forecasting error.

    SARIMA is selected as the final forecasting model.

    """)

    st.download_button(

        "📥 Download Model Comparison",

        comparison.to_csv(index=False),

        "model_comparison.csv",

        "text/csv"

    )

# ==========================================================
# ANOMALY DETECTION
# ==========================================================

elif page == "🚨 Anomaly Detection":

    st.header("🚨 Sales Anomaly Detection")

    monthly = (
        filtered_df
        .groupby(pd.Grouper(key="Order Date", freq="ME"))["Sales"]
        .sum()
        .reset_index()
    )

    monthly["Mean"] = monthly["Sales"].mean()
    monthly["Std"] = monthly["Sales"].std()

    monthly["Upper"] = monthly["Mean"] + (2 * monthly["Std"])
    monthly["Lower"] = monthly["Mean"] - (2 * monthly["Std"])

    monthly["Anomaly"] = (
        (monthly["Sales"] > monthly["Upper"]) |
        (monthly["Sales"] < monthly["Lower"])
    )

    fig = px.line(
        monthly,
        x="Order Date",
        y="Sales",
        title="Monthly Sales with Anomalies"
    )

    fig.add_scatter(
        x=monthly.loc[monthly["Anomaly"], "Order Date"],
        y=monthly.loc[monthly["Anomaly"], "Sales"],
        mode="markers",
        marker=dict(size=12, color="red"),
        name="Anomaly"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.metric(
        "Detected Anomalies",
        int(monthly["Anomaly"].sum())
    )

    st.dataframe(
        monthly[monthly["Anomaly"]],
        use_container_width=True
    )


# ==========================================================
# PRODUCT SEGMENTATION
# ==========================================================

elif page == "🎯 Product Segmentation":

    st.header("🎯 Product Segmentation")

    segment_df = (
        filtered_df
        .groupby("Sub-Category")
        .agg({
            "Sales": "sum",
            "Shipping Days": "mean"
        })
        .reset_index()
    )

    from sklearn.preprocessing import StandardScaler
    from sklearn.cluster import KMeans

    scaler = StandardScaler()

    X = scaler.fit_transform(
        segment_df[["Sales", "Shipping Days"]]
    )

    model = KMeans(
        n_clusters=3,
        random_state=42,
        n_init=10
    )

    segment_df["Cluster"] = model.fit_predict(X)

    fig = px.scatter(
        segment_df,
        x="Sales",
        y="Shipping Days",
        color=segment_df["Cluster"].astype(str),
        hover_name="Sub-Category",
        size="Sales",
        title="Product Segmentation"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.subheader("Cluster Summary")

    st.dataframe(
        segment_df,
        use_container_width=True
    )

    st.success(
        """
        Products are automatically grouped
        according to sales performance
        and shipping behaviour.
        """
    )

# ==========================================================
# VIDEO GAME DASHBOARD
# ==========================================================

elif page == "🎮 Video Game Dashboard":

    st.header("🎮 Video Game Sales Dashboard")

    c1,c2,c3,c4=st.columns(4)

    c1.metric(
        "Games",
        games_df.shape[0]
    )

    c2.metric(
        "Publishers",
        games_df["Publisher"].nunique()
    )

    c3.metric(
        "Platforms",
        games_df["Platform"].nunique()
    )

    c4.metric(
        "Genres",
        games_df["Genre"].nunique()
    )

    st.markdown("---")

    left,right=st.columns(2)

    with left:

        genre=(
            games_df
            .groupby("Genre")["Global_Sales"]
            .sum()
            .reset_index()
            .sort_values(
                "Global_Sales",
                ascending=False
            )
        )

        fig=px.bar(

            genre,

            x="Genre",

            y="Global_Sales",

            color="Genre",

            title="Sales by Genre"

        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    with right:

        publisher=(
            games_df
            .groupby("Publisher")["Global_Sales"]
            .sum()
            .reset_index()
            .sort_values(
                "Global_Sales",
                ascending=False
            )
            .head(10)
        )

        fig=px.bar(

            publisher,

            x="Global_Sales",

            y="Publisher",

            orientation="h",

            color="Global_Sales",

            title="Top Publishers"

        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    st.markdown("---")

    platform=(
        games_df
        .groupby("Platform")["Global_Sales"]
        .sum()
        .reset_index()
        .sort_values(
            "Global_Sales",
            ascending=False
        )
    )

    fig=px.bar(

        platform,

        x="Platform",

        y="Global_Sales",

        color="Platform",

        title="Platform Wise Sales"

    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.markdown("---")

    yearly=(
        games_df
        .dropna(subset=["Year"])
        .groupby("Year")["Global_Sales"]
        .sum()
        .reset_index()
    )

    fig=px.line(

        yearly,

        x="Year",

        y="Global_Sales",

        markers=True,

        title="Year Wise Global Sales"

    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.markdown("---")

    region_sales=pd.DataFrame({

        "Region":[
            "North America",
            "Europe",
            "Japan",
            "Other"
        ],

        "Sales":[

            games_df["NA_Sales"].sum(),

            games_df["EU_Sales"].sum(),

            games_df["JP_Sales"].sum(),

            games_df["Other_Sales"].sum()

        ]

    })

    fig=px.pie(

        region_sales,

        names="Region",

        values="Sales",

        hole=.45,

        title="Regional Sales"

    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.markdown("---")

    st.subheader("Top 20 Games")

    top_games=(

        games_df

        .sort_values(

            "Global_Sales",

            ascending=False

        )

        .head(20)

    )

    st.dataframe(

        top_games,

        use_container_width=True

    )

    st.download_button(

        "📥 Download Video Game Dataset",

        games_df.to_csv(index=False),

        "vgsales.csv",

        "text/csv"

    )
    
# ==========================================================
# ABOUT PROJECT
# ==========================================================

elif page == "ℹ About Project":

    st.header("ℹ About This Project")

    st.markdown("""
    ## Sales Forecasting & Demand Intelligence System

    This project was developed to analyze historical sales data and
    forecast future demand using multiple forecasting techniques.

    ### Objectives

    - Analyze historical sales performance
    - Forecast future sales
    - Detect anomalies
    - Segment products
    - Generate business insights
    - Build an interactive dashboard

    ### Forecasting Models

    - SARIMA
    - Prophet
    - XGBoost

    ### Machine Learning

    - KMeans Clustering
    - StandardScaler

    ### Visualization

    - Plotly
    - Streamlit

    ### Libraries

    - Pandas
    - NumPy
    - Plotly
    - Scikit-learn
    - Streamlit

    """)

    st.success(
        "Dashboard Developed for Internship Project"
    )


# ==========================================================
# FOOTER
# ==========================================================

st.markdown("---")

c1,c2,c3 = st.columns(3)

with c1:

    st.info(
        "Forecast Model : SARIMA"
    )

with c2:

    st.info(
        "Dashboard : Streamlit"
    )

with c3:

    st.info(
        "Visualization : Plotly"
    )

st.markdown(
"""
<center>

Developed using Streamlit, Plotly & Python

</center>
""",
unsafe_allow_html=True
)