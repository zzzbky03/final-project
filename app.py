
import json

import numpy as np
import plotly.graph_objects as go
import streamlit as st

r = json.load(open("results.json"))
st.set_page_config(page_title="Pet tariff", layout="wide")
st.title(r["question"])
st.caption(r["design"] + ", " + r["estimand"] + ", N = " + str(r["n"]))

st.sidebar.header("Your scenario")
sales = st.sidebar.number_input("Your factory's US sales before the tariff ($ million a year)",
                                min_value=0.1, value=10.0, step=1.0)
bias = st.sidebar.slider("Hidden bias you are willing to assume (share of the estimate)", 0.0, 1.0, 0.0, 0.05,
                         help="0 trusts the design. 0.5 assumes half the estimate is not the tariff.")

est = r["estimate"] * (1 - bias)
se = r["se"]
low = est - 1.96 * se
high = est + 1.96 * se

pct = np.exp(est) - 1
pct_low = np.exp(low) - 1
pct_high = np.exp(high) - 1

lost = -pct * sales
lost_low = -pct_high * sales
lost_high = -pct_low * sales

c1, c2, c3 = st.columns(3)
c1.metric("Change in US imports from China", str(round(100 * pct)) + "%",
          "95% CI " + str(round(100 * pct_low)) + "% to " + str(round(100 * pct_high)) + "%", delta_color="off")
c2.metric("Your US sales lost per year", "$" + str(round(lost, 1)) + " million",
          "95% CI $" + str(round(lost_low, 1)) + " to $" + str(round(lost_high, 1)) + " million", delta_color="off")
c3.metric("Decision threshold", "-20%")

if est <= r["threshold"]:
    st.success("The estimated fall is bigger than 20%: the rule says move part of production.")
else:
    st.warning("The estimated fall is smaller than 20%: the rule says stay in China.")
if high > r["threshold"] and low < r["threshold"]:
    st.info("The 95% interval includes the 20% threshold, so the data cannot rule out either decision.")

grid = np.linspace(0, 1, 41)
mid = np.exp(r["estimate"] * (1 - grid)) - 1
fig = go.Figure()
fig.add_trace(go.Scatter(x=grid, y=np.exp(r["estimate"] * (1 - grid) + 1.96 * se) - 1, mode="lines",
                         line=dict(width=0), showlegend=False))
fig.add_trace(go.Scatter(x=grid, y=np.exp(r["estimate"] * (1 - grid) - 1.96 * se) - 1, mode="lines",
                         line=dict(width=0), fill="tonexty", fillcolor="rgba(176,58,46,0.2)", name="95% CI"))
fig.add_trace(go.Scatter(x=grid, y=mid, mode="lines", line=dict(color="#b03a2e"), name="Change in imports"))
fig.add_hline(y=-0.2, line_dash="dash", line_color="grey", annotation_text="threshold -20%")
fig.add_vline(x=bias, line_dash="dot", line_color="black")
fig.update_layout(xaxis_title="Assumed hidden bias (share of the estimate)", yaxis_title="Change in imports",
                  yaxis_tickformat=".0%", template="plotly_white")
st.plotly_chart(fig)
st.caption("The app uses the estimate and standard error in results.json. It does not fit a model.")
