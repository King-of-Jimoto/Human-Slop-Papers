#!/usr/bin/env python3
"""Real-mergekit reproduction of I-02 (TensorWriter.finalize os.rename).

This script runs the real pinned mergekit on the host OS (Linux/POSIX) and
exercises the real mergekit.io.tensor_writer.TensorWriter.finalize rename
path by merging twice (single-shard output) into the same directory while
recording whether the rename destination already existed.

Honest split:
* Real and observed here: the rename call is reached, the destination file
  exists at call time, and on POSIX os.rename overwrites it, so the second
  merge succeeds and model.safetensors holds the new value.
* NOT observed here: the Windows-specific FileExistsError (WinError 183).
  On Windows os.rename does not overwrite an existing destination; this
  Linux host cannot produce that exception. The existing stdlib reproduce.py
  emulates the Windows rule; this script only records the trigger condition
  (destination exists) and notes the platform difference.

Requirements (CPU only):
    pip install torch --index-url https://download.pytorch.org/whl/cpu
    pip install -e <mergekit checkout at add55c029182bbbc6f45b8867eee160ff0195bfe>
"""

from __future__ import annotations

import json
import os
import sys
import tempfile

import pydantic
import safetensors
import safetensors.torch
import tokenizers
import torch
import transformers

import mergekit.io.tensor_writer as tensor_writer
from mergekit.config import MergeConfiguration
from mergekit.merge import run_merge
from mergekit.options import MergeOptions

VOCAB = ["<unk>", "<s>", "</s>"] + [f"tok_{i}" for i in range(3, 42)]
PROBE_KEY = "model.layers.0.self_attn.q_proj.weight"


def make_model(path: str, fill: float) -> str:
    os.makedirs(path, exist_ok=True)
    cfg = transformers.LlamaConfig(
        vocab_size=len(VOCAB),
        hidden_size=32,
        intermediate_size=48,
        num_attention_heads=2,
        num_key_value_heads=2,
        num_hidden_layers=2,
        bos_token_id=1,
        eos_token_id=2,
    )
    model = transformers.LlamaForCausalLM(cfg)
    model.load_state_dict(
        {k: torch.full_like(v, fill) for k, v in model.state_dict().items()}
    )
    model.save_pretrained(path, safe_serialization=True)
    tok_data = {
        "version": "1.0",
        "model": {"type": "BPE", "vocab": {t: i for i, t in enumerate(VOCAB)}, "merges": []},
        "added_tokens": [],
    }
    tok_file = os.path.join(path, "tokenizer.json")
    tokenizers.Tokenizer.from_str(json.dumps(tok_data)).save(tok_file)
    transformers.LlamaTokenizerFast(tokenizer_file=tok_file).save_pretrained(path)
    return path


def do_merge(model_path: str, out_path: str, events: list) -> str:
    cfg = MergeConfiguration.model_validate(
        {
            "merge_method": "passthrough",
            "models": [{"model": model_path}],
            "tokenizer_source": "base",
        }
    )
    original = tensor_writer.os.rename

    def spy(src, dst):
        events.append(
            {
                "src": os.path.basename(src),
                "dst": os.path.basename(dst),
                "dst_exists": os.path.exists(dst),
            }
        )
        return original(src, dst)

    tensor_writer.os.rename = spy
    try:
        run_merge(
            cfg,
            out_path,
            options=MergeOptions(
                out_shard_size=5_000_000_000, quiet=True, write_model_card=False
            ),
        )
    except FileExistsError as exc:
        return f"FileExistsError: {exc}"
    finally:
        tensor_writer.os.rename = original
    return "ok"


def read_probe(out_path: str) -> float:
    weights = safetensors.torch.load_file(
        os.path.join(out_path, "model.safetensors"), device="cpu"
    )
    return weights[PROBE_KEY].to(torch.float32).mean().item()


def main() -> None:
    print("case=I-02 Windows os.rename in TensorWriter.finalize (real mergekit on POSIX)")
    print(
        "implementation=mergekit 0.1.5 at add55c029182bbbc6f45b8867eee160ff0195bfe "
        "via MergeConfiguration + run_merge"
    )
    print(
        f"env=python={sys.version.split()[0]} torch={torch.__version__} "
        f"transformers={transformers.__version__} safetensors={safetensors.__version__} "
        f"pydantic={pydantic.__version__} tokenizers={tokenizers.__version__} "
        f"platform={sys.platform}"
    )
    print(
        "inputs=two synthetic LlamaConfig models (vocab_size=42,hidden_size=32,"
        "num_hidden_layers=2) old=1.0 new=2.0"
    )

    with tempfile.TemporaryDirectory() as tmp:
        old = make_model(os.path.join(tmp, "old"), 1.0)
        new = make_model(os.path.join(tmp, "new"), 2.0)

        reuse_dir = os.path.join(tmp, "reuse")
        events: list = []
        first = do_merge(old, reuse_dir, events)
        first_files = sorted(os.listdir(reuse_dir))
        first_events = list(events)
        first_value = read_probe(reuse_dir)
        print("[real POSIX mergekit, first single-shard merge into empty dir]")
        print(f"first_merge={first}")
        print(f"first_rename_dst_exists={first_events[0]['dst_exists']}")
        print(f"first_files={','.join(first_files)}")
        print(f"first_model_q_proj_mean={first_value:.6f}")

        events.clear()
        second = do_merge(new, reuse_dir, events)
        second_files = sorted(os.listdir(reuse_dir))
        second_value = read_probe(reuse_dir)
        print("[real POSIX mergekit, second single-shard merge into same dir]")
        print(f"second_merge={second}")
        print(
            "second_rename="
            + ",".join(f"{e['src']}->{e['dst']}" for e in events)
        )
        print(
            "second_rename_dst_exists="
            + ",".join(str(e["dst_exists"]) for e in events)
        )
        print(f"second_files={','.join(second_files)}")
        print(f"second_model_q_proj_mean={second_value:.6f}")

        print("[Windows semantics reference (NOT executed on this Linux host)]")
        print("windows_rule=os.rename raises FileExistsError (WinError 183) when dst exists")
        print(
            "windows_trigger_condition_met="
            + str(any(e["dst_exists"] for e in events)).lower()
        )
        print("windows_file_exists_error_observed_on_this_host=false")

        fresh_dir = os.path.join(tmp, "fresh")
        fresh_events: list = []
        fresh = do_merge(new, fresh_dir, fresh_events)
        fresh_value = read_probe(fresh_dir)
        print("[control: single-shard merge into fresh dir]")
        print(f"control_merge={fresh}")
        print(
            "control_rename_dst_exists="
            + ",".join(str(e["dst_exists"]) for e in fresh_events)
        )
        print(f"control_files={','.join(sorted(os.listdir(fresh_dir)))}")
        print(f"control_model_q_proj_mean={fresh_value:.6f}")

        assert first == "ok" and second == "ok" and fresh == "ok"
        assert first_events[0]["dst_exists"] is False
        assert any(e["dst_exists"] for e in events) is True
        assert first_value == 1.0 and second_value == 2.0 and fresh_value == 2.0
        assert second_files == ["config.json", "model.safetensors", "tokenizer.json", "tokenizer_config.json"]
        assert "model-1.safetensors" not in second_files
        print("integrity_old_and_new_values_distinct=true")
        print("integrity_posix_overwrite_succeeded_despite_existing_destination=true")
        print(
            "VERDICT: rename path executed; POSIX overwrite observed; "
            "Windows FileExistsError not observed on Linux"
        )


if __name__ == "__main__":
    main()
