"""FinOpsFlow dashboard. Run: streamlit run dashboard/app.py"""
import duckdb
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="FinOpsFlow", layout="wide")
st.title("FinOpsFlow: cloud cost and unit economics")
con = duckdb.connect("data/finops.duckdb", read_only=True)


def load(sql):
    return con.execute(sql).df()


def show(title, figure):
    st.subheader(title)
    st.plotly_chart(figure, use_container_width=True)


by_day = load("select * from cost_by_day order by ChargeDate")
providers = st.sidebar.multiselect("Cloud provider", ["AWS", "Microsoft"], default=["AWS", "Microsoft"])
by_day = by_day[by_day["ProviderName"].isin(providers)]
show("Cost by day: AWS vs Azure",
     px.line(by_day, x="ChargeDate", y="effective_cost", color="ProviderName"))

category = load("select ServiceCategory, sum(effective_cost) as cost "
                "from cost_by_service_category group by all order by cost desc")
show("Cost by category", px.bar(category, x="ServiceCategory", y="cost"))

dau = load("select * from dau_by_day order by ActivityDate")
show("Daily active users",
     px.line(dau, x="ActivityDate", y="ActiveUsers", color="UserPlan"))

unit = load("select * from unit_cost_per_user order by ChargeDate")
show("Cost per premium user per day",
     px.line(unit, x="ChargeDate", y="cost_per_premium_user"))

flow = load("select * from cost_by_service_category")
labels = []
for column in ["ProviderName", "ServiceCategory", "ServiceName"]:
    labels += [v for v in flow[column].unique() if v not in labels]
sources, targets, values = [], [], []
for a, b in [("ProviderName", "ServiceCategory"), ("ServiceCategory", "ServiceName")]:
    for row in flow.groupby([a, b])["effective_cost"].sum().reset_index().itertuples(index=False):
        if row[0] != row[1]:
            sources.append(labels.index(row[0]))
            targets.append(labels.index(row[1]))
            values.append(row[2])
show("Where the money goes (Sankey)", go.Figure(go.Sankey(
    node=dict(label=labels),
    link=dict(source=sources, target=targets, value=values))))

change = load("select * from waterfall_cost_change where change is not null "
              "order by ChargeDate desc limit 14").sort_values("ChargeDate")
show("Day-over-day cost change, last 14 days", go.Figure(go.Waterfall(
    x=change["ChargeDate"], y=change["change"], measure=["relative"] * len(change))))

st.subheader("Cost spikes")
st.dataframe(load("select * from anomalies order by charge_date desc"))
