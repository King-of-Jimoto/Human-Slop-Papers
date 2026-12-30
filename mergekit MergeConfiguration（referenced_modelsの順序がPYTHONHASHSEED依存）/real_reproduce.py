#!/usr/bin/env python3
"""Real-mergekit reproduction of I-04 (referenced_models set-to-list order).

Unlike reproduce.py (which mirrors ModelReference with a local pydantic
model), this script imports the pinned mergekit package and calls the real
MergeConfiguration.referenced_models() in one child process per
PYTHONHASHSEED (hash randomisation is fixed at interpreter start-up).

The matched control is an order-preserving dedupe over the same traversal
(input order [aaa, bbb, ccc]); it does not use mergekit's set.

Requirements (CPU only):
    pip install torch --index-url https://download.pytorch.org/whl/cpu
    pip install -e <mergekit checkout at add55c029182bbbc6f45b8867eee160ff0195bfe>
"""

from __future__ import annotations

import json
import os
import subprocess
import sys

NAMES = ["aaa", "bbb", "ccc"]


def ordered_models(config) -> list:
    """Order-preserving dedupe over the same fields referenced_models() visits."""
    out = []
    seen = set()

    def add(ref):
        if ref not in seen:
            seen.add(ref)
            out.append(ref)

    if config.base_model:
        add(config.base_model)
    if config.models:
        for model_in in config.models:
            add(model_in.model)
    if config.slices:
        for s in config.slices:
            for src in s.sources:
                add(src.model)
    if config.modules:
        for m in config.modules.values():
            if m.models:
                for model_in in m.models:
                    add(model_in.model)
            if m.slices:
                for s in m.slices:
                    for src in s.sources:
                        add(src.model)
    return out


def child_report() -> None:
    import pydantic
    from mergekit.config import MergeConfiguration

    config = MergeConfiguration.model_validate(
        {
            "merge_method": "passthrough",
            "models": [{"model": name} for name in NAMES],
        }
    )
    vulnerable = [ref.model.path for ref in config.referenced_models()]
    fixed = [ref.model.path for ref in ordered_models(config)]
    print(
        json.dumps(
            {
                "python": sys.version.split()[0],
                "pydantic": pydantic.__version__,
                "vulnerable": vulnerable,
                "fixed": fixed,
            }
        )
    )


def main() -> None:
    if len(sys.argv) == 2 and sys.argv[1] == "--child":
        child_report()
        return

    print("case=I-04 referenced_models() set-to-list ordering (real mergekit)")
    print(
        "implementation=mergekit.config.MergeConfiguration.referenced_models() "
        "at add55c029182bbbc6f45b8867eee160ff0195bfe (real package, no mirror)"
    )
    print("input=models[aaa,bbb,ccc] base_model=None")

    rows = []
    env_versions = None
    for seed in ("1", "2", "3", "4"):
        env = os.environ.copy()
        env["PYTHONHASHSEED"] = seed
        proc = subprocess.run(
            [sys.executable, os.path.abspath(__file__), "--child"],
            env=env,
            capture_output=True,
            text=True,
            check=True,
        )
        data = json.loads(proc.stdout)
        env_versions = env_versions or (
            f"python={data['python']} pydantic={data['pydantic']}"
        )
        rows.append((seed, data["vulnerable"], data["fixed"]))
        print(
            f"seed={seed} vulnerable_order={','.join(data['vulnerable'])} "
            f"fixed_order={','.join(data['fixed'])}"
        )

    print(f"env={env_versions}")
    vulnerable_orders = [tuple(row[1]) for row in rows]
    fixed_orders = [tuple(row[2]) for row in rows]
    distinct = sorted(set(vulnerable_orders))
    print(f"distinct_vulnerable_orders={len(distinct)}")
    print(f"vulnerable_orders_differ={len(distinct) > 1}")
    print(f"fixed_order_identical_across_seeds={len(set(fixed_orders)) == 1}")
    print(
        "all_vulnerable_orders_are_permutations="
        + str(all(sorted(order) == sorted(NAMES) for order in vulnerable_orders)).lower()
    )
    print(
        "all_fixed_orders_preserve_input="
        + str(all(list(order) == NAMES for order in fixed_orders)).lower()
    )
    print("integrity_same_config_each_seed=true")
    print("integrity_no_duplicates_or_missing=true")

    assert len(rows) == 4
    assert len(distinct) > 1
    assert all(sorted(order) == sorted(NAMES) for order in vulnerable_orders)
    assert all(list(order) == NAMES for order in fixed_orders)
    print("VERDICT: reproduced")


if __name__ == "__main__":
    main()
