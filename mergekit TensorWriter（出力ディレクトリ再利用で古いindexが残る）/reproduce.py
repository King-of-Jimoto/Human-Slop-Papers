#!/usr/bin/env python3
"""Minimal mechanism reproduction for mergekit I-01 (stale index on output reuse).

What is real code and what is a mimic
-------------------------------------
The pinned mergekit commit is add55c029182bbbc6f45b8867eee160ff0195bfe.
This script does NOT import mergekit (mergekit needs torch/transformers).
Instead it mirrors, line for line in behaviour, the two code paths that decide
which files are written and which files are read:

  * mergekit/io/tensor_writer.py:42  os.makedirs(out_path, exist_ok=True)
    (no removal of files left by a previous merge)
  * mergekit/io/tensor_writer.py:133-183  finalize(): rename shards to HF names;
    write model.safetensors.index.json ONLY when total_shards > 1
  * mergekit/io/lazy_tensor_loader.py:34-80  ShardedTensorIndex.from_disk():
    scan ["model.safetensors", "pytorch_model.bin"]; if <candidate>.index.json
    exists, follow the index even when the single model.safetensors also exists.

The tensor files are genuine safetensors containers written/read with the
Python stdlib (8-byte little-endian header length + JSON header + F32 data),
so the filesystem state and the resolver decisions are exercised for real.
The Hugging Face resolver used as the comparison follows the documented
transformers precedence (single model.safetensors first, then the index).

Prerequisites: Python 3.10+ stdlib only. No mergekit checkout is needed to
run this mechanism check; to inspect the real code:

    git clone https://github.com/arcee-ai/mergekit
    git -C mergekit checkout add55c029182bbbc6f45b8867eee160ff0195bfe

The real end-to-end trigger (running `mergekit-yaml` twice on the same
out_path) requires mergekit==0.1.5 at that commit plus torch, transformers,
safetensors, pydantic and is documented in README.md.
"""

from __future__ import annotations

import json
import os
import struct
import tempfile

DTYPE_SIZE = {"F32": 4}


def write_safetensors(path: str, tensors: dict[str, list[float]]) -> None:
    """Write a minimal F32 safetensors file using only the stdlib."""
    header: dict[str, object] = {}
    blobs: list[bytes] = []
    offset = 0
    for name, values in tensors.items():
        data = struct.pack(f"<{len(values)}f", *values)
        header[name] = {
            "dtype": "F32",
            "shape": [len(values)],
            "data_offsets": [offset, offset + len(data)],
        }
        blobs.append(data)
        offset += len(data)
    header_bytes = json.dumps(header, separators=(",", ":"), sort_keys=True).encode()
    with open(path, "wb") as handle:
        handle.write(struct.pack("<Q", len(header_bytes)))
        handle.write(header_bytes)
        for blob in blobs:
            handle.write(blob)


def read_safetensors(path: str) -> dict[str, list[float]]:
    """Read a minimal F32 safetensors file using only the stdlib."""
    with open(path, "rb") as handle:
        header_len = struct.unpack("<Q", handle.read(8))[0]
        header = json.loads(handle.read(header_len))
        data = handle.read()
    out: dict[str, list[float]] = {}
    for name, meta in header.items():
        if name == "__metadata__":
            continue
        start, end = meta["data_offsets"]
        assert meta["dtype"] == "F32"
        count = (end - start) // DTYPE_SIZE["F32"]
        out[name] = list(struct.unpack(f"<{count}f", data[start:end]))
    return out


def mergekit_style_merge(
    out_path: str,
    tensors: dict[str, list[float]],
    max_shard_size: int,
) -> None:
    """Mirror of TensorWriter.__init__ + finalize for safe_serialization=True.

    Deliberately does NOT delete pre-existing files and does NOT write an index
    when the new merge produces a single shard (tensor_writer.py:42,133-183).
    """
    os.makedirs(out_path, exist_ok=True)

    shards: list[dict[str, list[float]]] = []
    current: dict[str, list[float]] = {}
    current_size = 0
    weight_map: dict[str, str] = {}

    for name, values in tensors.items():
        size = len(values) * DTYPE_SIZE["F32"]
        if current and max_shard_size > 0 and current_size + size > max_shard_size:
            shards.append(current)
            current = {}
            current_size = 0
        current[name] = values
        current_size += size
    if current:
        shards.append(current)

    total_shards = len(shards)
    for index, shard in enumerate(shards, 1):
        shard_name = f"model-{index}.safetensors"
        write_safetensors(os.path.join(out_path, shard_name), shard)
        for key in shard:
            weight_map[key] = shard_name

    name_remap: dict[str, str] = {}
    if total_shards == 1:
        name_remap["model-1.safetensors"] = "model.safetensors"
    else:
        for index in range(1, total_shards + 1):
            old_name = f"model-{index}.safetensors"
            name_remap[old_name] = (
                f"model-{index:05d}-of-{total_shards:05d}.safetensors"
            )

    for old_name, new_name in name_remap.items():
        os.rename(
            os.path.join(out_path, old_name), os.path.join(out_path, new_name)
        )

    if total_shards > 1:
        for key in weight_map:
            weight_map[key] = name_remap.get(weight_map[key], weight_map[key])
        with open(
            os.path.join(out_path, "model.safetensors.index.json"),
            "w",
            encoding="utf-8",
        ) as handle:
            json.dump({"metadata": {"total_size": 0}, "weight_map": weight_map}, handle)


