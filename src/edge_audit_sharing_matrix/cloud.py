# src/cloud.py
"""
Cloud server module.

Responsibilities:
- Accept forwarded shares and their complete tags from Edge
- Store share data and tags
- On challenge, produce a proof (ProofGen) and combine with edge partial proof
"""

from typing import Dict, Tuple, List
from edge_audit_sharing_matrix.utils import hmac_sha256, log

class CloudServer:
    def __init__(self, cloud_id: str, cloud_key: bytes):
        self.cloud_id = cloud_id
        self.cloud_key = cloud_key
        self.store: Dict[Tuple[int,int], Tuple[bytes, bytes]] = {}  # (block_idx, share_id) -> (enc_share, complete_tag)

    def store_share(self, block_idx: int, share_id: int, enc_share: bytes, complete_tag: bytes):
        self.store[(block_idx, share_id)] = (enc_share, complete_tag)
        log(f"Cloud {self.cloud_id}: stored share (block {block_idx}, id {share_id})")

    def proof_gen(self, challenges: List[Tuple[int,int,int]], edge_partial_proof: bytes = None):
        """
        For demonstration, cloud produces concatenated HMACs computed over its stored complete tags.
        Then combines (concatenates) with edge_partial_proof. This mirrors the paper's notion of aggregated proof.
        """
        agg = b''
        for (bidx, sid, vi) in challenges:
            if (bidx, sid) not in self.store:
                raise KeyError("Requested share not present in cloud")
            _, ctag = self.store[(bidx, sid)]
            agg += hmac_sha256(self.cloud_key, ctag + vi.to_bytes(4,'big'))
        if edge_partial_proof:
            agg += edge_partial_proof
        log(f"Cloud {self.cloud_id}: generated cloud proof for {len(challenges)} items")
        return agg
