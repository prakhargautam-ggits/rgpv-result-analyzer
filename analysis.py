"""Result analysis: turns the downloaded RGPV sheet into the numbers used by the
Excel report and the dashboard."""
import re
import pandas as pd

FIXED = ["S. No", "Enrollment Number", "Student's Name", "SGPA", "CGPA", "Result Decision", "_status", "_error"]
EXCEL_GRADES = ["A+", "A", "B+", "B", "C+", "C", "C*", "D", "D*", "F", "F (ABS)"]
DASH_GRADES = ["A+", "A", "B+", "B", "C+", "C", "D", "F", "ABS"]

# Common RGPV subject names (editable in the app; unknown codes fall back to the code)
KNOWN_SUBJECTS = {
    "BT101": "Engineering Chemistry", "BT102": "Mathematics-I", "BT103": "English for Communication",
    "BT104": "Basic Electrical & Electronics Engg.", "BT105": "Engineering Graphics",
    "BT106": "Manufacturing Practices", "BT201": "Engineering Physics", "BT202": "Mathematics-II",
    "BT203": "Basic Mechanical Engg.", "BT204": "Basic Civil Engg. & Mechanics",
    "BT205": "Basic Computer Engg.", "BT206": "Language Lab & Seminars",
}

BRANCH_NAMES = {
    "AL": "CSE-AIML", "CS": "CSE", "CD": "CSE-DS", "IS": "CSE-IoT", "EC": "ECE", "EX": "EX",
    "EE": "EE", "ME": "ME", "CE": "Civil", "RA": "Robotics & Automation", "IT": "IT", "AD": "AI & DS",
}


def norm_grade(g) -> str:
    if g is None or (isinstance(g, float) and pd.isna(g)):
        return ""
    g = str(g).strip().upper().replace("##", "*")
    if g in ("NAN", "NONE", "-"):
        return ""
    if "ABS" in g:
        return "F (ABS)"
    return g


def subject_key(col: str):
    """'BT101- [T]' -> ('BT101', 'T')"""
    m = re.match(r"^\s*([A-Z]{2,4})\s*-?\s*(\d{3})", str(col).upper())
    base = (m.group(1) + m.group(2)) if m else str(col).strip()
    kind = "P" if "[P]" in str(col).upper() else ("T" if "[T]" in str(col).upper() else "")
    return base, kind


def pretty_code(col: str) -> str:
    base, kind = subject_key(col)
    m = re.match(r"([A-Z]+)(\d+)", base)
    s = f"{m.group(1)}-{m.group(2)}" if m else base
    return f"{s}[{kind}]" if kind else s


def is_fail(g: str) -> bool:
    return g == "F" or g == "F (ABS)"


def load_raw(df: pd.DataFrame) -> pd.DataFrame:
    """Clean an uploaded or downloaded result table."""
    df = df.copy()
    df.columns = [str(c).strip() for c in df.columns]
    ren = {}
    for c in df.columns:
        lc = c.lower()
        if "enroll" in lc or lc in ("roll no", "roll number"):
            ren[c] = "Enrollment Number"
        elif "name" in lc:
            ren[c] = "Student's Name"
        elif lc == "sgpa":
            ren[c] = "SGPA"
        elif lc == "cgpa":
            ren[c] = "CGPA"
        elif "result" in lc:
            ren[c] = "Result Decision"
    df = df.rename(columns=ren)
    df = df[df["Enrollment Number"].notna()]
    df["Enrollment Number"] = df["Enrollment Number"].astype(str).str.strip().str.upper()
    df = df[df["Enrollment Number"].str.match(r"^\d{4}[A-Z]{2}\d{6}$")]
    for c in subject_columns(df):
        df[c] = df[c].map(norm_grade)
    for c in ("SGPA", "CGPA", "Result Decision", "Student's Name"):
        if c not in df.columns:
            df[c] = "-"
    return df.reset_index(drop=True)


def subject_columns(df):
    cols = [c for c in df.columns if c not in FIXED and not str(c).startswith("_")]
    # theory first, then practical, keeping RGPV order inside each group
    th = [c for c in cols if subject_key(c)[1] != "P"]
    pr = [c for c in cols if subject_key(c)[1] == "P"]
    return th + pr


