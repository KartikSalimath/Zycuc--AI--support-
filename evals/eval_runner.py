"""
Evaluation Harness Runner for Zycus AI Support Agent.
Executes rule-based and quality evaluations for Task 1 and Task 2 test cases,
computes quality scores, prints an enterprise CLI summary table, and exports eval_report.json.
"""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Any, List

from src.config import TEST_CASES_PATH, EVAL_REPORT_PATH
from src.triage.agent import TriageAgent
from src.account_health.summarizer import AccountHealthSummarizer
from evals.test_triage import evaluate_triage_case
from evals.test_account_health import evaluate_account_health_case


def run_all_evaluations(verbose: bool = True) -> Dict[str, Any]:
    """
    Run complete evaluation suite across Task 1 and Task 2.
    Returns comprehensive evaluation report dictionary.
    """
    if not TEST_CASES_PATH.exists():
        raise FileNotFoundError(f"Test cases file not found at: {TEST_CASES_PATH}")

    with open(TEST_CASES_PATH, "r", encoding="utf-8") as f:
        test_suite = json.load(f)

    triage_agent = TriageAgent()
    health_summarizer = AccountHealthSummarizer()

    t1_cases = test_suite.get("task_1_triage", [])
    t2_cases = test_suite.get("task_2_account_health", [])

    results: List[Dict[str, Any]] = []

    # Run Task 1 Evals
    for case in t1_cases:
        res = evaluate_triage_case(case, triage_agent)
        results.append(res)

    # Run Task 2 Evals
    for case in t2_cases:
        res = evaluate_account_health_case(case, health_summarizer)
        results.append(res)

    total_cases = len(results)
    passed_cases = sum(1 for r in results if r["passed"])
    failed_cases = total_cases - passed_cases
    overall_score = round(sum(r["score"] for r in results) / max(total_cases, 1), 3)

    t1_results = [r for r in results if r["task"] == "Task 1: Ticket Triage"]
    t2_results = [r for r in results if r["task"] == "Task 2: Account Health"]

    t1_score = round(sum(r["score"] for r in t1_results) / max(len(t1_results), 1), 3)
    t2_score = round(sum(r["score"] for r in t2_results) / max(len(t2_results), 1), 3)

    report = {
        "metadata": {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "total_test_cases": total_cases,
            "passed_test_cases": passed_cases,
            "failed_test_cases": failed_cases,
            "overall_quality_score": overall_score,
            "task_1_score": t1_score,
            "task_2_score": t2_score,
            "triage_prompt_version": triage_agent.prompt_version,
            "account_health_prompt_version": health_summarizer.prompt_version,
            "llm_live_mode": triage_agent.llm.is_live
        },
        "summary": {
            "overall_pass_rate": f"{round((passed_cases / max(total_cases, 1)) * 100, 1)}%",
            "overall_quality_score": overall_score
        },
        "results": results
    }

    # Save to eval_report.json
    with open(EVAL_REPORT_PATH, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    if verbose:
        print_cli_report(report)

    return report


def print_cli_report(report: Dict[str, Any]):
    """Format and print an executive terminal report."""
    meta = report["metadata"]
    results = report["results"]

    print("\n" + "=" * 80)
    print("           ZYCUS AI SUPPORT AGENT - EVALUATION HARNESS REPORT           ")
    print("=" * 80)
    print(f" Timestamp:           {meta['timestamp']}")
    print(f" LLM Inference Mode:  {'LIVE API' if meta['llm_live_mode'] else 'OFFLINE DETERMINISTIC (Zero-Key)'}")
    print(f" Overall Pass Rate:   {report['summary']['overall_pass_rate']} ({meta['passed_test_cases']}/{meta['total_test_cases']} passed)")
    print(f" Quality Score:       {meta['overall_quality_score']} / 1.000")
    print(f" Task 1 Triage Score: {meta['task_1_score']} / 1.000")
    print(f" Task 2 Health Score: {meta['task_2_score']} / 1.000")
    print("-" * 80)
    print(f"{'ID':<12} | {'Task':<22} | {'Status':<6} | {'Score':<6} | {'Test Case Name'}")
    print("-" * 80)

    for r in results:
        status_str = "PASS" if r["passed"] else "FAIL"
        print(f"{r['id']:<12} | {r['task']:<22} | {status_str:<6} | {r['score']:<6.2f} | {r['name']}")

    print("=" * 80)
    print(f" Detailed report exported to: {EVAL_REPORT_PATH}\n")


if __name__ == "__main__":
    report = run_all_evaluations(verbose=True)
    if report["metadata"]["failed_test_cases"] > 0:
        sys.exit(1)
    sys.exit(0)
