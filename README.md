# Olist Brazilian E-Commerce Analysis

End-to-end data analysis portfolio project using **PostgreSQL** and **Streamlit**.

## Project Overview
This project analyzes the Brazilian E-Commerce Public Dataset by Olist (~100,000 orders from 2016–2018). It demonstrates a full professional data pipeline: raw data landing, cleaning and transformation in PostgreSQL, business analysis, and an interactive Streamlit dashboard.

## Tech Stack
- **PostgreSQL** – Data storage, cleaning, type conversion, analytical views
- **Streamlit + Plotly** – Interactive dashboard
- **Python** (pandas, psycopg2)
- **VS Code** + SQLTools

## Key Business Insights
- **Customer Retention**: Only 3% of customers place more than one order — strong opportunity to improve retention.
- **Seller Concentration**: 17.5% of sellers generate 80% of revenue — moderate concentration risk.
- **Delivery Impact**: Average review score drops from 4.41 to 3.01 when delivery exceeds 21 days.

## Project Structure
```
├── data/raw/                  # Original Olist CSV files (download from Kaggle)
├── sql/                       # Numbered SQL scripts (staging → clean → views → analysis)
├── streamlit_app/
│   └── app.py                 # Streamlit dashboard
├── requirements.txt
└── README.md
```

## How to Run
1. Clone the repository
2. Download the [Olist dataset from Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) and place CSVs in `data/raw/`
3. Create PostgreSQL database `olist_ecommerce` and run the SQL scripts in order
4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
5. Update the database password in `streamlit_app/app.py`
6. Run the dashboard:
   ```bash
   streamlit run streamlit_app/app.py
   ```

## Dataset
Brazilian E-Commerce Public Dataset by Olist  
Source: [Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)

## Author
Portfolio project demonstrating professional PostgreSQL data analysis and Streamlit visualization skills.
