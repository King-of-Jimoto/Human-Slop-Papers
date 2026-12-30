#!/usr/bin/env python3
"""Minimal mechanism reproduction for mergekit I-05(a) (special-token IDs).

What is real code and what is a mimic
-------------------------------------
Pinned mergekit commit: add55c029182bbbc6f45b8867eee160ff0195bfe.
The output config is built by _model_out_config (merge.py:287-306) from the
base_model config, or from referenced_models()[0] when no base_model is set.
The output tokenizer comes from tokenizer_source when it names another model
(tokenizer/build.py:218-224). After the merge, run_merge calls
_update_config_vocab (merge.py:349-366) and save_pretrained on the config;
nothing in merge.py writes bos_token_id/eos_token_id from the output tokenizer.
_update_config_vocab's exact body is copied below, as is set_config_value
(common.py:34-44). No other code path in mergekit/merge.py updates special
token IDs (a grep for bos_token_id/eos_token_id outside tokensurgeon finds
none in the merge path).

transformers is not installed here, so the "config" and "tokenizer" objects
are minimal JSON-backed mimics: a SimpleNamespace config with the same fields
and a MiniTokenizer with get_vocab/add_tokens/save_pretrained. They are not
transformers.PretrainedConfig / AutoTokenizer. The reproduction exercises the
decisions made by the pinned mergekit code (which ids are copied, which file
is saved), not the serialisation details of transformers.

Prerequisites: Python 3.10+ stdlib only to run this mirror. To inspect or run
the real code:

    git clone https://github.com/arcee-ai/mergekit
    git -C mergekit checkout add55c029182bbbc6f45b8867eee160ff0195bfe
    # end-to-end needs mergekit==0.1.5 at that commit plus torch, transformers,
    # safetensors, pydantic and two tokenizers whose special-token IDs differ.
"""

from __future__ import annotations

import json
import os
import tempfile
from copy import deepcopy
from types import SimpleNamespace


def set_config_value(config, key: str, value) -> None:
    """Mirror mergekit/common.py:34-44."""
    parts = key.split(".")
    obj = config
    for part in parts[:-1]:
        if not hasattr(obj, part):
            raise RuntimeError(f"Config has no attribute {part}")
        obj = getattr(obj, part)
    setattr(obj, parts[-1], value)


def _update_config_vocab(config, arch_info, tokenizer, pad_to_multiple_of=None):
    """Exact body of mergekit/merge.py:349-366."""
    vocab_size = len(tokenizer.get_vocab())
    if pad_to_multiple_of and vocab_size % pad_to_multiple_of:
        vocab_size = vocab_size + pad_to_multiple_of - (vocab_size % pad_to_multiple_of)
    try:
        set_config_value(
            config, arch_info.vocab_size_config_key or "vocab_size", vocab_size
        )
    except Exception:
        pass


def _model_out_config(merge_config, base_config):
    """Mirror mergekit/merge.py:287-306 (no dtype/architecture edits needed)."""
    if merge_config.base_model is not None:
        return deepcopy(base_config)
    return deepcopy(merge_config.models[0][1])


class MiniTokenizer:
    """Minimal stand-in for transformers.PreTrainedTokenizerBase."""

    def __init__(self, vocab: dict[str, int], bos_token_id: int, eos_token_id: int):
        self._vocab = dict(vocab)
        self.bos_token_id = bos_token_id
        self.eos_token_id = eos_token_id

    def get_vocab(self) -> dict[str, int]:
        return dict(self._vocab)

    def add_tokens(self, tokens):
        for token in tokens:
            if token not in self._vocab:
                self._vocab[token] = len(self._vocab)
        return len(tokens)

    def save_pretrained(self, out_path: str, safe_serialization: bool = True) -> None:
        os.makedirs(out_path, exist_ok=True)
        with open(
            os.path.join(out_path, "tokenizer_config.json"), "w", encoding="utf-8"
        ) as handle:
            json.dump(
                {
                    "bos_token_id": self.bos_token_id,
                    "eos_token_id": self.eos_token_id,
                    "vocab_size": len(self._vocab),
                },
                handle,
                indent=2,
                sort_keys=True,
            )
        with open(
            os.path.join(out_path, "tokenizer.json"), "w", encoding="utf-8"
        ) as handle:
            json.dump({"vocab": self._vocab}, handle, sort_keys=True)


