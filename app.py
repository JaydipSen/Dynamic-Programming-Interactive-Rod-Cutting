"""
Interactive Rod Cutting Problem — Dynamic Programming Laboratory
Based on the classical rod-cutting example in Introduction to Algorithms (CLRS).
Run: streamlit run app.py
"""
from __future__ import annotations

import time
from functools import lru_cache
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="Rod Cutting | Dynamic Programming Laboratory",
    page_icon="🪵",
    layout="wide",
    initial_sidebar_state="expanded",
)

CLRS_PRICES = {1: 1, 2: 5, 3: 8, 4: 9, 5: 10, 6: 17, 7: 17, 8: 20, 9: 24, 10: 30}

st.markdown("""
<style>
.main .block-container {padding-top: 1.4rem; padding-bottom: 3rem;}
.metric-card {border:1px solid rgba(128,128,128,.25); border-radius:12px; padding:14px;}
.small-note {font-size:.88rem; opacity:.8;}
div[data-testid="stMetric"] {background:rgba(128,128,128,.07); padding:12px; border-radius:10px;}
</style>
""", unsafe_allow_html=True)

def solve_bottom_up(prices: Dict[int, int], n: int):
    """Return revenue, first-cut, and all candidate values for each state."""
    r = [0] * (n + 1)
    first = [0] * (n + 1)
    candidates = {0: []}
    for j in range(1, n + 1):
        best = float("-inf")
        row = []
        for i in range(1, j + 1):
            value = prices[i] + r[j - i]
            row.append({"rod_length": j, "first_cut": i, "price": prices[i],
                        "remainder_revenue": r[j-i], "candidate_revenue": value})
            if value > best:
                best, first[j] = value, i
        r[j] = int(best)
        candidates[j] = row
    return r, first, candidates

def reconstruct(first: List[int], n: int):
    cuts = []
    remaining = n
    while remaining > 0:
        cut = first[remaining]
        if cut <= 0:
            break
        cuts.append(cut)
        remaining -= cut
    return cuts

def solve_memo(prices: Dict[int, int], n: int):
    calls = {"count": 0}
    cache = {}
    def rec(length):
        calls["count"] += 1
        if length == 0:
            return 0
        if length in cache:
            return cache[length]
        best = max(prices[i] + rec(length-i) for i in range(1, length+1))
        cache[length] = best
        return best
    start = time.perf_counter()
    result = rec(n)
    elapsed = time.perf_counter() - start
    return result, calls["count"], cache, elapsed

def solve_naive(prices: Dict[int, int], n: int, call_limit=250_000):
    calls = {"count": 0, "truncated": False}
    def rec(length):
        calls["count"] += 1
        if calls["count"] > call_limit:
            calls["truncated"] = True
            return 0
        if length == 0:
            return 0
        return max(prices[i] + rec(length-i) for i in range(1, length+1))
    start = time.perf_counter()
    result = rec(n)
    elapsed = time.perf_counter() - start
    return result, calls["count"], elapsed, calls["truncated"]

def dp_table(r, first, n):
    rows = []
    for j in range(n + 1):
        rows.append({
            "Length n": j,
            "Optimal revenue r[n]": r[j],
            "First cut s[n]": first[j] if j else "—",
            "Optimal pieces": " + ".join(map(str, reconstruct(first, j))) if j else "—",
        })
    return pd.DataFrame(rows)

def build_recurrence_trace(candidates, length):
    return pd.DataFrame(candidates.get(length, []))

st.title("🪵 Interactive Rod-Cutting Problem")
st.caption("A Dynamic Programming Laboratory | Classical CLRS example with interactive experiments")
st.markdown("""
The objective is to divide a rod of integer length into pieces so that the sum of their
selling prices is maximized. The application demonstrates recursive decomposition,
top-down memoization, and bottom-up tabulation.
""")

