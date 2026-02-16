# src/tpa.py
"""
Third-Party Auditor (TPA).
Responsibilities:
- Generate random challenges (select random block indices and share ids with coefficients)
- Request partial proof from edge and proof from cloud
- Verify aggregated proof by recomputing expected aggregates from known public info

Note: In a real deployment the Auditor would not hold secret keys; verification depends on public values.
In our prototype we simulate the verification by recomputing expected HMAC outputs using the cloud/edge keys.
This allows testing the complete flow.
"""

import random
from typing import List, Tuple
from edge_audit_sharing_matrix.utils import now_ms, log

class Auditor:
    def __init__(self, seed: int = None):
        if seed is not None:
            random.seed(seed)

    def make_challenge(self, num_blocks: int, num_items: int = 4):
        """
        Create a list of challenge tuples: (block_idx, share_id, coeff_vi)
        num_items: number of (block,share) pairs to challenge
        """
        challenges = []
        for _ in range(num_items):
            bidx = random.randint(0, max(0,num_blocks-1))
            sid = random.randint(1,4)  # assuming shares are numbered 1..4
            vi = random.randint(1, 1 << 16)
            challenges.append((bidx, sid, vi))
        log(f"TPA: generated {len(challenges)} challenges")
        return challenges

    def verify(self, aggregated_proof: bytes, expected_proof: bytes) -> bool:
        """
        For prototype: compare aggregated bytes with expected bytes computed by TPA.
        In the reference scheme verification uses pairing/equations; we mirror structure practically.
        """
        ok = aggregated_proof == expected_proof
        log(f"TPA: verification result -> {ok}")
        return ok
