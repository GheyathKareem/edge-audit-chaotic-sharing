"""
run_all_benchmarks_verify.py

A NEW runner (does not modify your old run_all_benchmarks_complete.py).

Runs 24 experiments:
- block_size in {512, 1024}
- num_blocks in {100, 500, 1000, 2000}
- rep in {0, 1, 2}
and writes:
results/aggregate_summary_complete_v2.csv
"""

import os
import pandas as pd
from edge_audit_sharing_matrix.benchmark_run_verify import run_experiment
from edge_audit_sharing_matrix.utils import log


RESULT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "results"))
os.makedirs(RESULT_DIR, exist_ok=True)


def main():
    block_sizes = [512, 1024]
    num_blocks_list = [100, 500, 1000, 2000]
    reps = [0, 1, 2]

    rows = []
    for block_size in block_sizes:
        for num_blocks in num_blocks_list:
            for rep in reps:
                seed = 42 + rep  # keep same pattern you used before
                log(f"RUN: size={block_size}, blocks={num_blocks}, rep={rep}, seed={seed}")
                r = run_experiment(
                    num_blocks=num_blocks,
                    block_size=block_size,
                    t=3,
                    n=4,
                    seed=seed,
                    rep=rep
                )
                rows.append(r)

    df = pd.DataFrame(rows)

    # Keep exactly the columns you requested (and in a clean order)
    wanted = [
        "block_size", "num_blocks", "rep", "seed",
        "audit_ok",
        "do_total", "do_avg",
        "edge_total", "edge_avg",
        "edge_proof_time", "cloud_proof_time", "verify_time",
        "storage_bytes", "ram_MB_peak",
    ]
    df = df[wanted]

    out_path = os.path.join(RESULT_DIR, "aggregate_summary_complete_v2.csv")
    df.to_csv(out_path, index=False)
    log(f"Done. Wrote: {out_path}")


if __name__ == "__main__":
    main()
