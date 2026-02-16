# Edge-Assisted Data Integrity Auditing with Chaotic Secret Sharing

This repository contains the reference implementation of the edge–cloud data integrity auditing framework based on chaotic secret sharing, developed as part of a Master's thesis in Software Engineering.

## Overview

The framework enables privacy-preserving integrity verification of outsourced data stored on edge servers without exposing plaintext to storage providers or auditors.

Key components:

- Data Owner (DO)
- Edge Server
- Cloud Server
- Third-Party Auditor (TPA)
- Chaotic sharing matrix for secret-share generation

## Project Structure

edge-audit-chaotic-sharing/
├─ src/        # Core implementation
├─ data/       # Input data (empty placeholder)
├─ results/    # Sample experimental results

## Installation

Tested with **Python 3.12.7 (Anaconda base environment)** on Windows 10 (64-bit).

Install dependencies using:

pip install -r requirements.txt

## Experimental Environment

Tested on HP ProBook 430 G3, Intel Core i5, 12 GB RAM, Windows 10 (64-bit).
Python 3.12.7 (Anaconda base environment).

## Running the Demo

From the project root:

python -m edge_audit_sharing_matrix.scripts.run_demo

## Running Benchmarks

python -m edge_audit_sharing_matrix.scripts.run_all_benchmarks_verify

## Reproducibility

Experiments use fixed random seeds to ensure reproducibility.

## License

For academic and research use.
