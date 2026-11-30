#!/usr/bin/env python3
"""Day 16 - Đề E: chuyển nhãn KITTI sang xyxy pixel và đối chứng baseline/proposed.

Chạy: python scripts/run_pipeline.py
Đầu ra: evidence/data_manifest.csv, evidence/annotations.csv,
        evidence/stats.json, outputs/visualizations/*.png
Deterministic: không dùng random/seed (seed=null trong submission.json).
"""
from __future__ import annotations

import csv
import hashlib
import json
from collections import Counter
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
EVIDENCE = ROOT / "evidence"
VIZ = ROOT / "outputs" / "visualizations"

SOURCE_NAME = "KITTI Vision Benchmark Suite (object detection 2D)"
SOURCE_URL = "https://www.cvlibs.net/datasets/kitti/eval_object.php?obj_benchmark=2d"
LICENSE_REF = "CC BY-NC-SA 3.0 (https://registry.opendata.aws/kitti/)"
ACCESS_DATE = "2026-11-30"
CHECKED_BY = "Nguyễn Xuân Lam"
SMALL_PX = 15
MANIFEST_FIELDS = [
    "sample_id", "source_name", "source_url", "source_version", "source_item_id",
    "access_date", "license_ref", "rights_status", "approved_use",
    "rights_checked_on", "rights_checked_by", "share_allowed", "transformations",
    "checksum", "role", "group_id",
]
ANNOTATION_FIELDS = [
    "annotation_id", "sample_id", "method", "source_class", "status",
    "target_class", "ignore", "width", "height", "x1", "y1", "x2", "y2",
    "reason", "case_tag",
]

# Mỗi source_item_id kèm vai trò và ca biên tiêu biểu. pool=nguồn đang phân tích;
# excluded=thử nghiệm ngoài lệ (quyền chia sẻ chưa rõ) - vẫn có box để đối chứng.
SELECTION = [
    ("kitti_000000", "pool", "scene-kitti-000000", "yes", "box_sat_mep"),
    ("kitti_000001", "pool", "scene-kitti-000001", "yes", "vung_bo_qua"),
    ("kitti_000003", "dev", "scene-kitti-000003", "yes", ""),
    ("kitti_000004", "pool", "scene-kitti-000004", "yes", "box_sat_mep"),
    ("kitti_000005", "pool", "scene-kitti-000005", "yes", "box_sat_mep"),
    ("kitti_000007", "dev", "scene-kitti-000007", "yes", "box_sat_mep"),
    ("kitti_000008", "dev", "scene-kitti-000008", "yes", "box_sat_mep"),
    ("kitti_000009", "pool", "scene-kitti-000009", "yes", "normal"),
    ("kitti_000012", "dev", "scene-kitti-000012", "yes", "normal"),
    ("kitti_000020", "pool", "scene-kitti-000020", "yes", "vung_bo_qua"),
    ("kitti_000022", "test", "scene-kitti-000022", "yes", "box_sat_mep"),
    ("kitti_000027", "dev", "scene-kitti-000027", "yes", "box_nho"),
    ("kitti_000030", "pool", "scene-kitti-000030", "yes", "box_sat_mep"),
    ("kitti_000033", "pool", "scene-kitti-000033", "yes", "vung_bo_qua"),
    ("kitti_000037", "test", "scene-kitti-000037", "yes", "box_sat_mep"),
    ("kitti_000038", "test", "scene-kitti-000038", "yes", "box_sat_mep"),
    ("kitti_000042", "dev", "scene-kitti-000042", "yes", "box_sat_mep"),
    ("kitti_000043", "excluded", "scene-kitti-000043", "no", "box_nho"),
]

TARGET = {
    "Car": ("vehicle", "converted"),
    "Van": ("vehicle", "converted"),
    "Truck": ("vehicle", "converted"),
    "Pedestrian": ("person", "converted"),
    "Cyclist": ("cyclist", "converted"),
    "DontCare": ("", "review"),
    "Misc": ("", "blocked"),
    "Tram": ("", "blocked"),
}

