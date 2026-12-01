#!/usr/bin/env python3
"""Zero-dependency CLI toolkit for guokao-real-exams-2022-2026 (summary, search & cross-audit)."""
from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
XINGCE_CSV = ROOT / "行测题库_结构化_2022-2026.csv"
SHENLUN_CSV = ROOT / "申论题本_结构化_2022-2026.csv"
DISPUTE_CSV = ROOT / "疑似争议题.csv"


def load_csv(path: Path) -> list[dict[str, str]]:
    with Path(path).open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def audit_archive(root: Path = ROOT) -> dict:
    xc = load_csv(root / XINGCE_CSV.name)
    sl = load_csv(root / SHENLUN_CSV.name)
    disp = load_csv(root / DISPUTE_CSV.name) if (root / DISPUTE_CSV.name).is_file() else []
    years = sorted({r.get("年份", "").strip() for r in xc if r.get("年份", "").strip()})
    papers = sorted({(r.get("年份", "").strip(), r.get("卷别简称", "").strip()) for r in xc})
    missing_stem = sum(1 for r in xc if not (r.get("题干") or "").strip())
    return {
        "xingce_questions": len(xc),
        "xingce_papers": len(papers),
        "shenlun_rows": len(sl),
        "disputed_rows": len(disp),
        "years": years,
        "missing_stem": missing_stem,
        "ok": len(xc) >= 1500 and len(papers) == 15 and missing_stem == 0,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python3 tools/exam_cli.py", description="国考 2022-2026 真题汇编检索与核验工具")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("audit", help="校验 15 套行测/申论结构化 CSV 完整性")
    sub.add_parser("summary", help="按年份与卷别汇总真题分布")

    p_s = sub.add_parser("search", help="按关键词/年份/模块检索真题")
    p_s.add_argument("keyword")
    p_s.add_argument("--year", default="")
    p_s.add_argument("--module", default="")
    p_s.add_argument("--limit", type=int, default=10)

    args = ap.parse_args(argv)
    if args.cmd == "audit":
        rep = audit_archive()
        print(json.dumps(rep, indent=2, ensure_ascii=False))
        return 0 if rep["ok"] else 1

    xc = load_csv(XINGCE_CSV)
    if args.cmd == "summary":
        by_paper = Counter(f"{r.get('年份')}-{r.get('卷别简称')}" for r in xc)
        by_mod = Counter(r.get("模块", "") for r in xc)
        print(json.dumps({
            "total_xingce": len(xc),
            "by_paper": dict(sorted(by_paper.items())),
            "by_module": dict(by_mod.most_common()),
        }, indent=2, ensure_ascii=False))
        return 0

    if args.cmd == "search":
        kw = args.keyword.lower()
        hits = []
        for r in xc:
            if args.year and r.get("年份", "").strip() != args.year:
                continue
            if args.module and args.module not in r.get("模块", ""):
                continue
            hay = f"{r.get('题干', '')} {r.get('考点', '')} {r.get('解析', '')}".lower()
            if kw in hay:
                hits.append({
                    "year": r.get("年份"),
                    "paper": r.get("卷别简称"),
                    "no": r.get("全卷题号"),
                    "module": r.get("模块"),
                    "answer": r.get("答案"),
                    "stem": (r.get("题干") or "").replace("\n", " ")[:100],
                })
        print(json.dumps({"total_hits": len(hits), "items": hits[: args.limit]}, indent=2, ensure_ascii=False))
        return 0

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
