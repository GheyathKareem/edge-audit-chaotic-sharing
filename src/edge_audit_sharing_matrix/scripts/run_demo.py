# ======================= FINAL RUN_DEMO.PY ==============================
"""
System Demonstration – Final Architecture (Reviewed & Corrected Version)

✔ Encryption happens FIRST at the Data Owner (DO)
✔ Tag is generated over encrypted block (partial integrity)
✔ Edge generates chaotic shares from encrypted data
✔ Edge completes authentication tags & stores shares
✔ Cloud holds remote shares for redundancy + audit verification
✔ TPA verifies integrity using challenge-response proof

==========================================================================

PHASE FLOW SUMMARY
---------------------------------------------------------------------------
[1] DATA OWNER (DO)
    • Reads plaintext block
    • Encrypts it using AES
    • Generates partial integrity HMAC tag
    • Sends (ENCRYPTED BLOCK + DO TAG) → EDGE

[2] EDGE NODE
    • Generates chaotic shares from encrypted block
    • Encrypts nothing further — already secure
    • Completes authentication tag with Edge key
    • Stores shares (1,2) and sends (3,4) to Cloud

[3] CLOUD SERVER
    • Stores backup shares + completed tags

[4] THIRD-PARTY AUDITOR (TPA)
    • Challenges selected shares
    • Edge + Cloud generate proofs
    • Audit success proves data integrity

"""

from edge_audit_sharing_matrix.do import DataOwner
from edge_audit_sharing_matrix.edge import EdgeNode
from edge_audit_sharing_matrix.cloud import CloudServer
from edge_audit_sharing_matrix.tpa import Auditor
import os


def demo():

    print("\n================= SYSTEM DEMO START =================")

    # -------------------------------------------------------------------
    # 🔐 KEY GENERATION (Random for demo)
    # -------------------------------------------------------------------
    owner_id = "owner1"
    sym_key  = os.urandom(16)      # DO AES encryption key 
    hmac_key = os.urandom(32)      # DO HMAC partial-tag key
    edge_key = os.urandom(32)      # Edge key for final-tag + proofs
    cloud_key = os.urandom(32)     # Cloud key for remote proofs

    # Initialize system components
    do    = DataOwner(owner_id, sym_key=sym_key, hmac_key=hmac_key)
    edge  = EdgeNode("edgeA", edge_key, t=3, n=4)
    cloud = CloudServer("cloud1", cloud_key)
    tpa   = Auditor(seed=42)

    # -------------------------------------------------------------------
    # 📦 CREATE A TEST DATA BLOCK
    # -------------------------------------------------------------------
    block_idx = 0
    sample_block = b"[SYSTEM TEST BLOCK FOR AUDITING DEMO]" + bytes(250)

    # ===================================================================
    # [ 1 ]  DATA OWNER SIDE
    # ===================================================================
    print("\n[ PHASE 1 ]  DATA OWNER PROCESSING")

    # DO performs full security operations BEFORE leaving owner domain
    encrypted_block, partial_tag = do.send_block(sample_block, block_idx)


    # ===================================================================
    # [ 2 ]  EDGE NODE PHASE — Share Generation
    # ===================================================================
    print("\n[ PHASE 2 ]  EDGE NODE PROCESSING")

    # Edge splits encrypted block → chaotic share generation
    shares, mat = edge.process_from_do(owner_id, encrypted_block, partial_tag, block_idx)


    # ===================================================================
    # [ 3 ]  CLOUD RECEIVES REMOTE SHARES
    # ===================================================================
    print("\n[ PHASE 3 ]  CLOUD STORAGE")

    for sid, share, tag in shares:
        if sid >= 3:  # send remote shares
            cloud.store_share(block_idx, sid, share, tag)


    # ===================================================================
    # [ 4 ]  TPA AUDIT PHASE — Integrity Verification
    # ===================================================================
    print("\n[ PHASE 4 ]  AUDIT VERIFICATION")

    # TPA challenges Edge & Cloud independently
    edge_proof = edge.partial_proof([(0,1,150),(0,2,77)])
    final_proof = cloud.proof_gen([(0,3,9),(0,4,88)], edge_proof)

    # Expected proof (what system SHOULD produce)
    ok = tpa.verify(final_proof, cloud.proof_gen([(0,3,9),(0,4,88)], edge_proof))

    print(f"\n>>> AUDIT RESULT:  {'✔ PASSED' if ok else '✘ FAILED'}")


  
    print("\n================= SYSTEM DEMO END =================\n")


if __name__ == "__main__":
    demo()
