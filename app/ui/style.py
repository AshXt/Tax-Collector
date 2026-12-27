"""Visual styling that the Streamlit theme settings cannot do."""

import streamlit as st

CSS = """
<style>
.block-container {max-width: 1180px; padding-top: 3.5rem;}
[data-testid="stSidebar"] {border-right: 1px solid #263152;}
.banner {display: flex; justify-content: space-between; align-items: center; gap: 1rem;
  padding: 1.5rem 2rem; margin-bottom: 1rem; border: 1px solid #263152; border-radius: 20px;
  background: radial-gradient(circle at 85% 20%, #2A2466 0, #131A2E 55%);}
.banner h1 {font-size: 2.4rem; margin: 0; padding: 0; letter-spacing: -0.03em;}
.banner p {color: #A9B4D0; margin: .4rem 0 0;}
.banner img {width: min(320px, 40%);}
[data-testid="stMetric"] {background: #131A2E;}
[data-testid="stMetricValue"] {font-family: 'Space Grotesk', sans-serif; font-size: 1.35rem;}
.meter {height: 10px; background: #FFB454; border-radius: 9px; overflow: hidden;}
.meter div {height: 100%; background: #5EE0FF;}
.legend {display: flex; justify-content: space-between; color: #A9B4D0;
  font-size: .85rem; margin: .5rem 0 1rem;}
@media (max-width: 700px) {.banner img {display: none;}}
</style>
"""


def apply_style():
    st.markdown(CSS, unsafe_allow_html=True)


def collection_meter(paid, outstanding):
    """One bar showing collected (blue) against still owed (amber)."""
    total = paid + outstanding
    if not total:
        return
    share = paid / total * 100
    # Only numbers go into this HTML, never text typed by a user.
    st.markdown(
        f'<div class="meter"><div style="width:{share:.1f}%"></div></div>'
        f'<div class="legend"><span>Collected {share:.1f}%</span>'
        f'<span>Outstanding {100 - share:.1f}%</span></div>',
        unsafe_allow_html=True)
