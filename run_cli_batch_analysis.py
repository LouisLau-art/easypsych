#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EasyPsych 纯命令行批量分析脚本（无 GUI 依赖）
"""

import argparse
import concurrent.futures
from pathlib import Path
from typing import Dict, List, Any, Tuple

import pandas as pd

from EasyPsych_source_code import (
    parse_questionnaire_file,
    process_single_question,
    calculate_scale_scores,
    save_current_results,
)


def load_subjects(path: Path, min_age: int, max_age: int) -> List[Dict[str, Any]]:
    """从 Excel/CSV 读取被试并标准化为主流程需要的结构。"""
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
            v = row[col]
            if pd.isna(v):
                continue
            subject[col] = v
        subjects.append(subject)

    return subjects


def run_one_subject(
    subject: Dict[str, Any],
    questions: List[Dict[str, Any]],
    max_workers: int,
    max_tokens: int,
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """并发处理单个被试的全部题目。"""
    question_list = []
    for i, q in enumerate(questions, 1):
        qq = q.copy()
        qq["random_index"] = i
        question_list.append(qq)

    subject_responses: List[Dict[str, Any]] = []
    subject_errors: List[Dict[str, Any]] = []

    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {
            executor.submit(
                process_single_question,
                (subject, q, "保持原样", {"max_tokens": max_tokens}),
            ): q
            for q in question_list
        }
        for fut in concurrent.futures.as_completed(futures):
            resp, err = fut.result()
            subject_responses.append(resp)
            if err:
                subject_errors.append(err)

    # 补充维度统计分数
    scale_scores = calculate_scale_scores(subject_responses)
    for resp in subject_responses:
        resp.update(scale_scores)

    # 保持题目顺序
    subject_responses.sort(key=lambda x: x.get("随机题目序号", 0))
    return subject_responses, subject_errors


def main() -> int:
    parser = argparse.ArgumentParser(description="EasyPsych CLI 批量分析")
    parser.add_argument(
        "--questionnaire",
        default="data/questionnaires/processed_core_questionnaire.xlsx",
        help="问卷文件路径（xlsx/xls/csv/docx）",
    )
    parser.add_argument(
        "--subjects",
        default="data/subjects/volc_subjects.xlsx",
        help="被试文件路径（xlsx/csv）",
    )
    parser.add_argument(
        "--out-dir",
        default="data/results",
        help="输出目录",
    )
    parser.add_argument(
        "--output-format",
        choices=["xlsx", "csv"],
        default="xlsx",
        help="输出格式",
    )
    parser.add_argument(
        "--output-filename",
        default="EasyPsych_CLI_Results",
        help="输出文件名（不含扩展名）",
    )
    parser.add_argument(
        "--subject-limit",
        type=int,
        default=0,
        help="仅处理前 N 个被试（0 表示全部）",
    )
    parser.add_argument(
        "--min-age",
        type=int,
        default=16,
        help="最小年龄过滤",
    )
    parser.add_argument(
        "--max-age",
        type=int,
        default=36,
        help="最大年龄过滤",
    )
    parser.add_argument(
        "--question-workers",
        type=int,
        default=8,
        help="单个被试内部题目并发数",
    )
    parser.add_argument(
        "--max-tokens",
        type=int,
        default=512,
        help="单题请求 max_tokens",
    )
    args = parser.parse_args()

    questionnaire_path = Path(args.questionnaire)
    subject_path = Path(args.subjects)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    print(f"[1/4] 解析问卷: {questionnaire_path}")
    questions = parse_questionnaire_file(str(questionnaire_path), token_limit=4000)
    if not questions:
        raise RuntimeError("问卷解析失败，未得到有效题目")
    print(f"  题目数量: {len(questions)}")

    print(f"[2/4] 读取被试: {subject_path}")
    subjects = load_subjects(subject_path, args.min_age, args.max_age)
    if args.subject_limit > 0:
        subjects = subjects[: args.subject_limit]
    if not subjects:
        raise RuntimeError("无可用被试，请检查文件或年龄过滤条件")
    print(f"  被试数量: {len(subjects)}")

    print("[3/4] 批量作答中...")
    all_results: List[Dict[str, Any]] = []
    failed_records: List[Dict[str, Any]] = []
    total = len(subjects)
    for idx, subject in enumerate(subjects, 1):
        responses, errors = run_one_subject(
            subject=subject,
            questions=questions,
            max_workers=args.question_workers,
            max_tokens=args.max_tokens,
        )
        all_results.extend(responses)
        failed_records.extend(errors)

        if idx % 10 == 0 or idx == total:
            print(f"  进度: {idx}/{total} 被试，累计记录 {len(all_results)} 条，失败 {len(failed_records)} 条")

    print("[4/4] 导出结果...")
    save_current_results(
        all_results=all_results,
        failed_records=failed_records,
        out_dir=out_dir,
        output_format=args.output_format,
        is_final=True,
        output_filename=args.output_filename,
    )

    out_file = out_dir / f"{args.output_filename}.{args.output_format}"
    print(f"完成: {out_file}")
    print(f"总记录: {len(all_results)}, 失败记录: {len(failed_records)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
