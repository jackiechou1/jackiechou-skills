#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import json
import math
from collections import Counter
from pathlib import Path
from typing import Any

from scripts.shared._common import save_json



def _load_rows(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    if path.suffix.lower() == ".json":
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))



def _rank(values: list[float]) -> list[float]:
    order = sorted(range(len(values)), key=lambda index: values[index])
    ranks = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        rank = (i + j + 2) / 2.0
        for k in range(i, j + 1):
            ranks[order[k]] = rank
        i = j + 1
    return ranks



def spearman(xs: list[float], ys: list[float]) -> float | None:
    if len(xs) != len(ys) or len(xs) < 2:
        return None
    rx = _rank(xs)
    ry = _rank(ys)
    mean_x = sum(rx) / len(rx)
    mean_y = sum(ry) / len(ry)
    cov = sum((a - mean_x) * (b - mean_y) for a, b in zip(rx, ry))
    std_x = math.sqrt(sum((a - mean_x) ** 2 for a in rx))
    std_y = math.sqrt(sum((b - mean_y) ** 2 for b in ry))
    if std_x == 0 or std_y == 0:
        return None
    return round(cov / (std_x * std_y), 4)



def intrinsic_metrics(run_dir: Path, config: dict[str, Any] | None = None) -> dict[str, Any]:
    raw_rows = _load_rows(run_dir / "raw_comments.json") or _load_rows(run_dir / "raw_comments.csv")
    filtered_rows = _load_rows(run_dir / "filtered_comment.json")
    clusters = _load_rows(run_dir / "cross_note_clusters.json")
    summary = json.loads((run_dir / "signal_summary.json").read_text(encoding="utf-8")) if (run_dir / "signal_summary.json").exists() else {}
    privacy = json.loads((run_dir / "privacy_audit.json").read_text(encoding="utf-8")) if (run_dir / "privacy_audit.json").exists() else {}

    raw_count = len(raw_rows)
    filtered_count = len(filtered_rows)
    by_type = Counter(str(row.get("signal_type") or "") for row in filtered_rows)
    true_demand_count = sum(1 for row in filtered_rows if str(row.get("signal_type")) == "demand" and float(row.get("real_demand_score", 0)) >= 0.6)
    avg_score = round(sum(float(row.get("real_demand_score", 0)) for row in filtered_rows) / max(filtered_count, 1), 4)
    min_cluster_size = int((((config or {}).get("clustering") or {}).get("min_cluster_size_for_repetition", 2)))
    reusable_clusters = [cluster for cluster in clusters if bool(cluster.get("reusable", int(cluster.get("count", 0)) >= min_cluster_size))]
    cluster_coverage = round(len(reusable_clusters) / max(len(clusters), 1), 4) if clusters else 0.0
    metrics = {
        "raw_comment_count": raw_count,
        "filtered_comment_count": filtered_count,
        "noise_compression_ratio": round(1 - (filtered_count / raw_count), 4) if raw_count else 0.0,
        "true_demand_count": true_demand_count,
        "true_demand_ratio": round(true_demand_count / max(filtered_count, 1), 4),
        "avg_real_demand_score": avg_score,
        "cluster_count": len(clusters),
        "reusable_cluster_ratio": cluster_coverage,
        "privacy_passed": bool(privacy.get("passed")) if privacy else None,
        "by_type": dict(by_type),
        "summary_consistent": int(summary.get("signal_count", filtered_count)) == filtered_count,
    }
    return metrics



def label_based_metrics(run_dir: Path, labels_file: Path) -> dict[str, Any]:
    pred_rows = _load_rows(run_dir / "filtered_comment.json")
    pred_by_id = {str(row.get("comment_id") or row.get("id") or ""): row for row in pred_rows}
    gold_rows = _load_rows(labels_file)
    gold_rows = [row for row in gold_rows if str(row.get("comment_id") or row.get("id") or "")]
    if not gold_rows:
        return {}

    totals = Counter()
    hits = Counter()
    y_pred: list[float] = []
    y_gold: list[float] = []
    for row in gold_rows:
        cid = str(row.get("comment_id") or row.get("id") or "")
        gold_type = str(row.get("signal_type") or row.get("label") or "discard")
        pred = pred_by_id.get(cid)
        pred_type = str(pred.get("signal_type") if pred else "discard")
        totals[(gold_type, "gold")] += 1
        totals[(pred_type, "pred")] += 1
        if gold_type == pred_type:
            hits[(gold_type, "tp")] += 1
        manual_score = row.get("manual_score")
        if manual_score is not None and pred is not None:
            try:
                y_gold.append(float(manual_score))
                y_pred.append(float(pred.get("real_demand_score", 0)))
            except Exception:
                pass
    result: dict[str, Any] = {"support": len(gold_rows), "by_type": {}}
    for label in sorted({key[0] for key in totals.keys()}):
        tp = hits.get((label, "tp"), 0)
        pred_count = totals.get((label, "pred"), 0)
        gold_count = totals.get((label, "gold"), 0)
        precision = tp / pred_count if pred_count else 0.0
        recall = tp / gold_count if gold_count else 0.0
        f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) else 0.0
        result["by_type"][label] = {
            "precision": round(precision, 4),
            "recall": round(recall, 4),
            "f1": round(f1, 4),
            "gold_count": gold_count,
            "pred_count": pred_count,
        }
    result["spearman"] = spearman(y_pred, y_gold)
    return result



