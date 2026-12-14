import streamlit as st

# ---------- Color themes, one per tour ----------
# The names (BLUE, ORANGE...) are kept for compatibility: BLUE = the tour's accent, ORANGE = its contrast color.
THEMES = {
    "ATP": dict(accent="#0071e3", accent2="#00a3a3", rgb="0,113,227", rgb2="0,163,163", glow="245,99,0",
                dark="#0b3d91", light="#a9cdf5", mid="#6aaef2", pale="#c7ddf7", soft="#e8f1fd",
                contrast="#f56300", ink="#0a2a5e",
                series=["#0071e3", "#00a3a3", "#0b3d91", "#5ac8fa", "#00706f", "#8e8e93", "#2f6fb5", "#6fcfcf"],
                rank=["#0a3d8f", "#0b4aa6", "#0b57bd", "#0a63d1", "#0071e3",
                      "#1a7fe8", "#338ded", "#4c9bf1", "#5ea7f3", "#70b2f5"]),
    "WTA": dict(accent="#d61f69", accent2="#8b5cf6", rgb="214,31,105", rgb2="139,92,246", glow="139,92,246",
                dark="#8a0f42", light="#f5b3cf", mid="#ec6fa3", pale="#fad3e3", soft="#fdeaf2",
                contrast="#00a3a3", ink="#5a0a2c",
                series=["#d61f69", "#8b5cf6", "#8a0f42", "#f472b6", "#6d28d9", "#8e8e93", "#be185d", "#a78bfa"],
                rank=["#7a0d3b", "#8f1046", "#a41451", "#b9185c", "#d61f69",
                      "#de3d7d", "#e45b91", "#ea79a5", "#ef92b6", "#f4abc7"]),
}
T = THEMES["ATP"]
BLUE = BLUE_DARK = BLUE_LIGHT = TEAL = ORANGE = GRAY = MID = PALE = FILL = INK_ON_LIGHT = None
SERIES = RANK_BLUES = None


def set_theme(tour):
    """Switch every color constant to the chosen tour's theme."""
    global T, BLUE, BLUE_DARK, BLUE_LIGHT, TEAL, ORANGE, GRAY, MID, PALE, FILL, INK_ON_LIGHT, SERIES, RANK_BLUES
    T = THEMES[tour]
    BLUE, BLUE_DARK, BLUE_LIGHT, TEAL = T["accent"], T["dark"], T["light"], T["accent2"]
    ORANGE, GRAY, MID, PALE = T["contrast"], "#c7c7cc", T["mid"], T["pale"]
    FILL, INK_ON_LIGHT = f"rgba({T['rgb']},0.07)", T["ink"]
    SERIES, RANK_BLUES = T["series"], T["rank"]


set_theme("ATP")

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"], .stMarkdown, button, input, select { font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif; }
#MainMenu, footer { visibility: hidden; }
[data-testid="stMain"] { overflow-x: hidden; }
.block-container { max-width: 1120px; padding-top: 2.5rem; }

/* ---------- Glass navigation bar ---------- */
header[data-testid="stHeader"] { background: rgba(255,255,255,0.72) !important; backdrop-filter: saturate(180%) blur(20px); -webkit-backdrop-filter: saturate(180%) blur(20px); border-bottom: 1px solid rgba(0,0,0,0.06); }

/* ---------- Motion ---------- */
@keyframes fadeUp { from { opacity: 0; transform: translateY(28px); } to { opacity: 1; transform: none; } }
@keyframes float { 0%, 100% { transform: translateY(-50%) perspective(1000px) rotateX(58deg) rotateZ(-28deg); } 50% { transform: translateY(-55%) perspective(1000px) rotateX(58deg) rotateZ(-22deg); } }
.hero-inner { animation: fadeUp 1s cubic-bezier(.2,.7,.2,1) both; }
.card, .tile, .stat, .b-item, .section-title { animation: fadeUp .8s cubic-bezier(.2,.7,.2,1) both; }
.bento .tile:nth-child(2) { animation-delay: .08s; } .bento .tile:nth-child(3) { animation-delay: .16s; }
.bento .tile:nth-child(4) { animation-delay: .24s; } .bento .tile:nth-child(5) { animation-delay: .32s; }
.bento .tile:nth-child(6) { animation-delay: .40s; } .bento .tile:nth-child(7) { animation-delay: .48s; }
@supports (animation-timeline: view()) {
  .card, .tile, .stat, .b-item, .section-title { animation: fadeUp linear both; animation-timeline: view(); animation-range: entry 5% cover 25%; }
}

