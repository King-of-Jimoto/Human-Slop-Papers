#!/usr/bin/env python3
"""Minimal mechanism reproduction for mergekit I-02 (Windows finalize rename).

What is real code and what is a mimic
-------------------------------------
Pinned mergekit commit: add55c029182bbbc6f45b8867eee160ff0195bfe.
This script does not import mergekit (it needs torch/transformers). It mirrors
the finalize() rename loop at mergekit/io/tensor_writer.py:145-168:

    if total_shards == 1:
        name_remap["model-1.safetensors"] = "model.safetensors"
    ...
    for old_name, new_name in name_remap.items():
        os.rename(old_path, new_path)

The defect is in the semantics of os.rename, not in Python code we can import
on Linux: POSIX os.rename overwrites an existing destination, while Windows
raises FileExistsError (WinError 183) when the destination exists. This script
therefore emulates the Windows destination-exists rule explicitly on non-Windows
hosts (windows_rename below) and also runs the real os.rename as a POSIX
control. The actual Windows run reported by the audit ("FileExistsError:
model-1.safetensors -> model.safetensors") is not repeated here.

The shard payload is a genuine minimal F32 safetensors file written with the
stdlib, so "the old weights survived and the new shard is left under the
temporary name" is checked on disk rather than asserted from variables.

Prerequisites: Python 3.10+ stdlib only. To inspect or run the real code:

    git clone https://github.com/arcee-ai/mergekit
    git -C mergekit checkout add55c029182bbbc6f45b8867eee160ff0195bfe
    # on Windows, with torch/transformers/safetensors installed, run the same
    # merge YAML twice with the same out_path.
"""

from __future__ import annotations

import errno
import json
import os
import struct
import tempfile


def write_safetensors(path: str, value: float) -> None:
    """Write one F32 scalar tensor named 'w' as a minimal safetensors file."""
    data = struct.pack("<1f", value)
    header = {
        "w": {"dtype": "F32", "shape": [1], "data_offsets": [0, len(data)]}
    }
    header_bytes = json.dumps(header, separators=(",", ":"), sort_keys=True).encode()
    with open(path, "wb") as handle:
        handle.write(struct.pack("<Q", len(header_bytes)))
        handle.write(header_bytes)
        handle.write(data)


def read_safetensors_w(path: str) -> float:
    with open(path, "rb") as handle:
        header_len = struct.unpack("<Q", handle.read(8))[0]
        header = json.loads(handle.read(header_len))
        data = handle.read()
    start, end = header["w"]["data_offsets"]
    assert header["w"]["dtype"] == "F32"
    return struct.unpack("<1f", data[start:end])[0]


def windows_rename(src: str, dst: str) -> None:
    """Emulate Windows MoveFileEx-without-replace: fail if dst already exists."""
    if os.path.exists(dst):
        raise FileExistsError(
            errno.EEXIST,
            "Cannot create a file when that file already exists",
            dst,
            183,
            src,
        )
    os.rename(src, dst)


def posix_rename(src: str, dst: str) -> None:
    os.rename(src, dst)


def write_new_merge(out_path: str, value: float) -> None:
    """Mirror TensorWriter: makedirs(exist_ok=True), write model-1, then finalize."""
    os.makedirs(out_path, exist_ok=True)
    write_safetensors(os.path.join(out_path, "model-1.safetensors"), value)


def finalize_single_shard(out_path: str, rename) -> None:
    """Mirror tensor_writer.py:153-168 for total_shards == 1."""
    name_remap = {"model-1.safetensors": "model.safetensors"}
    for old_name, new_name in name_remap.items():
        old_path = os.path.join(out_path, old_name)
        new_path = os.path.join(out_path, new_name)
        rename(old_path, new_path)


def merge(out_path: str, value: float, rename) -> str:
    write_new_merge(out_path, value)
    try:
        finalize_single_shard(out_path, rename)
    except FileExistsError:
        return "FileExistsError"
    return "ok"


def main() -> None:
    print("case=I-02 Windows os.rename in TensorWriter.finalize")
    print(
        "mechanism=pinned finalize rename sequence mirrored; Windows os.rename "
        "semantics emulated (raises FileExistsError when destination exists)"
    )

    with tempfile.TemporaryDirectory() as tmp:
        # A: Windows semantics, merge twice into the same directory.
        a_dir = os.path.join(tmp, "windows_reuse")
        first = merge(a_dir, 1.0, windows_rename)
        first_value = read_safetensors_w(os.path.join(a_dir, "model.safetensors"))
        second = merge(a_dir, 2.0, windows_rename)
        files_after = sorted(os.listdir(a_dir))
        legacy_value = read_safetensors_w(
            os.path.join(a_dir, "model.safetensors")
        )
        temp_value = read_safetensors_w(
            os.path.join(a_dir, "model-1.safetensors")
        )
        print("[windows semantics, same output directory]")
        print(f"first_merge={first}")
        print(f"first_model_w={first_value:.6f}")
        print(f"second_merge={second}")
        print(f"second_model_w_after_failure={legacy_value:.6f}")
        print(f"leftover_temp_w={temp_value:.6f}")
        print("leftover_files=" + ",".join(files_after))

        # B: POSIX control, same sequence with the real os.rename.
        b_dir = os.path.join(tmp, "posix_reuse")
        first_posix = merge(b_dir, 1.0, posix_rename)
        second_posix = merge(b_dir, 2.0, posix_rename)
        posix_files = sorted(os.listdir(b_dir))
        posix_value = read_safetensors_w(os.path.join(b_dir, "model.safetensors"))
        print("[posix control, same output directory]")
        print(f"first_merge={first_posix}")
        print(f"second_merge={second_posix}")
        print(f"posix_model_w_after_second_merge={posix_value:.6f}")
        print("posix_files=" + ",".join(posix_files))

        # C: Windows control, fresh output directory for the second merge.
        c_dir = os.path.join(tmp, "windows_fresh")
        fresh = merge(c_dir, 2.0, windows_rename)
        fresh_value = read_safetensors_w(os.path.join(c_dir, "model.safetensors"))
        print("[windows semantics, fresh output directory]")
        print(f"merge={fresh}")
        print(f"fresh_model_w={fresh_value:.6f}")

        # Data integrity: the failed finalize leaves two distinct files with
        # the old and new values, and the control removes the temporary name.
        assert first == "ok" and second == "FileExistsError"
        assert first_value == 1.0 and legacy_value == 1.0 and temp_value == 2.0
        assert files_after == ["model-1.safetensors", "model.safetensors"]
        assert first_posix == "ok" and second_posix == "ok"
        assert posix_value == 2.0 and posix_files == ["model.safetensors"]
        assert fresh == "ok" and fresh_value == 2.0
        print("integrity_old_and_new_values_distinct=true")
        print("integrity_windows_failure_leaves_temp_file=true")
        print("VERDICT: reproduced")


if __name__ == "__main__":
    main()
