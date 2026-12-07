import streamlit as st
import pandas as pd
import psycopg2
import plotly.express as px

st.set_page_config(
    page_title="Olist E-Commerce Analysis",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

@st.cache_resource
def get_connection():
    return psycopg2.connect(
        host="localhost",
        database="olist_ecommerce",
        user="postgres",
        password="YOUR_PASSWORD_HERE"
    )

conn = get_connection()

@st.cache_data
def load_order_summary():
    query = "SELECT * FROM vw_order_summary WHERE is_delivered = TRUE"
    return pd.read_sql(query, conn)

df_orders = load_order_summary()

st.sidebar.title("Olist Analysis")
st.sidebar.markdown("**Portfolio Project**")
st.sidebar.markdown("PostgreSQL + Streamlit")
st.sidebar.info("Brazilian E-Commerce Public Dataset by Olist")

st.title("Olist Brazilian E-Commerce Analysis")
st.markdown("End-to-end analysis using PostgreSQL and Streamlit")

st.header("Executive Overview")
col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Total Revenue", f"R$ {df_orders['total_order_value'].sum():,.0f}")
col2.metric("Total Orders", f"{df_orders['order_id'].nunique():,}")
col3.metric("Avg Order Value", f"R$ {df_orders['total_order_value'].mean():,.2f}")
col4.metric("Avg Delivery Days", f"{df_orders['delivery_days'].mean():.1f}")
col5.metric("Avg Review Score", f"{df_orders['review_score'].mean():.2f}")

st.markdown("---")
st.subheader("Monthly Revenue Trend")
df_monthly = (
    df_orders
    .assign(month=df_orders['order_purchase_timestamp'].dt.to_period('M').dt.to_timestamp())
    .groupby('month', as_index=False)['total_order_value']
    .sum()
)
fig_monthly = px.line(
    df_monthly, x='month', y='total_order_value',
    title='Monthly Revenue (Delivered Orders)',
    labels={'total_order_value': 'Revenue (R$)', 'month': 'Month'}
)
fig_monthly.update_layout(hovermode='x unified')
st.plotly_chart(fig_monthly, use_container_width=True)

st.markdown("---")
st.subheader("Delivery Performance vs Review Score")
df_delivery = df_orders.dropna(subset=['delivery_days', 'review_score']).copy()
df_delivery['delivery_bucket'] = pd.cut(
    df_delivery['delivery_days'],
    bins=[0, 7, 14, 21, 100],
    labels=['1-7 days', '8-14 days', '15-21 days', '22+ days']
)
df_bucket = (
    df_delivery.groupby('delivery_bucket', observed=True)
    .agg(orders=('order_id', 'count'),
         avg_review_score=('review_score', 'mean'),
         avg_order_value=('total_order_value', 'mean'))
    .reset_index()
)
col1, col2 = st.columns([2, 1])
with col1:
    fig_score = px.bar(
        df_bucket, x='delivery_bucket', y='avg_review_score',
        title='Average Review Score by Delivery Time',
        text=df_bucket['avg_review_score'].round(2)
    )
    fig_score.update_traces(textposition='outside')
    st.plotly_chart(fig_score, use_container_width=True)
with col2:
    st.dataframe(
        df_bucket.style.format({
            'avg_review_score': '{:.2f}',
            'avg_order_value': 'R$ {:,.0f}',
            'orders': '{:,}'
        }),
        use_container_width=True,
        hide_index=True
    )

st.markdown("---")
st.subheader("Customer Retention")
repeat_query = """
WITH customer_orders AS (
    SELECT customer_unique_id, COUNT(DISTINCT order_id) AS order_count
    FROM vw_order_summary
    WHERE is_delivered = TRUE
    GROUP BY customer_unique_id
)
SELECT 
    COUNT(*) AS total_customers,
    COUNT(*) FILTER (WHERE order_count > 1) AS repeat_customers,
    ROUND(100.0 * COUNT(*) FILTER (WHERE order_count > 1) / COUNT(*), 2) AS repeat_rate
FROM customer_orders
"""
df_repeat = pd.read_sql(repeat_query, conn)
col1, col2, col3 = st.columns(3)
col1.metric("Total Customers", f"{df_repeat['total_customers'].iloc[0]:,}")
col2.metric("Repeat Customers", f"{df_repeat['repeat_customers'].iloc[0]:,}")
col3.metric("Repeat Rate", f"{df_repeat['repeat_rate'].iloc[0]}%")
st.info("Low repeat purchase rate (3%) indicates strong opportunity to improve customer retention.")

st.markdown("---")
st.subheader("Seller Concentration")
conc_query = """
WITH seller_revenue AS (
    SELECT seller_id,
           SUM(total_revenue) AS revenue,
           SUM(SUM(total_revenue)) OVER () AS total_rev,
           SUM(SUM(total_revenue)) OVER (ORDER BY SUM(total_revenue) DESC) AS cum_rev
    FROM vw_seller_performance
    GROUP BY seller_id
)
SELECT 
    COUNT(*) AS total_sellers,
    ROUND(100.0 * COUNT(*) FILTER (WHERE cum_rev / total_rev <= 0.8) / COUNT(*), 1) AS pct_for_80
FROM seller_revenue
"""
df_conc = pd.read_sql(conc_query, conn)
col1, col2 = st.columns(2)
col1.metric("Total Sellers", f"{df_conc['total_sellers'].iloc[0]:,}")
col2.metric("% Sellers for 80% Revenue", f"{df_conc['pct_for_80'].iloc[0]}%")
st.warning("17.5% of sellers generate 80% of revenue — moderate concentration.")

st.markdown("---")
st.caption("Portfolio project | Data sourced from Olist Brazilian E-Commerce Public Dataset")
