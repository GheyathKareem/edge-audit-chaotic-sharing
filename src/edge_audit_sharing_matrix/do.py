# ===================== DATA OWNER (UPDATED — Approved by Prof. Tao) ===================== #
"""
Role:
- Encrypt the original data block immediately when read.
- Generate a partial integrity authentication tag (HMAC) *after encryption*.
- Send encrypted block + tag → Edge.

"""

from edge_audit_sharing_matrix.utils import aes_encrypt, hmac_sha256, log

class DataOwner:
    def __init__(self, owner_id: str, sym_key: bytes, hmac_key: bytes):
        self.owner_id = owner_id
        self.sym_key  = sym_key       # used for AES encryption of block
        self.hmac_key = hmac_key      # used for partial HMAC generation

    def send_block(self, block_bytes: bytes, block_idx: int):
        # 1) Encrypt block FIRST (required change)
        encrypted_block = aes_encrypt(self.sym_key, block_bytes)

        # 2) Generate partial tag over encrypted data (as professor required)
        msg = (
            self.owner_id.encode() +
            block_idx.to_bytes(4, 'big') +
            encrypted_block
        )
        partial_tag = hmac_sha256(self.hmac_key, msg)

        log(f"DO → encrypted block {block_idx} & generated partial tag.")
        return encrypted_block, partial_tag
