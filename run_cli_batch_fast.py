#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EasyPsych 高速批处理脚本（纯命令行）

核心思路：
- 每个被试只发 1 次 API 调用（一次回答全部题目）
- 要求模型返回 JSON（question_id -> score）
- 本地完成反向计分与维度汇总
"""

import argparse
import concurrent.futures
import json
import re
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Tuple

import pandas as pd

from EasyPsych_source_code import parse_questionnaire_file
from llm_model_pool import ModelPool, PooledLLMClient


def load_subjects(path: Path, min_age: int, max_age: int) -> List[Dict[str, Any]]:
    if not path.exists():
        raise FileNotFoundError(f"被试文件不存在: {path}")

    if path.suffix.lower() == ".csv":
        df = pd.read_csv(path, encoding="utf-8-sig")
    else:
        df = pd.read_excel(path)

    required = ["被试ID", "年龄", "性别"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"被试文件缺少必要列: {missing}")

    df["年龄"] = pd.to_numeric(df["年龄"], errors="coerce")
    df = df.dropna(subset=["年龄", "性别"])
    df = df[(df["年龄"] >= min_age) & (df["年龄"] <= max_age)]

    subjects: List[Dict[str, Any]] = []
    for _, row in df.iterrows():
        subject = {
            "subject_id": int(row["被试ID"]),
            "性别": str(row["性别"]).strip(),
            "年龄": int(row["年龄"]),
        }
        for col in df.columns:
            if col in ["被试ID", "年龄", "性别"]:
                continue
            val = row[col]
            if pd.isna(val):
                continue
            subject[col] = val
        subjects.append(subject)
    return subjects


def resolve_model_configs(selected_models: List[str]) -> List[Any]:
    """按模型名从 DEFAULT_MODELS 继承 rpm/weight/max_concurrent。"""
    default_map: Dict[str, Dict[str, Any]] = {}
    for item in ModelPool.DEFAULT_MODELS:
        if isinstance(item, dict) and "model_name" in item:
            default_map[item["model_name"]] = item

    resolved: List[Any] = []
    for m in selected_models:
        m = m.strip()
        if not m:
            continue
        if m in default_map:
            resolved.append(default_map[m])
        else:
            resolved.append({"model_name": m, "rpm": 30000, "weight": 30000, "max_concurrent": 30})
    return resolved


def build_messages(subject: Dict[str, Any], questions: List[Dict[str, Any]]) -> List[Dict[str, str]]:
    bg_lines = [f"- 性别: {subject['性别']}", f"- 年龄: {subject['年龄']}"]
    for k, v in subject.items():
        if k in ["subject_id", "性别", "年龄"]:
            continue
        bg_lines.append(f"- {k}: {v}")

    q_lines = []
    for i, q in enumerate(questions, 1):
        qid = q["question_id"]
        dim = q["dimension"]
        stem = q["stem"]
        min_s, max_s = q["score_range"]
        reverse_text = "是" if q.get("reverse_coded", False) else "否"
        q_lines.append(
            f"{i}. question_id={qid} | dimension={dim} | reverse={reverse_text} | "
            f"score_range={min_s}-{max_s} | question={stem}"
        )

    system_prompt = (
        "你是心理学调查的虚拟受访者。请根据被试背景，对每道题给出最符合背景的一项分数。"
        "必须严格输出 JSON，不要输出 JSON 以外的任何文字。"
    )

    user_prompt = f"""
被试背景：
{chr(10).join(bg_lines)}

题目列表：
{chr(10).join(q_lines)}

输出格式（严格 JSON）：
{{
  "answers": [
    {{"question_id": "Q1", "score": 3}},
    {{"question_id": "Q2", "score": 5}}
  ]
}}

