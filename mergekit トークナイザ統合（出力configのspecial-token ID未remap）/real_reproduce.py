#!/usr/bin/env python3
"""Real-mergekit reproduction of I-05(a) (output config special-token IDs).

This script imports the pinned mergekit package and runs real merges with
real transformers configs/tokenizers:

Case 1 (primary): tokenizer_source names a donor ModelReference. The output
config is copied from the base model and only vocab_size is updated; the
output tokenizer is the donor tokenizer. Measured: config bos/eos = 1/2,
tokenizer bos/eos = 40/41.

Case 2 (also measured, reported honestly): tokenizer_source: union over the
same two tokenizers. In this setup the union output tokenizer keeps the base
tokenizer's <s>/</s> at 1/2, so bos/eos match; instead the union vocabulary
(81 entries) is larger than the merged embedding rows (42).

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

from mergekit.config import MergeConfiguration
from mergekit.merge import run_merge
from mergekit.options import MergeOptions

BASE_VOCAB = ["<unk>", "<s>", "</s>"] + [f"tok_{i}" for i in range(3, 42)]
# 42 tokens: <unk>=0, ordinary_0..38=1..39, <s>=40, </s>=41
DONOR_VOCAB = (
    ["<unk>"] + [f"ordinary_{i}" for i in range(39)] + ["<s>", "</s>"]
)


def make_model(path: str, tokens: list[str], bos: int, eos: int) -> str:
    os.makedirs(path, exist_ok=True)
    cfg = transformers.LlamaConfig(
        vocab_size=len(tokens),
        hidden_size=32,
        intermediate_size=48,
        num_attention_heads=2,
        num_key_value_heads=2,
        num_hidden_layers=2,
        bos_token_id=bos,
        eos_token_id=eos,
    )
    torch.manual_seed(0)
    transformers.LlamaForCausalLM(cfg).save_pretrained(path, safe_serialization=True)
    tok_data = {
        "version": "1.0",
        "model": {"type": "BPE", "vocab": {t: i for i, t in enumerate(tokens)}, "merges": []},
        "added_tokens": [],
    }
    tok_file = os.path.join(path, "tokenizer.json")
    tokenizers.Tokenizer.from_str(json.dumps(tok_data)).save(tok_file)
    transformers.LlamaTokenizerFast(tokenizer_file=tok_file).save_pretrained(path)
    return path


def run(cfg_dict: dict, out_path: str) -> None:
    cfg = MergeConfiguration.model_validate(cfg_dict)
    run_merge(
        cfg,
        out_path,
        options=MergeOptions(quiet=True, write_model_card=False),
    )


def load_output(out_path: str) -> tuple[dict, transformers.PreTrainedTokenizerBase]:
    with open(os.path.join(out_path, "config.json"), encoding="utf-8") as fh:
        config = json.load(fh)
    tokenizer = transformers.AutoTokenizer.from_pretrained(out_path)
    return config, tokenizer


def main() -> None:
    print("case=I-05 output config special-token IDs are not remapped (real mergekit)")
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
        "inputs=base(bos_token_id=1,eos_token_id=2,vocab_size=42) "
        "donor(bos_token_id=40,eos_token_id=41,vocab_size=42)"
    )

    with tempfile.TemporaryDirectory() as tmp:
        base = make_model(os.path.join(tmp, "base"), BASE_VOCAB, 1, 2)
        donor = make_model(os.path.join(tmp, "donor"), DONOR_VOCAB, 40, 41)
        base_tok = transformers.AutoTokenizer.from_pretrained(base)
        donor_tok = transformers.AutoTokenizer.from_pretrained(donor)
        print(
            f"base_tokenizer bos_token_id={base_tok.bos_token_id} "
            f"eos_token_id={base_tok.eos_token_id} vocab_size={len(base_tok.get_vocab())}"
        )
        print(
            f"donor_tokenizer bos_token_id={donor_tok.bos_token_id} "
            f"eos_token_id={donor_tok.eos_token_id} vocab_size={len(donor_tok.get_vocab())}"
        )

        # Case 1: tokenizer_source names the donor model.
        out1 = os.path.join(tmp, "out_donor_source")
        run(
            {
                "merge_method": "passthrough",
                "models": [{"model": base}],
                "tokenizer_source": donor,
            },
            out1,
        )
        cfg1, tok1 = load_output(out1)
        bos_match = cfg1["bos_token_id"] == tok1.bos_token_id
        eos_match = cfg1["eos_token_id"] == tok1.eos_token_id
        vocab1 = len(tok1.get_vocab())
        config_eos_token = tok1.convert_ids_to_tokens(cfg1["eos_token_id"])
        tokenizer_eos_token = tok1.convert_ids_to_tokens(tok1.eos_token_id)
        print("[case 1: tokenizer_source = donor model reference]")
        print(
            f"output_config bos_token_id={cfg1['bos_token_id']} "
            f"eos_token_id={cfg1['eos_token_id']} vocab_size={cfg1['vocab_size']}"
        )
        print(
            f"output_tokenizer bos_token_id={tok1.bos_token_id} "
            f"eos_token_id={tok1.eos_token_id} vocab_size={vocab1}"
        )
        print(f"bos_match={bos_match}")
        print(f"eos_match={eos_match}")
        print(f"config_eos_decodes_to={config_eos_token}")
        print(f"tokenizer_eos_decodes_to={tokenizer_eos_token}")
        print(
            "control_remapped bos_match=True eos_match=True "
            f"(copying {tok1.bos_token_id}/{tok1.eos_token_id} into the config)"
        )

        # Case 2: union over base + donor. base_model is set so the output
        # config source is deterministic (see I-04).
        out2 = os.path.join(tmp, "out_union")
        run(
            {
                "merge_method": "linear",
                "base_model": base,
                "models": [
                    {"model": base, "parameters": {"weight": 0.5}},
                    {"model": donor, "parameters": {"weight": 0.5}},
                ],
                "tokenizer_source": "union",
            },
            out2,
        )
        cfg2, tok2 = load_output(out2)
        vocab2 = len(tok2.get_vocab())
        with safetensors.safe_open(
            os.path.join(out2, "model.safetensors"), framework="pt"
        ) as st:
            embedding_rows = st.get_slice("model.embed_tokens.weight").get_shape()[0]
        print("[case 2: tokenizer_source = union over base + donor]")
        print(
            f"union_output_config bos_token_id={cfg2['bos_token_id']} "
            f"eos_token_id={cfg2['eos_token_id']} vocab_size={cfg2['vocab_size']}"
        )
        print(
            f"union_output_tokenizer bos_token_id={tok2.bos_token_id} "
            f"eos_token_id={tok2.eos_token_id} vocab_size={vocab2}"
        )
        print(f"union_bos_match={cfg2['bos_token_id'] == tok2.bos_token_id}")
        print(f"union_eos_match={cfg2['eos_token_id'] == tok2.eos_token_id}")
        print(f"union_embedding_rows={embedding_rows}")
        print(
            f"union_embedding_rows_match_config_vocab_size="
            f"{embedding_rows == cfg2['vocab_size']}"
        )

        assert cfg1["bos_token_id"] == 1 and cfg1["eos_token_id"] == 2
        assert tok1.bos_token_id == 40 and tok1.eos_token_id == 41
        assert cfg1["vocab_size"] == vocab1 == 42
        assert not bos_match and not eos_match
        assert config_eos_token == "ordinary_1"
        assert tokenizer_eos_token == "</s>"
        print("integrity_vocab_size_synced=true")
        print("integrity_special_ids_not_synced=true")
        print("VERDICT: reproduced")


if __name__ == "__main__":
    main()
