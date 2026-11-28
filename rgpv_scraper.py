"""RGPV result downloader.

Logic taken from the working Colab cell (RGPV_RESULTS_ANALYSIS.ipynb, cell marked
"# WORKING"): session handshake on ProgramSelect.aspx, captcha solved with Tesseract
OCR, retry on wrong captcha, full scorecard parsing.
Only change: captcha image is decoded in memory (no temp file) so several students
can be fetched in parallel safely.
"""
import random
import re
import string
import time
import warnings

import cv2
import numpy as np
import pytesseract
import requests
from bs4 import BeautifulSoup

warnings.filterwarnings("ignore", category=UserWarning, module="bs4")

BASE = "http://result.rgpv.ac.in/Result/"
ENROLL_RE = re.compile(r"^\d{4}[A-Z]{2}\d{6}$")


def solve_ocr(img_data: bytes) -> str:
    arr = np.frombuffer(img_data, np.uint8)
    img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if img is None:
        return ""
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    _, thresh = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY_INV)
    kernel = np.ones((2, 2), np.uint8)
    processed = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel)
    final_img = cv2.bitwise_not(processed)
    text = pytesseract.image_to_string(
        final_img,
        config="--psm 7 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789",
    )
    return "".join(e for e in text if e.isalnum()).upper().strip()


def _random_string():
    return "".join(random.choice(string.ascii_letters + string.digits) for _ in range(24))


def _hidden(soup, name):
    tag = soup.find("input", {"id": name})
    return tag["value"] if tag else ""


def fetch_result(enrollment: str, semester: str, program_index: int = 1,
                 max_attempts: int = 10, wait: float = 5.0) -> dict:
    """Fetch one student's scorecard. Always returns a dict with at least
    Enrollment Number, Student's Name, SGPA, CGPA, Result Decision, _status."""
    enrollment = enrollment.strip().upper()
    sess = requests.session()
    sess.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0",
        "Cookies": "ASP.NET_SessionId=" + _random_string(),
    })

    # Handshake: select the programme (B.Tech = 1)
    a = sess.get(BASE + "ProgramSelect.aspx", timeout=60)
    soup = BeautifulSoup(a.text, "html5lib")
    deptid = "radlstProgram_" + str(program_index)
    value = soup.find("input", {"id": deptid})["value"]
    postdata = {
        "__EVENTTARGET": deptid.replace("_", "$"),
        "__EVENTARGUMENT": "",
        "__LASTFOCUS": "",
        "__VIEWSTATE": _hidden(soup, "__VIEWSTATE"),
        "__VIEWSTATEGENERATOR": _hidden(soup, "__VIEWSTATEGENERATOR"),
        "__EVENTVALIDATION": _hidden(soup, "__EVENTVALIDATION"),
        "radlstProgram": value,
    }
    resp = sess.post(BASE + "ProgramSelect.aspx", data=postdata, allow_redirects=True, timeout=60)
    target_url = resp.url

    for _attempt in range(1, max_attempts + 1):
        resp = sess.get(target_url, timeout=60)
        soup = BeautifulSoup(resp.text, "html5lib")
        imgs = soup.find_all("img")
        if len(imgs) < 2:
            time.sleep(2)
            continue
        cap = sess.get(BASE + imgs[1]["src"], allow_redirects=True, timeout=60)
        solution = solve_ocr(cap.content)
        if len(solution) < 4:
            continue

        time.sleep(wait)  # anti-bot pause (same as the working notebook)

        final_postdata = {
            "__EVENTTARGET": "",
            "__EVENTARGUMENT": "",
            "__LASTFOCUS": "",
            "__VIEWSTATE": _hidden(soup, "__VIEWSTATE"),
            "__VIEWSTATEGENERATOR": _hidden(soup, "__VIEWSTATEGENERATOR"),
            "__EVENTVALIDATION": _hidden(soup, "__EVENTVALIDATION"),
            "ctl00$ContentPlaceHolder1$txtrollno": enrollment,
            "ctl00$ContentPlaceHolder1$drpSemester": str(semester),
            "ctl00$ContentPlaceHolder1$rbtnlstSType": "G",
            "ctl00$ContentPlaceHolder1$TextBox1": solution,
            "ctl00$ContentPlaceHolder1$btnviewresult": "View Result",
        }
        result = sess.post(target_url, data=final_postdata, allow_redirects=True, timeout=60)

        if 'alert("you have entered a wrong text")' in result.text:
            continue
        if 'alert("Result for this Enrollment No. not Found")' in result.text:
            return _blank(enrollment, "Not Published", "not_found")
        return parse_scorecard(result.text, enrollment)

    return _blank(enrollment, "Captcha Failed", "captcha_failed")


def _blank(enrollment, name, status):
    return {"Enrollment Number": enrollment, "Student's Name": name,
            "SGPA": "-", "CGPA": "-", "Result Decision": "-", "_status": status}


def parse_scorecard(html: str, enrollment: str) -> dict:
    res_soup = BeautifulSoup(html, "html5lib")
    data = {"Enrollment Number": enrollment}
    name_node = res_soup.find(string=re.compile("Name", re.IGNORECASE))
    data["Student's Name"] = name_node.find_next("td").text.strip() if name_node else "UNKNOWN"

    for row in res_soup.find_all("tr"):
        cols = row.find_all("td")
        if len(cols) >= 4:
            sub_code = cols[0].text.strip()
            if re.match(r"^[A-Z]{2,4}[0-9]{3}.*", sub_code, re.IGNORECASE):
                data[sub_code] = cols[3].text.replace("##", "*").strip()

    cgpa_header = res_soup.find("th", string=re.compile(".*CGPA.*", re.IGNORECASE))
    if cgpa_header:
        td = cgpa_header.parent.find_next("td")
        data["Result Decision"] = td.text.strip()
        data["SGPA"] = td.find_next("td").text.strip()
        data["CGPA"] = td.find_next("td").find_next("td").text.strip()
        data["_status"] = "ok"
    else:
        data.update({"Result Decision": "N/A", "SGPA": "N/A", "CGPA": "N/A", "_status": "parse_error"})
    return data


def safe_fetch(enrollment, semester, program_index=1, retries=2, wait=5.0):
    """fetch_result with retries on connection errors."""
    last = None
    for _ in range(retries + 1):
        try:
            return fetch_result(enrollment, semester, program_index, wait=wait)
        except Exception as e:  # network hiccups, RGPV down, etc.
            last = e
            time.sleep(3)
    out = _blank(enrollment, "Connection Error", "error")
    out["_error"] = str(last)[:200]
    return out


def build_enrollments(prefix: str, start: int, end: int):
    return [f"{prefix}{i:03d}" for i in range(int(start), int(end) + 1)]


def enrollments_from_table(df) -> list:
    """Pick enrollment numbers from any uploaded roll list (any column)."""
    found = []
    for col in df.columns:
        for v in df[col].astype(str):
            v = v.strip().upper().replace(" ", "")
            if ENROLL_RE.match(v) and v not in found:
                found.append(v)
    return found