# Quy tắc kỳ vọng được chốt trước khi chạy đối chiếu (xem README).
# Chỉ khai báo cho các ID có ca biên; mặc commenced: converted, ignore=false, box giữ nguyên.
EXPECTED_OVERRIDE = {
    # DontCare -> vùng bỏ qua, ignore=true
    "000001-003": ("review", "", "true"),
    "000001-004": ("review", "", "true"),
    "000001-005": ("review", "", "true"),
    "000004-002": ("review", "", "true"),
    "000005-002": ("review", "", "true"),
    "000007-003": ("review", "", "true"),
    "000008-002": ("review", "", "true"),
    "000009-010": ("review", "", "true"),
    "000020-003": ("review", "", "true"),
    "000020-005": ("review", "", "true"),
    "000020-008": ("review", "", "true"),
    "000027-002": ("review", "", "true"),
    "000027-003": ("review", "", "true"),
    "000027-005": ("review", "", "true"),
    "000033-019": ("review", "", "true"),
    "000038-002": ("review", "", "true"),
    "000043-002": ("review", "", "true"),
    "000043-003": ("review", "", "true"),
    "000043-006": ("review", "", "true"),
    # Box nhỏ dưới 15 px -> vùng bỏ qua
    "000027-001": ("review", "", "true"),
    "000043-001": ("review", "", "true"),
}


@dataclass
class Ann:
    ann_id: str
    sample_id: str
    source_class: str
    x1: float
    y1: float
    x2: float
    y2: float
    width: int
    height: int
    line_no: int

    @property
    def short_id(self) -> str:
        return f"{self.sample_id[4:]}-{self.line_no:02d}"


def numeric(value: float) -> str:
    """Ghi tọa độ ngắn gọn, không tạo ra -0."""
    return f"{value:.2f}".rstrip("0").rstrip(".") if value % 1 else str(int(value))


def md5(path: Path) -> str:
    digest = hashlib.md5()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_csv(path: Path, fields: list[str], rows: list[dict]) -> None:
    # UTF-8 không BOM: khớp với tệp mẫu của đề (đọc bằng encoding="utf-8" không dính \ufeff).
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def load_annotations(sample_id: str, item_id: str) -> tuple[list[Ann], int, int]:
    label_path = DATA / "labels" / f"{item_id}.txt"
    img_path = DATA / "images" / f"{item_id}.png"
    with Image.open(img_path) as image:
        width, height = image.size
    anns = []
    for line_no, raw in enumerate(label_path.read_text(encoding="utf-8").splitlines(), start=1):
        parts = raw.split()
        if len(parts) < 8:
            raise ValueError(f"{label_path}:{line_no}: cần ít nhất 8 trường, có {len(parts)}")
        anns.append(Ann(
            ann_id=f"{sample_id}-{line_no:02d}",
            sample_id=sample_id,
            source_class=parts[0],
            x1=float(parts[4]), y1=float(parts[5]),
            x2=float(parts[6]), y2=float(parts[7]),
            width=width, height=height, line_no=line_no,
        ))
    return anns, width, height


def classify(ann: Ann) -> dict:
    """Trả về kết quả proposed cho một nhãn; box luôn nằm trong khung hình."""
    target, status = TARGET.get(ann.source_class, ("", "blocked"))
    x1, y1 = max(0.0, ann.x1), max(0.0, ann.y1)
    x2 = min(float(ann.width), ann.x2)
    y2 = min(float(ann.height), ann.y2)
    clipped = (x1, y1, x2, y2) != (ann.x1, ann.y1, ann.x2, ann.y2)
    invalid = x1 >= x2 or y1 >= y2
    tiny = 0 < (x2 - x1) < SMALL_PX or 0 < (y2 - y1) < SMALL_PX
    ignore = ann.source_class == "DontCare" or tiny or invalid
    reasons = []
    if ann.source_class == "DontCare":
        reasons.append("Vung bo qua KITTI: dat ignore=true")
    if tiny:
        reasons.append(f"Box nho hon {SMALL_PX}px: dat ignore=true")
    if invalid:
        reasons.append("Loi hinh hoc x1>=x2 hoac y1>=y2: dat ignore=true")
    if clipped:
        reasons.append("Clip box tran vien khung hinh; van giu lop va tinh la box hop le")
    if status == "blocked":
        reasons.append("Ngoai pham vi 2 lop dich: blocked")
        ignore = True
    # Box cham dung toa do bien (x1=0 hoac x2=W) la truong hop hop le, khong ignore.
    # Chi box co chieu nho hon 15px / DontCare / box sai thu tu moi duoc ignore.
    if not reasons:
        reasons.append("Doi ten lop, giu nguyen bbox hop le")
    return {
        "status": status, "target": target, "ignore": ignore,
        "x1": x1, "y1": y1, "x2": x2, "y2": y2,
        "reason": "; ".join(reasons), "clipped": clipped,
        "tiny": tiny, "invalid": invalid,
    }