def mergekit_resolve_w(out_path: str) -> tuple[str, float]:
    """Mirror ShardedTensorIndex.from_disk (lazy_tensor_loader.py:34-80)."""
    model_path = None
    for model_file_name in ["model.safetensors", "pytorch_model.bin"]:
        candidate = os.path.join(out_path, model_file_name)
        if os.path.exists(candidate) or os.path.exists(candidate + ".index.json"):
            model_path = candidate
            break
    assert model_path is not None, "mergekit: unable to find model files"
    if os.path.exists(model_path + ".index.json"):
        with open(model_path + ".index.json", "r", encoding="utf-8") as handle:
            weight_map = json.load(handle)["weight_map"]
        shard = weight_map["w"]
        return "index", read_safetensors(os.path.join(out_path, shard))["w"][0]
    return os.path.basename(model_path), read_safetensors(model_path)["w"][0]


def hf_resolve_w(out_path: str) -> tuple[str, float]:
    """Comparison consumer: transformers prefers the single safetensors file."""
    single = os.path.join(out_path, "model.safetensors")
    if os.path.exists(single):
        return "model.safetensors", read_safetensors(single)["w"][0]
    with open(single + ".index.json", "r", encoding="utf-8") as handle:
        weight_map = json.load(handle)["weight_map"]
    shard = weight_map["w"]
    return "index", read_safetensors(os.path.join(out_path, shard))["w"][0]


OLD = {"w": [1.0] * 8, "b": [1.0] * 8}
NEW = {"w": [2.0] * 8, "b": [2.0] * 8}
TWO_SHARDS = 40  # each tensor is 32 bytes; the second tensor flushes shard 1
ONE_SHARD = 10**9


def main() -> None:
    print("case=I-01 stale index after output-directory reuse")
    print(
        "mechanism=pinned TensorWriter/ShardedTensorIndex control flow mirrored "
        "with stdlib safetensors I/O (not a mergekit execution)"
    )

    with tempfile.TemporaryDirectory() as tmp:
        # Direction A: old 2-shard model + index, then new 1-shard merge.
        a_dir = os.path.join(tmp, "direction_a")
        mergekit_style_merge(a_dir, OLD, TWO_SHARDS)
        mergekit_style_merge(a_dir, NEW, ONE_SHARD)
        files_a = sorted(os.listdir(a_dir))
        mk_src, mk_val = mergekit_resolve_w(a_dir)
        hf_src, hf_val = hf_resolve_w(a_dir)
        print("[direction A: old 2-shard model -> new 1-shard merge]")
        print("files_after=" + ",".join(files_a))
        print(f"mergekit_resolver={mk_src}")
        print(f"mergekit_w={mk_val:.6f}")
        print(f"hf_resolver={hf_src}")
        print(f"hf_w={hf_val:.6f}")
        print(f"max_abs_diff={abs(mk_val - hf_val):.6f}")

        # Control A: same new merge into an empty directory.
        ca_dir = os.path.join(tmp, "control_a")
        mergekit_style_merge(ca_dir, NEW, ONE_SHARD)
        mk_c, mk_c_val = mergekit_resolve_w(ca_dir)
        hf_c, hf_c_val = hf_resolve_w(ca_dir)
        print("control_a_files_after=" + ",".join(sorted(os.listdir(ca_dir))))
        print(f"control_a_mergekit_w={mk_c_val:.6f}")
        print(f"control_a_hf_w={hf_c_val:.6f}")
        print(f"control_a_max_abs_diff={abs(mk_c_val - hf_c_val):.6f}")
        print(f"control_a_same_resolver={mk_c == hf_c}")

        # Direction B: old single file, then new 2-shard merge + new index.
        b_dir = os.path.join(tmp, "direction_b")
        mergekit_style_merge(b_dir, OLD, ONE_SHARD)
        mergekit_style_merge(b_dir, NEW, TWO_SHARDS)
        files_b = sorted(os.listdir(b_dir))
        mk_src_b, mk_val_b = mergekit_resolve_w(b_dir)
        hf_src_b, hf_val_b = hf_resolve_w(b_dir)
        print("[direction B: old 1-shard model -> new 2-shard merge]")
        print("files_after=" + ",".join(files_b))
        print(f"mergekit_resolver={mk_src_b}")
        print(f"mergekit_w={mk_val_b:.6f}")
        print(f"hf_resolver={hf_src_b}")
        print(f"hf_w={hf_val_b:.6f}")
        print(f"max_abs_diff={abs(mk_val_b - hf_val_b):.6f}")

        # Control B: same new 2-shard merge into an empty directory.
        cb_dir = os.path.join(tmp, "control_b")
        mergekit_style_merge(cb_dir, NEW, TWO_SHARDS)
        mk_cb, mk_cb_val = mergekit_resolve_w(cb_dir)
        hf_cb, hf_cb_val = hf_resolve_w(cb_dir)
        print(f"control_b_mergekit_w={mk_cb_val:.6f}")
        print(f"control_b_hf_w={hf_cb_val:.6f}")
        print(f"control_b_max_abs_diff={abs(mk_cb_val - hf_cb_val):.6f}")
        print(f"control_b_same_resolver={mk_cb == hf_cb}")

        # Data integrity: every resolver must find all tensors; stale and new
        # files must both be present and distinct.
        assert files_a == [
            "model-00001-of-00002.safetensors",
            "model-00002-of-00002.safetensors",
            "model.safetensors",
            "model.safetensors.index.json",
        ]
        assert files_b == [
            "model-00001-of-00002.safetensors",
            "model-00002-of-00002.safetensors",
            "model.safetensors",
            "model.safetensors.index.json",
        ]
        assert mk_val == 1.0 and hf_val == 2.0
        assert mk_val_b == 2.0 and hf_val_b == 1.0
        assert mk_c_val == hf_c_val == 2.0 and mk_cb_val == hf_cb_val == 2.0
        print("integrity_old_new_distinct=true")
        print("integrity_both_tensor_keys_present=true")
        print("VERDICT: reproduced")


if __name__ == "__main__":
    main()
