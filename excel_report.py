"""Builds the official one-sheet Result Analysis workbook (GGITS format).
Grade counts, pass % and fail counts are live Excel formulas over the student table."""
import io
import openpyxl
from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
from openpyxl.utils import get_column_letter as L

from analysis import EXCEL_GRADES, subject_columns

thin = Side(style="thin")
B = Border(left=thin, right=thin, top=thin, bottom=thin)
C = Alignment(horizontal="center", vertical="center", wrap_text=True)
LFT = Alignment(horizontal="left", vertical="center", wrap_text=True)
GREY = PatternFill("solid", fgColor="D9D9D9")
HEAD = PatternFill("solid", fgColor="DDEBF7")
WORDS = ["one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten",
         "eleven", "twelve", "thirteen", "fourteen", "fifteen"]


def build_excel(an: dict, meta: dict) -> bytes:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Result Analysis"
    df = an["df"]
    subs = an["subjects"]
    k = len(subs)
    last_col = max(18, 3 + k + 4)
    LC = L(last_col)

    def put(cell, v, f="Arial", sz=10, b=False, al=C, border=True, fill=None, nf=None, color=None):
        c = ws[cell]
        c.value = v
        c.font = Font(name=f, size=sz, bold=b, color=color)
        c.alignment = al
        if border:
            c.border = B
        if fill:
            c.fill = fill
        if nf:
            c.number_format = nf
        return c

    def box(rng):
        for row in ws[rng]:
            for c in row:
                c.border = B

    def merge(rng, v, border=True, **kw):
        put(rng.split(":")[0], v, border=border, **kw)
        ws.merge_cells(rng)
        if border:
            box(rng)

    # ---------- header ----------
    merge(f"A1:{LC}1", meta["college"], border=False, f="Times New Roman", sz=14, b=True)
    merge(f"A2:{LC}2", meta["department"], border=False, f="Times New Roman", sz=12, b=True)
    merge(f"A3:{LC}3", f"{meta['program']} {meta['sem_roman']} SEMESTER", border=False, f="Times New Roman", sz=12, b=True)
    merge(f"A4:{LC}4", "Result Analysis", border=False, f="Times New Roman", sz=14, b=True)
    merge(f"A5:{LC}5", f"Branch: {meta['branch_label']}", border=False, f="Times New Roman", sz=11, b=True)
    merge(f"A6:{LC}6", f"Batch: {meta['batch']}" + (f"     Session: {meta['session']}" if meta.get("session") else ""),
          border=False, f="Times New Roman", sz=11, b=True)
    merge(f"A7:{LC}7", f"Semester: {meta['sem_ordinal']}", border=False, f="Times New Roman", sz=11, b=True)

    # ---------- layout ----------
    n = len(df)
    SUB_TOP = 10
    SUB_END = SUB_TOP + k - 1
    maxf = max(5, max([s for s in an["fail_dist"]] or [0]))
    FN_TOP = SUB_END + 2
    OV = FN_TOP + maxf + 1
    show_br = len(an["branches"]) > 1
    BR = OV + 4
    TOP = (BR + len(an["branches"]) + 3) if show_br else (OV + 4)
    top_rows = max(len(an["top_sgpa"]), len(an["top_cgpa"]))
    ST = TOP + 3 + top_rows + 2
    D0 = ST + 3
    D1 = D0 + n - 1
    sc = {i: L(4 + i) for i in range(k)}
    SG, CG, RES, NF = L(4 + k), L(5 + k), L(6 + k), L(7 + k)

    # ---------- subject-wise grade table ----------
    put("A8", "SUBJECT CODE", f="Times New Roman", sz=9, b=True, fill=HEAD); ws.merge_cells("A8:A9"); box("A8:A9")
    put("B8", "FULL SUBJECT NAME", f="Times New Roman", sz=9, b=True, fill=HEAD); ws.merge_cells("B8:B9"); box("B8:B9")
    merge("C8:M8", "NUMBER OF STUDENTS HAVING GRADES:", f="Times New Roman", sz=9, b=True, fill=HEAD)
    merge("N8:Q8", "TOTAL STUDENTS", f="Times New Roman", sz=9, b=True, fill=HEAD)
    for j, g in enumerate(EXCEL_GRADES):
        put(f"{L(3 + j)}9", g, f="Times New Roman", sz=9, b=True, fill=HEAD)
    for j, h in enumerate(["APPEARED", "PASS", "PASS%", "FAIL%"]):
        put(f"{L(14 + j)}9", h, f="Times New Roman", sz=9, b=True, fill=HEAD)
    for i, s in enumerate(subs):
        r = SUB_TOP + i
        rng = f"${sc[i]}${D0}:${sc[i]}${D1}"
        put(f"A{r}", s["code"], sz=8, b=True)
        put(f"B{r}", s["name"], sz=9, al=LFT)
        for j, g in enumerate(EXCEL_GRADES):
            crit = g.replace("*", "~*")
            put(f"{L(3 + j)}{r}", f'=COUNTIF({rng},"{crit}")')
        put(f"N{r}", f"=SUM(C{r}:L{r})")
        put(f"O{r}", f"=SUM(C{r}:K{r})")
        put(f"P{r}", f"=IF(N{r}=0,0,O{r}*100/N{r})", nf="0.00")
        put(f"Q{r}", f"=IF(N{r}=0,0,L{r}*100/N{r})", nf="0.00")

    # ---------- fail in n subjects ----------
    for f in range(1, maxf + 1):
        r = FN_TOP + f - 1
        w = WORDS[f - 1] if f <= len(WORDS) else str(f)
        merge(f"A{r}:B{r}", f"Number of student fail in {w} subject", b=True, al=LFT)
        put(f"C{r}", f"=COUNTIF(${NF}${D0}:${NF}${D1},{f})")

    # ---------- overall ----------
    merge(f"A{OV}:G{OV}", "Overall Result", sz=13, b=True, fill=HEAD)
    h, v = OV + 1, OV + 2
    put(f"A{h}", "Total Student Appeared", b=True)
    put(f"B{h}", "Total Student Pass", b=True)
    put(f"C{h}", "Pass %", b=True)
    merge(f"D{h}:E{h}", "Total Student Fail", b=True)
    merge(f"F{h}:G{h}", "Fail %", b=True)
    put(f"A{v}", f'=COUNTIF({RES}{D0}:{RES}{D1},"<>-")')
    put(f"B{v}", f'=COUNTIF({RES}{D0}:{RES}{D1},"PASS*")')
    put(f"C{v}", f"=IF(A{v}=0,0,B{v}*100/A{v})", nf="0.00")
    merge(f"D{v}:E{v}", f"=A{v}-B{v}")
    merge(f"F{v}:G{v}", f"=IF(A{v}=0,0,D{v}*100/A{v})", nf="0.00")
    note = "Pass includes PASS WITH GRACE."
    if an["not_published"]:
        note = f"{an['not_published']} student(s) result not published / not fetched, excluded. " + note
    put(f"H{v}", note, sz=8, al=LFT, border=False)

    # ---------- branch-wise ----------
    if show_br:
        merge(f"A{BR - 1}:G{BR - 1}", "Branch-wise Result", sz=13, b=True, fill=HEAD)
        for j, hd in enumerate(["Branch", "Total Students", "Result Published", "Pass", "Fail", "Pass %"]):
            put(f"{L(1 + j)}{BR}", hd, b=True)
        for i, br in enumerate(an["branches"]):
            r = BR + 1 + i
            pat = f'"????{br["code"]}*"'
            put(f"A{r}", f'{br["code"]} ({br["name"]})')
            put(f"B{r}", f"=COUNTIF($B${D0}:$B${D1},{pat})")
            put(f"C{r}", f'=COUNTIFS($B${D0}:$B${D1},{pat},${RES}${D0}:${RES}${D1},"<>-")')
            put(f"D{r}", f'=COUNTIFS($B${D0}:$B${D1},{pat},${RES}${D0}:${RES}${D1},"PASS*")')
            put(f"E{r}", f"=C{r}-D{r}")
            put(f"F{r}", f"=IF(C{r}=0,0,D{r}*100/C{r})", nf="0.00")

    # ---------- top 10 SGPA (A-D) and CGPA (F-I) ----------
    def top_block(c0, title, items, label):
        cols = [L(c0 + i) for i in range(4)]
        merge(f"{cols[0]}{TOP}:{cols[3]}{TOP}", title, b=True, color="0000FF", fill=HEAD)
        for col, hd in zip(cols, ["Rank", "Enrollment", "Name of students", label]):
            put(f"{col}{TOP + 1}", hd, b=True, color="0000FF")
            ws.merge_cells(f"{col}{TOP + 1}:{col}{TOP + 2}")
            box(f"{col}{TOP + 1}:{col}{TOP + 2}")
        r = TOP + 3
        i = 0
        while i < len(items):
            j = i
            while j < len(items) and items[j]["rank"] == items[i]["rank"]:
                j += 1
            s = r
            for it in items[i:j]:
                put(f"{cols[1]}{r}", it["enroll"], f="Verdana", sz=8)
                put(f"{cols[2]}{r}", it["name"].upper(), f="Verdana", sz=8, al=LFT)
                r += 1
            put(f"{cols[0]}{s}", items[i]["rank"], f="Verdana", sz=8)
            put(f"{cols[3]}{s}", items[i]["value"], f="Verdana", sz=8, nf="0.00")
            if r - 1 > s:
                for col in (cols[0], cols[3]):
                    ws.merge_cells(f"{col}{s}:{col}{r - 1}")
                    box(f"{col}{s}:{col}{r - 1}")
            i = j

    top_block(1, "Top 10 Students WRT SGPA", an["top_sgpa"], "SGPA")
    top_block(6, "Top 10 Students WRT CGPA", an["top_cgpa"], "CGPA")

    # ---------- subject-wise result description ----------
    merge(f"A{ST}:{NF}{ST}", "SUBJECTWISE RESULT DESCRIPTION", f="Verdana", sz=9, b=True, fill=HEAD)
    h1, h2 = ST + 1, ST + 2
    if k:
        merge(f"D{h1}:{sc[k - 1]}{h1}", "SUBJECT CODES", sz=8, b=True)
    merge(f"{RES}{h1}:{NF}{h1}", "RESULT STATUS", sz=8, b=True)
    for col, hd in zip(["A", "B", "C", SG, CG], ["S.N.", "Enrollment", "Name of students", "SGPA", "CGPA"]):
        put(f"{col}{h2}", hd, sz=8, b=True)
        ws[f"{col}{h1}"].border = B
    put(f"{RES}{h2}", "Result", sz=8, b=True)
    put(f"{NF}{h2}", "No. of Fail Subjects", sz=8, b=True)
    for i, s in enumerate(subs):
        short = s["name"] if len(s["name"]) <= 14 else s["code"]
        put(f"{sc[i]}{h2}", f"{short}\n{s['code']}" if short != s["code"] else s["code"], sz=7, b=True)

    cols = subject_columns(df)
    for i, (_, st) in enumerate(df.iterrows()):
        r = D0 + i
        pub = str(st.get("Result Decision", "-")).strip() not in ("-", "", "N/A")
        put(f"A{r}", i + 1, f="Verdana", sz=8)
        put(f"B{r}", st["Enrollment Number"], f="Verdana", sz=8)
        put(f"C{r}", st["Student's Name"], f="Verdana", sz=8, al=LFT)
        for j, c in enumerate(cols):
            g = st.get(c, "") or ""
            cell = put(f"{sc[j]}{r}", g if g else "-", f="Verdana", sz=8)
            if g in ("F", "F (ABS)"):
                cell.font = Font(name="Verdana", size=8, bold=True, color="C00000")
        for col, key in ((SG, "SGPA"), (CG, "CGPA")):
            try:
                val = float(st.get(key))
            except (TypeError, ValueError):
                val = "-"
            put(f"{col}{r}", val, f="Verdana", sz=8, nf="0.00")
        put(f"{RES}{r}", st.get("Result Decision", "-") if pub else "-", f="Calibri", sz=10, al=LFT)
        put(f"{NF}{r}", f'=IF({RES}{r}="-","-",COUNTIF(D{r}:{sc[k - 1] if k else "D"}{r},"F*"))', f="Verdana", sz=8)
        if not pub:
            for cc in range(1, 8 + k):
                ws.cell(row=r, column=cc).fill = GREY

    # ---------- widths / print ----------
    for i in range(1, last_col + 1):
        ws.column_dimensions[L(i)].width = 7.5
    ws.column_dimensions["A"].width = 11
    ws.column_dimensions["B"].width = 26
    ws.column_dimensions["C"].width = 26
    ws.column_dimensions[RES].width = max(ws.column_dimensions[RES].width, 30)
    ws.column_dimensions["H"].width = max(ws.column_dimensions["H"].width, 26)
    ws.row_dimensions[9].height = 26
    ws.row_dimensions[h2].height = 40
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True

    # ---------- raw sheet ----------
    raw = wb.create_sheet("Downloaded Result")
    out_cols = ["Enrollment Number", "Student's Name"] + cols + ["SGPA", "CGPA", "Result Decision"]
    raw.append(["S. No"] + out_cols)
    for c in raw[1]:
        c.font = Font(name="Arial", bold=True, size=9)
        c.fill = HEAD
        c.border = B
        c.alignment = C
    for i, (_, st) in enumerate(df.iterrows()):
        raw.append([i + 1] + [st.get(c, "") for c in out_cols])
    for row in raw.iter_rows(min_row=2):
        for c in row:
            c.font = Font(name="Arial", size=9)
            c.border = B
    raw.column_dimensions["B"].width = 16
    raw.column_dimensions["C"].width = 28
    raw.column_dimensions[L(len(out_cols) + 1)].width = 34

    bio = io.BytesIO()
    wb.save(bio)
    return bio.getvalue()


def raw_excel(df) -> bytes:
    cols = ["Enrollment Number", "Student's Name"] + subject_columns(df) + ["SGPA", "CGPA", "Result Decision"]
    out = df[[c for c in cols if c in df.columns]].copy()
    out.insert(0, "S. No", range(1, len(out) + 1))
    bio = io.BytesIO()
    out.to_excel(bio, index=False)
    return bio.getvalue()
