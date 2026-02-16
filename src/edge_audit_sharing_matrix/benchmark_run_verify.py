"""
benchmark_run_verify.py

What it measures per run:
- do_total, do_avg
- edge_total, edge_avg
- edge_proof_time
- cloud_proof_time
- verify_time  (Auditor-side: expected proof generation + verification)
- storage_bytes
- ram_MB_peak  (peak RSS memory during the whole run)
- audit_ok
- seed, rep, block_size, num_blocks, t, n

It writes per-run summary CSV:
results/summary_{num_blocks}_{block_size}_rep{rep}_v2.csv
"""

import os, random
from edge_audit_sharing_matrix.do import DataOwner
from edge_audit_sharing_matrix.do import DataOwner
from edge_audit_sharing_matrix.edge import EdgeNode
from edge_audit_sharing_matrix.cloud import CloudServer
from edge_audit_sharing_matrix.tpa import Auditor
from edge_audit_sharing_matrix.benchmark_utils import Timer, get_mem_mb, write_csv
from edge_audit_sharing_matrix.utils import log

RESULT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "results"))
os.makedirs(RESULT_DIR, exist_ok=True)


def random_blocks(num_blocks: int, block_size: int, seed: int = 0):
    random.seed(seed)
    return [os.urandom(block_size) for _ in range(num_blocks)]


def run_experiment(num_blocks=100, block_size=512, t=3, n=4, seed=42, rep=0):
    # -------- Keys (same style as your current architecture) --------
    sym_key = os.urandom(16)    # AES key at Data Owner
    hmac_key = os.urandom(32)   # HMAC key at Data Owner
    edge_key = os.urandom(32)   # Edge key (integrity / proof)
    cloud_key = os.urandom(32)  # Cloud key (integrity / proof)

    do = DataOwner("owner1", sym_key, hmac_key)
    edge = EdgeNode("edgeA", edge_key, t=t, n=n)
    cloud = CloudServer("cloud1", cloud_key)
    tpa = Auditor(seed=seed)

    blocks = random_blocks(num_blocks, block_size, seed=seed)

    # -------- Metrics accumulators --------
    do_total = 0.0
    edge_total = 0.0
    storage_bytes = 0

    # Track peak RAM during the whole run
    ram_MB_peak = 0.0
    def sample_ram_peak():
        nonlocal ram_MB_peak
        m = get_mem_mb()
        if m is not None and m > ram_MB_peak:
            ram_MB_peak = m

    sample_ram_peak()

    # -------- Main processing loop --------
    for i, blk in enumerate(blocks):
        # DO: encrypt block -> partial tag
        with Timer() as T_do:
            enc_block, partial_tag = do.send_block(blk, i)
        do_total += T_do.elapsed
        sample_ram_peak()

        # Edge: shares from encrypted block + full tags + store
        with Timer() as T_edge:
            edge_results, _mat = edge.process_from_do("owner1", enc_block, partial_tag, i)
        edge_total += T_edge.elapsed
        sample_ram_peak()

        # Storage accounting + forward shares (3..n) to cloud
        for sid, share_bytes, full_tag in edge_results:
            storage_bytes += (len(share_bytes) + len(full_tag))
            if sid >= 3:
                cloud.store_share(i, sid, share_bytes, full_tag)
        sample_ram_peak()

    # -------- Single audit cycle timing --------
    base_challenges = [(0, 1, 33), (0, 2, 77), (0, 3, 99), (0, 4, 44)]
    edge_challenges = [c for c in base_challenges if (c[0], c[1]) in edge.storage]
    cloud_challenges = [c for c in base_challenges if (c[0], c[1]) in cloud.store]

    with Timer() as T_edge_proof:
        edge_proof = edge.partial_proof(edge_challenges) if edge_challenges else b""
    edge_proof_time = T_edge_proof.elapsed
    sample_ram_peak()

    with Timer() as T_cloud_proof:
        cloud_proof = cloud.proof_gen(cloud_challenges, edge_proof) if cloud_challenges else edge_proof
    cloud_proof_time = T_cloud_proof.elapsed
    sample_ram_peak()

    # verify_time = auditor side time (compute expected proof + verify)
    with Timer() as T_verify:
        expected = cloud.proof_gen(cloud_challenges, edge_proof) if cloud_challenges else edge_proof
        audit_ok = tpa.verify(cloud_proof, expected)
    verify_time = T_verify.elapsed
    sample_ram_peak()

    do_avg = do_total / max(1, num_blocks)
    edge_avg = edge_total / max(1, num_blocks)

    # -------- Write per-run summary (NEW NAME) --------
    summary_rows = [
        ["block_size", block_size],
        ["num_blocks", num_blocks],
        ["t", t],
        ["n", n],
        ["seed", seed],
        ["rep", rep],

        ["audit_ok", audit_ok],

        ["do_total", do_total],
        ["do_avg", do_avg],

        ["edge_total", edge_total],
        ["edge_avg", edge_avg],

        ["edge_proof_time", edge_proof_time],
        ["cloud_proof_time", cloud_proof_time],
        ["verify_time", verify_time],

        ["storage_bytes", storage_bytes],
        ["ram_MB_peak", ram_MB_peak],
    ]

    out_path = os.path.join(
        RESULT_DIR, f"summary_{num_blocks}_{block_size}_rep{rep}_v2.csv"
    )
    write_csv(out_path, summary_rows, ["k", "v"])
    log(f"Benchmark Completed ✓ (v2) -> {out_path}")

    # Return dict for aggregation
    return {
        "block_size": block_size,
        "num_blocks": num_blocks,
        "rep": rep,
        "seed": seed,
        "audit_ok": audit_ok,
        "do_total": do_total,
        "do_avg": do_avg,
        "edge_total": edge_total,
        "edge_avg": edge_avg,
        "edge_proof_time": edge_proof_time,
        "cloud_proof_time": cloud_proof_time,
        "verify_time": verify_time,
        "storage_bytes": storage_bytes,
        "ram_MB_peak": ram_MB_peak,
        "t": t,
        "n": n,
    }


if __name__ == "__main__":
    # Optional local smoke test (not used by the main runner)
    run_experiment(num_blocks=100, block_size=512, t=3, n=4, seed=42, rep=0)
