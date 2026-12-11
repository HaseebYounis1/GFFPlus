"""Keep source CSVs on disk and build a representative working dataset."""
import json
import shutil
from pathlib import Path

import numpy as np
import pandas as pd

from vx.com.py.sampling.CSVSample import sample_csv
from vx.com.py.sampling.Submodular import shortlist


def _encode_frame(frame, columns):
    encoded = {}
    categorical = []
    for column in columns:
        numeric = pd.to_numeric(frame[column], errors="coerce")
        if (numeric.notna() | frame[column].isna()).all():
            numeric = numeric.replace([np.inf, -np.inf], np.nan)
            encoded[column] = numeric.fillna(numeric.median() if numeric.notna().any() else 0)
        else:
            categorical.append(str(column))
            encoded[column] = pd.Categorical(frame[column].fillna("(missing)")).codes
    return pd.DataFrame(encoded, index=frame.index), categorical


def ingest_csv(directory, budget=None, use_budget=True, allow_custom_budget=False):
    directory = Path(directory)
    source = directory / "original.csv"
    columns = pd.read_csv(source, nrows=0, encoding="utf-8-sig").columns
    if len(columns) < 2:
        raise ValueError("The CSV needs at least one feature and a target column")
    # Budget for raw strings, numeric copies and the candidate reservoir.
    automatic = max(128, min(3000, 32 * 1024**2 // (len(columns) * 128)))

    if not use_budget:
        frame = pd.read_csv(source, dtype=str, encoding="utf-8-sig")
        if frame.empty:
            raise ValueError("The CSV contains no data rows")
        encoded, categorical = _encode_frame(frame, columns)
        total = len(frame)
        frame.to_csv(directory / "working.csv", index=False)
        encoded.to_csv(directory / "transform.csv", index=False)
        shutil.copyfile(directory / "transform.csv", directory / "sample.csv")
        selected_ids = list(range(total))
        (directory / "row_ids.json").write_text(json.dumps(selected_ids), encoding="utf-8")
        metadata = {
            "method": "full",
            "budget_enabled": False,
            "original_rows": total,
            "selected_rows": total,
            "candidate_rows": total,
            "budget": total,
            "automatic_budget": automatic,
            "seed": 7,
            "categorical_columns": categorical,
            "protected_column": None,
            "protected_classes": 0,
        }
        (directory / "sampling.json").write_text(json.dumps(metadata), encoding="utf-8")
        return metadata

    budget = automatic if budget is None else int(budget)
    max_allowed = 50000 if allow_custom_budget else automatic
    if not 1 <= budget <= max_allowed:
        raise ValueError("Row budget exceeds the allowed memory limit" if allow_custom_budget else "Row budget exceeds the automatic memory limit")
    frame, ids, total = sample_csv(source, budget * 2, dtype=str,
                                   protect_column=columns[-1])
    if frame.empty:
        raise ValueError("The CSV contains no data rows")
    encoded, categorical = _encode_frame(frame, columns)
    size = min(budget, len(frame))
    vectors = encoded.iloc[:, :-1].to_numpy(dtype=float)
    scale = vectors.std(axis=0)
    vectors = (vectors - vectors.mean(axis=0)) / np.where(scale > 0, scale, 1)
    chosen = shortlist(vectors, size, max_reference=128)
    groups = frame.iloc[:, -1].fillna("(missing)")
    protected = []
    if groups.nunique() <= min(100, size):
        protected = groups.drop_duplicates().index.tolist()
        # Keep coverage choices where possible while retaining every known class.
        chosen = list(dict.fromkeys(protected + chosen))[:size]
    chosen = sorted(chosen, key=lambda i: ids[i])
    frame.iloc[chosen].to_csv(directory / "working.csv", index=False)
    encoded.iloc[chosen].to_csv(directory / "transform.csv", index=False)
    shutil.copyfile(directory / "transform.csv", directory / "sample.csv")
    selected_ids = ids[chosen].astype(int).tolist()
    (directory / "row_ids.json").write_text(json.dumps(selected_ids), encoding="utf-8")
    metadata = {"method": "reservoir_submodular", "budget_enabled": True,
                "original_rows": total,
                "selected_rows": len(chosen), "candidate_rows": len(frame),
                "budget": budget, "automatic_budget": automatic, "seed": 7,
                "categorical_columns": categorical,
                "protected_column": str(columns[-1]) if protected else None,
                "protected_classes": len(protected)}
    (directory / "sampling.json").write_text(json.dumps(metadata), encoding="utf-8")
    return metadata


def source_ids(directory, local_ids):
    path = Path(directory) / "row_ids.json"
    if not path.exists():
        return np.asarray(local_ids, dtype=np.int64)
    mapping = np.asarray(json.loads(path.read_text(encoding="utf-8")), dtype=np.int64)
    return mapping[np.asarray(local_ids, dtype=int)]


def sampling_metadata(directory):
    path = Path(directory) / "sampling.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
