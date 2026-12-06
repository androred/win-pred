import sys
import os

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import streamlit as st

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from style import (
    base_css, style_fig, ACCENT, ACCENT_MUTED, GOOD, NEUTRAL, CRITICAL,
    INK_PRIMARY, INK_SECONDARY, SURFACE, SURFACE_BORDER, DIVERGING,
)

st.markdown(base_css(), unsafe_allow_html=True)

st.markdown(
    """
    <div class="page-header">
        <h1>Dashboard Insight</h1>
        <p>Analisis data historis pertandingan World Cup: hasil, tim terkuat, tren gol, home advantage, dan GDP vs performa</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Load data
# ---------------------------------------------------------------------------
@st.cache_data
def load_data():
    df = pd.read_csv("data/processed/wc_clean.csv", parse_dates=["date"])
    win_rate = pd.read_csv("data/processed/win_rate_per_team.csv")

    name_mapping = {
        "Ivory Coast": "Cote d'Ivoire",
        "South Korea": "Korea, Rep.",
        "North Korea": "Korea, Dem. People's Rep.",
        "Russia": "Russian Federation",
        "DR Congo": "Congo, Dem. Rep.",
        "Republic of Ireland": "Ireland",
        "Cape Verde": "Cabo Verde",
        "West Germany": "Germany",
        "German DR": "Germany",
        "Czechoslovakia": "Czech Republic",
        "Yugoslavia": "Serbia",
        "England": "United Kingdom",
        "Scotland": "United Kingdom",
        "Northern Ireland": "United Kingdom",
        "Wales": "United Kingdom",
    }
    win_rate["country_wb"] = win_rate["team"].replace(name_mapping)
    win_rate["country_wb"] = win_rate["country_wb"].fillna(win_rate["team"])

    gdp_raw = pd.read_csv("data/raw/gdp_per_capita.csv", skiprows=4)
    year_cols = [str(y) for y in range(2000, 2023)]
    gdp_raw["gdp_avg"] = gdp_raw[year_cols].mean(axis=1)
    gdp = gdp_raw[["Country Name", "Country Code", "gdp_avg"]].dropna(subset=["gdp_avg"])
    gdp.columns = ["country_name", "country_code", "gdp_avg"]

    merged_gdp = win_rate.merge(gdp, left_on="country_wb", right_on="country_name", how="inner")

    return df, win_rate, gdp, merged_gdp

df, win_rate, gdp, merged_gdp = load_data()

with st.expander("Lihat data mentah dan data bersih (10 baris pertama)", expanded=False):
    raw_files = {
        "results.csv": pd.read_csv("data/raw/results.csv"),
        "former_names.csv": pd.read_csv("data/raw/former_names.csv"),
        "goalscorers.csv": pd.read_csv("data/raw/goalscorers.csv"),
        "shootouts.csv": pd.read_csv("data/raw/shootouts.csv"),
        "gdp_per_capita.csv": pd.read_csv("data/raw/gdp_per_capita.csv", skiprows=4),
        "gdp_country_metadata.csv": pd.read_csv("data/raw/gdp_country_metadata.csv"),
    }

    st.caption("Data mentah")
    raw_tabs = st.tabs(list(raw_files.keys()))
    for tab, (name, raw_df) in zip(raw_tabs, raw_files.items()):
        with tab:
            st.dataframe(raw_df.head(10), use_container_width=True, height=385)

    st.caption("Data bersih")
    t_clean1, t_clean2 = st.tabs(["wc_clean.csv", "win_rate_per_team.csv"])
    with t_clean1:
        st.dataframe(df.head(10), use_container_width=True, height=385)
    with t_clean2:
        st.dataframe(win_rate.head(10), use_container_width=True, height=385)

st.write("")
kpi1, kpi2, kpi3, kpi4 = st.columns(4)
kpi1.metric("Total pertandingan", f"{len(df)}")
kpi2.metric("Total tim", f"{len(win_rate)}")
kpi3.metric("Rentang tahun", f"{df['year'].min()}–{df['year'].max()}")
kpi4.metric("Korelasi GDP vs win rate", f"{merged_gdp['gdp_avg'].corr(merged_gdp['win_rate']):.2f}")

# ---------------------------------------------------------------------------
# 1. Distribusi hasil pertandingan
# ---------------------------------------------------------------------------
st.markdown('<div class="section-title">Distribusi hasil pertandingan</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="section-sub">Dari sudut pandang tim yang disebut pertama (home) di setiap pertandingan</div>',
    unsafe_allow_html=True,
)

col1, col2 = st.columns([1, 1])

result_counts = df["result"].value_counts()
result_pct = df["result"].value_counts(normalize=True) * 100
labels_map = {"W": "Menang", "L": "Kalah", "D": "Seri"}
status_colors = {"W": GOOD, "L": CRITICAL, "D": NEUTRAL}

with col1:
    fig, ax = plt.subplots(figsize=(6, 4.3))
    ax.bar([labels_map[k] for k in result_counts.index],
           result_counts.values,
           color=[status_colors[k] for k in result_counts.index], width=0.55)
    for i, v in enumerate(result_counts.values):
        ax.text(i, v + 2, str(v), ha="center", fontweight="bold", color=INK_PRIMARY)
    ax.set_ylabel("Jumlah pertandingan")
    ax.set_title("Jumlah per hasil")
    style_fig(fig, ax)
    fig.tight_layout()
    st.pyplot(fig)

with col2:
    fig, ax = plt.subplots(figsize=(6, 4.3))
    wedges, texts, autotexts = ax.pie(
        result_pct.values, labels=[labels_map[k] for k in result_pct.index],
        colors=[status_colors[k] for k in result_pct.index], autopct="%1.1f%%", startangle=90,
        wedgeprops={"edgecolor": SURFACE, "linewidth": 2},
        textprops={"color": INK_PRIMARY},
    )
    for at in autotexts:
        at.set_color("#ffffff")
        at.set_fontweight("bold")
    ax.set_title("Persentase hasil", color=INK_PRIMARY)
    fig.patch.set_facecolor(SURFACE)
    st.pyplot(fig)

st.markdown(
    '<div class="card"><p>Tim yang disebut pertama (home) sedikit lebih sering menang, '
    'tapi data cukup seimbang antara menang, seri, dan kalah.</p></div>',
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# 2. Top win rate teams
# ---------------------------------------------------------------------------
st.markdown('<div class="section-title">Top 15 tim dengan win rate tertinggi</div>', unsafe_allow_html=True)
st.markdown('<div class="section-sub">Minimal 10 pertandingan dimainkan</div>', unsafe_allow_html=True)

home_counts = df["home_team"].value_counts()
away_counts = df["away_team"].value_counts()
total_matches = (home_counts.add(away_counts, fill_value=0)).astype(int)

win_rate_filtered = win_rate.copy()
win_rate_filtered["total_matches"] = win_rate_filtered["team"].map(total_matches)
win_rate_filtered = win_rate_filtered[win_rate_filtered["total_matches"] >= 10]
top15 = win_rate_filtered.sort_values("win_rate", ascending=False).head(15)

fig, ax = plt.subplots(figsize=(11, 6))
n = len(top15)
shades = [ACCENT if i == 0 else ACCENT_MUTED for i in range(n)]
bars = ax.barh(top15["team"][::-1], top15["win_rate"][::-1] * 100,
               color=list(reversed(shades)), height=0.6)
for bar, val in zip(bars, top15["win_rate"][::-1] * 100):
    ax.text(val + 0.6, bar.get_y() + bar.get_height() / 2, f"{val:.1f}%",
            va="center", fontweight="bold", color=INK_PRIMARY, fontsize=9)
ax.set_xlabel("Win rate (%)")
ax.set_xlim(0, 85)
style_fig(fig, ax)
fig.tight_layout()
st.pyplot(fig)

st.markdown(
    '<div class="card"><p>Brazil, Jerman, dan Argentina konsisten di puncak — negara dengan sistem '
    'pembinaan sepak bola kuat selama puluhan tahun.</p></div>',
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# 3. Tren gol per dekade + 4. Home advantage
# ---------------------------------------------------------------------------
col1, col2 = st.columns(2)

with col1:
    st.markdown('<div class="section-title">Tren gol per dekade</div>', unsafe_allow_html=True)
    df["decade"] = (df["year"] // 10 * 10).astype(str) + "s"
    df["total_goals"] = df["home_score"] + df["away_score"]
    goals_per_decade = df.groupby("decade").agg(
        avg_goals=("total_goals", "mean"),
        total_matches=("total_goals", "count"),
    ).reset_index()

    fig, ax = plt.subplots(figsize=(7, 4.4))
    ax.plot(goals_per_decade["decade"], goals_per_decade["avg_goals"],
            marker="o", linewidth=2.2, markersize=7, color=ACCENT)
    ax.fill_between(goals_per_decade["decade"], goals_per_decade["avg_goals"], alpha=0.15, color=ACCENT)
    ax.set_ylabel("Rata-rata gol per pertandingan")
    ax.set_ylim(0, 7.5)
    plt.setp(ax.get_xticklabels(), rotation=45, ha="right")
    style_fig(fig, ax)
    fig.tight_layout()
    st.pyplot(fig)

with col2:
    st.markdown('<div class="section-title">Home advantage</div>', unsafe_allow_html=True)
    home_adv = df.groupby("neutral")["result"].value_counts(normalize=True).unstack().fillna(0) * 100
    home_adv.index = ["Kandang sendiri", "Lapangan netral"]

    fig, ax = plt.subplots(figsize=(7, 4.4))
    x = range(len(home_adv.index))
    width = 0.25
    result_order = ["W", "D", "L"]
    labels_bar = ["Menang", "Seri", "Kalah"]
    for i, (colkey, label) in enumerate(zip(result_order, labels_bar)):
        if colkey in home_adv.columns:
            bars = ax.bar([xi + i * width for xi in x], home_adv[colkey],
                          width=width, label=label, color=status_colors[colkey])
            for bar in bars:
                ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.5,
                        f"{bar.get_height():.1f}%", ha="center", fontsize=8.5, color=INK_PRIMARY)
    ax.set_xticks([xi + width for xi in x])
    ax.set_xticklabels(home_adv.index)
    ax.set_ylabel("Persentase (%)")
    legend = ax.legend(frameon=False, labelcolor=INK_PRIMARY)
    ax.set_ylim(0, 60)
    style_fig(fig, ax)
    fig.tight_layout()
    st.pyplot(fig)

st.markdown(
    '<div class="card"><p>Era 1950-an paling banyak gol (sekitar 5 per pertandingan), makin ke sini makin sedikit — '
    'pertahanan modern lebih rapi. Kandang sendiri memberi sedikit keuntungan, tapi tidak dominan.</p></div>',
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# 5. GDP vs win rate
# ---------------------------------------------------------------------------
st.markdown('<div class="section-title">GDP per capita vs win rate</div>', unsafe_allow_html=True)

correlation_gdp = merged_gdp["gdp_avg"].corr(merged_gdp["win_rate"])

fig, ax = plt.subplots(figsize=(13, 8))
ax.scatter(merged_gdp["gdp_avg"] / 1000, merged_gdp["win_rate"] * 100,
           alpha=0.85, s=90, color=ACCENT, edgecolors=SURFACE, linewidth=0.6)
for _, row in merged_gdp.iterrows():
    ax.annotate(row["team"], xy=(row["gdp_avg"] / 1000, row["win_rate"] * 100),
                xytext=(5, 4), textcoords="offset points", fontsize=8, color=INK_SECONDARY, alpha=0.9)
z = np.polyfit(merged_gdp["gdp_avg"], merged_gdp["win_rate"] * 100, 1)
p = np.poly1d(z)
x_line = np.linspace(merged_gdp["gdp_avg"].min(), merged_gdp["gdp_avg"].max(), 100)
ax.plot(x_line / 1000, p(x_line), "--", color=CRITICAL, linewidth=2, alpha=0.85,
        label=f"Garis tren (korelasi: {correlation_gdp:.2f})")
ax.set_xlabel("GDP per capita rata-rata 2000–2022 (ribuan USD)")
ax.set_ylabel("Win rate (%)")
ax.legend(frameon=False, labelcolor=INK_PRIMARY)
style_fig(fig, ax)
fig.tight_layout()
st.pyplot(fig)

st.markdown(
    f'<div class="card"><p>Korelasi hanya <b>{correlation_gdp:.2f}</b> — lemah. '
    "Brazil (GDP biasa saja) punya win rate tertinggi; Qatar (kaya) hampir tidak pernah menang. "
    "Uang saja tidak cukup untuk membeli kemenangan di World Cup.</p></div>",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# 6. Faktor mana yang paling berpengaruh + heatmap
# ---------------------------------------------------------------------------
st.markdown('<div class="section-title">Faktor yang paling berpengaruh terhadap win rate</div>', unsafe_allow_html=True)

home_stats = df.groupby("home_team").agg(
    goals_scored_home=("home_score", "mean"),
    goals_conceded_home=("away_score", "mean"),
    matches_home=("home_score", "count"),
).reset_index().rename(columns={"home_team": "team"})

away_stats = df.groupby("away_team").agg(
    goals_scored_away=("away_score", "mean"),
    goals_conceded_away=("home_score", "mean"),
    matches_away=("away_score", "count"),
).reset_index().rename(columns={"away_team": "team"})

team_stats = home_stats.merge(away_stats, on="team", how="outer").fillna(0)
team_stats["avg_goals_scored"] = (team_stats["goals_scored_home"] + team_stats["goals_scored_away"]) / 2
team_stats["avg_goals_conceded"] = (team_stats["goals_conceded_home"] + team_stats["goals_conceded_away"]) / 2
team_stats["total_matches"] = team_stats["matches_home"] + team_stats["matches_away"]

team_full = team_stats[["team", "avg_goals_scored", "avg_goals_conceded", "total_matches"]]
team_full = team_full.merge(win_rate[["team", "win_rate", "country_wb"]], on="team", how="inner")
team_full = team_full.merge(gdp[["country_name", "gdp_avg"]], left_on="country_wb", right_on="country_name", how="left")
team_full = team_full[team_full["total_matches"] >= 10]

col1, col2 = st.columns([1, 1])

with col1:
    factors = {
        "Rata-rata gol cetak": "avg_goals_scored",
        "Rata-rata gol kemasukan": "avg_goals_conceded",
        "Jumlah pertandingan": "total_matches",
        "GDP per capita": "gdp_avg",
    }
    correlations = {}
    for label, colkey in factors.items():
        subset = team_full[["win_rate", colkey]].dropna()
        correlations[label] = subset["win_rate"].corr(subset[colkey])
    corr_df = pd.DataFrame(list(correlations.items()), columns=["Faktor", "Korelasi"]).sort_values("Korelasi")

    fig, ax = plt.subplots(figsize=(7, 4.4))
    colors_bar = [CRITICAL if v < 0 else GOOD for v in corr_df["Korelasi"]]
    bars = ax.barh(corr_df["Faktor"], corr_df["Korelasi"], color=colors_bar, height=0.5)
    for bar, val in zip(bars, corr_df["Korelasi"]):
        offset = 0.01 if val >= 0 else -0.01
        ha = "left" if val >= 0 else "right"
        ax.text(val + offset, bar.get_y() + bar.get_height() / 2, f"{val:.2f}",
                va="center", ha=ha, fontweight="bold", color=INK_PRIMARY, fontsize=9)
    ax.axvline(0, color=SURFACE_BORDER, linewidth=1)
    ax.set_xlim(-1.1, 1.1)
    ax.set_title("Korelasi faktor vs win rate")
    style_fig(fig, ax)
    fig.tight_layout()
    st.pyplot(fig)

with col2:
    heatmap_data = team_full[["win_rate", "avg_goals_scored", "avg_goals_conceded", "total_matches", "gdp_avg"]].dropna()
    heatmap_data = heatmap_data.rename(columns={
        "win_rate": "Win rate",
        "avg_goals_scored": "Gol cetak",
        "avg_goals_conceded": "Gol kemasukan",
        "total_matches": "Jml match",
        "gdp_avg": "GDP",
    })
    corr_matrix = heatmap_data.corr()

    fig, ax = plt.subplots(figsize=(7, 5.6))
    im = ax.imshow(corr_matrix.values, cmap=DIVERGING, vmin=-1, vmax=1)
    ax.set_xticks(range(len(corr_matrix.columns)))
    ax.set_yticks(range(len(corr_matrix.columns)))
    ax.set_xticklabels(corr_matrix.columns, rotation=30, ha="right")
    ax.set_yticklabels(corr_matrix.columns)
    for i in range(len(corr_matrix.columns)):
        for j in range(len(corr_matrix.columns)):
            val = corr_matrix.values[i, j]
            txt_color = "#ffffff" if abs(val) > 0.45 else INK_PRIMARY
            ax.text(j, i, f"{val:.2f}", ha="center", va="center",
                    color=txt_color, fontweight="bold", fontsize=9)
    ax.set_title("Heatmap korelasi antar faktor")
    ax.grid(False)
    for spine in ax.spines.values():
        spine.set_visible(False)
    fig.patch.set_facecolor(SURFACE)
    ax.tick_params(colors=INK_SECONDARY, labelsize=9)
    ax.title.set_color(INK_PRIMARY)
    fig.tight_layout()
    st.pyplot(fig)

st.markdown(
    '<div class="card"><p>Gol cetak (korelasi kuat positif) dan gol kemasukan (kuat negatif) paling '
    "menentukan win rate. GDP dan jumlah pertandingan pengaruhnya jauh lebih lemah.</p></div>",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# 7. Skor paling sering
# ---------------------------------------------------------------------------
st.markdown('<div class="section-title">10 skor paling sering terjadi</div>', unsafe_allow_html=True)

df["scoreline"] = df["home_score"].astype(str) + " - " + df["away_score"].astype(str)
top_scores = df["scoreline"].value_counts().head(10).reset_index()
top_scores.columns = ["Scoreline", "Frekuensi"]

fig, ax = plt.subplots(figsize=(11, 4.4))
bars = ax.bar(top_scores["Scoreline"], top_scores["Frekuensi"], color=ACCENT, width=0.55)
for bar in bars:
    ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.5,
            str(int(bar.get_height())), ha="center", fontweight="bold", color=INK_PRIMARY)
ax.set_xlabel("Skor (home - away)")
ax.set_ylabel("Frekuensi")
style_fig(fig, ax)
fig.tight_layout()
st.pyplot(fig)

st.markdown(
    """
    <div class="footer-note">
        Dashboard dibuat dari data historis FIFA World Cup (1930–2022) dan GDP per capita World Bank.
    </div>
    """,
    unsafe_allow_html=True,
)
