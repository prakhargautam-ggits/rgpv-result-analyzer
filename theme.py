"""College-portal look: plain top bar, bordered panels, one blue accent."""
import base64
import html as _html
import os

import streamlit as st

BLUE = "#1d4e89"
INK = "#1f2933"
LINE = "#d9dee5"


def _logo_b64():
    p = os.path.join(os.path.dirname(__file__), "assets", "logo.png")
    if os.path.exists(p):
        with open(p, "rb") as f:
            return base64.b64encode(f.read()).decode()
    return ""


CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Source+Sans+3:wght@400;500;600;700&display=swap');
html, body, .stApp, input, textarea, button, select {{font-family:'Source Sans 3',Arial,sans-serif}}
.stApp {{background:#f3f4f6;overflow-x:hidden}}
[data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stDecoration"] {{display:none !important}}
#MainMenu, footer {{visibility:hidden}}
.block-container {{max-width:1100px;padding:0 1rem !important}}

/* top bar */
.full {{width:100vw;margin-left:calc(50% - 50vw)}}
.wrap {{max-width:1100px;margin:0 auto;padding:0 1rem}}
.topbar {{background:#fff;border-bottom:1px solid {LINE}}}
.topbar .wrap {{display:flex;align-items:center;gap:14px;height:72px}}
.topbar img {{width:48px;height:48px}}
.topbar .c {{font-size:13px;color:#52606d;line-height:1.2}}
.topbar .a {{font-size:20px;font-weight:700;color:{INK};line-height:1.2}}
.topbar .r {{margin-left:auto;font-size:13px;color:#52606d}}
.crumb {{font-size:13px;color:#7b8794;margin:14px 0 12px}}
.crumb b {{color:{INK};font-weight:600}}

/* panels */
[data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .panel-h) {{background:#fff;border:1px solid {LINE} !important;
  border-radius:6px !important;padding:0 18px 16px !important;margin-bottom:6px;overflow:hidden}}
.panel-h {{display:flex;align-items:baseline;gap:10px;margin:0 -18px 4px;padding:11px 18px;background:#f8f9fb;border-bottom:1px solid {LINE}}}
.panel-h .n {{color:{BLUE};font-weight:700;font-size:14px}}
.panel-h .t {{font-weight:700;font-size:16px;color:{INK}}}
.panel-h .s {{margin-left:auto;font-size:13px;color:#7b8794}}

/* inputs & buttons */
[data-testid="stWidgetLabel"] p {{font-weight:600 !important;color:#3e4c59 !important;font-size:13.5px !important}}
[data-baseweb="input"], [data-baseweb="select"] > div, [data-baseweb="base-input"] {{border-radius:4px !important}}
[data-testid="stFileUploader"] section {{border:1px dashed #b8c2cc;border-radius:4px;background:#fafbfc}}
[data-testid="stExpander"] details {{border:1px solid {LINE} !important;border-radius:4px !important}}
.stButton > button, [data-testid="stDownloadButton"] button {{border-radius:4px !important;font-weight:600 !important;
  border:1px solid #b8c2cc !important;background:#fff !important;color:{INK} !important;box-shadow:none !important}}
.stButton > button:hover, [data-testid="stDownloadButton"] button:hover {{border-color:{BLUE} !important;color:{BLUE} !important}}
.stButton > button[kind="primary"], [data-testid="stDownloadButton"] button[kind="primary"] {{background:{BLUE} !important;
  border-color:{BLUE} !important;color:#fff !important}}
.stButton > button[kind="primary"]:hover, [data-testid="stDownloadButton"] button[kind="primary"]:hover {{background:#163d6c !important;color:#fff !important}}
.stButton > button:disabled {{opacity:.5}}
[data-testid="stButtonGroup"] button {{border-radius:4px !important}}
[data-testid="stProgress"] > div > div > div > div {{background:{BLUE} !important}}

/* summary numbers */
.nums {{display:grid;grid-template-columns:repeat(var(--n),1fr);border:1px solid {LINE};border-radius:4px;margin:8px 0 14px;background:#fff}}
.nums > div {{padding:10px 14px;border-left:1px solid {LINE}}}
.nums > div:first-child {{border-left:0}}
.nums .l {{font-size:12.5px;color:#52606d}}
.nums .v {{font-size:24px;font-weight:700;color:var(--c);line-height:1.25}}
.nums .d {{font-size:12px;color:#9aa5b1}}

.foot {{border-top:1px solid {LINE};margin-top:26px;padding:12px 0 18px;font-size:12.5px;color:#7b8794;display:flex;justify-content:space-between}}
@media (max-width:700px) {{
  .topbar .r, .panel-h .s {{display:none}} .topbar .a {{font-size:17px}}
  .nums {{grid-template-columns:repeat(2,1fr)}} .nums > div {{border-left:0;border-top:1px solid {LINE}}}
  .foot {{flex-direction:column;gap:4px}}
}}
</style>
"""


def header():
    logo = _logo_b64()
    img = f'<img src="data:image/png;base64,{logo}" alt="GGITS">' if logo else ""
    st.markdown(CSS + f"""
<div class="full topbar"><div class="wrap">{img}
<div><div class="c">Gyan Ganga Institute of Technology &amp; Sciences, Jabalpur</div><div class="a">RGPV Result Analyzer</div></div>
<div class="r">Data source: result.rgpv.ac.in</div></div></div>
<div class="crumb">Home &rsaquo; <b>Result Analysis</b></div>
""", unsafe_allow_html=True)


def step(num, title, sub=""):
    box = st.container(border=True)
    box.markdown(f'<div class="panel-h"><span class="n">{num}.</span><span class="t">{_html.escape(title)}</span>'
                 f'<span class="s">{_html.escape(sub)}</span></div>', unsafe_allow_html=True)
    return box


def kpis(items):
    """items: list of (label, value, sub, color)"""
    cells = "".join(f'<div style="--c:{c}"><div class="l">{_html.escape(str(l))}</div>'
                    f'<div class="v">{_html.escape(str(v))}</div><div class="d">{_html.escape(str(d))}</div></div>'
                    for l, v, d, c in items)
    st.markdown(f'<div class="nums" style="--n:{len(items)}">{cells}</div>', unsafe_allow_html=True)


def footer():
    st.markdown('<div class="foot"><span>GGITS Jabalpur</span><span>Results are fetched from result.rgpv.ac.in · nothing is stored</span></div>',
                unsafe_allow_html=True)
