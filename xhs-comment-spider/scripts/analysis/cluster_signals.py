#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from scripts.shared._common import normalize_text, save_json, similarity, slugify

STOP_WORDS = {"的", "了", "是", "一个", "一下", "一下子", "这个", "那个", "真的", "还是", "就是", "求", "推荐", "有没有", "怎么", "怎么办"}


def normalize_semantic_text(text: str, synonyms: dict[str, str] | None = None) -> str:
    value = normalize_text(text).lower()
    for source, target in (synonyms or {}).items():
        value = value.replace(str(source).lower(), str(target).lower())
    return value


def text_tokens(text: str) -> set[str]:
    value = normalize_text(text).lower()
    chunks = re.findall(r"[\u4e00-\u9fff]{1,4}|[a-z0-9_\-]{2,}", value)
    tokens = {chunk for chunk in chunks if chunk not in STOP_WORDS}
    if len(value) >= 2:
        tokens.update(value[i : i + 2] for i in range(len(value) - 1))
    return {token for token in tokens if token.strip() and token not in STOP_WORDS}


def jaccard(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def row_semantic_profile(row: dict[str, Any], keywords: dict[str, Any] | None = None) -> dict[str, Any]:
    demand = row.get("demand_detail") or {}
    complaint = row.get("complaint_detail") or {}
    semantic = row.get("semantic_detail") or {}
    obj = normalize_text(
        semantic.get("object")
        or demand.get("object")
        or complaint.get("object")
        or row.get("summary")
        or row.get("content")
    )
    constraints = demand.get("constraints") if isinstance(demand, dict) else []
    synonyms = (keywords or {}).get("semantic_synonyms", {}) if isinstance(keywords, dict) else {}
    normalized = normalize_semantic_text(f"{obj} {' '.join(constraints or [])} {row.get('content','')}", synonyms=synonyms)
    people_hints = [token for token in (keywords or {}).get("people_hints", []) if token in row.get("content", "")]
    constraint_hints = [token for token in (keywords or {}).get("constraint_hints", []) if token in row.get("content", "")]
    return {
        "object": obj or normalize_text(row.get("summary") or row.get("content") or "")[:24],
        "tokens": text_tokens(normalized),
        "people_hints": sorted(set(people_hints)),
        "constraint_hints": sorted(set(constraint_hints + list(constraints or []))),
        "note_id": row.get("note_id") or "",
        "content": row.get("content") or "",
    }


def semantic_similarity(
    left: dict[str, Any],
    right: dict[str, Any],
    *,
    base_threshold: float,
    same_object_bonus: float = 0.16,
    same_people_bonus: float = 0.08,
    same_constraints_bonus: float = 0.06,
    same_note_penalty: float = 0.1,
) -> float:
    seq = similarity(left["object"], right["object"])
    jac = jaccard(left["tokens"], right["tokens"])
    content_seq = similarity(left["content"], right["content"])
    score = 0.48 * seq + 0.34 * jac + 0.18 * content_seq
    if left["object"] and right["object"] and (left["object"] in right["object"] or right["object"] in left["object"]):
        score += same_object_bonus
    if set(left["people_hints"]) & set(right["people_hints"]):
        score += same_people_bonus
    if set(left["constraint_hints"]) & set(right["constraint_hints"]):
        score += same_constraints_bonus
    if left["note_id"] and left["note_id"] == right["note_id"]:
        score -= same_note_penalty
    return round(score, 4)


def choose_cluster_label(rows: list[dict[str, Any]]) -> str:
    candidates = sorted(
        rows,
        key=lambda row: (
            float(row.get("real_demand_score", 0)),
            int(row.get("like_count", 0)),
            len(normalize_text(row.get("summary") or row.get("content") or "")),
        ),
        reverse=True,
    )
    best = candidates[0] if candidates else {}
    label = normalize_text(best.get("summary") or best.get("content") or "signal")
    return label[:40] or "signal"


def cluster_signals(
    rows: list[dict[str, Any]],
    *,
    config: dict[str, Any] | None = None,
    keywords: dict[str, Any] | None = None,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    cfg = config or {}
    threshold = float(cfg.get("semantic_similarity_threshold", 0.56))
    same_object_bonus = float(cfg.get("same_object_bonus", 0.16))
    same_people_bonus = float(cfg.get("same_people_bonus", 0.08))
    same_constraints_bonus = float(cfg.get("same_constraints_bonus", 0.06))
    same_note_penalty = float(cfg.get("same_note_penalty", 0.1))
    max_samples = int(cfg.get("max_samples_per_cluster", 5))
    min_cluster_size = int(cfg.get("min_cluster_size_for_repetition", 2))

    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        grouped[str(row.get("signal_type") or "unknown")].append(row)

    updated: list[dict[str, Any]] = []
    cluster_records: list[dict[str, Any]] = []
    for signal_type, items in grouped.items():
        profiles = {id(row): row_semantic_profile(row, keywords=keywords) for row in items}
        clusters: list[dict[str, Any]] = []
        ranked_items = sorted(items, key=lambda row: (float(row.get("real_demand_score", 0)), int(row.get("like_count", 0))), reverse=True)
        for row in ranked_items:
            profile = profiles[id(row)]
            best_index = None
            best_score = -1.0
            for index, cluster in enumerate(clusters):
                score = semantic_similarity(
                    profile,
                    cluster["centroid"],
                    base_threshold=threshold,
                    same_object_bonus=same_object_bonus,
                    same_people_bonus=same_people_bonus,
                    same_constraints_bonus=same_constraints_bonus,
                    same_note_penalty=same_note_penalty,
                )
                if score > best_score:
                    best_score = score
                    best_index = index
            if best_index is not None and best_score >= threshold:
                cluster = clusters[best_index]
                cluster["rows"].append(row)
                cluster["profiles"].append(profile)
                if float(row.get("real_demand_score", 0)) >= float(cluster["best_score"]):
                    cluster["centroid"] = profile
                    cluster["best_score"] = float(row.get("real_demand_score", 0))
            else:
                clusters.append({"rows": [row], "profiles": [profile], "centroid": profile, "best_score": float(row.get("real_demand_score", 0))})

        for index, cluster in enumerate(clusters, 1):
            label = choose_cluster_label(cluster["rows"])
            cluster_id = f"{signal_type}-{slugify(label)[:32]}-{index:03d}"
            note_ids = {str(row.get("note_id") or "") for row in cluster["rows"] if str(row.get("note_id") or "")}
            avg_score = round(sum(float(row.get("real_demand_score", 0)) for row in cluster["rows"]) / max(len(cluster["rows"]), 1), 2)
            summary = {
                "cluster_id": cluster_id,
                "signal_type": signal_type,
                "summary": label,
                "count": len(cluster["rows"]),
                "note_count": len(note_ids),
                "avg_score": avg_score,
                "reusable": len(cluster["rows"]) >= min_cluster_size,
                "samples": [normalize_text(row.get("content") or "") for row in cluster["rows"][:max_samples]],
                "objects": sorted({profile["object"] for profile in cluster["profiles"] if profile["object"]})[:max_samples],
            }
            cluster_records.append(summary)
            for row in cluster["rows"]:
                row = dict(row)
                row["cluster_id"] = cluster_id
                row["cluster_label"] = label
                row["cluster_count"] = summary["count"]
                row["cluster_note_count"] = summary["note_count"]
                updated.append(row)

    cluster_records.sort(key=lambda item: (item["count"], item["avg_score"]), reverse=True)
    updated.sort(key=lambda row: (float(row.get("real_demand_score", 0)), int(row.get("like_count", 0))), reverse=True)
    return updated, cluster_records


def write_cluster_outputs(output_dir: Path, updated_rows: list[dict[str, Any]], clusters: list[dict[str, Any]]) -> dict[str, Path]:
    filtered_path = save_json(output_dir / "filtered_comment.json", updated_rows)
    clusters_path = save_json(output_dir / "cross_note_clusters.json", clusters)
    return {"filtered_comment_json": filtered_path, "cross_note_clusters_json": clusters_path}


def main() -> None:
    parser = argparse.ArgumentParser(description="Cluster filtered XHS signals across notes")
    parser.add_argument("--filtered-file", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--threshold", type=float, default=0.56)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    rows = json.loads(Path(args.filtered_file).read_text(encoding="utf-8"))
    updated, clusters = cluster_signals(rows, config={"semantic_similarity_threshold": args.threshold})
    result = write_cluster_outputs(Path(args.output_dir).expanduser().resolve(), updated, clusters)
    if args.json:
        print(json.dumps({k: str(v) for k, v in result.items()}, ensure_ascii=False, indent=2))
    else:
        print(f"clusters={len(clusters)}")


if __name__ == "__main__":
    main()
