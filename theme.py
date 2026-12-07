"""Official portal look (government-site style) for the Streamlit app."""
import base64
import os
from datetime import datetime

import streamlit as st

NAVY = "#0b2f6b"
SAFFRON = "#ff9933"
GREEN = "#138808"


def _logo_b64():
    p = os.path.join(os.path.dirname(__file__), "assets", "logo.png")
    if os.path.exists(p):
        with open(p, "rb") as f:
            return base64.b64encode(f.read()).decode()
    return ""


CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans:wght@400;500;600;700&family=Noto+Sans+Devanagari:wght@500;700&family=Noto+Serif:wght@600;700&display=swap');
html, body, [class*="css"], .stApp, input, textarea, button, select {{font-family:'Noto Sans','Noto Sans Devanagari',Arial,sans-serif !important}}
.stApp {{background:#eef1f6;overflow-x:hidden}}
[data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stDecoration"] {{display:none !important}}
#MainMenu, footer {{visibility:hidden}}
.block-container {{max-width:1180px;padding:0 1rem !important}}

/* ---- top tricolour + utility strip ---- */
.full {{width:100vw;margin-left:calc(50% - 50vw)}}
.wrap {{max-width:1180px;margin:0 auto;padding:0 1rem}}
.gov-tri {{height:6px;background:linear-gradient(90deg,{SAFFRON} 0 33.33%,#ffffff 33.33% 66.66%,{GREEN} 66.66%)}}
.gov-util {{background:#1f2937;color:#d1d5db;font-size:11.5px;padding:5px 0}}
.gov-util .wrap {{display:flex;justify-content:space-between}}
.gov-util b {{color:#fff;font-weight:600}}

/* ---- masthead ---- */
.gov-mast {{background:#fff;padding:14px 0;border-bottom:1px solid #d7dde8}}
.gov-mast .in {{display:flex;align-items:center;gap:16px}}
.gov-mast img {{width:76px;height:76px}}
.gov-mast .t1 {{font-family:'Noto Sans Devanagari',sans-serif;font-size:15px;color:#374151;font-weight:500}}
.gov-mast .t2 {{font-family:'Noto Serif',serif;font-size:27px;font-weight:700;color:{NAVY};line-height:1.15}}
.gov-mast .t3 {{font-size:12.5px;color:#4b5563;margin-top:2px}}
.gov-mast .seal {{margin-left:auto;text-align:right;font-size:11.5px;color:#4b5563;border-left:3px solid {SAFFRON};padding-left:12px}}
.gov-mast .seal b {{display:block;color:{NAVY};font-size:13px}}

/* ---- navy nav bar ---- */
.gov-nav {{background:{NAVY};margin-bottom:18px;border-bottom:3px solid {SAFFRON}}}
.gov-nav .wrap {{display:flex;gap:2px}}
.gov-nav span {{color:#fff;font-size:13px;font-weight:600;padding:10px 16px;letter-spacing:.2px}}
.gov-nav span.on {{background:#123f8a}}
.gov-nav span.r {{margin-left:auto;font-weight:400;opacity:.85}}

/* ---- notice ticker ---- */
.gov-notice {{background:#fff8e6;border:1px solid #f3d9a4;border-left:5px solid {SAFFRON};padding:8px 14px;font-size:13px;color:#5b4410;border-radius:3px;margin-bottom:16px}}
.gov-notice b {{color:#9a5b00}}

/* ---- section panels ---- */
.gov-sec {{display:flex;align-items:center;gap:10px;background:{NAVY};color:#fff;padding:9px 14px;border-radius:4px 4px 0 0;margin-top:20px}}
.gov-sec .n {{background:{SAFFRON};color:#1f2937;font-weight:700;width:26px;height:26px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:13px}}
.gov-sec .h {{font-weight:700;font-size:15.5px;letter-spacing:.3px}}
.gov-sec .s {{margin-left:auto;font-size:12px;opacity:.8}}
.gov-rule {{height:3px;background:linear-gradient(90deg,{SAFFRON},#fff,{GREEN});margin-bottom:12px}}

/* ---- widgets ---- */
label, [data-testid="stWidgetLabel"] p {{font-weight:600 !important;color:#1f2937 !important;font-size:13.5px !important}}
[data-baseweb="input"], [data-baseweb="select"] > div, [data-testid="stNumberInput"] > div > div {{border-radius:3px !important}}
[data-testid="stTextInput"] input, [data-testid="stNumberInput"] input {{background:#fff}}
.stButton > button, [data-testid="stDownloadButton"] button {{border-radius:3px !important;font-weight:600 !important;border:1px solid {NAVY} !important;color:{NAVY} !important;background:#fff !important}}
.stButton > button[kind="primary"], [data-testid="stDownloadButton"] button[kind="primary"] {{background:{NAVY} !important;color:#fff !important}}
.stButton > button:hover, [data-testid="stDownloadButton"] button:hover {{border-color:{SAFFRON} !important;box-shadow:0 0 0 2px #ffd9a8}}
.stButton > button:disabled {{opacity:.45}}
[data-testid="stExpander"] {{background:#fff;border:1px solid #d7dde8 !important;border-radius:3px}}
[data-testid="stRadio"] > div {{background:#fff;border:1px solid #d7dde8;border-radius:3px;padding:8px 12px}}
[data-testid="stFileUploader"] section {{background:#fff;border:1.5px dashed #9fb0cf;border-radius:3px}}
[data-testid="stProgress"] > div > div > div > div {{background:linear-gradient(90deg,{SAFFRON},{GREEN}) !important}}
[data-testid="stCaptionContainer"] {{color:#374151}}

/* ---- stat tiles ---- */
[data-testid="stMetric"] {{background:#fff;border:1px solid #d7dde8;border-top:4px solid {NAVY};border-radius:3px;padding:10px 14px}}
[data-testid="stMetricLabel"] p {{text-transform:uppercase;font-size:11.5px !important;letter-spacing:.6px;color:#4b5563 !important}}
[data-testid="stMetricValue"] {{color:{NAVY};font-weight:700}}

/* ---- tabs ---- */
.stTabs [data-baseweb="tab-list"] {{gap:4px;border-bottom:2px solid {NAVY}}}
.stTabs [data-baseweb="tab"] {{background:#dfe5f0;border-radius:3px 3px 0 0;padding:6px 16px;font-weight:600}}
.stTabs [aria-selected="true"] {{background:{NAVY} !important;color:#fff !important}}
.stTabs [data-baseweb="tab-highlight"] {{display:none}}

/* ---- footer ---- */
.gov-foot {{background:#14213d;color:#cbd5e1;margin-top:34px;padding:18px 0 10px;font-size:12px}}
.gov-foot .g {{display:grid;grid-template-columns:1.4fr 1fr 1fr;gap:20px}}
.gov-foot b {{color:#fff;display:block;margin-bottom:4px;font-size:13px}}
.gov-foot .c {{border-top:1px solid #2d3b5c;margin-top:12px;padding-top:8px;text-align:center;color:#94a3b8;font-size:11.5px}}
@media (max-width:700px){{.gov-mast .seal,.gov-nav span.r,.gov-util .wrap span:last-child{{display:none}} .gov-mast .t2{{font-size:20px}} .gov-mast img{{width:56px;height:56px}} .gov-sec .s{{display:none}} .gov-foot .g{{grid-template-columns:1fr}}}}
</style>
"""


def header():
    logo = _logo_b64()
    img = f'<img src="data:image/png;base64,{logo}" alt="GGITS">' if logo else ""
    today = datetime.now().strftime("%d %B %Y")
    st.markdown(CSS + f"""
<div class="full gov-tri"></div>
<div class="full gov-util"><div class="wrap"><span><b>Gyan Ganga Institute of Technology &amp; Sciences, Jabalpur</b> · Affiliated to RGPV, Bhopal</span><span>{today}</span></div></div>
<div class="full gov-mast"><div class="wrap in">{img}
<div><div class="t1">आरजीपीवी परिणाम विश्लेषण पोर्टल</div>
<div class="t2">RGPV Result Analysis Portal</div>
<div class="t3">Result Download · Official Analysis Report · One-page Dashboard</div></div>
<div class="seal"><b>GGITS, Jabalpur (M.P.)</b>For faculty &amp; class coordinators</div></div></div>
<div class="full gov-nav"><div class="wrap"><span class="on">Result Analysis</span><span class="r">Data source: result.rgpv.ac.in</span></div></div>
<div class="gov-notice"><b>Notice:</b> Enter the branch, semester and roll numbers, or upload a roll list. Keep this page open while results are being downloaded.</div>
""", unsafe_allow_html=True)


def section(num, title, sub=""):
    st.markdown(f'<div class="gov-sec"><span class="n">{num}</span><span class="h">{title}</span>'
                f'<span class="s">{sub}</span></div><div class="gov-rule"></div>', unsafe_allow_html=True)


def footer():
    yr = datetime.now().year
    st.markdown(f"""
<div class="full gov-foot"><div class="wrap"><div class="g">
<div><b>Gyan Ganga Institute of Technology &amp; Sciences</b>Bargi Hills, Jabalpur (M.P.)<br>Affiliated to Rajiv Gandhi Proudyogiki Vishwavidyalaya, Bhopal</div>
<div><b>Reports generated</b>Result Analysis Excel<br>One-page A4 Dashboard<br>Downloaded result sheet</div>
<div><b>Data</b>Results are fetched from result.rgpv.ac.in at the time of use. Nothing is stored on this portal.</div>
</div><div class="c">© {yr} GGITS, Jabalpur · RGPV Result Analysis Portal</div></div></div>
""", unsafe_allow_html=True)
