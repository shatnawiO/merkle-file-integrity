# Merkle Integrity Checker

A small CLI tool that uses a Merkle tree to detect changes in a folder's files — snapshot a folder's state, then verify later whether any files were added, removed, or modified.

## Why a Merkle Tree?

Instead of comparing every file byte-by-byte, a Merkle tree hashes each file individually, then repeatedly combines pairs of hashes upward until a single **root hash** represents the entire folder's state. If even one byte in one file changes, the root hash changes too — giving you a fast, reliable fingerprint of a whole dataset.

This is the same core idea used by Git, Bitcoin, and distributed databases like Cassandra to detect changes and verify data integrity efficiently.

## Features

- Build a Merkle tree from the files in any folder
- Save a snapshot (`snapshot.json`) containing the root hash and per-file leaf hashes
- Verify a folder against its snapshot and detect:
  - Added files
  - Removed files
  - Modified files (via leaf hash comparison)
- Generate and verify Merkle proofs — confirm a single file belongs to the tree without rehashing the entire folder

## Project Structure

```
merkle-integrity-checker/
├── merkle.py       # MerkleTree class: build, hash, prove, verify
├── checker.py      # CLI: snapshot and verify commands
├── snapshot.json   # generated after running "snapshot" (not committed)
└── README.md
```

## Usage

**1. Take a snapshot of a folder:**
```bash
python checker.py snapshot <folder>
```
Example:
```bash
python checker.py snapshot test_folder
```
```
Snapshot saved to snapshot.json
Root hash: 2e47e82b4d93f1a6d5cb32349bcad7af439a9f4b2e7b67d4309dab4ea60935db
Files tracked: 2
```

**2. Verify the folder later:**
```bash
python checker.py verify <folder>
```

If nothing changed:
```
No changes detected
```

If a file was modified:
```
changes detected !
old root: 2e47e82b4d93f1a6d5cb32349bcad7af439a9f4b2e7b67d4309dab4ea60935db
new root: ccc2abfdf7f59a5d855252cf8e4213e3d0aaaff23f7ab8bc397df7298f6daf8c
  [MODIFIED] a.txt

(Proof check demo: 'a.txt' verifies against new root: True)
```

## How It Works

1. **Hash each file** individually using SHA-256 — these are the tree's leaves.
2. **Combine pairs of hashes** level by level (if a level has an odd number of items, the last one is duplicated) until only one hash remains — the root.
3. **Snapshot** saves this root hash plus a manifest mapping filenames to their leaf hashes.
4. **Verify** rebuilds the tree from the folder's current state and compares root hashes. If they differ, it compares individual leaf hashes to pinpoint exactly which file(s) changed.
5. **Merkle proofs** (`get_proof` / `verify_proof`) allow verifying that a single file belongs to a tree using only a handful of sibling hashes — without needing the rest of the dataset. This is the real-world advantage of Merkle trees at scale: verification in O(log n) instead of O(n).

## Requirements

- Python 3.9+ (uses only the standard library — `hashlib`, `json`, `os`, `pathlib`)
- No external dependencies

## Notes

This project was built to practice tree-structured data and Merkle proof logic hands-on, as part of a broader Agile/CI-CD learning path. Contributions and improvements (e.g., recursive folder support, richer CLI output) are welcome.
