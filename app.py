import pandas as pd
from dash import Dash, dcc, html, dash_table
from dash.dependencies import Input, Output
import plotly.express as px
import dash_bootstrap_components as dbc

# =========================
# LOAD DATA
# =========================

df = pd.read_csv("data/survey_data.csv")
df = df.replace(r"^\s*$", pd.NA, regex=True)

for col in df.columns:
    if col.startswith("Q") and col != "Q3_4_COMMENT":
        df[col] = pd.to_numeric(df[col], errors="coerce")

# =========================
# MAP VARIABLES
# =========================

df["Age"] = df["Q2"].map({
    1: "18–24", 2: "25–34", 3: "35–44", 4: "45–54", 5: "55+"
})

df["Gender"] = df["Q3"].map({
    1: "Male", 2: "Female"
})

df["Country"] = df["Q4"].map({
    1: "United Kingdom", 2: "Nigeria"
})

df["Education"] = df["Q5"].map({
    1: "Secondary", 2: "Diploma", 3: "Undergraduate", 4: "Postgraduate"
})

df["Internet_Use"] = df["Q6"].map({
    1: "Several times a day", 2: "Daily", 3: "Weekly", 4: "Occasionally"
})

df["Digital_Literacy"] = df["Q7"].map({
    1: "Low", 2: "Moderate", 3: "High", 4: "Very High"
})

df["Used_Digital_Health"] = df["Q8"].map({
    1: "Yes", 2: "No"
})

# =========================
# CREATE SCORES
# =========================

awareness_cols = [f"Q{i}" for i in range(9, 16)]
knowledge_cols = [f"Q{i}" for i in range(16, 20)]
compliance_cols = [f"Q{i}" for i in range(20, 27)]
trust_cols = [f"Q{i}" for i in range(27, 32)]

df["Awareness_Score"] = df[awareness_cols].mean(axis=1)
df["Compliance_Score"] = df[compliance_cols].mean(axis=1)
df["Trust_Score"] = df[trust_cols].mean(axis=1)

df["Knowledge_Score"] = (
    (df["Q16"] == 1).astype(int) +
    (df["Q17"] == 2).astype(int) +
    (df["Q18"] == 1).astype(int) +
    (df["Q19"] == 2).astype(int)
)

# remove rows with missing key scores
df = df.dropna(subset=["Awareness_Score", "Compliance_Score", "Trust_Score", "Knowledge_Score"])

# =========================
# APP
# =========================

app = Dash(__name__, external_stylesheets=[dbc.themes.FLATLY])
server = app.server

# =========================
# LAYOUT
# =========================

app.layout = dbc.Container([

    html.Br(),

    html.H1(
        "Data Protection Awareness Dashboard (DPAD)",
        className="text-center text-primary fw-bold"
    ),

    html.P(
        "An interactive dashboard for visualising GDPR/NDPR awareness, behavioural compliance, objective knowledge, and digital health trust.",
        className="text-center fs-5"
    ),

    html.Hr(),

    dbc.Row([
        dbc.Col([
            html.Label("Filter by Country"),
            dcc.Dropdown(
                id="country_filter",
                options=[{"label": "All", "value": "All"}] +
                        [{"label": c, "value": c} for c in sorted(df["Country"].dropna().unique())],
                value="All",
                clearable=False
            )
        ], width=4),

        dbc.Col([
            html.Label("Filter by Gender"),
            dcc.Dropdown(
                id="gender_filter",
                options=[{"label": "All", "value": "All"}] +
                        [{"label": g, "value": g} for g in sorted(df["Gender"].dropna().unique())],
                value="All",
                clearable=False
            )
        ], width=4),

        dbc.Col([
            html.Label("Filter by Digital Health Use"),
            dcc.Dropdown(
                id="health_filter",
                options=[{"label": "All", "value": "All"}] +
                        [{"label": h, "value": h} for h in sorted(df["Used_Digital_Health"].dropna().unique())],
                value="All",
                clearable=False
            )
        ], width=4),
    ], className="mb-4"),

    dbc.Row(id="kpi_cards", className="mb-4"),

    dbc.Row([
        dbc.Col(dcc.Graph(id="country_chart"), width=6),
        dbc.Col(dcc.Graph(id="gender_chart"), width=6),
    ]),

    dbc.Row([
        dbc.Col(dcc.Graph(id="awareness_chart"), width=6),
        dbc.Col(dcc.Graph(id="compliance_chart"), width=6),
    ]),

    dbc.Row([
        dbc.Col(dcc.Graph(id="knowledge_chart"), width=6),
        dbc.Col(dcc.Graph(id="trust_chart"), width=6),
    ]),

    dbc.Row([
        dbc.Col(dcc.Graph(id="scatter_chart"), width=12),
    ]),

    html.Hr(),

    html.H3("Key Dashboard Insights", className="text-primary"),

    html.Div(id="insight_text", className="fs-5 mb-4"),

    html.H3("Filtered Dataset Preview", className="text-primary"),

    dash_table.DataTable(
        id="data_table",
        page_size=10,
        style_table={"overflowX": "auto"},
        style_cell={"textAlign": "left", "padding": "8px"},
        style_header={"fontWeight": "bold", "backgroundColor": "#e9ecef"}
    ),

    html.Br()

], fluid=True)

