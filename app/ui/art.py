"""Original SVG illustrations and page banners."""

import base64

import streamlit as st

CYAN, AMBER, VIOLET, INK = "#5EE0FF", "#FFB454", "#8B7CFF", "#0B1020"


def block(x, y, height, color):
    """One isometric column: a top face and two shaded sides."""
    top = y - height
    return (f'<path d="M{x} {top}l28-14 28 14-28 14z" fill="{color}"/>'
            f'<path d="M{x} {top}l28 14v{height}l-28-14z" fill="{color}" opacity=".55"/>'
            f'<path d="M{x+28} {top+14}l28-14v{height}l-28 14z" fill="{color}" opacity=".3"/>')


GLYPHS = {
    "Dashboard": '<path d="M4 20l7-8 5 4 8-11M18 5h6v6"/>',
    "Clients": '<circle cx="10" cy="9" r="4"/><path d="M3 23c1-9 13-9 14 0"/><circle cx="20" cy="11" r="3"/><path d="M18 17c5-1 7 2 7 6"/>',
    "Tax records": '<path d="M3 7h8l3 3h11v13H3zM8 16h12"/>',
    "Tax calculation": '<rect x="6" y="3" width="16" height="22" rx="2"/><path d="M10 8h8M10 14h1m6 0h1m-8 5h1m6 0h1"/>',
    "Payments": '<rect x="2" y="6" width="24" height="16" rx="3"/><path d="M2 11h24M6 17h7"/>',
    "Reports": '<path d="M5 3h13l5 5v17H5zM9 20v-5m5 5v-9m5 9v-7"/>',
}


def illustration(name):
    """A small isometric city of ledger columns with the page's symbol floating above."""
    grid = "".join(f'<path d="M{x} 200L{x+180} 110M{x} 110L{x+180} 200" />' for x in range(0, 200, 30))
    coins = "".join(f'<ellipse cx="300" cy="{y}" rx="24" ry="9" fill="{AMBER}" stroke="{INK}" stroke-width="2"/>'
                    for y in (168, 159, 150, 141))
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 200">'
           f'<g stroke="{VIOLET}" stroke-width=".6" opacity=".25">{grid}</g>'
           + block(70, 160, 40, VIOLET) + block(132, 172, 72, CYAN) + block(194, 160, 104, VIOLET)
           + coins
           + f'<circle cx="112" cy="55" r="32" fill="{INK}" stroke="{CYAN}" stroke-width="2"/>'
           f'<g transform="translate(98 41)" fill="none" stroke="{CYAN}" stroke-width="2" '
           f'stroke-linecap="round" stroke-linejoin="round">{GLYPHS[name]}</g></svg>')
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


SUBTITLES = {
    "Dashboard": "What has been collected, and what is still owed.",
    "Clients": "The people and businesses you file for.",
    "Tax records": "Income and deductions, one tax year at a time.",
    "Tax calculation": "Progressive slabs, shown step by step.",
    "Payments": "Record money received against a balance.",
    "Reports": "Filter records by client, year or status.",
}


def banner(title):
    # Only fixed text goes into this HTML, never anything typed by a user.
    st.markdown(f'<div class="banner"><div><h1>{title}</h1><p>{SUBTITLES[title]}</p></div>'
                f'<img src="{illustration(title)}" alt=""></div>', unsafe_allow_html=True)