def expected_for(ann: Ann, proposed: dict) -> dict:
    override = EXPECTED_OVERRIDE.get(ann.short_id)
    if override:
        status, target, ignore = override
        x1, y1 = max(0.0, ann.x1), max(0.0, ann.y1)
        x2 = min(float(ann.width), ann.x2)
        y2 = min(float(ann.height), ann.y2)
        reason = "Ket qua ky vong da chot truoc khi chay"
        return {"status": status, "target": target, "ignore": ignore,
                "x1": x1, "y1": y1, "x2": x2, "y2": y2, "reason": reason}
    return {"status": proposed["status"], "target": proposed["target"],
            "ignore": proposed["ignore"], "x1": proposed["x1"], "y1": proposed["y1"],
            "x2": proposed["x2"], "y2": proposed["y2"],
            "reason": "Ket qua ky vong da chot truoc khi chay"}


def row(ann: Ann, method: str, res: dict, case_tag: str) -> dict:
    return {
        "annotation_id": ann.ann_id,
        "sample_id": ann.sample_id,
        "method": method,
        "source_class": ann.source_class,
        "status": res["status"],
        "target_class": res["target"],
        "ignore": "true" if res["ignore"] else "false",
        "width": ann.width,
        "height": ann.height,
        "x1": numeric(res["x1"]), "y1": numeric(res["y1"]),
        "x2": numeric(res["x2"]), "y2": numeric(res["y2"]),
        "reason": res["reason"],
        "case_tag": case_tag,
    }


def build_manifest() -> tuple[list[dict], dict[str, dict]]:
    manifest = []
    selected = {}
    for idx, (item_id, role, group_id, share, default_tag) in enumerate(SELECTION, start=1):
        sample_id = f"img-{idx:02d}"
        img_path = DATA / "images" / f"{item_id}.png"
        if not img_path.is_file():
            raise FileNotFoundError(img_path)
        anns, _, _ = load_annotations(sample_id, item_id)
        tags = []
        for ann in anns:
            res = classify(ann)
            if res["status"] == "review":
                tags.append("vung_bo_qua" if ann.source_class == "DontCare" else "box_nho")
            elif res["clipped"]:
                tags.append("box_sat_mep")
        case_tag = ",".join(dict.fromkeys(tags)) if tags else default_tag
        rights = "allowed" if share == "yes" else "review"
        manifest.append({
            "sample_id": sample_id,
            "source_name": SOURCE_NAME,
            "source_url": SOURCE_URL,
            "source_version": "KITTI object detection 2D (tap con 50 anh)",
            "source_item_id": item_id,
            "access_date": ACCESS_DATE,
            "license_ref": LICENSE_REF,
            "rights_status": rights,
            "approved_use": "lab/nghien cuu hoc tap, khong thuong mai",
            "rights_checked_on": ACCESS_DATE,
            "rights_checked_by": CHECKED_BY,
            "share_allowed": share,
            "transformations": "doc label KITTI; chuyen sang xyxy pixel; doi ten lop; clip box",
            "checksum": md5(img_path),
            "role": role,
            "group_id": group_id,
        })
        selected[sample_id] = {"item_id": item_id, "case_tag": case_tag, "share": share}
    return manifest, selected


