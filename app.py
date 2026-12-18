
import json

import numpy as np
import plotly.graph_objects as go
import streamlit as st

r = json.load(open("results.json"))
st.set_page_config(page_title="Pet tariff", layout="wide")
st.title(r["question"])
st.caption(r["design"] + ", " + r["estimand"] + ", N = " + str(r["n"]) +
           ". The app only reads results.json and does not fit a model.")

st.sidebar.header("Your scenario")
sales = st.sidebar.number_input("Your factory's US sales before the tariff (million dollars a year)",
                                min_value=0.1, value=10.0, step=1.0)
exposure = st.sidebar.slider("Your factory's exposure (1 = same as all US imports from China)", 0.0, 2.0, 1.0, 0.05,
                             help="Below 1 if your buyers are less likely to switch, above 1 if more likely.")
bias = st.sidebar.slider("Hidden bias you are willing to assume (share of the estimate)", 0.0, 1.0, 0.0, 0.05,
                         help="0 trusts the design. 0.5 assumes half the estimate is not the tariff.")
move_cost = st.sidebar.number_input("Yearly cost of moving to Vietnam (million dollars a year)",
                                    min_value=0.0, value=2.0, step=0.5)

est = r["estimate"] * (1 - bias) * exposure
se = r["se"] * exposure
low = est - 1.96 * se
high = est + 1.96 * se

pct = np.exp(est) - 1
pct_low = np.exp(low) - 1
pct_high = np.exp(high) - 1

lost = -pct * sales
lost_low = -pct_high * sales
lost_high = -pct_low * sales

c1, c2, c3 = st.columns(3)
c1.metric("Change in your US sales", str(round(100 * pct)) + "%",
          "95% CI " + str(round(100 * pct_low)) + "% to " + str(round(100 * pct_high)) + "%", delta_color="off")
c2.metric("Sales lost per year", str(round(lost, 1)) + " million dollars",
          "95% CI " + str(round(lost_low, 1)) + " to " + str(round(lost_high, 1)) + " million", delta_color="off")
c3.metric("Yearly cost of moving", str(round(move_cost, 1)) + " million dollars")

if lost > move_cost:
    st.success("At the estimate, the sales lost are bigger than the cost of moving: moving part of production pays.")
else:
    st.warning("At the estimate, the cost of moving is bigger than the sales lost: staying in China is cheaper.")
if lost_low < move_cost < lost_high:
    st.info("The 95% interval includes the cost of moving, so the data cannot rule out either decision.")
if est <= r["threshold"]:
    st.write("The estimated fall is bigger than the 20% rule set before the analysis.")
else:
    st.write("The estimated fall is smaller than the 20% rule set before the analysis.")
if exposure > 1:
    st.caption("Exposure above 1 goes beyond the average effect in the data. Treat it as an extrapolation.")

grid = np.linspace(0, 2, 81)
mid = -(np.exp(r["estimate"] * (1 - bias) * grid) - 1) * sales
upper = -(np.exp((r["estimate"] * (1 - bias) - 1.96 * r["se"]) * grid) - 1) * sales
lower = -(np.exp((r["estimate"] * (1 - bias) + 1.96 * r["se"]) * grid) - 1) * sales
fig = go.Figure()
fig.add_trace(go.Scatter(x=grid, y=upper, mode="lines", line=dict(width=0), showlegend=False))
fig.add_trace(go.Scatter(x=grid, y=lower, mode="lines", line=dict(width=0), fill="tonexty",
                         fillcolor="rgba(176,58,46,0.2)", name="95% CI"))
fig.add_trace(go.Scatter(x=grid, y=mid, mode="lines", line=dict(color="#b03a2e"), name="Sales lost per year"))
fig.add_hline(y=move_cost, line_dash="dash", line_color="grey", annotation_text="cost of moving")
fig.add_vline(x=exposure, line_dash="dot", line_color="black")
fig.update_layout(xaxis_title="Your factory's exposure", yaxis_title="Sales lost per year (million dollars)",
                  template="plotly_white")
st.plotly_chart(fig)
