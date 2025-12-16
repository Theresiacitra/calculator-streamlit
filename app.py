import streamlit as st
import pandas as pd
import numpy as np
from mlxtend.frequent_patterns import apriori, association_rules

# ========== Language dictionary ==========
TEXT = {
    "EN": {
        "title": "Survey Analysis Web App",
        "upload": "Upload Survey Data (CSV or Excel)",
        "sheet": "Select Sheet",
        "preview": "Data Preview",
        "desc": "Descriptive Analysis",
        "assoc": "Association Analysis",
        "select_cols": "Select columns for analysis",
        "summary": "Summary Statistics",
        "freq": "Frequency Table",
        "charts": "Charts",
        "min_support": "Minimum Support",
        "min_conf": "Minimum Confidence",
        "rules": "Association Rules",
        "download_rules": "Download Rules CSV",
        "no_data": "Please upload data first"
    },
    "ID": {
        "title": "Aplikasi Analisis Data Survei",
        "upload": "Unggah Data Survei (CSV atau Excel)",
        "sheet": "Pilih Sheet",
        "preview": "Pratinjau Data",
        "desc": "Analisis Deskriptif",
        "assoc": "Analisis Asosiasi",
        "select_cols": "Pilih kolom untuk analisis",
        "summary": "Statistik Ringkasan",
        "freq": "Tabel Frekuensi",
        "charts": "Grafik",
        "min_support": "Support Minimum",
        "min_conf": "Confidence Minimum",
        "rules": "Aturan Asosiasi",
        "download_rules": "Unduh Aturan CSV",
        "no_data": "Silakan unggah data terlebih dahulu"
    }
}

# ===== Page config =====
st.set_page_config(page_title="Survey Analysis", layout="wide")

# ===== Language selector =====
lang = st.sidebar.selectbox("Language / Bahasa", ["EN", "ID"])
T = TEXT[lang]

st.markdown(
    f"<h1 style='text-align:center;'>{T['title']}</h1>",
    unsafe_allow_html=True
)

# ===== File upload =====
file = st.sidebar.file_uploader(T["upload"], type=["csv", "xlsx"])

if file is None:
    st.warning(T["no_data"])
    st.stop()

# ===== Read data =====
if file.name.endswith(".csv"):
    df = pd.read_csv(file)
else:
    xls = pd.ExcelFile(file)
    sheet = st.sidebar.selectbox(T["sheet"], xls.sheet_names)
    df = pd.read_excel(file, sheet_name=sheet)

# ===== Sidebar Filters =====
st.sidebar.markdown("### 🔍 Filters")

filter_col = st.sidebar.selectbox(
    "Filter column",
    ["None"] + list(df.columns),
    key="filter_column"
)

if filter_col != "None":
    filter_values = st.sidebar.multiselect(
        "Select values",
        df[filter_col].dropna().unique(),
        key="filter_values"
    )
    if filter_values:
        df = df[df[filter_col].isin(filter_values)]

# ===== Data Preview =====
st.subheader(T["preview"])
st.dataframe(df.head())

# ===== Dataset Overview =====
st.markdown("### 📊 Dataset Overview")

col1, col2, col3, col4 = st.columns(4)
col1.metric("Rows", df.shape[0])
col2.metric("Columns", df.shape[1])
col3.metric("Missing Values", df.isnull().sum().sum())
col4.metric("Categorical Columns", df.select_dtypes(include="object").shape[1])

# ===== Tabs =====
tab1, tab2 = st.tabs([T["desc"], T["assoc"]])

# ===== Descriptive Analysis =====
with tab1:
    cols = st.multiselect(
        T["select_cols"],
        df.columns,
        key="desc_cols"
    )

    if cols:
        sub_df = df[cols]
        st.markdown(f"### {T['summary']}")
        st.dataframe(sub_df.describe(include="all").transpose())

        st.markdown(f"### {T['freq']}")
        for c in cols:
            freq = sub_df[c].value_counts()
            st.write(f"**{c}**")
            st.bar_chart(freq)
    else:
        st.info(T["select_cols"])

# ===== Association Analysis =====
with tab2:
    cat_cols = st.multiselect(
        T["select_cols"],
        df.columns,
        key="assoc_cols"
    )

    if cat_cols:
        data = df[cat_cols].astype(str)
        basket = pd.get_dummies(data)
        basket = basket.applymap(lambda x: 1 if x > 0 else 0)

        min_support = st.slider(T["min_support"], 0.01, 1.0, 0.1)
        min_conf = st.slider(T["min_conf"], 0.01, 1.0, 0.5)

        frequent_items = apriori(
            basket,
            min_support=min_support,
            use_colnames=True
        )

        if not frequent_items.empty:
            rules = association_rules(
                frequent_items,
                metric="confidence",
                min_threshold=min_conf
            )

            st.metric("Number of Rules", rules.shape[0])
            st.dataframe(
                rules[["antecedents", "consequents", "support", "confidence", "lift"]]
            )

            csv = rules.to_csv(index=False).encode("utf-8")
            st.download_button(
                T["download_rules"],
                data=csv,
                file_name="association_rules.csv"
            )
        else:
            st.info("No frequent itemsets found")
    else:
        st.info(T["select_cols"])