要求：
1) answers 长度必须等于题目数量（{len(questions)}）。
2) 每个 question_id 必须与题目列表中的 question_id 完全一致。
3) score 必须是整数，且在对应题目的 score_range 内。
4) 不要解释，不要 markdown，不要多余文本。
""".strip()

    return [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]


def parse_scores(content: str, questions: List[Dict[str, Any]]) -> Tuple[Dict[str, int], int]:
    """解析模型返回分数。返回 (question_id->score, fallback_count)。"""
    fallback_count = 0
    parsed: Dict[str, int] = {}

    obj = None
    try:
        obj = json.loads(content)
    except Exception:
        # 尝试截取 JSON 片段
        m = re.search(r"\{[\s\S]*\}", content)
        if m:
            try:
                obj = json.loads(m.group(0))
            except Exception:
                obj = None

    if isinstance(obj, dict) and isinstance(obj.get("answers"), list):
        for item in obj["answers"]:
            if not isinstance(item, dict):
                continue
            qid = str(item.get("question_id", "")).strip()
            score = item.get("score")
            if qid and isinstance(score, (int, float)):
                parsed[qid] = int(score)

    # 位置兜底：如果 JSON 不完整，从文本抽数字并按题目顺序填
    if len(parsed) < len(questions):
        nums = [int(x) for x in re.findall(r"\b\d+\b", content)]
        idx = 0
        for q in questions:
            qid = q["question_id"]
            if qid in parsed:
                continue
            if idx < len(nums):
                parsed[qid] = nums[idx]
                idx += 1
                fallback_count += 1

    # 范围与反向处理
    final_scores: Dict[str, int] = {}
    for q in questions:
        qid = q["question_id"]
        min_s, max_s = q["score_range"]
        score = parsed.get(qid, (min_s + max_s) // 2)
        if not (min_s <= score <= max_s):
            score = (min_s + max_s) // 2
            fallback_count += 1
        if q.get("reverse_coded", False):
            score = max_s + min_s - score
        final_scores[qid] = score

    return final_scores, fallback_count


def process_subject(
    subject: Dict[str, Any],
    questions: List[Dict[str, Any]],
    client: PooledLLMClient,
    chunk_size: int,
) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    merged_scores: Dict[str, int] = {}
    fallback_count = 0
    model_used_list: List[str] = []
    raw_parts: List[str] = []

    for i in range(0, len(questions), chunk_size):
        q_chunk = questions[i:i + chunk_size]
        messages = build_messages(subject, q_chunk)
        result = client.chat_completion(
            messages,
            response_format={"type": "json_object"},
            max_retries=3,
        )
        raw = result.get("content", "")
        part_scores, part_fallback = parse_scores(raw, q_chunk)
        merged_scores.update(part_scores)
        fallback_count += part_fallback
        raw_parts.append(raw)
        if result.get("model_used"):
            model_used_list.append(str(result["model_used"]))

    row: Dict[str, Any] = {
        "被试ID": subject["subject_id"],
        "性别": subject["性别"],
        "年龄": subject["年龄"],
        "模型": ",".join(sorted(set(model_used_list))),
        "回退填充计数": fallback_count,
    }
    for k, v in subject.items():
        if k in ["subject_id", "性别", "年龄"]:
            continue
        row[k] = v

    for q in questions:
        row[q["question_id"]] = merged_scores[q["question_id"]]

    dim_scores: Dict[str, List[int]] = defaultdict(list)
    for q in questions:
        dim_scores[q["dimension"]].append(merged_scores[q["question_id"]])

    for dim, vals in dim_scores.items():
        row[f"{dim}_平均分"] = round(sum(vals) / len(vals), 3)
        row[f"{dim}_总分"] = sum(vals)

    meta = {
        "model_used": ",".join(sorted(set(model_used_list))),
        "fallback_count": fallback_count,
        "raw_response": "\n---\n".join(raw_parts),
    }
    return row, meta


def main() -> int:
    parser = argparse.ArgumentParser(description="EasyPsych 高速 CLI 批处理（每被试一次调用）")
    parser.add_argument("--questionnaire", default="data/questionnaires/processed_core_questionnaire.xlsx")
    parser.add_argument("--subjects", default="data/subjects/volc_subjects.xlsx")
    parser.add_argument("--out-dir", default="data/results")
    parser.add_argument("--output-filename", default="EasyPsych_CLI_1000_FAST")
    parser.add_argument("--output-format", choices=["xlsx", "csv"], default="xlsx")
    parser.add_argument("--subject-limit", type=int, default=1000)
    parser.add_argument("--min-age", type=int, default=16)
    parser.add_argument("--max-age", type=int, default=36)
    parser.add_argument("--subject-workers", type=int, default=20)
    parser.add_argument("--chunk-size", type=int, default=6, help="每次调用包含的题目数")
    parser.add_argument(
        "--models",
        default="doubao-seed-1-8-251228,glm-4-7-251222",
        help="逗号分隔模型列表",
    )
    args = parser.parse_args()

    q_path = Path(args.questionnaire)
    s_path = Path(args.subjects)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    print(f"[1/4] 解析问卷: {q_path}")
    questions = parse_questionnaire_file(str(q_path), token_limit=4000)
    if not questions:
        raise RuntimeError("问卷解析失败")
    print(f"  题目数: {len(questions)}")

    print(f"[2/4] 读取被试: {s_path}")
    subjects = load_subjects(s_path, args.min_age, args.max_age)
    if args.subject_limit > 0:
        subjects = subjects[: args.subject_limit]
    print(f"  被试数: {len(subjects)}")
    if not subjects:
        raise RuntimeError("无可用被试")

    selected_models = [m.strip() for m in args.models.split(",") if m.strip()]
    model_list = resolve_model_configs(selected_models)
    pool = ModelPool(model_list=model_list)
    client = PooledLLMClient(pool)

    print(f"[3/4] 并发作答中... (subject_workers={args.subject_workers})")
    rows: List[Dict[str, Any]] = []
    metas: List[Dict[str, Any]] = []
    errors: List[Dict[str, Any]] = []

    total = len(subjects)
    done = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.subject_workers) as executor:
        future_map = {
            executor.submit(process_subject, subject, questions, client, args.chunk_size): subject
            for subject in subjects
        }
        for fut in concurrent.futures.as_completed(future_map):
            sub = future_map[fut]
            done += 1
            try:
                row, meta = fut.result()
                rows.append(row)
                metas.append({"被试ID": sub["subject_id"], **meta})
            except Exception as e:
                errors.append({"被试ID": sub["subject_id"], "错误": str(e)})
            if done % 20 == 0 or done == total:
                print(f"  进度: {done}/{total}, 成功 {len(rows)}, 失败 {len(errors)}")

    print("[4/4] 导出结果...")
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_path = out_dir / f"{args.output_filename}_{ts}.{args.output_format}"
    meta_path = out_dir / f"{args.output_filename}_{ts}_meta.csv"
    err_path = out_dir / f"{args.output_filename}_{ts}_errors.csv"

    df = pd.DataFrame(rows).sort_values(by="被试ID")
    if args.output_format == "xlsx":
        df.to_excel(out_path, index=False)
    else:
        df.to_csv(out_path, index=False, encoding="utf-8-sig")

    pd.DataFrame(metas).to_csv(meta_path, index=False, encoding="utf-8-sig")
    if errors:
        pd.DataFrame(errors).to_csv(err_path, index=False, encoding="utf-8-sig")

    print(f"完成: {out_path}")
    print(f"元数据: {meta_path}")
    if errors:
        print(f"错误记录: {err_path}")
    print(f"总计: 成功 {len(rows)}, 失败 {len(errors)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