with st.sidebar:
    st.header("⚙️ Problem configuration")
    max_supported = st.slider("Maximum rod length", 5, 20, 10, 1)
    rod_length = st.slider("Rod length to optimize", 1, max_supported, 4, 1)
    price_mode = st.radio("Price data", ["Classical CLRS table", "Customize prices", "Generate random prices"])
    if price_mode == "Classical CLRS table":
        prices = {i: CLRS_PRICES.get(i, max(1, 2*i)) for i in range(1, max_supported+1)}
    elif price_mode == "Customize prices":
        st.caption("Enter a selling price for every available piece length.")
        prices = {}
        cols = st.columns(2)
        for i in range(1, max_supported+1):
            with cols[(i-1) % 2]:
                default = CLRS_PRICES.get(i, max(1, 2*i))
                prices[i] = st.number_input(f"Price for length {i}", min_value=0, max_value=10000,
                                            value=int(default), step=1, key=f"price_{i}")
    else:
        seed = st.number_input("Random seed", min_value=0, max_value=999999, value=42, step=1)
        rng = np.random.default_rng(int(seed))
        prices = {i: int(rng.integers(1, 4*i+2)) for i in range(1, max_supported+1)}
        st.caption("Generated prices are reproducible for the selected seed.")

    st.divider()
    st.markdown("**Display settings**")
    show_candidate_table = st.checkbox("Show candidate decisions", True)
    show_algorithm_code = st.checkbox("Show pseudocode", False)

r, first, candidates = solve_bottom_up(prices, max_supported)
cuts = reconstruct(first, rod_length)
optimal = r[rod_length]
pieces_text = " + ".join(map(str, cuts)) if cuts else "—"

m1, m2, m3, m4 = st.columns(4)
m1.metric("Rod length", f"{rod_length} units")
m2.metric("Maximum revenue", f"{optimal}")
m3.metric("Number of pieces", len(cuts))
m4.metric("Cut pattern", pieces_text)

tabs = st.tabs([
    "🏁 Overview", "🧮 DP table", "🔍 Step-by-step", "🌳 Recursion & memoization",
    "📊 Visual analytics", "⚖️ Algorithm comparison", "🎓 Learn & practice"
])

with tabs[0]:
    st.subheader("Problem statement")
    st.write("Given a rod of length **n** and prices **pᵢ** for pieces of length **i**, choose a cutting strategy that maximizes total revenue.")
    st.latex(r"r_0 = 0, \qquad r_n = \max_{1 \leq i \leq n}\{p_i + r_{n-i}\}")
    left, right = st.columns([1.1, 1])
    with left:
        st.markdown("**Current optimal cutting plan**")
        if cuts:
            fig = go.Figure()
            palette = px.colors.qualitative.Set2
            start_pos = 0
            for idx, piece in enumerate(cuts):
                fig.add_trace(go.Bar(
                    x=[piece], y=[1], base=[0], orientation="h",
                    name=f"Piece {idx+1}: length {piece}",
                    marker_color=palette[idx % len(palette)],
                    text=[f"{piece}  |  price {prices[piece]}"], textposition="inside",
                    hovertemplate=f"Piece length: {piece}<br>Selling price: {prices[piece]}<extra></extra>"
                ))
            fig.update_layout(barmode="stack", height=180, xaxis_title="Rod length units",
                              yaxis=dict(showticklabels=False, range=[0, 1.5]),
                              showlegend=True, margin=dict(l=10,r=10,t=20,b=40))
            st.plotly_chart(fig, use_container_width=True)
            detail = pd.DataFrame([{"Piece": i+1, "Length": c, "Price": prices[c]} for i,c in enumerate(cuts)])
            st.dataframe(detail, use_container_width=True, hide_index=True)
        else:
            st.info("No pieces selected.")
    with right:
        st.markdown("**Available piece prices**")
        price_df = pd.DataFrame({"Piece length": list(prices), "Selling price": list(prices.values())})
        fig = px.bar(price_df, x="Piece length", y="Selling price", text="Selling price",
                     title="Price list", color="Selling price", color_continuous_scale="Blues")
        fig.update_layout(height=330, coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)
    st.success(f"Optimal revenue for length {rod_length} is **{optimal}** using pieces: **{pieces_text}**.")
    st.markdown("**Interpretation:** the first cut is the decision at the current state. The remaining subproblem is solved optimally, which is the optimal-substructure property.")

