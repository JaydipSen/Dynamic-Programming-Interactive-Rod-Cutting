# Interactive Rod-Cutting Problem: A Dynamic Programming Laboratory

An interactive Streamlit application for exploring the classical rod-cutting problem presented in *Introduction to Algorithms* (CLRS), by Cormen, Leiserson, Rivest, and Stein.

## Features

- Classical CLRS price table as the default dataset
- Custom price entry and reproducible random price generation
- Adjustable rod length and supported problem size
- Optimal revenue and reconstructed cutting plan
- Bottom-up DP table and revenue heatmap
- Candidate first-cut decisions for any selected state
- Top-down memoization and cached-state inspection
- Conceptual recursive dependency visualization
- Revenue, revenue-per-unit, marginal-revenue, and first-cut charts
- Naive recursion, memoization, and tabulation comparison
- Execution-time and function-call visualizations
- Downloadable DP result table (CSV)
- Learning notes and a short knowledge check

## Project structure

```text
Interactive-Rod-Cutting-Dynamic-Programming/
├── app.py
├── requirements.txt
├── README.md
├── DP_Project_Documentation.docx
├── GitHub_Description.txt
└── GitHub_Topics.txt
```

## Run locally

Python 3.9 or later is recommended.

```bash
git clone https://github.com/<your-username>/Interactive-Rod-Cutting-Dynamic-Programming.git
cd Interactive-Rod-Cutting-Dynamic-Programming
python -m venv .venv
```

Activate the environment:

**Windows**
```bash
.venv\Scripts\activate
```

**macOS / Linux**
```bash
source .venv/bin/activate
```

Install packages and launch:

```bash
pip install -r requirements.txt
streamlit run app.py
```

Streamlit will print a local URL (usually `http://localhost:8501`) in the terminal.

## Rod-cutting formulation

Let `p[i]` be the price of a piece of length `i`, and let `r[n]` be the maximum revenue from a rod of length `n`.

- Base case: `r[0] = 0`
- Recurrence: `r[n] = max(p[i] + r[n-i])` for `1 <= i <= n`

The bottom-up algorithm evaluates lengths from 1 through n. For each length j, it checks j possible first cuts, so the total number of candidate evaluations is:

`1 + 2 + ... + n = n(n+1)/2 = Θ(n²)`

The revenue array and first-cut array each use Θ(n) space.

## Using the application

1. Choose the maximum rod length in the sidebar.
2. Select the classical CLRS data, enter custom prices, or generate prices from a seed.
3. Select the rod length to optimize.
4. Explore the Overview tab for the best revenue and cutting plan.
5. Use DP table and Step-by-step to inspect states and candidate decisions.
6. Inspect memoized states and the conceptual dependency tree.
7. Compare algorithms and explore the charts.
8. Download the computed DP table as CSV.

## Notes on interpretation

- The naive recursive implementation is intentionally limited to a finite call budget so that large inputs do not freeze the app.
- Runtime measurements are illustrative and depend on the machine, Python version, and current system load. They should not be treated as formal benchmarks.
- For equal-revenue alternatives, the implementation retains the first maximizing cut encountered (smallest first-cut length).
- The classical CLRS price table is provided as a teaching example. Users can change all prices and explore how the optimal policy changes.

## Deployment on Streamlit Community Cloud

1. Push the repository to GitHub.
2. Sign in to Streamlit Community Cloud.
3. Select **Create app** and choose the repository, branch, and `app.py`.
4. Deploy. Streamlit installs dependencies from `requirements.txt`.

## Suggested repository description

Interactive Streamlit laboratory for the classical CLRS rod-cutting problem, featuring dynamic programming tables, recursion, memoization, optimal-cut reconstruction, visual analytics, and algorithm comparisons.

## Suggested GitHub topics

`dynamic-programming`, `rod-cutting`, `algorithms`, `streamlit`, `python`, `algorithm-visualization`, `computer-science-education`, `memoization`, `optimization`, `clrs`

## Reference

Cormen, T. H., Leiserson, C. E., Rivest, R. L., & Stein, C. (2009). *Introduction to Algorithms* (3rd ed.). MIT Press. See the dynamic programming chapter and rod-cutting discussion. Check the edition used in your course, as section and page numbering differ across editions.

## Disclaimer

This is an independent educational implementation. It is not affiliated with, endorsed by, or a reproduction of the CLRS textbook. The application uses the familiar example data and explains the underlying algorithm in original wording.
