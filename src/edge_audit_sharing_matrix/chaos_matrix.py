# src/chaos_matrix.py
"""
Chaotic Sharing Matrix Module (prototype)

Implements a logistic-map-based sharing matrix and a prototype share generator.
Shares are represented as float64 bytes to preserve numeric precision during
experimental evaluation. This module is intended for reproducible benchmarking
and system-level validation within the thesis scope.

Functions:
 - logistic_map_sequence
 - generate_sharing_matrix
 - share_block  -> returns shares as float64 bytes
 """

import numpy as np
from edge_audit_sharing_matrix.utils import log

# ---------- Logistic Map Generator ----------
def logistic_map_sequence(length: int, x0: float = 0.5, r: float = 3.9999):
    seq = np.zeros(length, dtype=np.float64)
    x = float(x0)
    for i in range(length):
        x = r * x * (1.0 - x)
        seq[i] = x
    return seq

# ---------- Sharing Matrix ----------
def generate_sharing_matrix(t: int, n: int, x0: float = 0.5, r: float = 3.9999):
    total = n * t
    seq = logistic_map_sequence(total, x0, r)
    mat = seq.reshape((n, t))
    mat = (mat - mat.min()) / (mat.max() - mat.min())
    return mat

# ---------- Data Sharing (precision-preserving) ----------
def share_block(block_bytes: bytes, t: int = 3, n: int = 4):
    """
    Create shares from block_bytes.
    Each share is returned as raw float64 bytes representing the numeric row.
    """
    log(f"Generating {n} chaotic shares")
    mat = generate_sharing_matrix(t, n)

    block = np.frombuffer(block_bytes, dtype=np.uint8).astype(np.float64)
    L = block.size

    sizes = [(L // t) + (1 if i < (L % t) else 0) for i in range(t)]
    offsets = [sum(sizes[:i]) for i in range(t)]

    C = np.zeros((t, L), dtype=np.float64)
    for j in range(t):
        start = offsets[j]
        end = start + sizes[j]
        if start < end:
            C[j, start:end] = block[start:end]

    S = mat.astype(np.float64) @ C  # shape (n, L)

    shares = []
    for i in range(S.shape[0]):
        # store the float64 row as bytes (prototype representation)
        shares.append(S[i, :].astype(np.float64).tobytes())

    log(f"{len(shares)} shares generated.")
    return shares, mat

