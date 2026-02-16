# ===================== EDGE NODE (UPDATED — Matching Supervisor Revision) ===================== #
"""
Role:
- Receives (encrypted_block + DO partial tag)
- Generates chaotic shares from encrypted block
- Completes tag → full integrity tag
- Stores shares and optionally forwards to cloud

"""

from edge_audit_sharing_matrix.utils import hmac_sha256, log
from edge_audit_sharing_matrix.chaos_matrix import share_block
from typing import Dict, Tuple

class EdgeNode:
    def __init__(self, edge_id: str, edge_key: bytes, t=3, n=4):
        self.edge_id = edge_id
        self.edge_key = edge_key
        self.t, self.n = t, n

        # storage[(block_idx, share_id)] = (share_bytes, full_tag)
        self.storage: Dict[Tuple[int,int], Tuple[bytes,bytes]] = {}

    def process_from_do(self, owner_id, encrypted_block, partial_do_tag, block_idx):
        """
        NEW PIPELINE:
        1. Generate chaotic shares FROM *encrypted* data.
        2. Complete the HMAC tag using Edge secret.
        3. Store & output shares.
        """
        shares, mat = share_block(encrypted_block, t=self.t, n=self.n)  # <== uses encrypted input now

        result = []
        for sid, share in enumerate(shares, start=1):

            data = (
                partial_do_tag +              # from DO (tag over encrypted block)
                self.edge_id.encode() +
                owner_id.encode() +
                block_idx.to_bytes(4,'big') +
                sid.to_bytes(2,'big')
            )

            full_tag = hmac_sha256(self.edge_key, data)
            self.storage[(block_idx,sid)] = (share, full_tag)
            result.append((sid, share, full_tag))

        log(f"Edge {self.edge_id}: generated {self.n} shares from encrypted block {block_idx}.")
        return result, mat

    def partial_proof(self, challenges):
        """ Generates aggregated proof for TPA audit """
        agg = b''
        for (bidx, sid, vi) in challenges:
            if (bidx,sid) not in self.storage:
                raise KeyError("Share missing on edge.")

            _, tag = self.storage[(bidx,sid)]
            agg += hmac_sha256(self.edge_key, tag + vi.to_bytes(4,'big'))

        log(f"Edge {self.edge_id}: produced proof for {len(challenges)} shares.")
        return agg