def is_published(row) -> bool:
    r = str(row.get("Result Decision", "-")).strip().upper()
    return r not in ("-", "", "N/A", "NAN")


def analyse(df: pd.DataFrame, subject_names: dict | None = None) -> dict:
    subject_names = subject_names or {}
    subs = subject_columns(df)
    pub = df[df.apply(is_published, axis=1)].copy()
    pub["SGPA_N"] = pd.to_numeric(pub["SGPA"], errors="coerce")
    pub["CGPA_N"] = pd.to_numeric(pub["CGPA"], errors="coerce")
    res = pub["Result Decision"].astype(str).str.upper()
    pub["is_pass"] = res.str.contains("PASS")
    pub["is_grace"] = res.str.contains("GRACE")
    pub["fail_count"] = pub[subs].apply(lambda r: sum(is_fail(g) for g in r), axis=1) if subs else 0

    subjects = []
    for c in subs:
        g = pub[c].fillna("")
        base, kind = subject_key(c)
        cnt = {k: int((g == k).sum()) for k in EXCEL_GRADES}
        absent = cnt["F (ABS)"]
        taken = int((g != "").sum())
        appeared = taken - absent
        passed = appeared - cnt["F"]
        subjects.append({
            "col": c, "code": pretty_code(c), "base": base, "kind": kind or "T",
            "name": subject_names.get(c) or KNOWN_SUBJECTS.get(base, pretty_code(c)),
            "counts": cnt, "absent": absent, "appeared": appeared, "pass": passed,
            "fail": cnt["F"], "pass_pct": (passed * 100 / appeared) if appeared else 0.0,
            "dash": {
                "A+": cnt["A+"], "A": cnt["A"], "B+": cnt["B+"], "B": cnt["B"], "C+": cnt["C+"],
                "C": cnt["C"] + cnt["C*"], "D": cnt["D"] + cnt["D*"], "F": cnt["F"], "ABS": absent,
            },
        })

    n_app = len(pub)
    n_pass = int(pub["is_pass"].sum())
    n_grace = int(pub["is_grace"].sum())

    def dense_top(col, k=10):
        t = pub.dropna(subset=[col]).copy()
        t["rank"] = t[col].rank(method="dense", ascending=False).astype(int)
        t = t[t["rank"] <= k].sort_values(["rank", "Enrollment Number"])
        return [{"rank": int(r["rank"]), "enroll": r["Enrollment Number"],
                 "name": str(r["Student's Name"]).title(), "value": float(r[col])} for _, r in t.iterrows()]

    fail_dist = pub.loc[~pub["is_pass"], "fail_count"].value_counts().sort_index()
    fail_dist = {int(k): int(v) for k, v in fail_dist.items() if k > 0}

    branches = []
    codes = df["Enrollment Number"].str[4:6]
    for b in codes.value_counts().index:
        sub = pub[pub["Enrollment Number"].str[4:6] == b]
        tot = int((codes == b).sum())
        p = int(sub["is_pass"].sum())
        branches.append({"code": b, "name": BRANCH_NAMES.get(b, b), "total": tot, "published": len(sub),
                         "pass": p, "fail": len(sub) - p, "pass_pct": p * 100 / len(sub) if len(sub) else 0.0})

    return {
        "df": df, "pub": pub, "subjects": subjects, "subject_cols": subs,
        "total": len(df), "appeared": n_app, "passed": n_pass, "grace": n_grace,
        "failed": n_app - n_pass, "not_published": len(df) - n_app,
        "pass_pct": n_pass * 100 / n_app if n_app else 0.0,
        "avg_sgpa": float(pub["SGPA_N"].mean()) if n_app else 0.0,
        "top_sgpa": dense_top("SGPA_N"), "top_cgpa": dense_top("CGPA_N"),
        "fail_dist": fail_dist, "branches": branches,
        "sgpa_values": [float(x) for x in pub["SGPA_N"].dropna()],
        "fail3plus": int((pub["fail_count"] >= 3).sum()),
    }