def save_config(config, out_path: str) -> None:
    os.makedirs(out_path, exist_ok=True)
    payload = {
        "bos_token_id": config.bos_token_id,
        "eos_token_id": config.eos_token_id,
        "vocab_size": config.vocab_size,
    }
    with open(os.path.join(out_path, "config.json"), "w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2, sort_keys=True)


def main() -> None:
    print("case=I-05 output config special-token IDs are not remapped")
    print(
        "mechanism=pinned _model_out_config/_update_config_vocab flow mirrored "
        "with JSON config/tokenizer files (not a mergekit execution)"
    )

    base_config = SimpleNamespace(
        model_type="llama",
        bos_token_id=1,
        eos_token_id=2,
        vocab_size=8,
    )
    # Base tokenizer: ordinary tokens at 0..7, <s>=1, </s>=2 (like a Llama config).
    base_vocab = {f"base_{i}": i for i in range(8)}
    base_vocab["<s>"] = 1
    base_vocab["</s>"] = 2
    # Donor tokenizer: 40 ordinary tokens then <s>=40, </s>=41 (shifted IDs).
    donor_vocab = {f"ordinary_{i}": i for i in range(40)}
    donor_vocab["<s>"] = 40
    donor_vocab["</s>"] = 41
    donor_tokenizer = MiniTokenizer(donor_vocab, bos_token_id=40, eos_token_id=41)

    # merge_config: base_model is set; tokenizer_source names the donor model.
    merge_config = SimpleNamespace(base_model=object(), models=[object()])
    arch_info = SimpleNamespace(vocab_size_config_key="vocab_size")

    out_config = _model_out_config(merge_config, base_config)
    _update_config_vocab(out_config, arch_info, donor_tokenizer)

    print(
        "base_model=base config "
        f"bos_token_id={base_config.bos_token_id} "
        f"eos_token_id={base_config.eos_token_id} "
        f"vocab_size={base_config.vocab_size}"
    )
    print(
        "tokenizer_source=donor "
        f"bos_token_id={donor_tokenizer.bos_token_id} "
        f"eos_token_id={donor_tokenizer.eos_token_id} "
        f"vocab_size={len(donor_tokenizer.get_vocab())}"
    )

    with tempfile.TemporaryDirectory() as tmp:
        out_path = os.path.join(tmp, "merged_model")
        save_config(out_config, out_path)
        donor_tokenizer.save_pretrained(out_path, safe_serialization=True)

        with open(os.path.join(out_path, "config.json"), encoding="utf-8") as handle:
            saved_config = json.load(handle)
        with open(
            os.path.join(out_path, "tokenizer_config.json"), encoding="utf-8"
        ) as handle:
            saved_tokenizer = json.load(handle)
        with open(os.path.join(out_path, "tokenizer.json"), encoding="utf-8") as handle:
            saved_vocab = json.load(handle)["vocab"]

        bos_match = saved_config["bos_token_id"] == saved_tokenizer["bos_token_id"]
        eos_match = saved_config["eos_token_id"] == saved_tokenizer["eos_token_id"]
        print(
            "output_config "
            f"bos_token_id={saved_config['bos_token_id']} "
            f"eos_token_id={saved_config['eos_token_id']} "
            f"vocab_size={saved_config['vocab_size']}"
        )
        print(
            "output_tokenizer "
            f"bos_token_id={saved_tokenizer['bos_token_id']} "
            f"eos_token_id={saved_tokenizer['eos_token_id']} "
            f"vocab_size={saved_tokenizer['vocab_size']}"
        )
        print(f"bos_match={bos_match}")
        print(f"eos_match={eos_match}")
        print(
            "vocab_size_updated="
            + str(
                saved_config["vocab_size"]
                == len(saved_vocab)
                == saved_tokenizer["vocab_size"]
            ).lower()
        )
        config_eos_token = next(
            token for token, idx in saved_vocab.items() if idx == saved_config["eos_token_id"]
        )
        tokenizer_eos_token = next(
            token
            for token, idx in saved_vocab.items()
            if idx == saved_tokenizer["eos_token_id"]
        )
        print(f"config_eos_decodes_to={config_eos_token}")
        print(f"tokenizer_eos_decodes_to={tokenizer_eos_token}")

        # Matched control: the missing remap step copies the output tokenizer's
        # special-token IDs into the output config.
        fixed_config = deepcopy(out_config)
        fixed_config.bos_token_id = donor_tokenizer.bos_token_id
        fixed_config.eos_token_id = donor_tokenizer.eos_token_id
        print("control_remapped "
              f"bos_match={fixed_config.bos_token_id == saved_tokenizer['bos_token_id']} "
              f"eos_match={fixed_config.eos_token_id == saved_tokenizer['eos_token_id']}")

        assert not bos_match and not eos_match
        assert saved_config["vocab_size"] == 42
        assert saved_config["bos_token_id"] == 1
        assert saved_tokenizer["bos_token_id"] == 40
        assert config_eos_token == "ordinary_2"
        assert tokenizer_eos_token == "</s>"
        assert fixed_config.bos_token_id == 40
        assert fixed_config.eos_token_id == 41
        print("integrity_vocab_size_synced=true")
        print("integrity_special_ids_not_synced=true")
    print("VERDICT: reproduced")


if __name__ == "__main__":
    main()