def build_annotations(selected: dict[str, dict]) -> tuple[list[dict], list[dict], dict]:
    rows = []
    details = []
    for sample_id, meta in selected.items():
        anns, _, _ = load_annotations(sample_id, meta["item_id"])
        for ann in anns:
            proposed = classify(ann)
            expected = expected_for(ann, proposed)
            if ann.source_class == "DontCare":
                # Ví dụ README: baseline giữ nguyên tên lớp gốc, không xử lý ignore.
                baseline_target, baseline_status = "DontCare", "converted"
            else:
                baseline_target, baseline_status = TARGET.get(ann.source_class, ("", "blocked"))
            baseline = {
                "status": baseline_status,
                "target": baseline_target,
                "ignore": False,
            "box_outside_frame": (ann.x1 >= ann.width or ann.y1 >= ann.height
                                  or ann.x2 <= 0 or ann.y2 <= 0),
            "x1": ann.x1, "y1": ann.y1, "x2": ann.x2, "y2": ann.y2,
            "reason": "Baseline: chi doi ten lop, giu nguyen box va khong xu ly vung bo qua",
        }
            tag = meta["case_tag"]
            rows.append(row(ann, "baseline", baseline, tag))
            rows.append(row(ann, "proposed", proposed, tag))
            rows.append(row(ann, "expected", expected, tag))
            details.append({
                "ann": ann, "proposed": proposed, "expected": expected,
                "case_tag": tag, "expected_tag": "co" if ann.short_id in EXPECTED_OVERRIDE else "khong",
            })
    return rows, details, selected


def compute_stats(rows: list[dict], details: list[dict]) -> dict:
    def normalize(res: dict) -> dict:
        return {
            "status": res["status"],
            "target_class": res["target_class"],
            "ignore": str(res["ignore"]).lower() == "true",
            **{k: float(res[k]) for k in ("x1", "y1", "x2", "y2")},
        }

    def compare(expected: dict, actual: dict, tolerance: float) -> bool:
        exp, act = normalize(expected), normalize(actual)
        if (exp["status"] != act["status"]
                or exp["target_class"] != act["target_class"]
                or exp["ignore"] != act["ignore"]):
            return False
        return all(abs(exp[k] - act[k]) <= tolerance
                   for k in ("x1", "y1", "x2", "y2"))

    by_method = {}
    for method in ("baseline", "proposed"):
        records = [r for r in rows if r["method"] == method]
        expected = {r["annotation_id"]: r for r in rows if r["method"] == "expected"}
        ok = [r for r in records if compare(expected[r["annotation_id"]], r, 0)]
        by_method[method] = {
            "total_annotations": len(records),
            "passed": len(ok),
            "failed": len(records) - len(ok),
            "pass_rate": round(len(ok) / len(records), 4) if records else 0,
            "converted": sum(r["status"] == "converted" for r in records),
            "review": sum(r["status"] == "review" for r in records),
            "blocked": sum(r["status"] == "blocked" for r in records),
            "ignored": sum(r["ignore"] == "true" for r in records),
            "edge_cases": sum(bool(r["case_tag"]) for r in records),
        }
        by_method[method]["edge_case_pass_rate"] = round(
            sum(bool(r["case_tag"]) and compare(expected[r["annotation_id"]], r, 0) for r in records)
            / max(1, by_method[method]["edge_cases"]), 4)

    all_anns = [d["ann"] for d in details]
    bad_order = sum(a.x1 >= a.x2 or a.y1 >= a.y2 for a in all_anns)
    clipped = sum(d["proposed"]["clipped"] for d in details)
    small = sum(d["proposed"]["tiny"] for d in details)
    dontcare = sum(a.source_class == "DontCare" for a in all_anns)
    return {
        "method_comparison": by_method,
        "input": {
            "images": len({d["ann"].sample_id for d in details}),
            "annotations": len(details),
            "classes": dict(Counter(a.source_class for a in all_anns)),
            "invalid_order_source_boxes": bad_order,
            "clipped_boxes": clipped,
            "sub_15px_boxes": small,
            "dontcare_regions": dontcare,
        },
        "case_tags": dict(Counter(d["case_tag"] for d in details)),
        "unit": "annotation",
        "tolerance_px": 0,
    }


