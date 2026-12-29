"""Recalculate the General Motors OLS example in Kleiber and Zeileis (2010)."""
import csv
import hashlib
import json
from collections import Counter
from math import fsum
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA = HERE / "grunfeld.csv"
PAPER = "https://www.zeileis.org/papers/Kleiber%2BZeileis-2010.pdf"
raw = DATA.read_bytes()
with DATA.open(newline="", encoding="utf-8") as stream:
    rows = list(csv.DictReader(stream))
counts = Counter(row["firm"] for row in rows)
gm = [row for row in rows if row["firm"] == "General Motors"]
years = [int(row["year"]) for row in gm]
assert len(gm) == len(set(years)) == 20 and min(years) == 1935 and max(years) == 1954
y = [float(r["invest"]) for r in gm]
x = [float(r["value"]) for r in gm]
z = [float(r["capital"]) for r in gm]
n = len(y)
means = [fsum(v)/n for v in (y, x, z)]
yc, xc, zc = [[a-m for a in v] for v,m in zip((y,x,z),means)]
cross = lambda a,b: fsum(i*j for i,j in zip(a,b))
xx, zz, xz = cross(xc,xc), cross(zc,zc), cross(xc,zc)
xy, zy = cross(xc,yc), cross(zc,yc)
det = xx*zz-xz*xz
if abs(det) < 1e-12:
    raise ValueError("Singular design matrix")
value = (xy*zz-zy*xz)/det
capital = (zy*xx-xy*xz)/det
intercept = means[0]-value*means[1]-capital*means[2]
rss = fsum((a-intercept-value*b-capital*c)**2 for a,b,c in zip(y,x,z))
r2 = 1-rss/cross(yc,yc)
estimated = {"value":value, "capital":capital, "r_squared":r2}
# Published recomputations in section 3, printed page 8, rounded to three decimals.
reference = {"value":0.119, "capital":0.371, "r_squared":0.921}
tolerance = 0.0005
comparison = {k:{"reference":reference[k], "estimate":v, "absolute_difference":abs(v-reference[k]),
                 "status":"pass" if abs(v-reference[k]) <= tolerance else "fail"}
              for k,v in estimated.items()}
report = {
    "case":"General Motors investment regression",
    "paper":{"title":"The Grunfeld Data at 50","authors":["Christian Kleiber","Achim Zeileis"],
             "year":2010,"url":PAPER,"doi":"10.1111/j.1468-0475.2010.00513.x",
             "section":"3. Replication","printed_page":8,"pdf_page":8,
             "reference_note":"Authors' recomputed GM coefficients and R-squared, rounded to three decimals."},
    "data":{"source":"statsmodels 0.14.5 public domain Grunfeld dataset",
            "source_url":"https://www.statsmodels.org/stable/datasets/generated/grunfeld.html",
            "sha256":hashlib.sha256(raw).hexdigest(),"rows":len(rows),"firms":len(counts),
            "selected_firm":"General Motors","selected_rows":n,"years":[min(years),max(years)],
            "missing_cells":sum(not v.strip() for row in rows for v in row.values())},
    "model":{"formula":"invest = intercept + beta_value * value + beta_capital * capital",
             "estimator":"OLS with intercept, one firm","units":"millions of 1947 dollars",
             "tolerance_absolute":tolerance},
    "estimates":{"intercept":intercept,**estimated},"comparison":comparison,
    "status":"pass" if all(v["status"]=="pass" for v in comparison.values()) else "fail",
    "script_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    "scope":"Selected GM OLS results reported by Kleiber and Zeileis. No causal interpretation."
}
out = ROOT/"outputs"/"management-evidence.json"
out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n")
print(json.dumps({"status":report["status"],"estimates":estimated,"evidence":str(out)},indent=2))