def _average_metric(label_metrics: dict[str, Any], metric_name: str) -> float | None:
    values: list[float] = []
    for label, item in (label_metrics.get("by_type") or {}).items():
        if label == "discard":
            continue
        metric_value = item.get(metric_name)
        if metric_value is None:
            continue
        values.append(float(metric_value))
    if not values:
        return None
    return round(sum(values) / len(values), 4)



def build_expectations(config: dict[str, Any] | None, intrinsic: dict[str, Any], label_metrics: dict[str, Any]) -> dict[str, Any]:
    evaluation_cfg = (config or {}).get("evaluation") or {}
    actual_recall = _average_metric(label_metrics, "recall")
    actual_precision = _average_metric(label_metrics, "precision")
    actual_spearman = label_metrics.get("spearman")
    checks = {
        "l1_recall": {
            "expected": evaluation_cfg.get("expect_l1_recall"),
            "actual": actual_recall,
        },
        "l1_l2_precision": {
            "expected": evaluation_cfg.get("expect_l1_l2_precision"),
            "actual": actual_precision,
        },
        "spearman": {
            "expected": evaluation_cfg.get("expect_spearman"),
            "actual": actual_spearman,
        },
    }
    all_passed = True
    any_evaluated = False
    for item in checks.values():
        expected = item.get("expected")
        actual = item.get("actual")
        if expected is None or actual is None:
            item["passed"] = None
            continue
        any_evaluated = True
        item["passed"] = bool(float(actual) >= float(expected))
        all_passed = all_passed and bool(item["passed"])
    return {
        "checks": checks,
        "all_passed": all_passed if any_evaluated else None,
        "summary_consistent": intrinsic.get("summary_consistent"),
    }



def build_markdown(intrinsic: dict[str, Any], label_metrics: dict[str, Any], expectations: dict[str, Any]) -> str:
    lines = ["# 评测报告", "", "## 内在指标", ""]
    for key in [
        "raw_comment_count",
        "filtered_comment_count",
        "noise_compression_ratio",
        "true_demand_count",
        "true_demand_ratio",
        "avg_real_demand_score",
        "cluster_count",
        "reusable_cluster_ratio",
        "privacy_passed",
        "summary_consistent",
    ]:
        lines.append(f"- {key}: {intrinsic.get(key)}")
    lines += ["", "## 类型分布", ""]
    for label, count in intrinsic.get("by_type", {}).items():
        lines.append(f"- {label}: {count}")
    if label_metrics:
        lines += ["", "## 标注对齐指标", ""]
        lines.append(f"- support: {label_metrics.get('support')}")
        lines.append(f"- spearman: {label_metrics.get('spearman')}")
        for label, item in label_metrics.get("by_type", {}).items():
            lines.append(
                f"- {label}: precision={item['precision']} recall={item['recall']} f1={item['f1']} gold={item['gold_count']} pred={item['pred_count']}"
            )
    lines += ["", "## 阈值检查", ""]
    for name, item in (expectations.get("checks") or {}).items():
        lines.append(f"- {name}: expected={item.get('expected')} actual={item.get('actual')} passed={item.get('passed')}")
    lines.append(f"- all_passed: {expectations.get('all_passed')}")
    return "\n".join(lines).strip() + "\n"



def evaluate_run(run_dir: Path, labels_file: str = "", config: dict[str, Any] | None = None) -> dict[str, Any]:
    intrinsic = intrinsic_metrics(run_dir, config=config)
    label_metrics = label_based_metrics(run_dir, Path(labels_file).expanduser().resolve()) if labels_file else {}
    expectations = build_expectations(config, intrinsic, label_metrics)
    result = {"intrinsic": intrinsic, "label_metrics": label_metrics, "expectations": expectations}
    save_json(run_dir / "evaluation_report.json", result)
    write_markdown = bool(((config or {}).get("evaluation") or {}).get("write_markdown", True))
    if write_markdown:
        (run_dir / "evaluation_report.md").write_text(build_markdown(intrinsic, label_metrics, expectations), encoding="utf-8")
    return result



def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate xhs-comment-crawl outputs")
    parser.add_argument("--run-dir", required=True)
    parser.add_argument("--labels-file", default="")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    result = evaluate_run(Path(args.run_dir).expanduser().resolve(), labels_file=args.labels_file)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"evaluation_report.json -> {Path(args.run_dir).expanduser().resolve() / 'evaluation_report.json'}")


if __name__ == "__main__":
    main()
