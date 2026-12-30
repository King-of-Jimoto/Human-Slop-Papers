#!/usr/bin/env python3
"""Minimal mechanism reproduction for mergekit I-04 (set-to-list ordering).

What is real code and what is a mimic
-------------------------------------
Pinned mergekit commit: add55c029182bbbc6f45b8867eee160ff0195bfe.
mergekit/config.py:122-142 implements MergeConfiguration.referenced_models()
by accumulating ModelReference objects into a Python set and returning
list(models). The exact body is copied below.

mergekit itself cannot be imported here without torch/transformers. Instead,
ModelPath and ModelReference are re-declared as pydantic v2 frozen BaseModels
with the same fields as mergekit/common.py:63-98 (pydantic is a mergekit
dependency, pinned pydantic>=2.10.6,<3). A frozen pydantic model hashes its
field values, so these mirrors reproduce the string-hash-seeded bucket order
that the audit observed with the real ModelReference objects. This is still a
mechanism reproduction, not an execution of the mergekit package; the real
order values quoted in README.md come from the audit host (Python 3.11).

The parent process spawns one child process per PYTHONHASHSEED (1..4), because
hash randomisation is fixed at interpreter start-up. The matched control is
an order-preserving dedup (dict/seen-set) over the same references, which
must always return the input order [aaa, bbb, ccc].

Prerequisites: Python 3.10+ and pydantic v2 (>=2.10.6,<3) for the pydantic
mirror. If pydantic is unavailable the script falls back to a frozen stdlib
dataclass with tuple-of-fields hashing and prints the backend name.
To inspect or run the real code:

    git clone https://github.com/arcee-ai/mergekit
    git -C mergekit checkout add55c029182bbbc6f45b8867eee160ff0195bfe
    # full mergekit import additionally needs torch, transformers, safetensors
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from types import SimpleNamespace

try:
    from pydantic import BaseModel

    class ModelPath(BaseModel, frozen=True):
        path: str
        revision: str | None = None

    class ModelReference(BaseModel, frozen=True):
        model: ModelPath
        lora: ModelPath | None = None
        override_architecture: str | None = None

    BACKEND = "pydantic-frozen-basemodel"

except ImportError:  # pragma: no cover - stdlib fallback
    from dataclasses import dataclass

    @dataclass(frozen=True)
    class ModelPath:
        path: str
        revision: str | None = None

    @dataclass(frozen=True)
    class ModelReference:
        model: ModelPath
        lora: ModelPath | None = None
        override_architecture: str | None = None

    BACKEND = "stdlib-frozen-dataclass"


def make_config():
    """Mirror a MergeConfiguration with models=[aaa, bbb, ccc], no base_model."""
    refs = [
        SimpleNamespace(model=ModelReference(model=ModelPath(path=name)))
        for name in ("aaa", "bbb", "ccc")
    ]
    return SimpleNamespace(
        base_model=None,
        models=refs,
        slices=None,
        modules=None,
    )


def referenced_models(config) -> list[ModelReference]:
    """Exact body of mergekit/config.py:122-142."""
    models = set()
    if config.base_model:
        models.add(config.base_model)
    if config.models:
        for model_in in config.models:
            models.add(model_in.model)
    if config.slices:
        for s in config.slices:
            for src in s.sources:
                models.add(src.model)
    if config.modules:
        for m in config.modules.values():
            if m.models:
                for model_in in m.models:
                    models.add(model_in.model)
            if m.slices:
                for s in m.slices:
                    for src in s.sources:
                        models.add(src.model)
    return list(models)


def referenced_models_ordered(config) -> list[ModelReference]:
    """Matched control: same traversal with order-preserving dedup."""
    models: list[ModelReference] = []
    seen: set[ModelReference] = set()

    def add(ref: ModelReference) -> None:
        if ref not in seen:
            seen.add(ref)
            models.append(ref)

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
    return models


def child_report() -> None:
    config = make_config()
    vulnerable = [ref.model.path for ref in referenced_models(config)]
    ordered = [ref.model.path for ref in referenced_models_ordered(config)]
    print(
        json.dumps(
            {"backend": BACKEND, "vulnerable": vulnerable, "fixed": ordered}
        )
    )


def main() -> None:
    if len(sys.argv) == 3 and sys.argv[1] == "--child":
        child_report()
        return

    names = ["aaa", "bbb", "ccc"]
    print("case=I-04 referenced_models() set-to-list ordering")
    print(
        "mechanism=pinned referenced_models() body run on frozen mirrors of "
        "ModelReference/ModelPath (not a mergekit import)"
    )
    print(f"hash_backend={BACKEND}")
    print("input=models[aaa,bbb,ccc] base_model=None")

    rows = []
    for seed in ("1", "2", "3", "4"):
        env = os.environ.copy()
        env["PYTHONHASHSEED"] = seed
        proc = subprocess.run(
            [sys.executable, os.path.abspath(__file__), "--child", seed],
            env=env,
            capture_output=True,
            text=True,
            check=True,
        )
        data = json.loads(proc.stdout)
        assert data["backend"] == BACKEND, data
        rows.append((seed, data["vulnerable"], data["fixed"]))
        print(
            f"seed={seed} vulnerable_order={','.join(data['vulnerable'])} "
            f"fixed_order={','.join(data['fixed'])}"
        )

    vulnerable_orders = [tuple(row[1]) for row in rows]
    fixed_orders = [tuple(row[2]) for row in rows]
    distinct = sorted(set(vulnerable_orders))
    print(f"distinct_vulnerable_orders={len(distinct)}")
    print(f"vulnerable_orders_differ={len(distinct) > 1}")
    print(f"fixed_order_identical_across_seeds={len(set(fixed_orders)) == 1}")
    print(
        "all_vulnerable_orders_are_permutations="
        + str(all(sorted(order) == sorted(names) for order in vulnerable_orders)).lower()
    )
    print(
        "all_fixed_orders_preserve_input="
        + str(all(list(order) == names for order in fixed_orders)).lower()
    )

    assert len(rows) == 4
    assert len(distinct) > 1, "hash-seed ordering did not vary"
    assert all(sorted(order) == sorted(names) for order in vulnerable_orders)
    assert all(list(order) == names for order in fixed_orders)
    print("VERDICT: reproduced")


if __name__ == "__main__":
    main()
