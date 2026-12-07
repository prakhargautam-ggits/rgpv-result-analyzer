import os
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

import pandas as pd
import streamlit as st

from analysis import load_raw, analyse, subject_columns, subject_key, pretty_code, KNOWN_SUBJECTS, BRANCH_NAMES
from dashboard import build_dashboard
from excel_report import build_excel, raw_excel
from theme import header, step, kpis, footer
from rgpv_scraper import safe_fetch, build_enrollments, enrollments_from_table

ROMAN = {1: "I", 2: "II", 3: "III", 4: "IV", 5: "V", 6: "VI", 7: "VII", 8: "VIII"}
ORD = {1: "1st", 2: "2nd", 3: "3rd", 4: "4th", 5: "5th", 6: "6th", 7: "7th", 8: "8th"}
M_RANGE, M_LIST, M_FILE = "Roll number range", "Upload roll list", "Upload result Excel"

st.set_page_config(page_title="RGPV Result Analyzer · GGITS",
                   page_icon=os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "logo.png"),
                   layout="wide")
header()

ss = st.session_state
ss.setdefault("results", {})      # enrollment -> row dict
ss.setdefault("order", [])        # enrollment order

# ---------------- STEP 1: students & data source ----------------
with step(1, "Select students", "Branch, semester and the students you want"):
    c1, c2, c3, c4 = st.columns(4)
    college = c1.text_input("College code", "0206")
    branch = c2.text_input("Branch code", "AL", help="AL = CSE-AIML, CS = CSE, CD = CSE-DS, IS, EC, ME, CE ...").strip().upper()
    year = c3.text_input("Admission year (2 digits)", "25", max_chars=2)
    semester = c4.selectbox("Semester", list(range(1, 9)), index=0)

    mode = st.segmented_control("Choose students by", [M_RANGE, M_LIST, M_FILE], default=M_RANGE) or M_RANGE

    enrollments, uploaded_result = [], None
    if mode == M_RANGE:
        a, b = st.columns(2)
        start = a.number_input("Start roll (last 3 digits)", 1, 999, 1)
        end = b.number_input("End roll (last 3 digits)", 1, 999, 60)
        with st.expander("Advanced: enrollment prefix"):
            prefix = st.text_input("Enrollment prefix", f"{college}{branch}{year}1",
                                   help="Part of the enrollment number before the last 3 digits. Regular students end with 1")
        if end >= start:
            enrollments = build_enrollments(prefix, start, end)
            st.caption(f"**{len(enrollments)} students** · {enrollments[0]} → {enrollments[-1]}")
    elif mode == M_LIST:
        f = st.file_uploader("Roll list (enrollment numbers in any column)", type=["xlsx", "xls", "csv"])
        if f:
            t = pd.read_csv(f, dtype=str) if f.name.lower().endswith(".csv") else pd.read_excel(f, dtype=str, header=None)
            enrollments = enrollments_from_table(t)
            st.caption(f"**{len(enrollments)} enrollment numbers found**" + (f" · {enrollments[0]} → {enrollments[-1]}" if enrollments else ""))
    else:
        f = st.file_uploader("Result Excel downloaded earlier (this tool's or the Colab format)", type=["xlsx", "xls", "csv"])
        if f:
            uploaded_result = pd.read_csv(f, dtype=str) if f.name.lower().endswith(".csv") else pd.read_excel(f, dtype=str)

n_step = 2
# ---------------- STEP 2: download ----------------
if mode != M_FILE:
    with step(n_step, "Download from RGPV", "Captchas are solved automatically · keep this tab open while it runs"):
        with st.expander("Speed settings"):
            workers = st.slider("Students fetched in parallel (more = faster, but RGPV may block)", 1, 4, 1)
            wait = st.slider("Wait after captcha (seconds)", 2.0, 8.0, 5.0, 0.5)
        est = len(enrollments) * (wait + 4) / max(workers, 1) / 60

        b1, b2, b3, sp = st.columns([1.1, 1.3, 0.7, 1.6])
        go = b1.button("Start download", type="primary", disabled=not enrollments, width="stretch")
        retry = b2.button("Retry failed / captcha", disabled=not ss.results, width="stretch")
        if b3.button("Reset", width="stretch"):
            ss.results, ss.order = {}, []
            st.rerun()
        if enrollments:
            sp.caption(f"⏱ About {max(est, 1):.0f} min for {len(enrollments)} students")

        todo = []
        if go:
            ss.order = list(enrollments)
            todo = [e for e in enrollments if ss.results.get(e, {}).get("_status") not in ("ok", "not_found")]
        elif retry:
            todo = [e for e in ss.order if ss.results.get(e, {}).get("_status") not in ("ok", "not_found")]

        if todo:
            bar = st.progress(0.0, text="Starting…")
            live = st.empty()
            done = 0
            t0 = time.time()
            with ThreadPoolExecutor(max_workers=workers) as ex:
                futs = {ex.submit(safe_fetch, e, str(semester), 1, 2, wait): e for e in todo}
                for fu in as_completed(futs):
                    e = futs[fu]
                    row = fu.result()
                    ss.results[e] = row
                    done += 1
                    eta = (time.time() - t0) / done * (len(todo) - done) / 60
                    icon = {"ok": "✅", "not_found": "❌"}.get(row["_status"], "⚠️")
                    nm = row.get("Student's Name", "")
                    bar.progress(done / len(todo), text=f"{done}/{len(todo)} · {icon} {e} {nm} · ~{eta:.0f} min left")
                    live.caption(f"Last: {e} → {nm} · SGPA {row.get('SGPA')} · {row.get('Result Decision')}")
            bar.progress(1.0, text="Download complete ✅")

        if ss.results:
            rows = [ss.results[e] for e in ss.order if e in ss.results]
            stat = pd.Series([r["_status"] for r in rows]).value_counts().to_dict()
            kpis([("Fetched", stat.get("ok", 0), "results downloaded", "#0e7490"),
                  ("Not published", stat.get("not_found", 0), "no result on RGPV", "#64748b"),
                  ("Captcha / error", sum(v for k, v in stat.items() if k not in ("ok", "not_found")), "use Retry", "#d97706"),
                  ("Total", len(ss.order), "students", "#1e3a8a")])
            uploaded_result = pd.DataFrame(rows)
    n_step += 1