# =========================
# CALLBACKS
# =========================

@app.callback(
    Output("kpi_cards", "children"),
    Output("country_chart", "figure"),
    Output("gender_chart", "figure"),
    Output("awareness_chart", "figure"),
    Output("compliance_chart", "figure"),
    Output("knowledge_chart", "figure"),
    Output("trust_chart", "figure"),
    Output("scatter_chart", "figure"),
    Output("insight_text", "children"),
    Output("data_table", "data"),
    Input("country_filter", "value"),
    Input("gender_filter", "value"),
    Input("health_filter", "value")
)
def update_dashboard(country, gender, health_use):

    filtered = df.copy()

    if country != "All":
        filtered = filtered[filtered["Country"] == country]

    if gender != "All":
        filtered = filtered[filtered["Gender"] == gender]

    if health_use != "All":
        filtered = filtered[filtered["Used_Digital_Health"] == health_use]

    total = len(filtered)
    avg_awareness = round(filtered["Awareness_Score"].mean(), 2)
    avg_compliance = round(filtered["Compliance_Score"].mean(), 2)
    avg_knowledge = round(filtered["Knowledge_Score"].mean(), 2)
    avg_trust = round(filtered["Trust_Score"].mean(), 2)

    cards = [
        dbc.Col(dbc.Card(dbc.CardBody([
            html.H5("Respondents"),
            html.H2(total)
        ]), color="primary", inverse=True), width=3),

        dbc.Col(dbc.Card(dbc.CardBody([
            html.H5("Avg Awareness"),
            html.H2(avg_awareness)
        ]), color="success", inverse=True), width=3),

        dbc.Col(dbc.Card(dbc.CardBody([
            html.H5("Avg Compliance"),
            html.H2(avg_compliance)
        ]), color="warning", inverse=True), width=3),

        dbc.Col(dbc.Card(dbc.CardBody([
            html.H5("Avg Trust"),
            html.H2(avg_trust)
        ]), color="danger", inverse=True), width=3),
    ]

    country_fig = px.pie(
        filtered,
        names="Country",
        title="Country Distribution"
    )

    gender_fig = px.histogram(
        filtered,
        x="Gender",
        title="Gender Distribution",
        text_auto=True
    )

    awareness_fig = px.histogram(
        filtered,
        x="Awareness_Score",
        nbins=10,
        title="Perceived Awareness Score Distribution"
    )

    compliance_fig = px.histogram(
        filtered,
        x="Compliance_Score",
        nbins=10,
        title="Behavioural Compliance Score Distribution"
    )

    knowledge_fig = px.histogram(
        filtered,
        x="Knowledge_Score",
        nbins=5,
        title="Objective Knowledge Score Distribution"
    )

    trust_fig = px.box(
        filtered,
        x="Country",
        y="Trust_Score",
        title="Digital Health Trust by Country"
    )

    scatter_fig = px.scatter(
        filtered,
        x="Awareness_Score",
        y="Compliance_Score",
        color="Country",
        trendline="ols",
        title="Relationship between Awareness and Behavioural Compliance"
    )

    insight = html.Div([
        html.P(f"The filtered dataset contains {total} respondents."),
        html.P(f"The average perceived awareness score is {avg_awareness}, while the average compliance score is {avg_compliance}."),
        html.P(f"The average objective knowledge score is {avg_knowledge} out of 4, suggesting a distinction between perceived awareness and factual knowledge."),
        html.P(f"The average digital health trust score is {avg_trust}, indicating the role of perceived data protection in shaping confidence in digital health systems.")
    ])

    table_data = filtered[[
        "Age", "Gender", "Country", "Education", "Digital_Literacy",
        "Used_Digital_Health", "Awareness_Score", "Knowledge_Score",
        "Compliance_Score", "Trust_Score"
    ]].round(2).to_dict("records")

    return (
        cards, country_fig, gender_fig, awareness_fig, compliance_fig,
        knowledge_fig, trust_fig, scatter_fig, insight, table_data
    )

# =========================
# RUN
# =========================

if __name__ == "__main__":
    app.run(debug=True)