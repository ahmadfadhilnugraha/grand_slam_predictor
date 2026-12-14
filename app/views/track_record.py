import plotly.graph_objects as go
import streamlit as st
import style
from wiki import photo_url
from data_utils import current_tour, load

SURFACE = {"Australian Open": "Hard", "Roland Garros": "Clay", "Wimbledon": "Grass", "US Open": "Hard"}
SHORT = {"Australian Open": "AO", "Roland Garros": "RG", "Wimbledon": "WIM", "US Open": "USO"}
COLORS = {"Hard": "#0071e3", "Clay": "#d2691e", "Grass": "#1e9e4a"}

bt = load("backtest_slams.csv").copy()
bt["event"] = bt.slam.str.rsplit(" ", n=1).str[0]
bt["year"] = bt.slam.str.rsplit(" ", n=1).str[1]
bt["surface"] = bt.event.map(SURFACE)
bt["label"] = bt.event.map(SHORT) + " '" + bt.year.str[-2:]
n = len(bt)

style.hero("Track record", "Tested before<br>every Slam.",
           f"For each of the last {n} Grand Slams, the model only saw matches played before the tournament "
           "started, then simulated the real draw 10,000 times. Here's how it did.")

# ---------- Headline stats ----------
st.write("")
c = st.columns(4)
c[0].markdown(style.stat(f"{(bt.champ_rank <= 3).sum()}/{n}", "champions in the model's top 3"), unsafe_allow_html=True)
c[1].markdown(style.stat(f"{bt.champ_prob.mean():.0%}", "average title chance given to the eventual champion"), unsafe_allow_html=True)
c[2].markdown(style.stat(f"{bt.match_acc.mean():.0%}", "of Slam matches called correctly"), unsafe_allow_html=True)
c[3].markdown(style.stat(f"{(bt.champ_rank == 1).sum()}/{n}", "won by the model's favorite"), unsafe_allow_html=True)

# ---------- Calibration at tournament level ----------
expected, won = bt.fav_prob.sum(), int((bt.champ_rank == 1).sum())
if won > expected + 1:
    verdict = ("Favorites won a little more often than expected, so if anything the model is slightly "
               "cautious about dominant players.")
elif won < expected - 1:
    verdict = "Favorites won less often than expected, so the model is somewhat overconfident in them."
else:
    verdict = "That's very close, so the model's confidence matches reality."
style.section("Are the probabilities honest?",
              f"Adding up the favorites' title chances, they were expected to win about <b>{expected:.1f} of {n}</b> "
              f"Slams. They won <b>{won}</b>. {verdict}")

# ---------- Champion photo chart ----------
style.section("What the model said before each Slam",
              "Each bar is the title chance the model gave the eventual champion before the tournament. "
              "Full blue means the champion was the model's favorite.")


def face(name, cls):
    url = photo_url(name)
    if url:
        return f'<img class="{cls}" src="{url}" alt="{name}">'
    initials = "".join(w[0] for w in name.split()[:2])
    return f'<div class="{cls} tr-initials">{initials}</div>'


scale = max(bt.champ_prob.max(), bt.fav_prob.max()) * 1.08
cols_html = []
for i, r in enumerate(bt.itertuples()):
    shade = style.BLUE if r.champ_rank == 1 else style.MID if r.champ_rank <= 3 else style.PALE
    tip = f"{r.slam}: {r.champion} won with a {r.champ_prob:.0%} pre-tournament chance (model rank #{r.champ_rank})"
    fav = ""
    if r.champ_rank > 1:
        tip += f". Favorite: {r.favorite} ({r.fav_prob:.0%})"
        fav = (f'<div style="position:absolute;left:0;right:0;bottom:{r.fav_prob / scale:.1%}" '
               f'title="Favorite: {r.favorite} ({r.fav_prob:.0%})">{face(r.favorite, "tr-fav")}</div>')
    cols_html.append(
        f'<div class="tr-col" title="{tip}"><div class="tr-track">{fav}'
        f'<div class="tr-bar" style="height:{r.champ_prob / scale:.1%};background:{shade};animation-delay:{i * 0.04:.2f}s">'
        f'<div class="tr-pct">{r.champ_prob:.0%}</div>{face(r.champion, "tr-face")}</div></div>'
        f'<div class="tr-label">{r.label}</div></div>')
style.html(f'<div class="tr-chart">{"".join(cols_html)}</div>'
           '<div class="tr-legend">Photo on each bar: the champion · Small gray photo: the model\'s favorite, '
           'when they didn\'t win · Hover any bar for details</div>')

# ---------- Results list ----------
style.section("Every result")
rows = []
for r in bt.iloc[::-1].itertuples():
    cls = "b1" if r.champ_rank == 1 else "b23" if r.champ_rank <= 3 else "bx"
    fav_note = "the model's favorite" if r.champ_rank == 1 else f"favorite was {r.favorite} ({r.fav_prob:.0%})"
    rows.append(f'<div class="match-row"><span class="badge {cls}">#{r.champ_rank}</span>'
                f'<span class="m-main">{r.champion}</span>'
                f'<span class="m-meta">{r.slam} · {fav_note}</span>'
                f'<span class="m-prob">{r.champ_prob:.0%}</span></div>')
style.html("".join(rows))
st.caption("Badge: where the eventual champion ranked among the model's title favorites before the tournament.")

# ---------- Limitations ----------
LIMITS = {
    "ATP": ("Elo ratings adapt slowly to big career changes, and that shows up in two ways.",
            ("Veterans stay rated too long",
             "In 2024, the model made 37-year-old Novak Djokovic the favorite at the Australian Open, Roland "
             "Garros and Wimbledon. He won none of them. A player with hundreds of matches has a slow-moving "
             "rating, so a decline takes time to show."),
            ("Breakthroughs arrive early",
             "Rising stars are underrated at first: Carlos Alcaraz had a 15% title chance before winning the "
             "2022 US Open, and Jannik Sinner 18% before his first Slam, in Melbourne in 2024.")),
    "WTA": ("The women's tour is more open, and grass is the hardest surface to call.",
            ("Wimbledon long shots",
             "Three straight Wimbledon champions were extreme long shots: Elena Rybakina in 2022 (under 1%), "
             "Marketa Vondrousova in 2023 and Barbora Krejcikova in 2024 (both under 0.5%). Grass has the "
             "shortest season, so grass-court ratings rest on the fewest matches."),
            ("Dominance is underrated",
             "The model's favorites won more Slams than their title chances implied, mostly during Iga "
             "Swiatek's peak. With only 20 tournaments that may be chance, but it hints the model "
             "underrates truly dominant players.")),
}
intro, card1, card2 = LIMITS[current_tour().upper()]
style.section("What the model gets wrong", intro)
c1, c2 = st.columns(2)
for col, (title, text) in zip([c1, c2], [card1, card2]):
    col.markdown(f'<div class="card"><div class="name">{title}</div><div class="details">{text}</div></div>',
                 unsafe_allow_html=True)