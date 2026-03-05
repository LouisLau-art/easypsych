#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EasyPsych 高吞吐批处理（纯命令行）

目标：
- 每位被试 1 次 API 调用（一次返回全部题目分数）
- 通过高并发 + 短响应 + 关闭深度思考提升吞吐
- 输出可直接分析的宽表结果
"""

import argparse
import concurrent.futures
import json
import random
import re
import threading
import time
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Tuple

import pandas as pd

from EasyPsych_source_code import parse_questionnaire_file
from config_volcengine import VolcEngineConfig
from llm_volcengine import VolcEngineLLM


def load_subjects(path: Path, min_age: int, max_age: int, limit: int) -> List[Dict[str, Any]]:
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
    if limit > 0:
        df = df.head(limit)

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


def build_messages(subject: Dict[str, Any], questions: List[Dict[str, Any]]) -> List[Dict[str, str]]:
    bg = [f"性别={subject['性别']}", f"年龄={subject['年龄']}"]
    for k, v in subject.items():
        if k in ["subject_id", "性别", "年龄"]:
            continue
        bg.append(f"{k}={v}")

    qlines = []
    for q in questions:
        qid = q["question_id"]
        min_s, max_s = q["score_range"]
        qlines.append(f"{qid}|{min_s}-{max_s}|{q['stem']}")

    system = (
        "你是心理学调查被试。请根据背景对每题给出分数。"
        "严格返回 JSON，不要任何解释。"
    )
    user = f"""
背景:
{"; ".join(bg)}

题目:
{chr(10).join(qlines)}

输出格式（严格 JSON）:
{{
  "scores": {{
    "Q1": 3,
    "Q2": 5
  }}
}}

