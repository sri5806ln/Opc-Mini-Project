"""
Operations Research: Single-Machine Job Scheduling
====================================================
Rules: SPT | EDD | Weighted Hybrid (alpha sweep)
Python 3.7+ compatible | uses typing module
Seed: 42 (reproducible results)
"""

import random
from typing import List, Tuple, Dict
from dataclasses import dataclass

# ── Data Structures ──────────────────────────────────────────────────────────

@dataclass
class Job:
    job_id: int
    p: int   # processing time  ~ Uniform[1, 20]
    d: int   # due date         ~ Uniform[20, 100]

@dataclass
class ScheduledJob:
    job_id: int
    p: int
    d: int
    C: int   # completion time  = sum of p up to & including this job
    L: int   # lateness         = C - d  (can be negative)
    T: int   # tardiness        = max(0, L)

# ── Data Generation ──────────────────────────────────────────────────────────

def generate_jobs(n: int = 40, seed: int = 42) -> List[Job]:
    """Generate a library of n jobs with random p and d values."""
    random.seed(seed)
    return [
        Job(job_id=i + 1,
            p=random.randint(1, 20),
            d=random.randint(20, 100))
        for i in range(n)
    ]

# ── Scheduling Engine ────────────────────────────────────────────────────────

def schedule(jobs: List[Job]) -> List[ScheduledJob]:
    """
    Given a job sequence, compute C, L, T for each job.
    Machine starts at t=0, processes jobs without interruption.
    """
    scheduled: List[ScheduledJob] = []
    t = 0
    for job in jobs:
        t += job.p
        C = t
        L = C - job.d
        T = max(0, L)
        scheduled.append(
            ScheduledJob(job_id=job.job_id, p=job.p, d=job.d, C=C, L=L, T=T)
        )
    return scheduled

# ── Performance Metrics ──────────────────────────────────────────────────────

def mean_flow_time(scheduled: List[ScheduledJob]) -> float:
    """Mean completion time (= mean flow time when release dates are 0)."""
    return sum(s.C for s in scheduled) / len(scheduled)

def max_tardiness(scheduled: List[ScheduledJob]) -> int:
    """Maximum tardiness across all jobs."""
    return max(s.T for s in scheduled)

# ── Scheduling Rules ─────────────────────────────────────────────────────────

def spt(jobs: List[Job]) -> List[Job]:
    """Shortest Processing Time — minimises mean flow time (optimal)."""
    return sorted(jobs, key=lambda j: j.p)

def edd(jobs: List[Job]) -> List[Job]:
    """Earliest Due Date — minimises maximum lateness (optimal)."""
    return sorted(jobs, key=lambda j: j.d)

def hybrid(jobs: List[Job], alpha: float) -> List[Job]:
    """
    Weighted Hybrid rule.

    Score = alpha * p + (1 - alpha) * (d - p)

    alpha = 0.0  →  pure EDD-like (slack-based)
    alpha = 1.0  →  dominated by p  →  approaches SPT
    alpha = 0.5  →  balanced trade-off (optimal in this dataset)
    """
    return sorted(jobs, key=lambda j: alpha * j.p + (1 - alpha) * (j.d - j.p))

# ── Display Helpers ──────────────────────────────────────────────────────────

def print_table(scheduled: List[ScheduledJob], title: str) -> None:
    print(f"\n{'=' * 60}")
    print(f"  {title}")
    print(f"{'=' * 60}")
    header = f"{'Job':>4} {'p':>4} {'d':>4} {'C':>5} {'L':>6} {'T':>5}"
    print(header)
    print("-" * len(header))
    for s in scheduled:
        print(f"{s.job_id:>4} {s.p:>4} {s.d:>4} {s.C:>5} {s.L:>6} {s.T:>5}")
    print("-" * len(header))
    mft = mean_flow_time(scheduled)
    mt  = max_tardiness(scheduled)
    print(f"  Mean Flow Time : {mft:.2f}")
    print(f"  Max Tardiness  : {mt}")

def print_alpha_sweep(results: List[Tuple[float, float, int]]) -> None:
    print(f"\n{'=' * 50}")
    print("  Hybrid Rule — Alpha Sweep")
    print(f"{'=' * 50}")
    print(f"{'alpha':>6}  {'Mean Flow Time':>14}  {'Max Tardiness':>13}")
    print("-" * 40)
    for alpha, mft, mt in results:
        print(f"{alpha:>6.1f}  {mft:>14.2f}  {mt:>13}")

# ── Main ─────────────────────────────────────────────────────────────────────

def main() -> None:

    # 1. Generate data library
    jobs: List[Job] = generate_jobs(n=40, seed=42)

    print("DATA LIBRARY — First 10 Jobs")
    print(f"{'Job':>4} {'p':>4} {'d':>4}")
    print("-" * 14)
    for j in jobs[:10]:
        print(f"{j.job_id:>4} {j.p:>4} {j.d:>4}")

    # 2 & 3. SPT
    spt_sched: List[ScheduledJob] = schedule(spt(jobs))
    print_table(spt_sched, "SPT — Shortest Processing Time")

    # 2 & 3. EDD
    edd_sched: List[ScheduledJob] = schedule(edd(jobs))
    print_table(edd_sched, "EDD — Earliest Due Date")

    # 4. Hybrid alpha sweep
    results: List[Tuple[float, float, int]] = []
    for a_int in range(0, 11):
        a = round(a_int / 10, 1)
        h_sched = schedule(hybrid(jobs, a))
        mft = mean_flow_time(h_sched)
        mt  = max_tardiness(h_sched)
        results.append((a, mft, mt))

    print_alpha_sweep(results)

    # Identify optimal alpha
    min_mt = min(r[2] for r in results)
    candidates = [r for r in results if r[2] == min_mt]
    opt_alpha, opt_mft, opt_mt = min(candidates, key=lambda x: x[1])

    print(f"\n  ★ Optimal alpha : {opt_alpha}")
    print(f"    Max Tardiness  : {opt_mt}")
    print(f"    Mean Flow Time : {opt_mft:.2f}")
    print(f"\n  Baseline (EDD) MFT : {mean_flow_time(edd_sched):.2f}")
    print(f"  Flow Time increase : "
          f"{opt_mft - mean_flow_time(edd_sched):+.2f} vs EDD")

if __name__ == "__main__":
    main()
