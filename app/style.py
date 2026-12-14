import streamlit as st

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"], .stMarkdown, button, input, select { font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif; }
#MainMenu, footer { visibility: hidden; }
.block-container { max-width: 1120px; padding-top: 2.5rem; }
.eyebrow { color: #0071e3; font-weight: 600; font-size: 0.9rem; letter-spacing: 0.06em; text-transform: uppercase; }
.hero-title { font-size: clamp(2.4rem, 6vw, 4.4rem); font-weight: 800; letter-spacing: -0.035em; line-height: 1.04; color: #1d1d1f; margin: 0.4rem 0 1rem; }
.hero-sub { font-size: 1.25rem; color: #6e6e73; max-width: 740px; line-height: 1.5; }
.section-title { font-size: 2.1rem; font-weight: 700; letter-spacing: -0.025em; color: #1d1d1f; margin: 4rem 0 0.3rem; }
.section-sub { color: #6e6e73; font-size: 1.05rem; margin-bottom: 1.6rem; }
.card { background: #f5f5f7; border-radius: 22px; padding: 1.5rem 1.6rem; margin-bottom: 1rem; transition: transform .2s ease, box-shadow .2s ease; }
.card:hover { transform: translateY(-4px); box-shadow: 0 12px 30px rgba(0,0,0,.08); }
.card .rank { color: #86868b; font-weight: 600; font-size: 0.85rem; }
.card .name { font-size: 1.2rem; font-weight: 700; color: #1d1d1f; margin: 0.25rem 0 0.9rem; }
.card .big { font-size: 2.1rem; font-weight: 800; letter-spacing: -0.03em; color: #1d1d1f; }
.card .label { color: #86868b; font-size: 0.85rem; }
.card .details { color: #6e6e73; font-size: 0.9rem; margin-top: 0.8rem; }
.stat { text-align: center; padding: 1.2rem 0; }
.stat .num { font-size: 3.2rem; font-weight: 800; letter-spacing: -0.04em;
  background: linear-gradient(90deg, #0071e3, #7c3aed); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
.stat .txt { color: #6e6e73; font-size: 0.95rem; }
.pill { display: inline-block; background: #fff1f0; color: #d70015; border-radius: 999px; padding: 0.3rem 0.9rem; font-size: 0.85rem; font-weight: 600; margin-top: 1.2rem; }
.footer { color: #86868b; font-size: 0.85rem; margin-top: 5rem; border-top: 1px solid #e5e5ea; padding-top: 1.2rem; }
.photo { width: 100%; aspect-ratio: 4/5; object-fit: cover; border-radius: 24px; }
.avatar { width: 100%; aspect-ratio: 4/5; border-radius: 24px; background: linear-gradient(135deg, #0071e3, #7c3aed); color: #fff; display: flex; align-items: center; justify-content: center; font-size: 4rem; font-weight: 800; }
.profile-name { font-size: clamp(2.2rem, 5vw, 3.6rem); font-weight: 800; letter-spacing: -0.035em; line-height: 1.05; color: #1d1d1f; margin: 0.3rem 0 0.6rem; }
.facts { color: #6e6e73; font-size: 1.05rem; margin-bottom: 1rem; }
.bio { color: #1d1d1f; font-size: 1.02rem; line-height: 1.6; margin-bottom: 0.6rem; }
.match-row { display: flex; align-items: center; gap: 1rem; padding: 0.8rem 0; border-bottom: 1px solid #f0f0f2; }
.wl-w, .wl-l { width: 28px; height: 28px; border-radius: 50%; display: inline-flex; align-items: center; justify-content: center; font-weight: 700; font-size: 0.8rem; flex-shrink: 0; }
.wl-w { background: #e8f8ee; color: #1a7f37; }
.wl-l { background: #fff1f0; color: #d70015; }
.m-main { font-weight: 600; color: #1d1d1f; min-width: 190px; }
.m-meta { color: #6e6e73; flex: 1; font-size: 0.9rem; }
.m-date { color: #86868b; font-size: 0.85rem; }
.stButton button { border-radius: 999px; border: 1px solid #e5e5ea; background: #fff; font-weight: 500; }
.stButton button:hover { border-color: #0071e3; color: #0071e3; }
.face-photo { width: 150px; height: 150px; object-fit: cover; border-radius: 50%; display: block; margin: 0 auto 0.8rem; }
.face-avatar { width: 150px; height: 150px; border-radius: 50%; margin: 0 auto 0.8rem; background: linear-gradient(135deg, #0071e3, #7c3aed); color: #fff; display: flex; align-items: center; justify-content: center; font-size: 2.6rem; font-weight: 800; }
.face-name { text-align: center; font-size: 1.35rem; font-weight: 700; color: #1d1d1f; }
.face-sub { text-align: center; color: #86868b; font-size: 0.9rem; }
.prob-row { display: flex; justify-content: space-between; align-items: baseline; margin-top: 2.2rem; }
.prob-big { font-size: 3.6rem; font-weight: 800; letter-spacing: -0.04em; }
.vs-bar { display: flex; height: 14px; border-radius: 999px; overflow: hidden; margin: 0.4rem 0 0.6rem; }
.cmp-row { display: grid; grid-template-columns: 1fr 2fr 1fr; align-items: center; padding: 1rem 0; border-bottom: 1px solid #f0f0f2; }
.cmp-row .v { font-size: 1.6rem; font-weight: 700; letter-spacing: -0.02em; color: #1d1d1f; }
.cmp-row .l { text-align: left; } .cmp-row .r { text-align: right; }
.cmp-row .lab { text-align: center; color: #86868b; font-size: 0.9rem; }
.cmp-row .dim { color: #c7c7cc; }
.mini-bar { grid-column: 1 / -1; display: flex; height: 6px; border-radius: 999px; overflow: hidden; background: #f0f0f2; margin-top: 0.7rem; }
.badge { display: inline-block; padding: 0.2rem 0.7rem; border-radius: 999px; font-size: 0.8rem; font-weight: 600; flex-shrink: 0; }
.b1 { background: #e8f8ee; color: #1a7f37; }
.b23 { background: #e8f1fd; color: #0071e3; }
.bx { background: #f2f2f7; color: #6e6e73; }
.m-prob { font-weight: 700; color: #1d1d1f; min-width: 60px; text-align: right; }
</style>
"""

IOC_TO_ISO = {
    "ESP": "es", "ITA": "it", "SRB": "rs", "GER": "de", "USA": "us", "RUS": "ru", "FRA": "fr",
    "AUS": "au", "GBR": "gb", "CAN": "ca", "SUI": "ch", "NOR": "no", "DEN": "dk", "GRE": "gr",
    "POL": "pl", "ARG": "ar", "CHI": "cl", "BRA": "br", "CZE": "cz", "NED": "nl", "BEL": "be",
    "AUT": "at", "CRO": "hr", "BUL": "bg", "JPN": "jp", "CHN": "cn", "KAZ": "kz", "POR": "pt",
    "HUN": "hu", "RSA": "za", "SWE": "se", "FIN": "fi", "GEO": "ge", "UKR": "ua", "SVK": "sk",
    "SLO": "si", "MON": "mc", "COL": "co", "PER": "pe", "URU": "uy", "ECU": "ec", "MEX": "mx",
    "IND": "in", "KOR": "kr", "TPE": "tw", "LTU": "lt", "ROU": "ro", "BLR": "by", "TUN": "tn",
    "EGY": "eg", "ISR": "il", "BIH": "ba", "MDA": "md", "CYP": "cy", "EST": "ee", "LAT": "lv",
    "BOL": "bo", "PAR": "py", "DOM": "do", "NZL": "nz", "IRL": "ie", "LUX": "lu", "INA": "id",
}


def apply():
    st.markdown(CSS, unsafe_allow_html=True)


def html(s):
    st.markdown(s, unsafe_allow_html=True)


def flag(ioc, width=22):
    iso = IOC_TO_ISO.get(str(ioc))
    if not iso:
        return ""
    return (f'<img src="https://flagcdn.com/w40/{iso}.png" width="{width}" '
            f'style="border-radius:3px;vertical-align:middle;margin-right:8px">')


def hero(eyebrow, title, sub):
    html(f'<div class="eyebrow">{eyebrow}</div><div class="hero-title">{title}</div>'
         f'<div class="hero-sub">{sub}</div>')


def section(title, sub=""):
    html(f'<div class="section-title">{title}</div><div class="section-sub">{sub}</div>')


def card(rank, name, ioc, big, label, details=""):
    return (f'<div class="card"><div class="rank">{rank}</div>'
            f'<div class="name">{flag(ioc)}{name}</div>'
            f'<div class="big">{big}</div><div class="label">{label}</div>'
            f'<div class="details">{details}</div></div>')


def stat(num, txt):
    return f'<div class="stat"><div class="num">{num}</div><div class="txt">{txt}</div></div>'


def footer():
    html('<div class="footer">Built by Ahmad Fadhil Nugraha · Match data: TennisMyLife (TML) database, '
         'based on Jeff Sackmann\'s tennis datasets · For educational, non-commercial use</div>')

def metric(big, label):
    return f'<div class="card"><div class="big">{big}</div><div class="label">{label}</div></div>'


def clean(fig, height=300):
    """Apply the minimal chart style used across the app."""
    fig.update_layout(height=height, margin=dict(l=0, r=0, t=10, b=0), showlegend=False,
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(family="Inter, sans-serif", color="#1d1d1f"),
                      hoverlabel=dict(bgcolor="white", font_family="Inter"))
    fig.update_xaxes(showgrid=False, zeroline=False)
    fig.update_yaxes(showgrid=True, gridcolor="#f0f0f2", zeroline=False)
    return fig