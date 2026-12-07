"""Modern look for the Streamlit app: gradient hero, white step cards, KPI tiles."""
import base64
import html as _html
import os

import streamlit as st

INK = "#0f1c3f"


def _logo_b64():
    p = os.path.join(os.path.dirname(__file__), "assets", "logo.png")
    if os.path.exists(p):
        with open(p, "rb") as f:
            return base64.b64encode(f.read()).decode()
    return ""


CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap');
html, body, .stApp, input, textarea, button, select {{font-family:'Inter',system-ui,sans-serif}}
.stApp {{background:
  radial-gradient(900px 420px at 92% -8%, rgba(20,122,133,.13), transparent 60%),
  radial-gradient(800px 380px at -5% 8%, rgba(37,99,235,.10), transparent 60%),
  #f4f6fb}}
[data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stDecoration"] {{display:none !important}}
#MainMenu, footer {{visibility:hidden}}
.block-container {{max-width:1120px;padding:1.6rem 1rem 0 !important}}

/* hero */
.hero {{position:relative;overflow:hidden;border-radius:22px;padding:26px 30px;color:#fff;margin-bottom:22px;
  background:linear-gradient(120deg,#0f1c3f 0%,#1e3a8a 48%,#0e7490 100%);box-shadow:0 18px 40px -18px rgba(15,28,63,.55)}}
.hero:before,.hero:after {{content:"";position:absolute;border-radius:50%;background:rgba(255,255,255,.07)}}
.hero:before {{width:340px;height:340px;right:-90px;top:-150px}}
.hero:after {{width:220px;height:220px;right:140px;bottom:-140px;background:rgba(255,255,255,.05)}}
.hero .row {{display:flex;align-items:center;gap:18px;position:relative;z-index:1}}
.hero img {{width:66px;height:66px;border-radius:18px;background:#fff;padding:6px;box-shadow:0 6px 18px rgba(0,0,0,.25)}}
.hero .eyebrow {{font-size:11.5px;letter-spacing:1.6px;text-transform:uppercase;opacity:.75;font-weight:600}}
.hero h1 {{font-family:'Plus Jakarta Sans',sans-serif;font-size:31px;font-weight:800;margin:2px 0 4px;color:#fff;padding:0;line-height:1.15}}
.hero p {{margin:0;font-size:14.5px;opacity:.85}}
.chips {{display:flex;gap:8px;flex-wrap:wrap;margin-top:16px;position:relative;z-index:1}}
.chips span {{background:rgba(255,255,255,.12);border:1px solid rgba(255,255,255,.18);
  padding:6px 12px;border-radius:999px;font-size:12.5px;font-weight:500}}

/* step cards */
[data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .step) {{background:#fff;border:1px solid #e6eaf2 !important;border-radius:18px !important;
  box-shadow:0 8px 28px -12px rgba(15,28,63,.12);padding:18px 20px 20px !important;margin-bottom:8px}}
.step {{display:flex;align-items:center;gap:14px;margin:4px 0 6px}}
.step .n {{width:36px;height:36px;border-radius:11px;display:flex;align-items:center;justify-content:center;color:#fff;font-weight:700;
  background:linear-gradient(135deg,#1e3a8a,#0e7490);box-shadow:0 6px 14px -6px rgba(14,116,144,.8);flex:none}}
.step .t {{font-family:'Plus Jakarta Sans',sans-serif !important;font-size:18px;font-weight:700;color:{INK};line-height:1.2}}
.step .s {{font-size:13px;color:#64748b;margin-top:1px}}

/* inputs */
[data-testid="stWidgetLabel"] p {{font-weight:600 !important;color:#334155 !important;font-size:13px !important}}
[data-baseweb="input"], [data-baseweb="select"] > div, [data-baseweb="base-input"] {{border-radius:10px !important;background:#f8fafc !important;border-color:#e2e8f0 !important}}
[data-testid="stFileUploader"] section {{background:#f8fafc;border:1.5px dashed #b6c3d8;border-radius:14px}}
[data-testid="stExpander"] details {{border:1px solid #e6eaf2 !important;border-radius:12px !important;background:#fbfcfe}}
[data-testid="stCaptionContainer"] {{color:#64748b}}

/* buttons */
.stButton > button, [data-testid="stDownloadButton"] button {{border-radius:11px !important;font-weight:600 !important;
  border:1px solid #dbe2ee !important;background:#fff !important;color:{INK} !important;transition:all .15s}}
.stButton > button:hover, [data-testid="stDownloadButton"] button:hover {{transform:translateY(-1px);box-shadow:0 8px 18px -10px rgba(15,28,63,.45)}}
.stButton > button[kind="primary"], [data-testid="stDownloadButton"] button[kind="primary"] {{border:0 !important;color:#fff !important;
  background:linear-gradient(120deg,#1e3a8a,#0e7490) !important;box-shadow:0 10px 22px -12px rgba(14,116,144,.9)}}
.stButton > button:disabled {{opacity:.45;transform:none;box-shadow:none}}
[data-testid="stProgress"] > div > div > div > div {{background:linear-gradient(90deg,#2563eb,#14b8a6) !important}}

/* KPI tiles */
.kpis {{display:grid;grid-template-columns:repeat(var(--n),1fr);gap:12px;margin:6px 0 14px}}
.kpi {{background:linear-gradient(180deg,#fff,#fbfcfe);border:1px solid #e6eaf2;border-radius:14px;padding:12px 14px 12px 16px;position:relative;overflow:hidden}}
.kpi:before {{content:"";position:absolute;left:0;top:0;bottom:0;width:4px;background:var(--c)}}
.kpi .l {{font-size:11.5px;letter-spacing:.8px;text-transform:uppercase;color:#64748b;font-weight:600}}
.kpi .v {{font-family:'Plus Jakarta Sans',sans-serif;font-size:26px;font-weight:800;color:var(--c);line-height:1.2;margin-top:2px}}
.kpi .d {{font-size:12px;color:#94a3b8}}

/* tabs */
.stTabs [data-baseweb="tab-list"] {{gap:6px;background:#eef2f8;padding:5px;border-radius:12px;width:fit-content}}
.stTabs [data-baseweb="tab"] {{border-radius:9px;padding:6px 16px;font-weight:600;color:#475569}}
.stTabs [aria-selected="true"] {{background:#fff !important;color:{INK} !important;box-shadow:0 2px 8px rgba(15,28,63,.10)}}
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] {{display:none}}

.foot {{text-align:center;color:#94a3b8;font-size:12px;padding:26px 0 18px}}
@media (max-width:700px) {{
  .hero {{padding:20px}} .hero h1 {{font-size:23px}} .hero img {{width:52px;height:52px}}
  .kpis {{grid-template-columns:repeat(2,1fr)}}
}}
</style>
"""


def header():
    logo = _logo_b64()
    img = f'<img src="data:image/png;base64,{logo}" alt="GGITS">' if logo else ""
    st.markdown(CSS + f"""
<div class="hero"><div class="row">{img}<div>
<div class="eyebrow">GGITS Jabalpur · RGPV results</div>
<h1>RGPV Result Analyzer</h1>
<p>Download results, get the analysis Excel and a one-page dashboard, in one go.</p></div></div>
<div class="chips"><span>⚡ Captcha solved automatically</span><span>📘 Analysis Excel</span><span>📊 One-page A4 dashboard</span><span>📄 Raw result sheet</span></div></div>
""", unsafe_allow_html=True)


def step(num, title, sub=""):
    box = st.container(border=True)
    box.markdown(f'<div class="step"><span class="n">{num}</span><div><div class="t">{_html.escape(title)}</div>'
                 f'<div class="s">{_html.escape(sub)}</div></div></div>', unsafe_allow_html=True)
    return box


def kpis(items):
    """items: list of (label, value, sub, color)"""
    tiles = "".join(f'<div class="kpi" style="--c:{c}"><div class="l">{_html.escape(str(l))}</div>'
                    f'<div class="v">{_html.escape(str(v))}</div><div class="d">{_html.escape(str(d))}</div></div>'
                    for l, v, d, c in items)
    st.markdown(f'<div class="kpis" style="--n:{len(items)}">{tiles}</div>', unsafe_allow_html=True)


def footer():
    st.markdown('<div class="foot">GGITS Jabalpur · Results fetched live from result.rgpv.ac.in · Nothing is stored</div>',
                unsafe_allow_html=True)
