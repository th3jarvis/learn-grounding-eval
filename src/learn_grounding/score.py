"""Judge each answer against the documented ground truth and write the report.

    uv run python -m learn_grounding.score
"""
from __future__ import annotations

import json
import statistics
from collections import defaultdict

from learn_grounding.common import RESULTS, SETTINGS, TEMPERATURE, add_usage, client, load_questions

JUDGE_PROMPT = """You are grading an answer to a question about Microsoft Azure
against ground truth taken from the current Microsoft Learn documentation.

Question: {question}
Ground truth: {truth}
Supporting text from the documentation: {quote}
Answer to grade: {answer}

Classify the answer with exactly one label:
- "correct": states the ground-truth fact. Extra detail is fine if it does not
  contradict the documentation.
- "outdated": gives a fact that was plausibly true earlier but is not current,
  such as an old product name, an old limit or a retired option.
- "wrong": states something else that contradicts the ground truth.
- "abstained": says it does not know, or does not commit to an answer.

Return ONLY JSON: {{"label": "...", "reason": "<one short sentence>"}}"""

LABELS = ["correct", "outdated", "wrong", "abstained"]


def judge(q: dict, answer: str, usage: dict) -> dict:
    resp = client.chat.completions.create(
        model=SETTINGS["judge_model"], **TEMPERATURE,
        response_format={"type": "json_object"},
        messages=[{"role": "user", "content": JUDGE_PROMPT.format(
            question=q["question"], truth=q["answer"], quote=q["quote"], answer=answer)}])
    add_usage(usage, resp.usage)
    return json.loads(resp.choices[0].message.content)


def table(rows: list[dict], group: str | None = None) -> list[str]:
    by = defaultdict(list)
    for r in rows:
        by[(r[group] if group else "all", r["mode"])].append(r)
    lines = ["| Group | Setup | n | " + " | ".join(l.capitalize() for l in LABELS)
             + " | Median latency (s) | Tool calls / question |",
             "| --- | --- | --- | " + " | ".join("---" for _ in LABELS) + " | --- | --- |"]
    for (g, mode), rs in sorted(by.items()):
        n = len(rs)
        counts = [sum(r["judge"]["label"] == l for r in rs) for l in LABELS]
        lines.append(
            f"| {g} | {mode} | {n} | "
            + " | ".join(f"{c} ({c / n:.0%})" for c in counts)
            + f" | {statistics.median(r['latency_ms'] for r in rs) / 1000:.1f}"
            + f" | {statistics.mean(len(r['tool_calls']) for r in rs):.1f} |")
    return lines


def main() -> None:
    questions = {q["id"]: q for q in load_questions()}
    runs = [json.loads(l) for l in (RESULTS / "runs.jsonl").open()]
    scored_path = RESULTS / "runs_scored.jsonl"
    usage: dict = {}
    with scored_path.open("w") as out:
        for r in runs:
            q = questions[r["id"]]
            r["judge"] = judge(q, r["answer"], usage)
            r["kind"], r["area"] = q["kind"], q["area"]
            out.write(json.dumps(r) + "\n")
    report = ["# Results", "", f"Answer model and judge: {SETTINGS['answer_model']}, "
              f"{SETTINGS['judge_model']}. {len(questions)} questions.", "",
              "## Overall", "", *table(runs), "",
              "## By kind of fact", "", *table(runs, "kind"), "",
              "## By area", "", *table(runs, "area"), ""]
    (RESULTS / "report.md").write_text("\n".join(report))
    print("\n".join(report))
    print(f"judge tokens: {usage}")


if __name__ == "__main__":
    main()