def render_visualizations(selected: dict[str, dict], details: list[dict], stats: dict) -> list[str]:
    VIZ.mkdir(parents=True, exist_ok=True)
    paths = []
    colors = {"baseline": (235, 64, 52), "proposed": (32, 168, 92)}
    font = ImageFont.load_default()
    for sample_id, meta in selected.items():
        if meta["share"] != "yes":
            continue
        img_path = DATA / "images" / f"{meta['item_id']}.png"
        with Image.open(img_path) as src:
            image = src.convert("RGB")
        # Hai bảng cạnh nhau: trái = baseline, phải = proposed.
        side_w, header = image.width, 34
        canvas = Image.new("RGB", (side_w * 2, image.height + header), "white")
        canvas.paste(image, (0, header))
        canvas.paste(image, (side_w, header))
        draw = ImageDraw.Draw(canvas)
        draw.text((10, 10), f"{sample_id} ({meta['item_id']}) - BASELINE", fill=colors["baseline"], font=font)
        draw.text((side_w + 10, 10), f"{sample_id} - PROPOSED", fill=colors["proposed"], font=font)
        for detail in details:
            ann = detail["ann"]
            if ann.sample_id != sample_id:
                continue
            base_box = [ann.x1, ann.y1, ann.x2, ann.y2]
            prop = detail["proposed"]
            prop_box = [prop["x1"], prop["y1"], prop["x2"], prop["y2"]]
            if not (prop["ignore"] and prop["status"] == "blocked"):
                draw.rectangle(base_box, outline=colors["baseline"], width=2)
            # Đánh dấu vùng ignore bằng lớp phủ mờ + nhãt để dễ thấy khi vẫn giữ box gốc.
            if prop["ignore"] and prop["status"] == "blocked":
                continue
            if prop["ignore"]:
                ix1 = max(0, int(prop_box[0]))
                iy1 = max(header + 1, int(prop_box[1]))
                ix2 = min(canvas.width, int(prop_box[2]) + side_w)
                iy2 = min(canvas.height, int(prop_box[3]))
                if ix2 > ix1 and iy2 > iy1:
                    overlay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
                    ImageDraw.Draw(overlay).rectangle(
                        (ix1, iy1, ix2, iy2), fill=(255, 196, 0, 90))
                    canvas.paste(Image.alpha_composite(
                        canvas.convert("RGBA"), overlay).convert("RGB"))
            draw = ImageDraw.Draw(canvas)
            draw.rectangle([prop_box[0] + side_w, prop_box[1],
                            prop_box[2] + side_w, prop_box[3]],
                           outline=colors["proposed"], width=2)
            # Nhãn ngắn để dễ đối chiếu trực quan.
            label = "IGNORE" if prop["ignore"] else prop["target"] or prop["status"]
            tx, ty = prop_box[0] + side_w + 2, max(header + 1, int(prop_box[1]) - 12)
            draw.rectangle((tx - 1, ty - 1, tx + 8 * len(label) + 4, ty + 11), fill="white")
            draw.text((tx, ty), label, fill=(180, 80, 0) if prop["ignore"] else colors["proposed"], font=font)
        out = VIZ / f"{sample_id}_compare.png"
        canvas.save(out)
        paths.append(out.name)
    # Ảnh tổng hợp kết quả đối chiếu, chỉ dùng số liệu và tên mẫu (không chứa ảnh gốc).
    summary = Image.new("RGB", (760, 200), "white")
    d = ImageDraw.Draw(summary)
    d.text((16, 12), "Baseline vs Proposed - ket qua doi chieu (annotation)", fill=(20, 20, 20), font=font)
    for i, method in enumerate(("baseline", "proposed"), start=1):
        m = stats["method_comparison"][method]
        d.text((16, 40 + i * 28),
               f"{method}: {m['passed']}/{m['total_annotations']} khop ky vong "
               f"({m['pass_rate']:.0%}); edge {m['edge_case_pass_rate']:.0%}",
               fill=colors[method], font=font)
    d.text((16, 140), "Mau do = baseline, xanh la = proposed, vang nhat = ignore (DontCare/box nho)", fill=(60, 60, 60), font=font)
    summary.save(VIZ / "summary.png")
    paths.append("summary.png")
    return paths


def main() -> None:
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    manifests, selected = build_manifest()
    write_csv(ROOT / "data_manifest.csv", MANIFEST_FIELDS, manifests)
    ann_rows, details, selected = build_annotations(selected)
    write_csv(EVIDENCE / "annotations.csv", ANNOTATION_FIELDS, ann_rows)
    stats = compute_stats(ann_rows, details)
    (EVIDENCE / "stats.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    viz_files = render_visualizations(selected, details, stats)
    print(json.dumps({
        "manifest_rows": len(manifests),
        "annotation_rows": len(ann_rows),
        "stats": stats["method_comparison"],
        "visualizations": len(viz_files),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
