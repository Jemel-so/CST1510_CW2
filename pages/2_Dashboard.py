import streamlit as st

from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login

st.set_page_config(page_title="Dashboard", layout="wide")
require_login()

st.title("Dashboard")
conn = connect_database()
df = get_all_records(conn)
conn.close()

if df.empty:
    st.info("The database is empty. Run `python load_data.py` in the terminal first.")
    st.stop()

# Choose what to look at
text_columns = list(df.select_dtypes(exclude="number").columns)
number_columns = [c for c in df.select_dtypes("number").columns if c != "row_id"]

category = st.sidebar.selectbox("Group by (text column)", text_columns)
value = st.sidebar.selectbox("Measure (number column)", number_columns)

# Filter
choices = sorted(df[category].dropna().unique())
chosen = st.sidebar.multiselect(f"Show these {category} values", choices, default=choices)
df = df[df[category].isin(chosen)].dropna(subset=[value])

if df.empty:
    st.warning("No rows match these filters.")
    st.stop()

# Rank groups and default to Top 15
group_means = df.groupby(category)[value].mean().sort_values(ascending=False)

if len(group_means) > 1:
    default_n = min(15, len(group_means))
    top_n = st.sidebar.slider(f"Show top N {category} groups", 1, len(group_means), default_n)
    top_groups = group_means.head(top_n).index
    df = df[df[category].isin(top_groups)]
    group_means = group_means.head(top_n)
else:
    top_n = 1

# Headline KPI numbers
col1, col2, col3, col4 = st.columns(4)

avg_val = df[value].mean()
max_val = df[value].max()
top_cat = str(group_means.index[0])
top_avg = group_means.iloc[0]

col1.metric("Rows shown", f"{len(df):,}")
col2.metric(f"Average {value}", f"{avg_val:,.0f}")
col3.metric(f"Highest {value}", f"{max_val:,.0f}")
col4.metric(
    f"Top ({category})",
    top_cat,
    f"{top_avg / 1_000_000:.1f}M" if top_avg >= 1_000_000 else f"{top_avg:,.0f}",
)

st.divider()

# Readable horizontal charts
left_col, right_col = st.columns(2)

with left_col:
    group_col = "continent" if "continent" in df.columns and category == "country" else category
    st.subheader(f"Total {value} by {group_col}")
    grouped_total = (
        df.groupby(group_col)[value]
        .sum()
        .sort_values(ascending=False)
        .head(15)
    )
    st.bar_chart(grouped_total)

with right_col:
    st.subheader(f"Top {top_n} {category} by average {value}")
    st.bar_chart(group_means.head(15))