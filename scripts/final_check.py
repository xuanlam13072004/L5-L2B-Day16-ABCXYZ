"""Kiem tra cuoi cung cac yeu cau bai nop (chay: python scripts/final_check.py)."""
import csv
import hashlib
import json
import re
import subprocess
from collections import Counter
from pathlib import Path

ok, fail = [], []


def chk(name, cond, detail=""):
    (ok if cond else fail).append(f"{name} {detail}")


ROOT = Path(__file__).resolve().parents[1]

# 1. Untitled da xoa
tracked = subprocess.run(["git", "ls-files"], capture_output=True, text=True,
                         cwd=ROOT).stdout.splitlines()
chk("Untitled removed", not (ROOT / "Untitled").exists())
chk("Untitled not tracked", not any("Untitled" in p for p in tracked))

# 2. rights_checked_by
manifest = list(csv.DictReader((ROOT / "data_manifest.csv").open(encoding="utf-8")))
checkers = {r["rights_checked_by"] for r in manifest}
chk("rights_checked_by all xuanlam13072004", checkers == {"xuanlam13072004"}, str(checkers))
script = (ROOT / "scripts/run_pipeline.py").read_text(encoding="utf-8")
chk("script CHECKED_BY updated", 'CHECKED_BY = "xuanlam13072004"' in script)
chk("no stale group string in script", "L5-L2B-Day16-ABCXYZ" not in script)

# 3. submission.json
cfg = json.loads((ROOT / "submission.json").read_text(encoding="utf-8"))
chk("group_id kept", cfg["group_id"] == "L5-L2B-ABCXYZ", cfg["group_id"])
chk("schema/track/status", cfg["schema"] == "day16-codex-v1"
    and cfg["track"] == "E" and cfg["status"] == "completed")
chk("protocol keys", set(cfg["protocol"]) == {
    "pool", "evaluation_unit", "baseline", "proposed", "split_rule",
    "verification_rule", "tolerance_px", "target_guideline", "box_coordinates"})
chk("tolerance_px=0 / xyxy_pixel",
    cfg["protocol"]["tolerance_px"] == 0
    and cfg["protocol"]["box_coordinates"] == "xyxy_pixel")
chk("seeds null", cfg["protocol"]["baseline"]["seed"] is None
    and cfg["protocol"]["proposed"]["seed"] is None)

# 4. README muc 6 - bang phan cong
raw = (ROOT / "README.md").read_text(encoding="utf-8")
headings = re.findall(r"^### (.+)$", raw, re.M)
chk("6 report sections", len(headings) == 6, str(headings))
sec6 = raw.split(headings[-1], 1)[1]
for name in ["xuanlam13072004", "binhybc0-alt", "minhdzvkl203@gmail.com", "v1nhleee"]:
    chk(f"sec6 names {name}", name in sec6)
for role in ["Quản lý dữ liệu & Bản quyền", "Thiết kế quy tắc & Pipeline",
             "Kiểm thử & Trực quan hóa", "Tổng hợp báo cáo & Nghiệm thu"]:
    chk(f"sec6 role {role}", role in sec6)
for detail in ["CC BY-NC-SA 3.0", "checksum", "evidence/mapping.csv",
               "scripts/run_pipeline.py", "123 mẫu", "17 ảnh", "UTF-8/JSON", "6 mục"]:
    chk(f"sec6 detail {detail}", detail in sec6)
chk("no placeholder left", not re.search(r"\[(Nêu|Ghi|Mô tả)", raw))
chk("README no BOM", (ROOT / "README.md").read_bytes()[:3] != b"\xef\xbb\xbf")
chk("README rights_checked_by name", "xuanlam13072004" in raw)

# 5. CSV integrity
HEADERS = {
    "data_manifest.csv": ("sample_id,source_name,source_url,source_version,"
                           "source_item_id,access_date,license_ref,rights_status,"
                           "approved_use,rights_checked_on,rights_checked_by,"
                           "share_allowed,transformations,checksum,role,group_id"),
    "evidence/mapping.csv": "source_class,target_class,action,rule,version",
    "evidence/annotations.csv": ("annotation_id,sample_id,method,source_class,status,"
                                 "target_class,ignore,width,height,x1,y1,x2,y2,"
                                 "reason,case_tag"),
}
for rel, header in HEADERS.items():
    path = ROOT / rel
    got = next(csv.reader(path.open(encoding="utf-8")))
    chk(f"header {rel}", got == header.split(","), f"({len(got)} cols)")
    chk(f"no BOM {rel}", path.read_bytes()[:3] != b"\xef\xbb\xbf")

ann = list(csv.DictReader((ROOT / "evidence/annotations.csv").open(encoding="utf-8")))
chk("ann rows 369", len(ann) == 369, str(len(ann)))
chk("methods 123 each", Counter(r["method"] for r in ann)
    == {"baseline": 123, "proposed": 123, "expected": 123})
chk("ignore enum", {r["ignore"] for r in ann} <= {"true", "false"})
chk("status enum", {r["status"] for r in ann} <= {"converted", "review", "blocked"})
chk("reason filled", all(r["reason"].strip() for r in ann))
by_id = {}
for r in ann:
    by_id.setdefault(r["annotation_id"], []).append(r)
chk("3 methods per id", all({x["method"] for x in v} == {"baseline", "proposed", "expected"}
                            for v in by_id.values()))
chk("stable fields per id", all(len({(x["sample_id"], x["source_class"], x["width"], x["height"])
                                     for x in v}) == 1 for v in by_id.values()))
chk("md5 correct", all(hashlib.md5(
    (ROOT / "data/images" / f"{r['source_item_id']}.png").read_bytes()).hexdigest() == r["checksum"]
    for r in manifest))
chk("manifest 18 rows", len(manifest) == 18, str(len(manifest)))
chk("manifest unique checksum", len({r["checksum"] for r in manifest}) == 18)
chk("viz 18 files", len(list((ROOT / "outputs/visualizations").glob("*.png"))) == 18)
chk("no viz for share_allowed=no",
    not [r for r in manifest if r["share_allowed"] == "no"
         and (ROOT / "outputs/visualizations" / f"{r['sample_id']}_compare.png").exists()])

print(f"PASS: {len(ok)}")
for line in ok:
    print("  OK ", line)
print(f"FAIL: {len(fail)}")
for line in fail:
    print("  XX ", line)
raise SystemExit(1 if fail else 0)