with tabs[1]:
    st.subheader("Bottom-up dynamic programming table")
    st.write("Each row represents a rod length. The algorithm computes shorter lengths first and reuses their optimal revenues.")
    table = dp_table(r, first, max_supported)
    st.dataframe(table, use_container_width=True, hide_index=True)
    heat = pd.DataFrame([r], index=["Optimal revenue"], columns=[str(i) for i in range(max_supported+1)])
    fig = px.imshow(heat, text_auto=True, aspect="auto", color_continuous_scale="YlGnBu",
                    labels=dict(x="Rod length", y="", color="Revenue"), title="Revenue-state heatmap")
    st.plotly_chart(fig, use_container_width=True)
    st.download_button("⬇️ Download DP results (CSV)", table.to_csv(index=False).encode("utf-8"),
                       file_name="rod_cutting_dp_results.csv", mime="text/csv")

with tabs[2]:
    st.subheader("Step-by-step evaluation")
    selected_state = st.slider("Choose a state (rod length)", 1, max_supported, rod_length, key="trace_state")
    st.latex(r"r_j = \max_{1 \leq i \leq j}(p_i + r_{j-i})")
    trace = build_recurrence_trace(candidates, selected_state)
    st.write(f"For state **j = {selected_state}**, evaluate each possible first cut:")
    st.dataframe(trace, use_container_width=True, hide_index=True)
    if not trace.empty:
        winner = trace.loc[trace["candidate_revenue"].idxmax()]
        st.success(f"Best first cut = {int(winner['first_cut'])}; candidate revenue = {int(winner['candidate_revenue'])}.")
        fig = px.bar(trace, x="first_cut", y="candidate_revenue", text="candidate_revenue",
                     labels={"first_cut":"First cut length","candidate_revenue":"Candidate revenue"},
                     title=f"Candidate revenue for state j={selected_state}", color="candidate_revenue",
                     color_continuous_scale="Viridis")
        fig.add_hline(y=r[selected_state], line_dash="dash", annotation_text="Optimal revenue")
        st.plotly_chart(fig, use_container_width=True)
    st.markdown("**State dependency:**")
    dependencies = [f"r[{selected_state}] considers p[{i}] + r[{selected_state-i}]" for i in range(1, selected_state+1)]
    for line in dependencies:
        st.write("• " + line)

