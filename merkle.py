"""
merkle.py
A minimal Merkle Tree implementation for file integrity checking.
"""

import hashlib


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


class MerkleTree:
    """
    Builds a Merkle tree from a list of data blocks and supports
    proof generation/verification for individual leaves.
    """

    def __init__(self, data_blocks: list[bytes]):
        self.leaves = [sha256(block) for block in data_blocks]
        self.levels = []
        self._build_tree()

    def _combine_level(self, level: list[str]) -> list[str]:
        level = level.copy()
        if len(level) % 2 != 0:
            level.append(level[-1])

        new_level = []
        for i in range(0, len(level), 2):
            new_level.append(sha256(bytes.fromhex(level[i]) + bytes.fromhex(level[i+1])))

        return new_level
    def pad_level(self,level:list[str])->list[str]:
        level = level.copy()
        if len(level)%2!=0:
            level.append(level[-1])
        return level
    def _build_tree(self) -> None:
        self.levels = [self.pad_level(self.leaves)]   

        current_level = self.levels[0]
        while len(current_level)>1 : 
            current_level = self.pad_level(current_level)                    
            current_level = self._combine_level(current_level)
            self.levels.append(current_level)

        self.root_hash = current_level[0]     

    def get_proof(self, index: int) -> list[tuple[str, str]]:
        """
        Return the proof path for the leaf at `index`.

        The proof should be a list of (sibling_hash, position) pairs,
        where position is "left" or "right" — indicating which side
        the sibling was on, so the verifier knows the concatenation
        order at each level.

        Example return value:
        [("abc123...", "right"), ("def456...", "left")]

        """
        proof = []
        cuurent_index = index
        for level in self.levels[:-1]:
            if cuurent_index%2==0:
                sibling_index = cuurent_index+1
                position = "right" 
            else:
                sibling_index = cuurent_index-1
                position = "left" 
            sibling_hash = level[sibling_index]
            proof.append((sibling_hash,position))
            cuurent_index = cuurent_index//2
        return proof


def verify_proof(leaf_hash: str, proof: list[tuple[str, str]], root_hash: str) -> bool:
    """
    Recompute the root hash starting from `leaf_hash`, applying each
    step in `proof` in order, and check it matches `root_hash`.

    For each (sibling_hash, position) in proof:
    - if position == "left": new_hash = hash(sibling_hash + current_hash)
    - if position == "right": new_hash = hash(current_hash + sibling_hash)

    Return True if the final computed hash == root_hash, else False.
    """
    current_hash = leaf_hash
    for k in proof:
        if k[1]=="left":
            current_hash = sha256(bytes.fromhex(k[0])+bytes.fromhex(current_hash))
        elif k[1]=="right":
            current_hash = sha256(bytes.fromhex(current_hash)+bytes.fromhex(k[0]))
    if current_hash == root_hash:
        return True
    return False
