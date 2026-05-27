"""
Utility to pretty-print the evaluation scorecard and log to CSV.
"""
import os
import csv
from datetime import datetime
from collections import defaultdict

def print_scorecard(results: list, mode: str = "dry-run"):
    """
    Prints a nicely formatted table of the evaluation results.
    results is a list of dicts:
    {
      "id": case_id,
      "category": category,
      "status": "PASS"/"FAIL",
      "latency_ms": int,
      "tool_call_count": int,
      "response_length": int,
      "error": str
    }
    """
    now_str = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
    
    print("\n" + "=" * 64)
    print(f"{'ASTROAGENT EVALUATION SCORECARD':^64}")
    print(f"{'Run: ' + now_str:^64}")
    print("=" * 64)
    print(f"{'CATEGORY':<18}| {'CASES':<5} | {'PASS':<4} | {'FAIL':<4} | {'AVG LAT':<7} | {'P50':<4} | {'P95':<4}")
    print("-" * 64)
    
    # Group metrics by category
    cats = defaultdict(lambda: {"total": 0, "pass": 0, "fail": 0, "lats": []})
    
    total_cases = len(results)
    total_pass = 0
    total_fail = 0
    all_lats = []
    total_tool_calls = 0
    
    for r in results:
        cat = r["category"]
        cats[cat]["total"] += 1
        if r["status"] == "PASS":
            cats[cat]["pass"] += 1
            total_pass += 1
        else:
            cats[cat]["fail"] += 1
            total_fail += 1
            
        cats[cat]["lats"].append(r["latency_ms"])
        all_lats.append(r["latency_ms"])
        total_tool_calls += r["tool_call_count"]
        
    for cat, data in cats.items():
        c_tot = data["total"]
        c_pass = data["pass"]
        c_fail = data["fail"]
        lats = data["lats"]
        
        avg_lat = int(sum(lats) / len(lats)) if lats else 0
        sorted_lats = sorted(lats)
        p50 = sorted_lats[len(sorted_lats) // 2] if sorted_lats else 0
        p95 = sorted_lats[int(len(sorted_lats) * 0.95)] if sorted_lats else 0
        
        print(f"{cat:<18}| {c_tot:<5} | {c_pass:<4} | {c_fail:<4} | {str(avg_lat)+'ms':<7} | {p50:<4} | {p95:<4}")
        
    print("-" * 64)
    
    global_avg_lat = int(sum(all_lats) / len(all_lats)) if all_lats else 0
    sorted_all_lats = sorted(all_lats)
    global_p50 = sorted_all_lats[len(sorted_all_lats) // 2] if sorted_all_lats else 0
    global_p95 = sorted_all_lats[int(len(sorted_all_lats) * 0.95)] if sorted_all_lats else 0
    
    avg_tools = total_tool_calls / total_cases if total_cases > 0 else 0
    fail_rate = (total_fail / total_cases) * 100 if total_cases > 0 else 0
    
    print(f"{'TOTAL':<18}| {total_cases:<5} | {total_pass:<4} | {total_fail:<4} | {str(global_avg_lat)+'ms':<7} | {global_p50:<4} | {global_p95:<4}")
    print(f"FAILURE RATE      | {fail_rate:.1f}%")
    print(f"AVG TOOL CALLS    | {avg_tools:.1f} per case")
    print("=" * 64 + "\n")
    
    # -----------------------------------------------------------
    # CSV Logging
    # -----------------------------------------------------------
    results_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
    os.makedirs(results_dir, exist_ok=True)
    
    csv_file = os.path.join(results_dir, "results_log.csv")
    file_exists = os.path.isfile(csv_file)
    
    row = {
        "run_timestamp": now_str,
        "total_cases": total_cases,
        "passed": total_pass,
        "failed": total_fail,
        "failure_rate_pct": round(fail_rate, 2),
        "avg_latency_ms": global_avg_lat,
        "p50_latency_ms": global_p50,
        "p95_latency_ms": global_p95,
        "avg_tool_calls": round(avg_tools, 2),
        "mode": mode
    }
    
    fieldnames = [
        "run_timestamp", "total_cases", "passed", "failed", "failure_rate_pct",
        "avg_latency_ms", "p50_latency_ms", "p95_latency_ms", "avg_tool_calls", "mode"
    ]
    
    with open(csv_file, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        if not file_exists:
            writer.writeheader()
        writer.writerow(row)