/* ---------- Light hero ---------- */
.hero-wrap { position: relative; width: 100vw; left: 50%; margin-left: -50vw; margin-top: -2.5rem; padding: 6.5rem 0 4.5rem; overflow: hidden;
  background: radial-gradient(900px 440px at 8% 0%, rgba(0,113,227,.13), transparent 60%),
              radial-gradient(700px 440px at 100% 35%, rgba(245,99,0,.10), transparent 60%),
              linear-gradient(180deg, #fbfbfd, #ffffff); }
.hero-inner { position: relative; z-index: 1; max-width: 1120px; margin: 0 auto; padding: 0 1.5rem; }
.court { position: absolute; width: 400px; right: 7%; top: 50%; color: #0071e3; opacity: .16; pointer-events: none;
  transform: translateY(-50%) perspective(1000px) rotateX(58deg) rotateZ(-28deg); animation: float 10s ease-in-out infinite; }
.eyebrow { color: #0071e3; font-weight: 600; font-size: 0.9rem; letter-spacing: 0.08em; text-transform: uppercase; }
.hero-title { font-size: clamp(2.6rem, 6.5vw, 5rem); font-weight: 800; letter-spacing: -0.04em; line-height: 1.04; margin: 0.5rem 0 1.1rem; color: #1d1d1f; }
.grad { background: linear-gradient(90deg, #0071e3, #00a3a3); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
.hero-sub { font-size: 1.25rem; color: #6e6e73; max-width: 640px; line-height: 1.5; }
.chip { display: inline-block; margin: 1.8rem 0.5rem 0 0; padding: 0.5rem 1.05rem; border-radius: 999px; font-size: 0.9rem; font-weight: 500;
  background: #ffffff; border: 1px solid #e5e5ea; color: #1d1d1f; box-shadow: 0 2px 8px rgba(0,0,0,.04); }
.chip.red { background: #fff5f5; border-color: #ffd6d6; color: #d70015; }
@media (max-width: 800px) { .court { opacity: .08; right: -25%; } }

/* ---------- Sections and cards ---------- */
.section-title { font-size: 2.3rem; font-weight: 700; letter-spacing: -0.03em; color: #1d1d1f; margin: 4.5rem 0 0.4rem; }
.section-sub { color: #6e6e73; font-size: 1.08rem; margin-bottom: 1.6rem; max-width: 760px; }
.note { color: #86868b; font-size: 0.95rem; margin-top: 1.4rem; }
.card { background: #f5f5f7; border-radius: 24px; padding: 1.6rem 1.7rem; margin-bottom: 1rem; transition: transform .25s ease, box-shadow .25s ease; }
.card:hover { transform: translateY(-4px); box-shadow: 0 16px 40px rgba(0,0,0,.08); }
.card .rank { color: #86868b; font-weight: 600; font-size: 0.85rem; }
.card .name { font-size: 1.2rem; font-weight: 700; color: #1d1d1f; margin: 0.25rem 0 0.9rem; }
.card .big { font-size: 2.1rem; font-weight: 800; letter-spacing: -0.03em; color: #1d1d1f; }
.card .label { color: #86868b; font-size: 0.85rem; }
.card .details { color: #6e6e73; font-size: 0.92rem; margin-top: 0.8rem; line-height: 1.5; }
.stat { text-align: center; padding: 1.2rem 0; }
.stat .num { font-size: 3.2rem; font-weight: 800; letter-spacing: -0.04em;
  background: linear-gradient(90deg, #0071e3, #00a3a3); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
.stat .txt { color: #6e6e73; font-size: 0.95rem; }
.pill { display: inline-block; background: #fff1f0; color: #d70015; border-radius: 999px; padding: 0.3rem 0.9rem; font-size: 0.85rem; font-weight: 600; margin-top: 1.2rem; }

/* ---------- Bento grid ---------- */
.bento { display: grid; grid-template-columns: repeat(4, 1fr); grid-auto-rows: 200px; gap: 16px; }
.tile { position: relative; overflow: hidden; border-radius: 28px; padding: 1.6rem; background: #f5f5f7; transition: transform .3s ease, box-shadow .3s ease; }
.tile:hover { transform: scale(1.015); box-shadow: 0 20px 50px rgba(0,0,0,.08); }
.tile.big { grid-column: span 2; grid-row: span 2; background: radial-gradient(600px 320px at 0% 100%, rgba(0,113,227,.16), transparent 70%), #f5f5f7; }
.tile.wide { grid-column: span 2; }
.t-photo { position: absolute; right: 0; bottom: 0; height: 100%; width: 58%; object-fit: cover; object-position: top;
  -webkit-mask-image: linear-gradient(to left, #000 45%, transparent); mask-image: linear-gradient(to left, #000 45%, transparent); }
.t-body { position: relative; z-index: 1; height: 100%; display: flex; flex-direction: column; justify-content: flex-end; }
.t-rank { color: #86868b; font-weight: 600; font-size: 0.8rem; letter-spacing: 0.06em; text-transform: uppercase; }
.t-name { font-size: 1.2rem; font-weight: 700; color: #1d1d1f; margin: 0.3rem 0 0.5rem; }
.t-big { font-size: 2.2rem; font-weight: 800; letter-spacing: -0.03em; color: #1d1d1f; line-height: 1; }
.t-label { color: #86868b; font-size: 0.85rem; margin-top: 0.3rem; }
.t-details { color: #6e6e73; font-size: 0.85rem; margin-top: 0.7rem; max-width: 58%; line-height: 1.45; }
.tile.big .t-name { font-size: 2.1rem; letter-spacing: -0.02em; }
.tile.big .t-big { font-size: 4.8rem; background: linear-gradient(90deg, #0071e3, #00a3a3); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
.t-meter { height: 6px; border-radius: 999px; background: #e5e5ea; margin-top: 0.8rem; max-width: 58%; overflow: hidden; }
.t-meter div { height: 100%; border-radius: 999px; background: linear-gradient(90deg, #00a3a3, #0071e3); }
.tile:not(.big):not(.wide) .t-meter { max-width: 100%; }
@media (max-width: 800px) { .bento { grid-template-columns: repeat(2, 1fr); } .t-details, .t-meter { max-width: 100%; } }

/* ---------- Light statement band ---------- */
.band { position: relative; width: 100vw; left: 50%; margin-left: -50vw; padding: 5rem 0; margin-top: 4.5rem; background: #f5f5f7; }
.band-inner { max-width: 1120px; margin: 0 auto; padding: 0 1.5rem; display: grid; grid-template-columns: repeat(3, 1fr); gap: 2rem; }
.band-title { max-width: 1120px; margin: 0 auto 2.6rem; padding: 0 1.5rem; color: #1d1d1f; font-size: 2.3rem; font-weight: 700; letter-spacing: -0.03em; }
.b-num { font-size: clamp(3rem, 6vw, 4.6rem); font-weight: 800; letter-spacing: -0.05em; line-height: 1;
  background: linear-gradient(90deg, #0071e3, #00a3a3 60%, #f56300); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
.b-txt { color: #6e6e73; font-size: 1rem; margin-top: 0.8rem; max-width: 280px; line-height: 1.5; }
@media (max-width: 800px) { .band-inner { grid-template-columns: 1fr; } }

/* ---------- Explore links and FAQ ---------- */
[data-testid="stPageLink"] a { background: #f5f5f7; border-radius: 20px; padding: 1.1rem 1.3rem; transition: background .2s ease, transform .2s ease; }
[data-testid="stPageLink"] a:hover { background: #e8f1fd; transform: translateY(-2px); }
[data-testid="stExpander"] details { border: none; background: #f5f5f7; border-radius: 18px; }
[data-testid="stExpander"] summary { font-weight: 600; }

/* ---------- Player profiles ---------- */
.photo { width: 100%; aspect-ratio: 4/5; object-fit: cover; border-radius: 24px; }
.avatar { width: 100%; aspect-ratio: 4/5; border-radius: 24px; background: linear-gradient(135deg, #0071e3, #00a3a3); color: #fff; display: flex; align-items: center; justify-content: center; font-size: 4rem; font-weight: 800; }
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
.m-prob { font-weight: 700; color: #1d1d1f; min-width: 60px; text-align: right; }
.stButton button { border-radius: 999px; border: 1px solid #e5e5ea; background: #fff; font-weight: 500; }
.stButton button:hover { border-color: #0071e3; color: #0071e3; }

/* ---------- Face-off ---------- */
.face-photo { width: 150px; height: 150px; object-fit: cover; border-radius: 50%; display: block; margin: 0 auto 0.8rem; }
.face-avatar { width: 150px; height: 150px; border-radius: 50%; margin: 0 auto 0.8rem; background: linear-gradient(135deg, #0071e3, #00a3a3); color: #fff; display: flex; align-items: center; justify-content: center; font-size: 2.6rem; font-weight: 800; }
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

/* ---------- Badges ---------- */
.badge { display: inline-block; padding: 0.2rem 0.7rem; border-radius: 999px; font-size: 0.8rem; font-weight: 600; flex-shrink: 0; }
.b1 { background: #e8f8ee; color: #1a7f37; }
.b23 { background: #e8f1fd; color: #0071e3; }
.bx { background: #f2f2f7; color: #6e6e73; }

.footer { color: #86868b; font-size: 0.85rem; margin-top: 5rem; border-top: 1px solid #e5e5ea; padding-top: 1.2rem; }

/* ---------- Layout v3: wider page, header-safe spacing, soft background ---------- */
[data-testid="stApp"] { background:
    radial-gradient(1200px 600px at 5% -5%, rgba(0,113,227,.07), transparent 60%),
    radial-gradient(1000px 520px at 100% 0%, rgba(0,163,163,.06), transparent 60%), #ffffff; }
.block-container { max-width: 1400px; padding: 5.5rem 2.5rem 2rem; }
.hero-wrap { margin-top: -5.5rem; padding-top: 8.5rem; }
.hero-inner, .band-inner, .band-title { max-width: 1400px; padding-left: 2.5rem; padding-right: 2.5rem; }
.bento { grid-auto-rows: 230px; }
.t-photo { width: 58% !important; height: 100% !important; max-width: none !important; }
[data-baseweb="select"] > div { border-radius: 14px; background: #fff; border-color: #e5e5ea; box-shadow: 0 4px 16px rgba(0,0,0,.05); }
.b1 { background: #0071e3; color: #fff; }
.b23 { background: #e8f1fd; color: #0071e3; }
.wl-w { background: #e8f1fd; color: #0071e3; }
.wl-l { background: #f2f2f7; color: #86868b; }

/* ---------- Track record photo chart ---------- */
@keyframes grow { from { transform: scaleY(0); } to { transform: scaleY(1); } }
.tr-chart { display: flex; gap: 10px; align-items: stretch; height: 420px; padding-top: 70px; overflow-x: auto; }
.tr-col { flex: 1; min-width: 46px; display: flex; flex-direction: column; align-items: center; }
.tr-track { position: relative; flex: 1; width: 100%; display: flex; align-items: flex-end; justify-content: center; border-bottom: 1px solid #e5e5ea; }
.tr-bar { position: relative; width: 70%; border-radius: 12px 12px 4px 4px; transform-origin: bottom; animation: grow .9s cubic-bezier(.2,.7,.2,1) both; }
.tr-col:hover .tr-bar { filter: brightness(1.08); }
.tr-face { position: absolute; left: 50%; top: -22px; transform: translateX(-50%); width: 42px; height: 42px; border-radius: 50%; object-fit: cover; object-position: top; border: 3px solid #fff; box-shadow: 0 4px 12px rgba(0,0,0,.15); background: #e5e5ea; }
.tr-initials { display: flex; align-items: center; justify-content: center; color: #fff; font-weight: 700; font-size: .8rem; background: #0071e3; }
.tr-pct { position: absolute; top: -46px; width: 100%; text-align: center; color: #1d1d1f; font-weight: 700; font-size: .8rem; }
.tr-fav { position: absolute; left: 50%; transform: translate(-50%, 50%); width: 24px; height: 24px; border-radius: 50%; object-fit: cover; object-position: top; filter: grayscale(1); opacity: .9; border: 2px solid #fff; box-shadow: 0 2px 8px rgba(0,0,0,.18); z-index: 2; background: #c7c7cc; }
.tr-label { margin-top: .6rem; font-size: .75rem; color: #86868b; white-space: nowrap; }
.tr-legend { color: #86868b; font-size: .85rem; margin-top: 1rem; }

/* ---------- Face-off v2: scoreboard header ---------- */
.h2h-head { display: grid; grid-template-columns: 1fr auto auto auto 1fr; align-items: center; gap: 2rem; margin: 1.5rem 0 3rem; }
.h2h-player { display: flex; flex-direction: column; align-items: center; gap: 1.1rem; }
.h2h-photo { width: 170px; height: 170px; border-radius: 50%; object-fit: cover; object-position: top; border: 5px solid; box-shadow: 0 12px 30px rgba(0,0,0,.10); background: #e5e5ea; }
.h2h-initials { display: flex; align-items: center; justify-content: center; font-size: 3rem; font-weight: 800; color: #fff; }
.name-pill { display: inline-flex; align-items: center; gap: .5rem; padding: .7rem 1.4rem; border-radius: 999px; color: #fff; font-weight: 700; font-size: 1.05rem; box-shadow: 0 8px 20px rgba(0,0,0,.10); }
.name-pill .ioc { font-weight: 500; opacity: .85; font-size: .85rem; }
.h2h-num { font-size: clamp(3.5rem, 7vw, 6rem); font-weight: 800; letter-spacing: -0.05em; line-height: 1; }
.vs-ring { width: 210px; height: 210px; border-radius: 50%; display: flex; align-items: center; justify-content: center; }
.vs-ring-inner { width: 184px; height: 184px; border-radius: 50%; background: #fff; display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; }
.vs-ring-inner .vs { font-size: 2.4rem; font-weight: 800; color: #1d1d1f; letter-spacing: -0.03em; }
.vs-ring-inner .vs-sub { color: #86868b; font-size: .85rem; max-width: 120px; }
.h2h-grid { display: grid; grid-template-columns: 1fr 2fr 1fr; gap: 2rem; align-items: start; }
.profile-card { background: #fff; border: 1px solid #e5e5ea; border-radius: 22px; padding: .3rem 1.3rem; box-shadow: 0 6px 20px rgba(0,0,0,.04); }
.p-row { display: flex; justify-content: space-between; gap: 1rem; padding: .85rem 0; border-bottom: 1px solid #f0f0f2; }
.p-row:last-child { border-bottom: none; }
.p-row .k { color: #86868b; } .p-row .val { font-weight: 700; color: #1d1d1f; text-align: right; }
.h2h-grid .cmp-row .v { font-size: 1.3rem; }
.split { grid-column: 1 / -1; display: flex; height: 3px; margin-top: .75rem; border-radius: 999px; overflow: hidden; background: #f0f0f2; }
.center-col { max-width: 780px; margin: 0 auto; }
@media (max-width: 900px) {
  .h2h-head { grid-template-columns: 1fr 1fr; } .vs-ring, .h2h-num { display: none; }
  .h2h-grid { grid-template-columns: 1fr; }

/* ---------- Tour switch: our own pill, fixed in the center of the navigation bar ---------- */
.tour-switch { position: fixed; top: 76px; right: 28px; z-index: 1000002;
  display: flex; gap: 2px; padding: 4px; border-radius: 999px;
  background: rgba(255,255,255,.85); backdrop-filter: blur(12px); -webkit-backdrop-filter: blur(12px);
  box-shadow: 0 4px 16px rgba(0,0,0,.08), inset 0 0 0 1px #e5e5ea; }
.tour-switch a { padding: .38rem 1.15rem; border-radius: 999px; font-weight: 600; font-size: .85rem;
  color: #6e6e73 !important; text-decoration: none !important; transition: background .2s ease, color .2s ease; }
.tour-switch a:hover { color: #1d1d1f !important; }
.tour-switch a.on { background: #0071e3; color: #fff !important; box-shadow: 0 2px 6px rgba(0,0,0,.12); }
[data-testid="stBaseButton-segmented_controlActive"] { background: #0071e3 !important; color: #fff !important; border-color: #0071e3 !important; }
[data-baseweb="tag"] { background-color: #0071e3 !important; }
}
</style>
"""

# An original tennis-court line drawing (doubles court proportions), used in the hero
COURT_SVG = ('<svg class="court" viewBox="0 0 360 780" fill="none" stroke="currentColor" stroke-width="3">'
             '<rect x="2" y="2" width="356" height="776" rx="2"/>'
             '<line x1="45" y1="2" x2="45" y2="778"/><line x1="315" y1="2" x2="315" y2="778"/>'
             '<line x1="45" y1="180" x2="315" y2="180"/><line x1="45" y1="600" x2="315" y2="600"/>'
             '<line x1="180" y1="180" x2="180" y2="600"/>'
             '<line x1="-30" y1="390" x2="390" y2="390" stroke-width="6"/>'
             '<line x1="180" y1="2" x2="180" y2="18"/><line x1="180" y1="762" x2="180" y2="778"/></svg>')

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
    """Send the CSS, with the ATP colors swapped for the current tour's colors."""
    css = CSS
    for old, new in [("#0071e3", T["accent"]), ("#00a3a3", T["accent2"]), ("0,113,227", T["rgb"]),
                     ("0,163,163", T["rgb2"]), ("245,99,0", T["glow"]), ("#e8f1fd", T["soft"]),
                     ("#0b3d91", T["dark"])]:
        css = css.replace(old, new)
    st.markdown(css, unsafe_allow_html=True)


def html(s):
    st.markdown(s, unsafe_allow_html=True)


def flag(ioc, width=22):
    iso = IOC_TO_ISO.get(str(ioc))
    if not iso:
        return ""
    return (f'<img src="https://flagcdn.com/w40/{iso}.png" width="{width}" '
            f'style="border-radius:3px;vertical-align:middle;margin-right:8px">')


def hero(eyebrow, title, sub, chips=()):
    """Full-width light hero with a floating court. chips: strings, or (text, 'red') tuples."""
    chip_html = "".join(f'<span class="chip {c[1]}">{c[0]}</span>' if isinstance(c, tuple)
                        else f'<span class="chip">{c}</span>' for c in chips)
    html(f'<div class="hero-wrap">{COURT_SVG}<div class="hero-inner"><div class="eyebrow">{eyebrow}</div>'
         f'<div class="hero-title">{title}</div><div class="hero-sub">{sub}</div>'
         f'<div>{chip_html}</div></div></div>')


def section(title, sub=""):
    html(f'<div class="section-title">{title}</div><div class="section-sub">{sub}</div>')


def card(rank, name, ioc, big, label, details=""):
    return (f'<div class="card"><div class="rank">{rank}</div>'
            f'<div class="name">{flag(ioc)}{name}</div>'
            f'<div class="big">{big}</div><div class="label">{label}</div>'
            f'<div class="details">{details}</div></div>')


def tile(size, rank, name, big, label, details="", ioc=None, photo=None, extra_class="", meter=None):
    """One bento tile. size: 'big', 'wide' or '' (small). meter: 0–1 strength bar."""
    img = f'<img class="t-photo" src="{photo}">' if photo else ""
    bar = f'<div class="t-meter"><div style="width:{meter:.0%}"></div></div>' if meter is not None else ""
    return (f'<div class="tile {size} {extra_class}">{img}<div class="t-body">'
            f'<div class="t-rank">{rank}</div><div class="t-name">{flag(ioc) if ioc else ""}{name}</div>'
            f'<div class="t-big">{big}</div><div class="t-label">{label}</div>{bar}'
            f'<div class="t-details">{details}</div></div></div>')


def bento(tiles, note=""):
    html(f'<div class="bento">{"".join(tiles)}</div>' + (f'<div class="note">{note}</div>' if note else ""))


def band(title, items):
    """Full-width light-gray band with big gradient numbers. items: [(number, text), ...]"""
    cells = "".join(f'<div class="b-item"><div class="b-num">{n}</div><div class="b-txt">{t}</div></div>'
                    for n, t in items)
    html(f'<div class="band"><div class="band-title">{title}</div><div class="band-inner">{cells}</div></div>')


def stat(num, txt):
    return f'<div class="stat"><div class="num">{num}</div><div class="txt">{txt}</div></div>'


def metric(big, label):
    return f'<div class="card"><div class="big">{big}</div><div class="label">{label}</div></div>'


def clean(fig, height=300):
    """Apply the minimal chart style used across the app."""
    fig.update_layout(height=height, margin=dict(l=0, r=0, t=10, b=0), showlegend=False, colorway=SERIES,
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(family="Inter, sans-serif", color="#1d1d1f"),
                      hoverlabel=dict(bgcolor="white", font_family="Inter"))
    fig.update_xaxes(showgrid=False, zeroline=False)
    fig.update_yaxes(showgrid=True, gridcolor="#f0f0f2", zeroline=False)
    return fig


def footer():
    html('<div class="footer"><b>Courtcast</b> · Built by Ahmad Fadhil Nugraha · Match data: TennisMyLife (TML) '
         'database, based on Jeff Sackmann\'s tennis datasets · For educational, non-commercial use</div>')