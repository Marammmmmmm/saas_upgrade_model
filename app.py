import streamlit as st
import pandas as pd

st.set_page_config(page_title="SaaS Expansion & Churn Predictor", layout="centered")

@st.cache_data
def load_data():
    return pd.read_csv("account_scores.csv")

scores = load_data()

st.title("SaaS Expansion Revenue Predictor")
st.caption("Look up any customer to see their live upgrade and churn probability.")

search = st.text_input("Customer ID (paste full ID or start typing to search)")

if search:
    matches = scores[scores["Customer_ID"].str.contains(search, case=False, na=False)]
else:
    matches = scores.head(0)

if search and matches.empty:
    st.warning("No customer found with that ID.")
elif search and len(matches) > 1:
    st.info(f"{len(matches)} matches — refine your search or paste the full ID.")
    st.dataframe(matches[["Customer_ID", "Login_Frequency", "Daily_Usage_Mins"]], use_container_width=True)
elif len(matches) == 1:
    row = matches.iloc[0]
    up, ch = row["upgrade_probability"], row["churn_probability"]

    st.subheader(row["Customer_ID"])
    st.write(f"**Login frequency:** {row['Login_Frequency']} · "
             f"**Daily usage:** {row['Daily_Usage_Mins']} min · "
             f"**Last ticket type:** {row['ticket_category']}")

    col1, col2 = st.columns(2)
    col1.metric("Upgrade probability", f"{up*100:.0f}%")
    col2.metric("Churn risk", f"{ch*100:.0f}%")

    if up > 0.3 and ch < 0.3:
        st.success("Good expansion outreach candidate this week.")
    elif ch > 0.5:
        st.error("Prioritize retention outreach — churn risk is elevated.")
    else:
        st.info("No urgent signal — monitor.")

st.divider()
st.subheader("Top opportunity accounts")
top_n = st.slider("How many to show", 5, 50, 15)
st.dataframe(
    scores.sort_values("upgrade_probability", ascending=False).head(top_n)
    [["Customer_ID", "Login_Frequency", "Daily_Usage_Mins", "ticket_category",
      "upgrade_probability", "churn_probability"]],
    use_container_width=True,
)

st.subheader("Top at-risk accounts")
st.dataframe(
    scores.sort_values("churn_probability", ascending=False).head(top_n)
    [["Customer_ID", "Login_Frequency", "Daily_Usage_Mins", "ticket_category",
      "upgrade_probability", "churn_probability"]],
    use_container_width=True,
)
