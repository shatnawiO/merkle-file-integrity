import sys
import os
import json
from pathlib import Path
from merkle import MerkleTree, verify_proof

SNAPSHOT_FILE = "snapshot.json"

def get_sorted_files(folder:str)->list[str]:
    #return a sorted list of filenames in the folder 
    folder_path = Path(folder)
    files = [f.name for f in folder_path.iterdir() if f.is_file()]
    return sorted(files)



def read_file_bytes(folder:str,filename)->bytes:
    #read a files raw bytes
    with open(Path(folder)/filename,"rb")as f:
        return f.read()



def build_tree_from_folder(folder:str) -> tuple[MerkleTree,list[str]]:
    # build a merkleTree from all files in a folder . returns (tree,filenames)
    filenames = get_sorted_files(folder)
    data_blocks = [read_file_bytes(folder,name) for name in filenames]
    tree =  MerkleTree(data_blocks)
    return tree, filenames



def snapshot(folder:str)->None:
    tree , filenames = build_tree_from_folder(folder)

    manifest = {
        "root_hash":tree.root_hash,
        "files":{name:idx for idx , name in enumerate(filenames)},
        "leaf_hashes":tree.leaves
    }
    with open(SNAPSHOT_FILE, "w") as f:
        json.dump(manifest,f,indent=2)

    print(f"Snapshot saved to {SNAPSHOT_FILE}")
    print(f"Root hash: {tree.root_hash}") 



def verify(folder:str)-> None :
    if not os.path.exists(SNAPSHOT_FILE):
        print(f"No snapshot found . Run 'snapshot {folder}' first.")
        return
    with open(SNAPSHOT_FILE,"r")as f:
        old_manifest = json.load(f)
    old_root =  old_manifest['root_hash'] 
    old_files = old_manifest['files']
    old_leaf_hashes = old_manifest['leaf_hashes'] 

    new_tree , new_filenames = build_tree_from_folder(folder)

    if new_tree.root_hash == old_root:
        print("No changes detected")
        return
    print("changes detected !")
    print(f"old root:{old_root}")
    print(f"new root: {new_tree.root_hash}\n")

    old_names = set(old_files.keys())
    new_names = set(new_filenames)


    added = new_names - old_names
    removed  = old_names - new_names
    common = old_names & new_names


    for name in sorted(added):
        print(f"[ADDED] {name}")

    for name in sorted(removed):
        print(f"[REMOVED]{name}")

    for name in sorted(common):
        old_idx = old_files[name]
        new_idx = new_filenames.index(name)
        if old_leaf_hashes[old_idx] != new_tree.leaves[new_idx]:
            print(f"  [MODIFIED] {name}")

    if new_filenames:
        sample_name = new_filenames[0]
        sample_idx = new_filenames.index(sample_name)
        proof = new_tree.get_proof(sample_idx)
        is_valid = verify_proof(new_tree.leaves[sample_idx], proof, new_tree.root_hash)
        print(f"\n(Proof check demo: '{sample_name}' verifies against new root: {is_valid})")



def main():
    if len(sys.argv) != 3:
        print("Usage:")
        print("  python checker.py snapshot <folder>")
        print("  python checker.py verify <folder>")
        sys.exit(1)

    command = sys.argv[1]
    folder = sys.argv[2]

    if not os.path.isdir(folder):
        print(f"Error: '{folder}' is not a valid folder.")
        sys.exit(1)

    if command == "snapshot":
        snapshot(folder)
    elif command == "verify":
        verify(folder)
    else:
        print(f"Unknown command: {command}")
        print("Use 'snapshot' or 'verify'.")
        sys.exit(1)


if __name__ == "__main__":
    main()        