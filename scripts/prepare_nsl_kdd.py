from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd


# NSL-KDD columns (KDDTrain+/KDDTest+) include 41 features + label + difficulty
COLUMNS = [
    "duration",
    "protocol_type",
    "service",
    "flag",
    "src_bytes",
    "dst_bytes",
    "land",
    "wrong_fragment",
    "urgent",
    "hot",
    "num_failed_logins",
    "logged_in",
    "num_compromised",
    "root_shell",
    "su_attempted",
    "num_root",
    "num_file_creations",
    "num_shells",
    "num_access_files",
    "num_outbound_cmds",
    "is_host_login",
    "is_guest_login",
    "count",
    "srv_count",
    "serror_rate",
    "srv_serror_rate",
    "rerror_rate",
    "srv_rerror_rate",
    "same_srv_rate",
    "diff_srv_rate",
    "srv_diff_host_rate",
    "dst_host_count",
    "dst_host_srv_count",
    "dst_host_same_srv_rate",
    "dst_host_diff_srv_rate",
    "dst_host_same_src_port_rate",
    "dst_host_srv_diff_host_rate",
    "dst_host_serror_rate",
    "dst_host_srv_serror_rate",
    "dst_host_rerror_rate",
    "dst_host_srv_rerror_rate",
    "attack_type",
    "difficulty",
]


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Convert NSL-KDD raw txt to headered CSV with binary label."
    )
    p.add_argument(
        "--input",
        required=True,
        help="Path to NSL-KDD raw file (e.g., KDDTrain+.txt or KDDTest+.txt)",
    )
    p.add_argument(
        "--output",
        required=True,
        help="Path to output CSV (e.g., data/nsl_kdd_train.csv)",
    )
    return p.parse_args()


def main() -> None:
    args = parse_args()

    inp = Path(args.input)
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(inp, header=None, names=COLUMNS)

    # Binary label: 0=normal, 1=attack
    df["label"] = (df["attack_type"].astype(str).str.lower() != "normal").astype(int)

    # Optional: keep attack_type for demo, drop difficulty if not needed
    # Keeping both is fine; the app will one-hot encode categoricals.

    df.to_csv(out, index=False)
    print(f"Wrote: {out} (rows={len(df)})")


if __name__ == "__main__":
    main()