要求:
1) 必须覆盖全部题目 question_id；
2) score 必须是整数，且在对应分值范围内；
3) 禁止输出 JSON 以外的任何文字。
""".strip()
    return [{"role": "system", "content": system}, {"role": "user", "content": user}]


def parse_scores(raw: str, questions: List[Dict[str, Any]]) -> Tuple[Dict[str, int], int]:
    fallback = 0
    parsed: Dict[str, int] = {}

    obj = None
    try:
        obj = json.loads(raw)
    except Exception:
        m = re.search(r"\{[\s\S]*\}", raw)
        if m:
            try:
                obj = json.loads(m.group(0))
            except Exception:
                obj = None

    if isinstance(obj, dict) and isinstance(obj.get("scores"), dict):
        for k, v in obj["scores"].items():
            if isinstance(v, (int, float)):
                parsed[str(k)] = int(v)

    nums = [int(x) for x in re.findall(r"\b\d+\b", raw)]
    idx = 0

    final: Dict[str, int] = {}
    for q in questions:
        qid = q["question_id"]
        min_s, max_s = q["score_range"]
        if qid in parsed:
            s = parsed[qid]
        elif idx < len(nums):
            s = nums[idx]
            idx += 1
            fallback += 1
        else:
            s = (min_s + max_s) // 2
            fallback += 1

        if s < min_s or s > max_s:
            s = (min_s + max_s) // 2
            fallback += 1

        if q.get("reverse_coded", False):
            s = max_s + min_s - s
        final[qid] = s

    return final, fallback


def build_row(subject: Dict[str, Any], questions: List[Dict[str, Any]], scores: Dict[str, int], model: str, fallback: int) -> Dict[str, Any]:
    row: Dict[str, Any] = {
        "被试ID": subject["subject_id"],
        "性别": subject["性别"],
        "年龄": subject["年龄"],
        "模型": model,
        "回退填充计数": fallback,
    }
    for k, v in subject.items():
        if k in ["subject_id", "性别", "年龄"]:
            continue
        row[k] = v

    for q in questions:
        row[q["question_id"]] = scores[q["question_id"]]

    dim_map: Dict[str, List[int]] = defaultdict(list)
    for q in questions:
        dim_map[q["dimension"]].append(scores[q["question_id"]])
    for dim, vals in dim_map.items():
        row[f"{dim}_总分"] = sum(vals)
        row[f"{dim}_平均分"] = round(sum(vals) / len(vals), 3)
    return row


def make_worker(config: VolcEngineConfig):
    local = threading.local()

    def get_client() -> VolcEngineLLM:
        if not hasattr(local, "client"):
            local.client = VolcEngineLLM(config)
        return local.client

    return get_client


def process_subject(
    subject: Dict[str, Any],
    questions: List[Dict[str, Any]],
    get_client,
    max_retries: int,
) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    messages = build_messages(subject, questions)
    last_err = None
    for i in range(max_retries):
        try:
            client = get_client()
            result = client.chat_completion(
                messages=messages,
                stream=False,
                response_format={"type": "json_object"},
            )
            raw = result.get("content", "")
            scores, fallback = parse_scores(raw, questions)
            row = build_row(subject, questions, scores, result.get("model", ""), fallback)
            meta = {
                "被试ID": subject["subject_id"],
                "model_used": result.get("model"),
                "fallback_count": fallback,
            }
            return row, meta
        except Exception as e:
            last_err = e
            # 指数退避 + 抖动
            time.sleep(min(6, 0.6 * (2 ** i)) + random.uniform(0, 0.4))
    raise RuntimeError(f"被试 {subject['subject_id']} 处理失败: {last_err}")


def main() -> int:
    parser = argparse.ArgumentParser(description="EasyPsych 高吞吐 1000份 批处理")
    parser.add_argument("--questionnaire", default="data/questionnaires/processed_core_questionnaire.xlsx")
    parser.add_argument("--subjects", default="data/subjects/volc_subjects.xlsx")
    parser.add_argument("--out-dir", default="data/results")
    parser.add_argument("--output-filename", default="EasyPsych_CLI_1000_RPM")
    parser.add_argument("--output-format", choices=["xlsx", "csv"], default="xlsx")
    parser.add_argument("--subject-limit", type=int, default=1000)
    parser.add_argument("--min-age", type=int, default=16)
    parser.add_argument("--max-age", type=int, default=36)
    parser.add_argument("--workers", type=int, default=80, help="并发 worker 数")
    parser.add_argument("--max-retries", type=int, default=3)
    parser.add_argument("--model", default="doubao-seed-1-8-251228")
    parser.add_argument("--max-tokens", type=int, default=220)
    parser.add_argument("--temperature", type=float, default=0.2)
    args = parser.parse_args()

    q_path = Path(args.questionnaire)
    s_path = Path(args.subjects)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    print(f"[1/4] 解析问卷: {q_path}")
    questions = parse_questionnaire_file(str(q_path), token_limit=4000)
    if not questions:
        raise RuntimeError("问卷解析失败")
    print(f"  题目数量: {len(questions)}")

    print(f"[2/4] 加载被试: {s_path}")
    subjects = load_subjects(s_path, args.min_age, args.max_age, args.subject_limit)
    if not subjects:
        raise RuntimeError("没有可用被试")
    print(f"  被试数量: {len(subjects)}")

    cfg = VolcEngineConfig()
    cfg.MODEL_NAME = args.model
    cfg.MAX_TOKENS = args.max_tokens
    cfg.TEMPERATURE = args.temperature
    cfg.THINKING_TYPE = "disabled"
    cfg.REASONING_EFFORT = "minimal"
    get_client = make_worker(cfg)

    print(f"[3/4] 并发执行: workers={args.workers}, model={args.model}")
    rows: List[Dict[str, Any]] = []
    metas: List[Dict[str, Any]] = []
    errors: List[Dict[str, Any]] = []
    t0 = time.time()
    total = len(subjects)

    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
        future_map = {
            ex.submit(process_subject, s, questions, get_client, args.max_retries): s
            for s in subjects
        }
        done = 0
        for fut in concurrent.futures.as_completed(future_map):
            sub = future_map[fut]
            done += 1
            try:
                row, meta = fut.result()
                rows.append(row)
                metas.append(meta)
            except Exception as e:
                errors.append({"被试ID": sub["subject_id"], "错误": str(e)})

            if done % 20 == 0 or done == total:
                elapsed = time.time() - t0
                rps = done / elapsed if elapsed > 0 else 0
                eta = (total - done) / rps if rps > 0 else -1
                eta_text = f"{eta:.1f}s" if eta >= 0 else "NA"
                print(f"  进度 {done}/{total} | 成功 {len(rows)} 失败 {len(errors)} | RPS {rps:.2f} | ETA {eta_text}")

    print("[4/4] 导出结果")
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

    elapsed = time.time() - t0
    print(f"完成: {out_path}")
    print(f"元数据: {meta_path}")
    if errors:
        print(f"错误: {err_path}")
    print(f"耗时: {elapsed:.1f}s | 成功 {len(rows)} | 失败 {len(errors)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