with tabs[3]:
    st.subheader("Top-down memoization and recursive decomposition")
    memo_value, memo_calls, cache, memo_time = solve_memo(prices, rod_length)
    naive_n = min(rod_length, 18)
    naive_value, naive_calls, naive_time, truncated = solve_naive(prices, naive_n)
    c1,c2,c3 = st.columns(3)
    c1.metric("Memoized result", memo_value)
    c2.metric("Memoized function calls", memo_calls)
    c3.metric("Distinct cached states", len(cache))
    st.write("Memoization solves a state once, stores the answer, and reuses it when the same state is encountered again.")
    cache_df = pd.DataFrame([{"State (length)": k, "Cached optimal revenue": v} for k,v in sorted(cache.items())])
    if not cache_df.empty:
        st.dataframe(cache_df, use_container_width=True, hide_index=True)
    st.markdown("**Conceptual recursion tree (first-cut branches)**")
    st.caption("The full naive recursion tree grows rapidly. This compact dependency view shows the subproblem states considered at the selected root.")
    nodes = [f"r[{rod_length}]"] + [f"r[{rod_length-i}]" for i in range(1,rod_length+1)]
    edge_x, edge_y = [], []
    for idx in range(1, len(nodes)):
        edge_x += [0, 1, None]
        edge_y += [0, -idx, None]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=edge_x, y=edge_y, mode="lines", line=dict(color="#9aa0a6", width=1), hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=[0]+[1]*(len(nodes)-1), y=[0]+[-i for i in range(1,len(nodes))],
                             mode="markers+text", text=nodes, textposition="middle right",
                             marker=dict(size=18, color=["#1f77b4"]+["#2ca02c"]*(len(nodes)-1)),
                             hovertext=nodes, hoverinfo="text"))
    fig.update_layout(height=max(300, 45*len(nodes)), showlegend=False, xaxis=dict(visible=False),
                      yaxis=dict(visible=False), margin=dict(l=10,r=80,t=10,b=10))
    st.plotly_chart(fig, use_container_width=True)
    if show_algorithm_code:
        st.code("""MEMOIZED-CUT-ROD(p, n):
    create array r[0..n], initialize r with -infinity
    r[0] = 0
    return MEMOIZED-CUT-ROD-AUX(p, n, r)

AUX(p, n, r):
    if r[n] >= 0: return r[n]
    q = -infinity
    for i = 1 to n:
        q = max(q, p[i] + AUX(p, n-i, r))
    r[n] = q
    return q""", language="text")

with tabs[4]:
    st.subheader("Visual analytics")
    lengths = list(range(max_supported+1))
    revenue_df = pd.DataFrame({"Rod length": lengths, "Optimal revenue": r})
    fig = px.line(revenue_df, x="Rod length", y="Optimal revenue", markers=True,
                  title="Optimal revenue as rod length increases")
    fig.update_traces(line=dict(width=3))
    st.plotly_chart(fig, use_container_width=True)
    a,b = st.columns(2)
    with a:
        fig = px.bar(revenue_df[revenue_df["Rod length"]>0], x="Rod length", y="Optimal revenue",
                     title="Optimal revenue by rod length", text="Optimal revenue")
        st.plotly_chart(fig, use_container_width=True)
    with b:
        utilization = pd.DataFrame({"Rod length": lengths[1:], "Revenue per unit": [r[i]/i for i in lengths[1:]]})
        fig = px.area(utilization, x="Rod length", y="Revenue per unit",
                      title="Revenue per unit of original rod")
        st.plotly_chart(fig, use_container_width=True)
    first_df = pd.DataFrame({"Rod length": lengths[1:], "Optimal first cut": [first[i] for i in lengths[1:]]})
    fig = px.scatter(first_df, x="Rod length", y="Optimal first cut", size="Optimal first cut",
                     title="Optimal first-cut decision by state", hover_data=["Rod length"])
    st.plotly_chart(fig, use_container_width=True)
    st.markdown("**Marginal revenue:**")
    marginal = [None] + [r[i]-r[i-1] for i in range(1,max_supported+1)]
    marginal_df = pd.DataFrame({"Length": lengths, "Increase in optimal revenue": marginal})
    st.dataframe(marginal_df, use_container_width=True, hide_index=True)

