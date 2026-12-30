#!/usr/bin/env python3
"""Real-mergekit reproduction of I-01 (stale index after output reuse).

Unlike reproduce.py (a stdlib mirror of the mechanism), this script imports
the pinned mergekit package and runs actual merges with real PyTorch tensors,
a real safetensors writer, the real mergekit loader and the real transformers
loader.

Requirements (CPU only):
    pip install torch --index-url https://download.pytorch.org/whl/cpu
    pip install -e <mergekit checkout at add55c029182bbbc6f45b8867eee160ff0195bfe>

What is exercised for real
--------------------------
* mergekit.config.MergeConfiguration + mergekit.merge.run_merge
* mergekit.io.tensor_writer.TensorWriter.finalize (16-shard and 1-shard)
* mergekit.io.lazy_tensor_loader.LazyTensorLoader / ShardedTensorIndex
* transformers.LlamaForCausalLM.from_pretrained on the same directory

Synthetic inputs: two tiny Llama models (42-token vocab, hidden size 32,
2 layers, 21 tensors) whose weights are all 1.0 (old) and all 2.0 (new).
"""

from __future__ import annotations

import json
import os
import sys
import tempfile

import pydantic
import safetensors
import tokenizers
import torch
import transformers

from mergekit.config import MergeConfiguration
from mergekit.io.lazy_tensor_loader import LazyTensorLoader
from mergekit.merge import run_merge
from mergekit.options import MergeOptions

VOCAB = ["<unk>", "<s>", "</s>"] + [f"tok_{i}" for i in range(3, 42)]
PROBE_KEY = "model.layers.0.self_attn.q_proj.weight"
MULTI_SHARD = 8000
SINGLE_SHARD = 5_000_000_000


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


def do_merge(model_path: str, out_path: str, out_shard_size: int) -> None:
    cfg = MergeConfiguration.model_validate(
        {
            "merge_method": "passthrough",
            "models": [{"model": model_path}],
            "tokenizer_source": "base",
        }
    )
    run_merge(
        cfg,
        out_path,
        options=MergeOptions(
            out_shard_size=out_shard_size, quiet=True, write_model_card=False
        ),
    )


def mergekit_values(out_path: str) -> tuple[str, dict[str, torch.Tensor]]:
    loader = LazyTensorLoader.from_disk(out_path)
    index_path = os.path.join(out_path, "model.safetensors.index.json")
    if os.path.exists(index_path):
        with open(index_path, encoding="utf-8") as fh:
            shard = json.load(fh)["weight_map"][PROBE_KEY]
        source = "model.safetensors.index.json"
    else:
        shard = loader.index.tensor_paths[PROBE_KEY]
        source = "model.safetensors"
    tensors = {
        key: loader.get_tensor(key).to(torch.float32)
        for key in sorted(loader.index.tensor_paths)
    }
    return f"{source} -> {shard}", tensors


def hf_values(out_path: str) -> tuple[dict[str, torch.Tensor], dict]:
    model = transformers.LlamaForCausalLM.from_pretrained(out_path, dtype=torch.float32)
    config = json.load(open(os.path.join(out_path, "config.json"), encoding="utf-8"))
    return {k: v.to(torch.float32) for k, v in model.state_dict().items()}, config


def max_abs_diff(a: dict[str, torch.Tensor], b: dict[str, torch.Tensor]) -> float:
    assert set(a) == set(b), "tensor key sets differ"
    return max((a[k] - b[k]).abs().max().item() for k in a)


def report_direction(label: str, out_path: str) -> float:
    files = sorted(os.listdir(out_path))
    mk_shard, mk_tensors = mergekit_values(out_path)
    hf_tensors, hf_config = hf_values(out_path)
    diff = max_abs_diff(mk_tensors, hf_tensors)
    print(f"[{label}]")
    print("files_after=" + ",".join(files))
    print(f"mergekit_source={mk_shard}")
    print(f"mergekit_q_proj_mean={mk_tensors[PROBE_KEY].mean().item():.6f}")
    hf_source = (
        "model.safetensors"
        if os.path.exists(os.path.join(out_path, "model.safetensors"))
        else "model.safetensors.index.json"
    )
    print(f"hf_resolved_file={hf_source}")
    print(f"hf_q_proj_mean={hf_tensors[PROBE_KEY].mean().item():.6f}")
    print(f"max_abs_diff_all_tensors={diff:.6f}")
    print(f"output_config_vocab_size={hf_config['vocab_size']}")
    print(f"tensor_count={len(mk_tensors)}")
    return diff


def main() -> None:
    print("case=I-01 stale index after output-directory reuse (real mergekit)")
    print(
        "implementation=mergekit 0.1.5 at add55c029182bbbc6f45b8867eee160ff0195bfe "
        "via MergeConfiguration + run_merge"
    )
    print(
        f"env=python={sys.version.split()[0]} torch={torch.__version__} "
        f"transformers={transformers.__version__} safetensors={safetensors.__version__} "
        f"pydantic={pydantic.__version__} tokenizers={tokenizers.__version__}"
    )
    print(
        "inputs=two synthetic LlamaConfig models (vocab_size=42,hidden_size=32,"
        "num_hidden_layers=2,21 tensors) old=1.0 new=2.0"
    )

    with tempfile.TemporaryDirectory() as tmp:
        old = make_model(os.path.join(tmp, "old"), 1.0)
        new = make_model(os.path.join(tmp, "new"), 2.0)

        # Direction A: multi-shard old model, then single-shard new merge.
        a_dir = os.path.join(tmp, "direction_a")
        do_merge(old, a_dir, MULTI_SHARD)
        do_merge(new, a_dir, SINGLE_SHARD)
        diff_a = report_direction(
            "direction A: old multi-shard merge -> new single-shard merge into same dir",
            a_dir,
        )

        ca_dir = os.path.join(tmp, "control_a")
        do_merge(new, ca_dir, SINGLE_SHARD)
        diff_ca = report_direction(
            "control A: new single-shard merge into empty dir", ca_dir
        )

        # Direction B: single-shard old model, then multi-shard new merge.
        b_dir = os.path.join(tmp, "direction_b")
        do_merge(old, b_dir, SINGLE_SHARD)
        do_merge(new, b_dir, MULTI_SHARD)
        diff_b = report_direction(
            "direction B: old single-shard merge -> new multi-shard merge into same dir",
            b_dir,
        )

        cb_dir = os.path.join(tmp, "control_b")
        do_merge(new, cb_dir, MULTI_SHARD)
        diff_cb = report_direction(
            "control B: new multi-shard merge into empty dir", cb_dir
        )

        files_a = sorted(os.listdir(a_dir))
        files_b = sorted(os.listdir(b_dir))
        assert "model.safetensors" in files_a and "model.safetensors.index.json" in files_a
        assert any(n.startswith("model-00001-of-") for n in files_a)
        assert "model.safetensors" in files_b and "model.safetensors.index.json" in files_b
        assert any(n.startswith("model-00001-of-") for n in files_b)
        assert diff_a == 1.0 and diff_b == 1.0
        assert diff_ca == 0.0 and diff_cb == 0.0
        print("integrity_old_and_new_distinct=true")
        print("integrity_stale_index_and_new_single_coexist=true")
        print("VERDICT: reproduced")


if __name__ == "__main__":
    main()