# ---------------- STEP 3: report details ----------------
if uploaded_result is not None and len(uploaded_result):
    df = load_raw(uploaded_result)
    if df.empty:
        st.error("No valid enrollment numbers found in this file.")
        st.stop()

    with step(n_step, "Report details", "Printed on the Excel and the dashboard"):
        br_codes = df["Enrollment Number"].str[4:6].unique().tolist()
        yr = int(df["Enrollment Number"].str[6:8].mode()[0])
        d1, d2, d3 = st.columns(3)
        dept = d1.text_input("Department", f"Department of {BRANCH_NAMES.get(br_codes[0], br_codes[0])}" if len(br_codes) == 1 else "Department of CSE-AIML")
        branch_label = d2.text_input("Branch / section label", BRANCH_NAMES.get(br_codes[0], br_codes[0]) if len(br_codes) == 1 else "Mixed Branches")
        batch = d3.text_input("Batch", f"20{yr:02d}-20{yr + 4:02d}")
        d4, d5, d6 = st.columns(3)
        sem_no = d4.selectbox("Semester (on report)", list(range(1, 9)), index=int(semester) - 1)
        session = d5.text_input("Session (optional)", "")
        college_name = d6.text_input("College", "Gyan Ganga Institute of Technology & Sciences, Jabalpur (M.P.)")

        keep_np = st.toggle("Include 'Not Published' students in the student list", value=True)
        if not keep_np:
            df = df[df["Result Decision"].astype(str).str.strip().isin(["-", "", "N/A"]) == False].reset_index(drop=True)

        subs = subject_columns(df)
        with st.expander("Subject names (edit if needed)"):
            names = pd.DataFrame({"Column": subs, "Code": [pretty_code(c) for c in subs],
                                  "Subject name": [KNOWN_SUBJECTS.get(subject_key(c)[0], pretty_code(c)) for c in subs]})
            names = st.data_editor(names, hide_index=True, disabled=["Column", "Code"], width="stretch",
                                   column_config={"Column": None})
        subject_names = dict(zip(names["Column"], names["Subject name"]))
    n_step += 1

    meta = dict(college=college_name, department=dept, dept_short=dept.replace("Department of ", ""),
                program="B.Tech", sem_roman=ROMAN[sem_no], sem_ordinal=ORD[sem_no], batch=batch,
                branch_label=branch_label, session=session)
    an = analyse(df, subject_names)

    with step(n_step, "Results & reports", "Download the Excel, the dashboard or the raw result"):
        kpis([("Appeared", an["appeared"], f"{an['not_published']} not published" if an["not_published"] else "result published", "#1e3a8a"),
              ("Passed", an["passed"], f"incl. {an['grace']} with grace", "#16a34a"),
              ("Pass %", f"{an['pass_pct']:.1f}%", "cleared all papers", "#0e7490"),
              ("Failed", an["failed"], f"{an['failed'] * 100 / an['appeared']:.1f}% of appeared" if an["appeared"] else "", "#dc2626"),
              ("Avg SGPA", f"{an['avg_sgpa']:.2f}", "batch mean", "#7c3aed")])

        tag = f"{branch_label.replace(' ', '_')}_Sem{sem_no}_{batch}"
        html = build_dashboard(an, meta)
        x1, x2, x3 = st.columns(3)
        x1.download_button("📘 Result Analysis Excel", build_excel(an, meta), f"Result_Analysis_{tag}.xlsx",
                           "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", type="primary",
                           width="stretch")
        x2.download_button("📊 Dashboard (HTML → PDF)", html.encode(), f"Dashboard_{tag}.html", "text/html",
                           width="stretch")
        x3.download_button("📄 Raw result sheet", raw_excel(df), f"RGPV_Result_{tag}.xlsx",
                           "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", width="stretch")
        st.caption("Open the dashboard file and click **Save as PDF** for a one-page A4 PDF.")

        tabs = st.tabs(["Dashboard preview", "Subject-wise", "Students"])
        with tabs[0]:
            st.iframe(html, height=1250)
        with tabs[1]:
            st.dataframe(pd.DataFrame([{"Code": s["code"], "Subject": s["name"], "Appeared": s["appeared"],
                                        "Pass": s["pass"], "Fail": s["fail"], "Absent": s["absent"],
                                        "Pass %": round(s["pass_pct"], 2)} for s in an["subjects"]]),
                         hide_index=True, width="stretch")
        with tabs[2]:
            st.dataframe(df[["Enrollment Number", "Student's Name"] + subs + ["SGPA", "CGPA", "Result Decision"]],
                         hide_index=True, width="stretch")

footer()
