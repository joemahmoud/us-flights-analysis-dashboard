# ✈️ U.S. Flights Analysis Dashboard

![Python](https://img.shields.io/badge/Python-3.10+-blue?style=flat-square&logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-1.x-red?style=flat-square&logo=streamlit)
![Plotly](https://img.shields.io/badge/Plotly-Interactive-green?style=flat-square&logo=plotly)
![Status](https://img.shields.io/badge/Status-Completed-brightgreen?style=flat-square)

---

## 📌 About the Project

A data analysis project exploring U.S. flight delay and cancellation patterns across airlines and airports from **2019 to 2023**, with an interactive dashboard built using Streamlit and Plotly.

---

## 👥 Team Members

| Name | Role |
|------|------|
| **Mohamed Sayed** | Data Analysis & Modeling |
| **Abdelrahman Hany** | Data Processing & Statistical Analysis |
| **[Your Name]** | Dashboard Development & Data Visualization |

> 🎓 Group Project — Faculty of Computer Science & Artificial Intelligence

---

## 📂 Project Structure

```
flights-analysis/
│
├── app.py                    # Main Streamlit application
├── flights_analysis.xlsx     # Analyzed data (Excel)
├── notebooks2.ipynb          # Jupyter Notebook for analysis
└── README.md                 # Project documentation
```

---

## 🗂️ Data Source

- **Dataset:** `flights_sample_3m.csv` — A sample of 3 million U.S. domestic flights
- **Time Period:** 2019 – 2023
- **Source:** Bureau of Transportation Statistics (BTS)

---

## 🔍 Workflow

### 1. Data Cleaning
- Dropped unnecessary columns (`TAXI_OUT`, `WHEELS_OFF`, `DOT_CODE`, ...)
- Filled missing delay reason values with `0`
- Handled `CANCELLATION_CODE` for non-cancelled flights
- Converted `FL_DATE` to `datetime` and extracted year, month, and day

### 2. Feature Engineering
- Created `DELAY_more_15` column to flag flights delayed more than 15 minutes
- Segmented flights into: **Cancelled** / **Active**

### 3. Exploratory Data Analysis (EDA)
- Airline performance analysis (avg delay + cancellation rate)
- Airport-level performance breakdown
- Root cause analysis for delays
- Monthly and yearly trend analysis

### 4. Interactive Dashboard — Streamlit
- 5-page interactive dashboard
- Plotly charts (Bar, Line, Scatter, Pie, Dual-axis)
- Dynamic filters and file upload support

---

## 📊 Key Findings

| Metric | Value |
|--------|-------|
| Total Flights Analyzed | ~3,000,000 flights |
| Airlines Covered | 18 carriers |
| #1 Delay Cause | Carrier Delay |
| Highest Avg Delay | JetBlue Airways (~18.3 min) |
| Lowest Avg Delay | Alaska Airlines (~4.6 min) |
| Worst Delay Year | 2023 |
| Best Delay Year | 2020 (COVID-19 effect) |

---

## 🛠️ Technologies Used

| Technology | Purpose |
|------------|---------|
| `Python` | Core programming language |
| `Pandas` | Data manipulation and analysis |
| `Matplotlib` | Exploratory plots in the Notebook |
| `Plotly` | Interactive charts in the Dashboard |
| `Streamlit` | Dashboard framework |
| `OpenPyXL` | Reading Excel files |

---

## 🚀 Getting Started

```bash
# 1. Install dependencies
pip install streamlit plotly pandas openpyxl

# 2. Run the app
streamlit run app.py
```

Then open your browser at: `http://localhost:8501`

---

## 📸 Dashboard Pages

- **📊 Overview** — Key KPIs and overall performance summary
- **✈️ Airlines** — Detailed airline-by-airline comparison
- **🏢 Airports** — U.S. airport performance analysis
- **⏱ Delay Causes** — Breakdown of delay root causes
- **📅 Trends** — Year-over-year trends from 2019 to 2023

---

*Project completed as part of a Data Analysis course — Faculty of Computer Science & Artificial Intelligence*
