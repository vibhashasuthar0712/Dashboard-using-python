# =========================
# IMPORTS
# =========================
import pandas as pd
import streamlit as st
import plotly.express as px # type: ignore
import warnings
warnings.filterwarnings("ignore")

# =========================
# PAGE CONFIG
# =========================
st.set_page_config(
    page_title="IPL Dashboard",
    page_icon="🏏",
    layout="wide"
)

# =========================
# CLEAN UI THEME
# =========================
st.markdown("""
<style>
.stApp {
    background-color: #F8FAFC;
}
h1, h2, h3 {
    color: #0F172A;
    font-weight: 600;
}
[data-testid="metric-container"] {
    background-color: white;
    border-radius: 12px;
    padding: 18px;
    border-left: 6px solid #1D4ED8;
    box-shadow: 0 4px 12px rgba(0,0,0,0.05);
}
.stPlotlyChart {
    background-color: white;
    border-radius: 12px;
    padding: 10px;
    box-shadow: 0 4px 12px rgba(0,0,0,0.05);
}
.css-1d391kg {
    background-color: #FFFFFF;
}
</style>
""", unsafe_allow_html=True)

# =========================
# TITLE
# =========================
st.title("🏏 IPL Match Analysis Dashboard")
st.caption("Clean • Interactive • Recruiter-Ready")

# =========================
# LOAD DATA
# =========================
file = st.file_uploader("Upload IPL match-level CSV", type=["csv"])
if file is None:
    st.stop()

df = pd.read_csv(file, encoding="ISO-8859-1")

# =========================
# SIDEBAR FILTERS
# =========================
st.sidebar.header("Filters")

teams_all = sorted(set(df["team1"]).union(df["team2"]))
teams = st.sidebar.multiselect("Teams", teams_all, default=teams_all)

venues = st.sidebar.multiselect(
    "Venues",
    sorted(df["venue"].unique()),
    default=sorted(df["venue"].unique())
)

stages = st.sidebar.multiselect(
    "Stage",
    df["stage"].unique(),
    default=df["stage"].unique()
)

# =========================
# FILTER DATA
# =========================
df_f = df[
    (df["team1"].isin(teams) | df["team2"].isin(teams)) &
    (df["venue"].isin(venues)) &
    (df["stage"].isin(stages))
]

# =========================
# DOWNLOAD
# =========================
st.sidebar.download_button(
    "Download Filtered CSV",
    df_f.to_csv(index=False),
    "ipl_filtered_data.csv",
    "text/csv"
)

# =========================
# TABS
# =========================
overview, teams_tab, players_tab, venues_tab = st.tabs(
    ["Overview", "Teams", "Players", "Venues"]
)

# =========================
# OVERVIEW TAB
# =========================
with overview:
    st.subheader("Tournament Overview")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Matches", df_f.shape[0])
    c2.metric("Venues", df_f["venue"].nunique())
    c3.metric("Highest Score", df_f["highscore"].max())
    c4.metric("Biggest Margin", df_f["margin"].max())

    st.markdown("### Key Insights")
    st.write(
        f"""
        • **{df_f.shape[0]} matches** played across **{df_f['venue'].nunique()} venues**  
        • Highest individual score: **{df_f['highscore'].max()} runs**  
        • Largest winning margin: **{df_f['margin'].max()}**
        """
    )

# =========================
# TEAMS TAB
# =========================
with teams_tab:
    st.subheader("Team Performance")

    team_wins = df_f["match_winner"].value_counts().reset_index()
    team_wins.columns = ["Team", "Wins"]

    fig = px.bar(
        team_wins,
        x="Team",
        y="Wins",
        color="Wins",
        color_continuous_scale="Blues",
        title="Matches Won by Teams"
    )
    st.plotly_chart(fig, use_container_width=True)

# =========================
# PLAYERS TAB
# =========================
with players_tab:
    st.subheader("Top Performers")

    pom = df_f["player_of_the_match"].value_counts().head(10).reset_index()
    pom.columns = ["Player", "Awards"]

    fig = px.bar(
        pom,
        x="Player",
        y="Awards",
        color="Awards",
        color_continuous_scale="Blues",
        title="Top 10 Player of the Match"
    )
    st.plotly_chart(fig, use_container_width=True)

    st.info(
        f"{pom.iloc[0,0]} stands out as the most impactful player based on Player of the Match awards."
    )

# =========================
# VENUES TAB
# =========================
with venues_tab:
    st.subheader("Venue Distribution")

    venue_df = df_f["venue"].value_counts().reset_index()
    venue_df.columns = ["Venue", "Matches"]

    fig = px.bar(
        venue_df,
        x="Venue",
        y="Matches",
        color="Matches",
        color_continuous_scale="Blues",
        title="Matches per Venue"
    )
    st.plotly_chart(fig, use_container_width=True)

# =========================
# DATA TABLE
# =========================
st.subheader("Match-Level Data")
st.dataframe(df_f, use_container_width=True)
