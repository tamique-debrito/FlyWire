import pickle
import csv
from pathlib import Path
from typing import List, Union

def pickle_lists_to_csv(pickle_files: List[str], output_csv: Union[str, Path]):
    rows = []
    
    # Load all pickle files
    for file_path in pickle_files:
        with open(file_path, 'rb') as f:
            data = pickle.load(f)
            if not isinstance(data, list):
                raise ValueError(f"File {file_path} does not contain a list.")
            if not all(isinstance(x, str) for x in data):
                raise ValueError(f"File {file_path} contains non-string elements.")
            rows.append(data)

    # Write to CSV
    with open(output_csv, mode='w', newline='', encoding='utf-8') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerows(rows)

files = [
    "i=0 list.pkl",
    "i=1 list (simple exansion from node_idx=10000).pkl",
    "i=2 list (simple exansion from node_idx=10000).pkl",
    "i=3 list (simple exansion from node_idx=10000).pkl",
    "i=4 list (simple exansion from node_idx=8000).pkl",
    "i=5 list (simple exansion from node_idx=8000).pkl",
    "i=6 list (simple exansion from node_idx=8000).pkl",
    "i=7 list (simple exansion from node_idx=8000).pkl",
    "i=8 list (simple exansion from node_idx=10000).pkl",
    "i=9 list (simple exansion from node_idx=10000).pkl",
    "i=10 list (simple exansion from node_idx=10000).pkl",
    "i=11 list (simple exansion from node_idx=10000).pkl",
]

pickle_lists_to_csv(files, "my_solution.csv")