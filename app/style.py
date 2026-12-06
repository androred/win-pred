"""Shared visual system for both Streamlit pages: colors, base CSS, chart theming."""
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

# ---------------------------------------------------------------------------
# Palette — fixed roles, reused everywhere so W/D/L and +/- always mean the
# same color on every chart across both pages. Light theme.
# ---------------------------------------------------------------------------
PAGE_BG = "#f5f6f8"
SURFACE = "#ffffff"
SURFACE_BORDER = "#e2e5eb"
INK_PRIMARY = "#101828"
INK_SECONDARY = "#475467"
INK_MUTED = "#8a94a6"
GRID = "#eceff3"

ACCENT = "#2563eb"          # single sequential hue — rankings, trend lines
ACCENT_DIM = "#dbe7fc"      # light tint — sequential ramp background end
ACCENT_MUTED = "#93b8f5"    # visible-but-secondary bars (non-highlighted rank)
ACCENT_HOVER = "#1d4ed8"

GOOD = "#1f9d55"            # win / positive
NEUTRAL = "#8a94a6"         # draw / no effect
CRITICAL = "#d92d20"        # loss / negative

BANNER_TEXT_LIGHT = "#ffffff"

CATEGORICAL = [ACCENT, CRITICAL, NEUTRAL, "#c98500"]

DIVERGING = LinearSegmentedColormap.from_list(
    "diverging_blue_red", [CRITICAL, "#eceff3", ACCENT]
)

SEQUENTIAL = LinearSegmentedColormap.from_list(
    "sequential_blue", [ACCENT_DIM, ACCENT]
)


def base_css() -> str:
    return f"""
    <style>
        .stApp {{ background: {PAGE_BG}; }}
        .block-container {{ padding-top: 2rem; padding-bottom: 3rem; max-width: 1080px; }}

        [data-testid="stSidebarNav"] {{ padding-top: 0.5rem; }}
        [data-testid="stSidebarNavItems"] li {{ margin-bottom: 0.35rem; }}
        [data-testid="stSidebarNavLink"] {{
            font-size: 0.88rem !important;
            padding: 0.5rem 0.75rem !important;
            border-radius: 8px !important;
            gap: 0.6rem !important;
        }}
        [data-testid="stSidebarNavLink"] span {{ font-size: 0.88rem !important; }}
        [data-testid="stSidebarNavLink"] svg {{ width: 1.05rem !important; height: 1.05rem !important; }}

        .page-header {{
            padding: 0 0 1.1rem 0;
            border-bottom: 1px solid {SURFACE_BORDER};
            margin-bottom: 1.6rem;
        }}
        .page-header h1 {{
            font-size: 1.7rem;
            color: {INK_PRIMARY};
            margin: 0 0 0.3rem 0;
            font-weight: 700;
        }}
        .page-header p {{
            color: {INK_SECONDARY};
            font-size: 0.95rem;
            margin: 0;
        }}
        .page-header .meta {{
            color: {INK_MUTED};
            font-size: 0.82rem;
            margin-top: 0.5rem;
        }}

        .card {{
            background: {SURFACE};
            border-radius: 12px;
            padding: 1.1rem 1.3rem;
            border: 1px solid {SURFACE_BORDER};
            margin-bottom: 1.1rem;
        }}
        .card p, .card li {{ color: {INK_SECONDARY}; font-size: 0.92rem; margin: 0; line-height: 1.5; }}
        .card b {{ color: {INK_PRIMARY}; }}

        .section-title {{
            color: {INK_PRIMARY};
            font-size: 1.05rem;
            font-weight: 700;
            margin: 1.6rem 0 0.6rem 0;
        }}
        .section-sub {{
            color: {INK_MUTED};
            font-size: 0.85rem;
            margin: -0.4rem 0 0.8rem 0;
        }}

        div[data-testid="stMetric"] {{
            background: {SURFACE};
            border: 1px solid {SURFACE_BORDER};
            border-radius: 12px;
            padding: 0.8rem 1rem;
        }}
        div[data-testid="stMetricLabel"] {{ color: {INK_MUTED} !important; }}
        div[data-testid="stMetricValue"] {{ color: {INK_PRIMARY} !important; }}

        div[data-testid="stButton"] button[kind="primary"] {{
            background: {ACCENT} !important;
            border: none !important;
            border-radius: 8px !important;
            font-weight: 600 !important;
            padding: 0.55rem 1.4rem !important;
            box-shadow: none !important;
        }}
        div[data-testid="stButton"] button[kind="primary"]:hover {{
            background: {ACCENT_HOVER} !important;
        }}

        .result-banner {{
            text-align: center;
            padding: 1rem;
            border-radius: 10px;
            font-size: 1.15rem;
            font-weight: 700;
            color: {BANNER_TEXT_LIGHT};
            margin-bottom: 1rem;
        }}
        .result-win  {{ background: {GOOD}; }}
        .result-draw {{ background: {NEUTRAL}; color: {BANNER_TEXT_LIGHT}; }}
        .result-lose {{ background: {CRITICAL}; }}

        .stExpander {{
            border: 1px solid {SURFACE_BORDER} !important;
            border-radius: 10px !important;
            background: {SURFACE} !important;
        }}
        .stExpander summary {{
            font-size: 0.95rem !important;
            font-weight: 600 !important;
            color: {INK_PRIMARY} !important;
        }}

        .footer-note {{
            text-align: center;
            color: {INK_MUTED};
            font-size: 0.8rem;
            margin-top: 1.8rem;
        }}

        [data-testid="stDataFrame"] {{ border: 1px solid {SURFACE_BORDER}; border-radius: 8px; }}
    </style>
    """


def style_fig(fig, ax=None):
    """Apply the light chart theme (surface, ink, grid) to a matplotlib figure."""
    axes = ax if ax is not None else fig.get_axes()
    if not isinstance(axes, (list, tuple)):
        axes = [axes]

    fig.patch.set_facecolor(SURFACE)
    for a in axes:
        a.set_facecolor(SURFACE)
        a.tick_params(colors=INK_SECONDARY, labelsize=9)
        a.xaxis.label.set_color(INK_SECONDARY)
        a.yaxis.label.set_color(INK_SECONDARY)
        a.title.set_color(INK_PRIMARY)
        for spine in a.spines.values():
            spine.set_color(SURFACE_BORDER)
        a.grid(True, color=GRID, linewidth=0.7, alpha=0.9)
        a.set_axisbelow(True)
    return fig