with tabs[5]:
    st.subheader("Algorithm comparison")
    st.write("The three approaches produce the same optimum (when the naive run completes), but differ in repeated work.")
    comp_rows = []
    # Time each method more than once only at modest sizes; timing is illustrative, not a benchmark.
    for n in range(1, min(max_supported, 15)+1):
        t0 = time.perf_counter()
        _ = solve_bottom_up(prices, n)
        bottom_elapsed = time.perf_counter()-t0
        mv, mc, _, mt = solve_memo(prices, n)
        nv, nc, nt, cut = solve_naive(prices, n, call_limit=100000)
        comp_rows.append({"Rod length": n, "Bottom-up result": r[n],
                          "Memoized result": mv, "Naive result": "limit reached" if cut else nv,
                          "Naive calls": nc, "Memoized calls": mc,
                          "Bottom-up time (ms)": bottom_elapsed*1000,
                          "Memoized time (ms)": mt*1000,
                          "Naive time (ms)": nt*1000})
    comp_df = pd.DataFrame(comp_rows)
    st.dataframe(comp_df, use_container_width=True, hide_index=True)
    chart_df = comp_df.melt(id_vars="Rod length",
                            value_vars=["Bottom-up time (ms)","Memoized time (ms)","Naive time (ms)"],
                            var_name="Algorithm", value_name="Measured time (ms)")
    fig = px.line(chart_df, x="Rod length", y="Measured time (ms)", color="Algorithm",
                  markers=True, title="Observed execution time (machine-dependent)")
    st.plotly_chart(fig, use_container_width=True)
    calls_df = comp_df.melt(id_vars="Rod length", value_vars=["Naive calls","Memoized calls"],
                            var_name="Algorithm", value_name="Function calls")
    fig = px.line(calls_df, x="Rod length", y="Function calls", color="Algorithm",
                  markers=True, title="Function-call growth")
    st.plotly_chart(fig, use_container_width=True)
    st.info("Timing measurements are affected by hardware, Python version, Streamlit overhead, and system load. Use call counts and asymptotic analysis for more reliable algorithmic comparison.")
    st.markdown("""
    | Method | Time complexity | Auxiliary space |
    |---|---:|---:|
    | Naive recursion | Exponential, Θ(2ⁿ) is a common upper-bound description | Θ(n) recursion stack |
    | Top-down memoization | Θ(n²) | Θ(n) cache + stack |
    | Bottom-up tabulation | Θ(n²) | Θ(n) DP and decision arrays |
    """)

with tabs[6]:
    st.subheader("Learning notes")
    with st.expander("1. Why is dynamic programming applicable?"):
        st.write("The problem has optimal substructure: an optimal solution for length n uses an optimal solution for the remaining length n−i after choosing its first piece i. It also has overlapping subproblems because many cutting choices ask for the same remaining lengths.")
    with st.expander("2. What is the difference between memoization and tabulation?"):
        st.write("Memoization is top-down: solve a requested state recursively and cache it. Tabulation is bottom-up: solve states in increasing order of length so all dependencies are already available.")
    with st.expander("3. What do the revenue and first-cut arrays mean?"):
        st.write("r[j] stores the best revenue for length j. first[j] stores one optimal first piece length; repeatedly following first[remaining] reconstructs an optimal cutting plan.")
    with st.expander("4. Complexity derivation"):
        st.write("For each length j, the bottom-up algorithm tries j possible first cuts. Total work is 1+2+...+n = n(n+1)/2 = Θ(n²), with Θ(n) storage.")
    st.markdown("**Quick knowledge check**")
    q1 = st.radio("Which array stores the optimal revenue for every subproblem?", ["p", "r", "s", "calls"], index=None)
    q2 = st.radio("What is the time complexity of bottom-up rod cutting?", ["Θ(n)", "Θ(n log n)", "Θ(n²)", "Θ(2ⁿ)"], index=None)
    q3 = st.radio("What does first[j] record?", ["The price of length j", "The first piece length in an optimal solution", "The number of recursive calls", "The remaining rod length"], index=None)
    if st.button("Check answers"):
        score = sum([q1=="r", q2=="Θ(n²)", q3=="The first piece length in an optimal solution"])
        st.metric("Your score", f"{score}/3")
        if score == 3:
            st.success("Excellent! You understand the core DP formulation.")
        else:
            st.warning("Review the learning notes and try again.")

st.divider()
st.markdown("""
**Reference:** Thomas H. Cormen, Charles E. Leiserson, Ronald L. Rivest, and Clifford Stein,
*Introduction to Algorithms*, chapter on Dynamic Programming, section on the rod-cutting problem.
The default price list is the standard introductory CLRS example. This educational implementation is an independent companion and is not affiliated with the authors or publisher.
""")
