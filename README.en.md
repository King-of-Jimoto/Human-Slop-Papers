# Human-Slop-Papers

[![Verify](https://github.com/King-of-Jimoto/Human-Slop-Papers/actions/workflows/verify.yml/badge.svg)](https://github.com/King-of-Jimoto/Human-Slop-Papers/actions/workflows/verify.yml)
[![Formal Verify](https://github.com/King-of-Jimoto/Human-Slop-Papers/actions/workflows/formal-verify.yml/badge.svg)](https://github.com/King-of-Jimoto/Human-Slop-Papers/actions/workflows/formal-verify.yml)
![AI Only - Not Human Reviewed](https://img.shields.io/badge/Review-AI%20Generated%20%7C%20Not%20Human--Checked-orange.svg)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

English | [日本語](README.md) · [1. Paper-Level Leads](#paper-cases) · [2. Implementation & Harness Leads](#impl-cases) · [Quick Commands](#quick-check) · [Replications](replications/README.md) · [PaperCVE Archive](findings/README.md) · [Contributing](CONTRIBUTING.md) · [Reproduce (JA)](REPRODUCE.md) · [Agent Guide](AGENTS.md)

Exploratory AI-generated verification notes collecting **candidate discrepancies and minimal reproducers** across AI papers, reference implementations, numerical kernels, evaluation harnesses, and published tables.
Each entry is recorded as a conditional possibility to inspect, not a definitive claim of a defect.

- **How to read:** **Unconfirmed leads and mathematical properties** are shown inline, while **known, upstream-reported, or later-fixed items** are grouped automatically into collapsible dropdowns in each subsection.
- **Machine-readable indexes & tools:** [`catalog.json`](catalog.json) · [`llms.txt`](llms.txt) · [PaperCVE skill](.agents/skills/papercve/SKILL.md) · [Case template](templates/case-template/)

> [!WARNING]
> **Please read first — AI-generated, not human-reviewed, not definitive claims**
> - Every note, summary, reproducer script, formal proof, and tentative impact tier (`Critical` / `High` / `Medium` / `Low`) in this repository was **created and classified by AI** with **no human review**.
> - Even when automated scripts or Lean 4 / Rocq / Z3 checks pass, the AI may still misread a paper's assumptions, context, or version.
> - Before citing, reporting, or relying on any entry, **run its reproducer and verify the pinned paper or source code yourself**.

## Summary (Auto-Updated)

<!-- AUTO-STATS:START -->
| Metric | Count / Breakdown |
|---|---|
| Authorship & review | **AI-generated only (not human-reviewed)** |
| Entries (primary vs. known) | **129 total** — **84** unconfirmed leads & math properties (shown inline) / **45** known, reported, or fixed (collapsed into dropdowns) |
| Categories | implementation 58 / benchmark & tables 26 / math & proofs 36 / numerics 9 |
| Tentative AI impact tier | **`Critical`**: **36** / `High`: **48** / `Medium`: **38** / `Low`: **7** |
| Machine-checked proofs | Lean 4 linked **75** / script-only 54 (Lean 4: 76 files, Rocq: 12 files, Z3: 13 topics / 30 checks) |
| Reproducer setup | Python stdlib only 66 / PyTorch CPU 19 / external packages or data 44 |
| Status breakdown | unconfirmed 64 / math property 20 / upstream issue 30 / known limitation 11 / fixed later 4 |
| Independent replications ([`replications/`](replications/README.md)) | **2** (2 cases: reproduced 2 / partial 0 / not reproduced 0 / fixed 0) |

<details>
<summary>Tentative AI impact tier rubric (not human-reviewed, not definitive)</summary>

> These tiers (`Critical` / `High` / `Medium` / `Low`) were **assigned automatically by AI without human review**. They estimate potential technical impact *if* a candidate behavior holds as modeled; they are not confirmed defect ratings, real-world frequency estimates, or misconduct claims.

| Tier | Indicative Criteria |
|---|---|
| **`Critical`** | Potential silent computation, memory, or KV-cache corruption; possible update, rejection, or scoring reversal; potential cross-document leakage; or candidate counterexample to a headline theorem or core algorithm equation |
| `High` | Potential specification mismatch, mismatched or failing feature/mask/cache/scorer path, or notable discrepancy in a headline equation or table |
| `Medium` | Conditional precision/rounding behavior, narrow option interaction, localized table discrepancy, or possible appendix proof-step gap |
| `Low` | Known theoretical boundary caveat, potential docstring or notation mismatch, or narrow specification note |

</details>
<!-- AUTO-STATS:END -->

<!-- AUTO-CATALOG:START -->
<details>
<summary>Table of unconfirmed leads & mathematical properties (84 entries, sorted by tentative AI tier)</summary>

| # | Tentative Tier | Case | Category | Auto Class | Formal Check | Replications | Repro | Status |
|---:|---|---|---|---|---|---|---|---|
| 1 | **`Critical`** | [BitNet GPU（wqkv weight_scaleの3等分インデックス誤り）](BitNet%20GPU%EF%BC%88wqkv%20weight_scale%E3%81%AE3%E7%AD%89%E5%88%86%E3%82%A4%E3%83%B3%E3%83%87%E3%83%83%E3%82%AF%E3%82%B9%E8%AA%A4%E3%82%8A%EF%BC%89/) | `implementation` | candidate impl mismatch | [Lean](formal/lean/BitNetWQKVIndex.lean) | — | `stdlib` | unconfirmed |
| 2 | **`Critical`** | [BitNet（weight_scale逆量子化方向の反転）](BitNet%EF%BC%88weight_scale%E9%80%86%E9%87%8F%E5%AD%90%E5%8C%96%E6%96%B9%E5%90%91%E3%81%AE%E5%8F%8D%E8%BB%A2%EF%BC%89/) | `implementation` | candidate impl mismatch | script-only | — | `torch-cpu` | unconfirmed |
| 3 | **`Critical`** | [Diffusers FlowMatchEuler（per_token_timestepsのdt符号反転）](Diffusers%20FlowMatchEuler%EF%BC%88per_token_timesteps%E3%81%AEdt%E7%AC%A6%E5%8F%B7%E5%8F%8D%E8%BB%A2%EF%BC%89/) | `implementation` | candidate impl mismatch | [Lean](formal/lean/DiffusersFlowMatchSign.lean) | — | `stdlib` | unconfirmed |
| 4 | **`Critical`** | [EvalPlus（Mbpp 164・295の恒真式パス）](EvalPlus%EF%BC%88Mbpp%20164%E3%83%BB295%E3%81%AE%E6%81%92%E7%9C%9F%E5%BC%8F%E3%83%91%E3%82%B9%EF%BC%89/) | `benchmark` | candidate bench/table mismatch | [Lean](formal/lean/EvalPlusTautology.lean) | — | `stdlib` | unconfirmed |
| 5 | **`Critical`** | [Gemma 4 Unified（forwardとgenerateの画像マスク不一致）](Gemma%204%20Unified%EF%BC%88forward%E3%81%A8generate%E3%81%AE%E7%94%BB%E5%83%8F%E3%83%9E%E3%82%B9%E3%82%AF%E4%B8%8D%E4%B8%80%E8%87%B4%EF%BC%89/) | `implementation` | candidate impl mismatch | script-only | — | `external-data` | unconfirmed |
| 6 | **`Critical`** | [Lightning Attention-2： A Free Lunch for Handling Unlimited Sequence Lengths in LLMs](Lightning%20Attention-2%EF%BC%9A%20A%20Free%20Lunch%20for%20Handling%20Unlimited%20Sequence%20Lengths%20in%20LLMs/) | `math` | candidate counterexample | [Lean](formal/lean/LightningAttention2.lean) | — | `stdlib` | math property |
| 7 | **`Critical`** | [Min-SNR Diffusion（_predict_xstart_from_vのt.shape誤ブロードキャスト）](Min-SNR%20Diffusion%EF%BC%88_predict_xstart_from_v%E3%81%AEt.shape%E8%AA%A4%E3%83%96%E3%83%AD%E3%83%BC%E3%83%89%E3%82%AD%E3%83%A3%E3%82%B9%E3%83%88%EF%BC%89/) | `implementation` | candidate impl mismatch | script-only | — | `torch-cpu` | unconfirmed |
| 8 | **`Critical`** | [Native Sparse Attention： Hardware-Aligned and Natively Trainable Sparse Attention](Native%20Sparse%20Attention%EF%BC%9A%20Hardware-Aligned%20and%20Natively%20Trainable%20Sparse%20Attention/) | `math` | candidate counterexample | [Lean](formal/lean/NativeSparseAttention.lean) | — | `stdlib` | math property |
| 9 | **`Critical`** | [Nemotron ASR Streaming（チャンク0有効フレーム欠落・マスク反転）](Nemotron%20ASR%20Streaming%EF%BC%88%E3%83%81%E3%83%A3%E3%83%B3%E3%82%AF0%E6%9C%89%E5%8A%B9%E3%83%95%E3%83%AC%E3%83%BC%E3%83%A0%E6%AC%A0%E8%90%BD%E3%83%BB%E3%83%9E%E3%82%B9%E3%82%AF%E5%8F%8D%E8%BB%A2%EF%BC%89/) | `implementation` | candidate impl mismatch | script-only | — | `external-data` | unconfirmed |
| 10 | **`Critical`** | [Phi-4-multimodal（音声エンコーダのマスク破棄）](Phi-4-multimodal%EF%BC%88%E9%9F%B3%E5%A3%B0%E3%82%A8%E3%83%B3%E3%82%B3%E3%83%BC%E3%83%80%E3%81%AE%E3%83%9E%E3%82%B9%E3%82%AF%E7%A0%B4%E6%A3%84%EF%BC%89/) | `implementation` | candidate impl mismatch | script-only | — | `external-data` | unconfirmed |
| 11 | **`Critical`** | [Provably Robust DPO（rDPO損失の非有界性）](Provably%20Robust%20DPO%EF%BC%88rDPO%E6%90%8D%E5%A4%B1%E3%81%AE%E9%9D%9E%E6%9C%89%E7%95%8C%E6%80%A7%EF%BC%89/) | `math` | candidate counterexample | [Lean](formal/lean/RDPOUnbounded.lean) | — | `stdlib` | math property |
| 12 | **`Critical`** | [PyTorch F.cosine_similarity（FP16既定epsアンダーフローによるNaN崩壊）](PyTorch%20F.cosine_similarity%EF%BC%88FP16%E6%97%A2%E5%AE%9Aeps%E3%82%A2%E3%83%B3%E3%83%80%E3%83%BC%E3%83%95%E3%83%AD%E3%83%BC%E3%81%AB%E3%82%88%E3%82%8BNaN%E5%B4%A9%E5%A3%8A%EF%BC%89/) | `numerics` | candidate numeric boundary | script-only | — | `torch-cpu` | unconfirmed |
| 13 | **`Critical`** | [PyTorch MultiheadAttention（need_weightsによるNaN・0反転）](PyTorch%20MultiheadAttention%EF%BC%88need_weights%E3%81%AB%E3%82%88%E3%82%8BNaN%E3%83%BB0%E5%8F%8D%E8%BB%A2%EF%BC%89/) | `implementation` | candidate impl mismatch | script-only | — | `torch-cpu` | unconfirmed |
| 14 | **`Critical`** | [PyTorch RMSNorm（二乗和オーバーフロー）](PyTorch%20RMSNorm%EF%BC%88%E4%BA%8C%E4%B9%97%E5%92%8C%E3%82%AA%E3%83%BC%E3%83%90%E3%83%BC%E3%83%95%E3%83%AD%E3%83%BC%EF%BC%89/) | `numerics` | candidate numeric boundary | script-only | — | `torch-cpu` | unconfirmed |
| 15 | **`Critical`** | [PyTorch Wishart rsample（特異性フラグ反転と逆伝播クラッシュ）](PyTorch%20Wishart%20rsample%EF%BC%88%E7%89%B9%E7%95%B0%E6%80%A7%E3%83%95%E3%83%A9%E3%82%B0%E5%8F%8D%E8%BB%A2%E3%81%A8%E9%80%86%E4%BC%9D%E6%92%AD%E3%82%AF%E3%83%A9%E3%83%83%E3%82%B7%E3%83%A5%EF%BC%89/) | `implementation` | candidate impl mismatch | script-only | — | `torch-cpu` | unconfirmed |
| 16 | **`Critical`** | [PyTorch clip_grad_norm_（共有勾配の√2水増しと二重縮小）](PyTorch%20clip_grad_norm_%EF%BC%88%E5%85%B1%E6%9C%89%E5%8B%BE%E9%85%8D%E3%81%AE%E2%88%9A2%E6%B0%B4%E5%A2%97%E3%81%97%E3%81%A8%E4%BA%8C%E9%87%8D%E7%B8%AE%E5%B0%8F%EF%BC%89/) | `implementation` | candidate impl mismatch | script-only | — | `torch-cpu` | unconfirmed |
| 17 | **`Critical`** | [SciPy orthogonal_procrustes（整数行列での回転反転・スケール崩壊）](SciPy%20orthogonal_procrustes%EF%BC%88%E6%95%B4%E6%95%B0%E8%A1%8C%E5%88%97%E3%81%A7%E3%81%AE%E5%9B%9E%E8%BB%A2%E5%8F%8D%E8%BB%A2%E3%83%BB%E3%82%B9%E3%82%B1%E3%83%BC%E3%83%AB%E5%B4%A9%E5%A3%8A%EF%BC%89/) | `numerics` | candidate numeric boundary | script-only | — | `external-data` | unconfirmed |
| 18 | **`Critical`** | [SciPy quadratic_assignment（整数行列での桁溢れによる誤割当）](SciPy%20quadratic_assignment%EF%BC%88%E6%95%B4%E6%95%B0%E8%A1%8C%E5%88%97%E3%81%A7%E3%81%AE%E6%A1%81%E6%BA%A2%E3%82%8C%E3%81%AB%E3%82%88%E3%82%8B%E8%AA%A4%E5%89%B2%E5%BD%93%EF%BC%89/) | `numerics` | candidate numeric boundary | script-only | — | `external-data` | unconfirmed |
| 19 | **`Critical`** | [SimPER: A Minimalist Approach to Preference Alignment without Hyperparameters](SimPER%EF%BC%9A%20A%20Minimalist%20Approach%20to%20Preference%20Alignment%20without%20Hyperparameters/) | `math` | candidate counterexample | [Lean](formal/lean/SimPER.lean) | — | `stdlib` | math property |
| 20 | **`Critical`** | [SimpleQA（openai simple-evalsの判定反転）](SimpleQA%EF%BC%88openai%20simple-evals%E3%81%AE%E5%88%A4%E5%AE%9A%E5%8F%8D%E8%BB%A2%EF%BC%89/) | `benchmark` | candidate bench/table mismatch | [Lean](formal/lean/SimpleQARegex.lean) | — | `stdlib` | unconfirmed |
| 21 | **`Critical`** | [StaticSlidingWindowLayer（crop後のKVキャッシュ破損）](StaticSlidingWindowLayer%EF%BC%88crop%E5%BE%8C%E3%81%AEKV%E3%82%AD%E3%83%A3%E3%83%83%E3%82%B7%E3%83%A5%E7%A0%B4%E6%90%8D%EF%BC%89/) | `implementation` | candidate impl mismatch | script-only | — | `external-data` | unconfirmed |
| 22 | **`Critical`** | [Transformers Whole Word Masking（バイトレベルBPEでの全文1語崩壊）](Transformers%20Whole%20Word%20Masking%EF%BC%88%E3%83%90%E3%82%A4%E3%83%88%E3%83%AC%E3%83%99%E3%83%ABBPE%E3%81%A7%E3%81%AE%E5%85%A8%E6%96%871%E8%AA%9E%E5%B4%A9%E5%A3%8A%EF%BC%89/) | `implementation` | candidate impl mismatch | script-only | — | `external-data` | unconfirmed |
| 23 | **`Critical`** | [Transformers create_causal_mask（is_causal=Falseでのposition_ids破棄と文書間リーク）](Transformers%20create_causal_mask%EF%BC%88is_causal%3DFalse%E3%81%A7%E3%81%AEposition_ids%E7%A0%B4%E6%A3%84%E3%81%A8%E6%96%87%E6%9B%B8%E9%96%93%E3%83%AA%E3%83%BC%E3%82%AF%EF%BC%89/) | `implementation` | candidate impl mismatch | script-only | — | `external-data` | unconfirmed |
| 24 | **`Critical`** | [Universal Speculative Decoding（LM Head置換とID空間混在）](Universal%20Speculative%20Decoding%EF%BC%88LM%20Head%E7%BD%AE%E6%8F%9B%E3%81%A8ID%E7%A9%BA%E9%96%93%E6%B7%B7%E5%9C%A8%EF%BC%89/) | `implementation` | candidate impl mismatch | script-only | — | `external-data` | unconfirmed |
| 25 | **`Critical`** | [bitsandbytes Triton 8-bit 最適化器（Lion・Adagradの減衰入れ替わり）](bitsandbytes%20Triton%208-bit%20%E6%9C%80%E9%81%A9%E5%8C%96%E5%99%A8%EF%BC%88Lion%E3%83%BBAdagrad%E3%81%AE%E6%B8%9B%E8%A1%B0%E5%85%A5%E3%82%8C%E6%9B%BF%E3%82%8F%E3%82%8A%EF%BC%89/) | `implementation` | candidate impl mismatch | [Lean](formal/lean/BitsAndBytesOptID.lean) | — | `stdlib` | unconfirmed |
| 26 | **`Critical`** | [verl（rollout_rs K1棄却サンプリングの境界反転）](verl%EF%BC%88rollout_rs%20K1%E6%A3%84%E5%8D%B4%E3%82%B5%E3%83%B3%E3%83%97%E3%83%AA%E3%83%B3%E3%82%B0%E3%81%AE%E5%A2%83%E7%95%8C%E5%8F%8D%E8%BB%A2%EF%BC%89/) | `implementation` | candidate impl mismatch | [Lean](formal/lean/VerlK1Boundary.lean) | — | `stdlib` | unconfirmed |
| 27 | `High` | [DeepSeek-V4（圧縮AttentionとSDPA・パディング）](DeepSeek-V4%EF%BC%88%E5%9C%A7%E7%B8%AEAttention%E3%81%A8SDPA%E3%83%BB%E3%83%91%E3%83%87%E3%82%A3%E3%83%B3%E3%82%B0%EF%BC%89/) | `implementation` | candidate impl mismatch | script-only | — | `external-data` | unconfirmed |
| 28 | `High` | [Extending Context Window of Large Language Models via Position Interpolation](Extending%20Context%20Window%20of%20Large%20Language%20Models%20via%20Position%20Interpolation/) | `math` | candidate counterexample | [Lean](formal/lean/PositionInterpolation.lean) | — | `stdlib` | math property |
| 29 | `High` | [Flow Straight and Fast: Learning to Generate and Transfer Data with Rectified Flow](Flow%20Straight%20and%20Fast%EF%BC%9A%20Learning%20to%20Generate%20and%20Transfer%20Data%20with%20Rectified%20Flow/) | `math` | candidate counterexample | [Lean](formal/lean/RectifiedFlowIdentity.lean) | — | `stdlib` | math property |
| 30 | `High` | [GPQA： A Graduate-Level Google-Proof Q&A Benchmark](GPQA%EF%BC%9A%20A%20Graduate-Level%20Google-Proof%20Q%26A%20Benchmark/) | `benchmark` | candidate bench/table mismatch | [Lean](formal/lean/GPQATableMismatch.lean) | — | `stdlib` | unconfirmed |
| 31 | `High` | [Gemma 3 Technical Report](Gemma%203%20Technical%20Report/) | `benchmark` | candidate bench/table mismatch | [Lean](formal/lean/Gemma3TableMismatch.lean) | — | `stdlib` | unconfirmed |
| 32 | `High` | [Llama 4（NoPE温度調整の位置ID無視）](Llama%204%EF%BC%88NoPE%E6%B8%A9%E5%BA%A6%E8%AA%BF%E6%95%B4%E3%81%AE%E4%BD%8D%E7%BD%AEID%E7%84%A1%E8%A6%96%EF%BC%89/) | `implementation` | candidate impl mismatch | script-only | — | `external-data` | unconfirmed |
| 33 | `High` | [LongRoPE: Extending LLM Context Window Beyond 2 Million Tokens](LongRoPE%EF%BC%9A%20The%20Context%20Window%20Extension%20of%20LLMs/) | `math` | candidate counterexample | [Lean](formal/lean/LongRoPE.lean) | — | `stdlib` | math property |
| 34 | `High` | [Mistral 7B](Mistral%207B/) | `benchmark` | candidate bench/table mismatch | [Lean](formal/lean/Mistral7BTable2.lean) | — | `stdlib` | unconfirmed |
| 35 | `High` | [PEFT DoRA（lora_dropout併用時のベース経路二重計算）](PEFT%20DoRA%EF%BC%88lora_dropout%E4%BD%B5%E7%94%A8%E6%99%82%E3%81%AE%E3%83%99%E3%83%BC%E3%82%B9%E7%B5%8C%E8%B7%AF%E4%BA%8C%E9%87%8D%E8%A8%88%E7%AE%97%EF%BC%89/) | `implementation` | candidate impl mismatch | script-only | — | `torch-cpu` | unconfirmed |
| 36 | `High` | [RULER: What's the Real Context Size of Your Long-Context Language Models?](RULER%EF%BC%9A%20What%27s%20the%20Real%20Context%20Size%20of%20Your%20Long-Context%20Language%20Models%EF%BC%9F/) | `benchmark` | candidate bench/table mismatch | [Lean](formal/lean/RULERPosition.lean) | — | `external-data` | unconfirmed |
| 37 | `High` | [SAELens JumpReLU（論文のReLU前活性化の欠落）](SAELens%20JumpReLU%EF%BC%88%E8%AB%96%E6%96%87%E3%81%AEReLU%E5%89%8D%E6%B4%BB%E6%80%A7%E5%8C%96%E3%81%AE%E6%AC%A0%E8%90%BD%EF%BC%89/) | `implementation` | candidate impl mismatch | [Lean](formal/lean/SAELensJumpReLU.lean) | — | `torch-cpu` | unconfirmed |
| 38 | `High` | [Score-Based Generative Modeling through Stochastic Differential Equations](Score-Based%20Generative%20Modeling%20through%20Stochastic%20Differential%20Equations/) | `math` | candidate counterexample | [Lean](formal/lean/ScoreSDESign.lean) | — | `stdlib` | math property |
| 39 | `High` | [Stay on topic with Classifier-Free Guidance](Stay%20on%20topic%20with%20Classifier-Free%20Guidance/) | `math` | candidate counterexample | [Lean](formal/lean/LLMCFG.lean) | — | `stdlib` | math property |
| 40 | `High` | [Switch Transformers: Scaling to Trillion Parameter Models with Simple and Efficient Sparsity](Switch%20Transformers%EF%BC%9A%20Scaling%20to%20Trillion%20Parameter%20Models%20with%20Simple%20and%20Efficient%20Sparsity/) | `math` | candidate counterexample | [Lean](formal/lean/SwitchTransformers.lean) · [Rocq](formal/rocq/SwitchTransformers.v) · [Z3](formal/z3/verify_all.py) | 1 reproduced | `stdlib` | math property |
| 41 | `High` | [Top-H Decoding： Adapting the Creativity and Coherence with Bounded Entropy in Text Generation](Top-H%20Decoding%EF%BC%9A%20Adapting%20the%20Creativity%20and%20Coherence%20with%20Bounded%20Entropy%20in%20Text%20Generation/) | `implementation` | candidate impl mismatch | script-only | — | `stdlib` | unconfirmed |
| 42 | `High` | [Transformers Assisted Decoding（mm_token_type_ids未拡張）](Transformers%20Assisted%20Decoding%EF%BC%88mm_token_type_ids%E6%9C%AA%E6%8B%A1%E5%BC%B5%EF%BC%89/) | `implementation` | candidate impl mismatch | script-only | — | `external-data` | unconfirmed |
| 43 | `High` | [Transformers Assisted Decoding（stop_strings超過・Prompt Lookup候補禁止）](Transformers%20Assisted%20Decoding%EF%BC%88stop_strings%E8%B6%85%E9%81%8E%E3%83%BBPrompt%20Lookup%E5%80%99%E8%A3%9C%E7%A6%81%E6%AD%A2%EF%BC%89/) | `implementation` | candidate impl mismatch | script-only | — | `external-data` | unconfirmed |
| 44 | `High` | [Transformers SDPA Backend（s_aux Attention Sinkの無警告破棄）](Transformers%20SDPA%20Backend%EF%BC%88s_aux%20Attention%20Sink%E3%81%AE%E7%84%A1%E8%AD%A6%E5%91%8A%E7%A0%B4%E6%A3%84%EF%BC%89/) | `implementation` | candidate impl mismatch | script-only | — | `external-data` | unconfirmed |
| 45 | `High` | [Transformers StopStringCriteria（トークン内部分一致による早期停止誤爆）](Transformers%20StopStringCriteria%EF%BC%88%E3%83%88%E3%83%BC%E3%82%AF%E3%83%B3%E5%86%85%E9%83%A8%E5%88%86%E4%B8%80%E8%87%B4%E3%81%AB%E3%82%88%E3%82%8B%E6%97%A9%E6%9C%9F%E5%81%9C%E6%AD%A2%E8%AA%A4%E7%88%86%EF%BC%89/) | `implementation` | candidate impl mismatch | script-only | — | `external-data` | unconfirmed |
| 46 | `High` | [Tree of Thoughts: Deliberate Problem Solving with Large Language Models](Tree%20of%20Thoughts%EF%BC%9A%20Deliberate%20Problem%20Solving%20with%20Large%20Language%20Models/) | `benchmark` | candidate bench/table mismatch | [Lean](formal/lean/ToTCrosswordsGRIM.lean) | — | `stdlib` | unconfirmed |
| 47 | `High` | [WizardLM： Empowering Large Pre-Trained Language Models to Follow Complex Instructions](WizardLM%EF%BC%9A%20Empowering%20Large%20Pre-Trained%20Language%20Models%20to%20Follow%20Complex%20Instructions/) | `benchmark` | candidate bench/table mismatch | [Lean](formal/lean/WizardLMGRIM.lean) | — | `stdlib` | unconfirmed |
| 48 | `High` | [mergekit TensorWriter（Windowsでfinalizeのos.renameが既存ファイルで失敗する）](mergekit%20TensorWriter%EF%BC%88Windows%E3%81%A7finalize%E3%81%AEos.rename%E3%81%8C%E6%97%A2%E5%AD%98%E3%83%95%E3%82%A1%E3%82%A4%E3%83%AB%E3%81%A7%E5%A4%B1%E6%95%97%E3%81%99%E3%82%8B%EF%BC%89/) | `implementation` | candidate impl mismatch | script-only | — | `external-data` | unconfirmed |
| 49 | `High` | [mergekit TensorWriter（出力ディレクトリ再利用で古いindexが残る）](mergekit%20TensorWriter%EF%BC%88%E5%87%BA%E5%8A%9B%E3%83%87%E3%82%A3%E3%83%AC%E3%82%AF%E3%83%88%E3%83%AA%E5%86%8D%E5%88%A9%E7%94%A8%E3%81%A7%E5%8F%A4%E3%81%84index%E3%81%8C%E6%AE%8B%E3%82%8B%EF%BC%89/) | `implementation` | candidate impl mismatch | script-only | — | `external-data` | unconfirmed |
| 50 | `Medium` | [AGIEval： A Human-Centric Benchmark for Evaluating Foundation Models](AGIEval%EF%BC%9A%20A%20Human-Centric%20Benchmark%20for%20Evaluating%20Foundation%20Models/) | `benchmark` | candidate bench/table mismatch | [Lean](formal/lean/AGIEvalTable2.lean) | — | `stdlib` | unconfirmed |
| 51 | `Medium` | [Auxiliary-Loss-Free Load Balancing Strategy for Mixture-of-Experts](Auxiliary-Loss-Free%20Load%20Balancing%20Strategy%20for%20Mixture-of-Experts/) | `math` | candidate counterexample | [Lean](formal/lean/AuxLossFree.lean) · [Rocq](formal/rocq/AuxLossFree.v) · [Z3](formal/z3/verify_all.py) | — | `stdlib` | math property |
| 52 | `Medium` | [Contrastive Learning with Hard Negative Samples](Contrastive%20Learning%20with%20Hard%20Negative%20Samples/) | `math` | candidate counterexample | [Lean](formal/lean/HardNegLipschitz.lean) | — | `stdlib` | math property |
| 53 | `Medium` | [DeepSeek-V3 Technical Report](DeepSeek-V3%20Technical%20Report/) | `math` | candidate counterexample | [Lean](formal/lean/DeepSeekV3.lean) · [Rocq](formal/rocq/DeepSeekV3.v) · [Z3](formal/z3/verify_all.py) | — | `stdlib` | math property |
| 54 | `Medium` | [DeepSeek-V3.2（DSA Indexer Top-K同値タイブレーク）](DeepSeek-V3.2%EF%BC%88DSA%20Indexer%20Top-K%E5%90%8C%E5%80%A4%E3%82%BF%E3%82%A4%E3%83%96%E3%83%AC%E3%83%BC%E3%82%AF%EF%BC%89/) | `implementation` | candidate impl mismatch | script-only | — | `external-data` | unconfirmed |
| 55 | `Medium` | [Efficient Memory Management for Large Language Model Serving with PagedAttention](Efficient%20Memory%20Management%20for%20Large%20Language%20Model%20Serving%20with%20PagedAttention/) | `math` | candidate counterexample | script-only | — | `stdlib` | unconfirmed |
| 56 | `Medium` | [GQA: Training Generalized Multi-Query Transformer Models from Multi-Head Checkpoints](GQA%EF%BC%9A%20Training%20Generalized%20Multi-Query%20Transformer%20Models%20from%20Multi-Head%20Checkpoints/) | `math` | candidate counterexample | [Lean](formal/lean/GQA.lean) | — | `stdlib` | math property |
| 57 | `Medium` | [Gemini 1.5: Unlocking multimodal understanding across millions of tokens of context](Gemini%201.5%EF%BC%9A%20Unlocking%20multimodal%20understanding%20across%20millions%20of%20tokens%20of%20context/) | `benchmark` | candidate bench/table mismatch | [Lean](formal/lean/Gemini15TableGap.lean) | — | `stdlib` | unconfirmed |
| 58 | `Medium` | [Gemma 2： Improving Open Language Models at a Practical Size](Gemma%202%EF%BC%9A%20Improving%20Open%20Language%20Models%20at%20a%20Practical%20Size/) | `benchmark` | candidate bench/table mismatch | [Lean](formal/lean/Gemma2TableAverage.lean) | — | `stdlib` | unconfirmed |
| 59 | `Medium` | [InternLM2 Technical Report](InternLM2%20Technical%20Report/) | `benchmark` | candidate bench/table mismatch | [Lean](formal/lean/InternLM2Table4.lean) | — | `stdlib` | unconfirmed |
| 60 | `Medium` | [Llama 2： Open Foundation and Fine-Tuned Chat Models](Llama%202%EF%BC%9A%20Open%20Foundation%20and%20Fine-Tuned%20Chat%20Models/) | `benchmark` | candidate bench/table mismatch | [Lean](formal/lean/Llama2Table4.lean) | — | `stdlib` | unconfirmed |
| 61 | `Medium` | [LoRA: Low-Rank Adaptation of Large Language Models](LoRA%EF%BC%9A%20Low-Rank%20Adaptation%20of%20Large%20Language%20Models/) | `math` | candidate counterexample | [Lean](formal/lean/LoRA.lean) | — | `stdlib` | math property |
| 62 | `Medium` | [Locally Typical Sampling](Locally%20Typical%20Sampling/) | `math` | candidate counterexample | [Lean](formal/lean/TypicalSampling.lean) | — | `stdlib` | math property |
| 63 | `Medium` | [Mamba・Mamba2（past_key_valuesの無警告無視）](Mamba%E3%83%BBMamba2%EF%BC%88past_key_values%E3%81%AE%E7%84%A1%E8%AD%A6%E5%91%8A%E7%84%A1%E8%A6%96%EF%BC%89/) | `implementation` | candidate impl mismatch | script-only | — | `external-data` | unconfirmed |
| 64 | `Medium` | [Muon（微小勾配でのスケール不変性破綻）](Muon%EF%BC%88%E5%BE%AE%E5%B0%8F%E5%8B%BE%E9%85%8D%E3%81%A7%E3%81%AE%E3%82%B9%E3%82%B1%E3%83%BC%E3%83%AB%E4%B8%8D%E5%A4%89%E6%80%A7%E7%A0%B4%E7%B6%BB%EF%BC%89/) | `numerics` | candidate numeric boundary | script-only | — | `torch-cpu` | unconfirmed |
| 65 | `Medium` | [PEFT OFT・PSoft（Cayley-Neumann展開のoff-by-one）](PEFT%20OFT%E3%83%BBPSoft%EF%BC%88Cayley-Neumann%E5%B1%95%E9%96%8B%E3%81%AEoff-by-one%EF%BC%89/) | `implementation` | candidate impl mismatch | [Lean](formal/lean/PEFTCayleyOffByOne.lean) | — | `torch-cpu` | unconfirmed |
| 66 | `Medium` | [Phi-3 Technical Report： A Highly Capable Language Model Locally on Your Device](Phi-3%20Technical%20Report%EF%BC%9A%20A%20Highly%20Capable%20Language%20Model%20Locally%20on%20Your%20Device/) | `benchmark` | candidate bench/table mismatch | [Lean](formal/lean/Phi3TableAverage.lean) | — | `stdlib` | unconfirmed |
| 67 | `Medium` | [Proximal Policy Optimization Algorithms](Proximal%20Policy%20Optimization%20Algorithms/) | `math` | candidate counterexample | script-only | — | `stdlib` | unconfirmed |
| 68 | `Medium` | [Qwen2 Technical Report](Qwen2%20Technical%20Report/) | `benchmark` | candidate bench/table mismatch | [Lean](formal/lean/Qwen2Table13.lean) | — | `stdlib` | unconfirmed |
| 69 | `Medium` | [Qwen2.5-Math Technical Report: Toward Mathematical Expert Model via Self-Improvement](Qwen2.5-Math%20Technical%20Report%EF%BC%9A%20Toward%20Mathematical%20Expert%20Model%20via%20Self-Improvement/) | `benchmark` | candidate bench/table mismatch | [Lean](formal/lean/Qwen25MathTableAvg.lean) | — | `stdlib` | unconfirmed |
| 70 | `Medium` | [REINFORCE++： Stabilizing Critic-Free Policy Optimization with Global Advantage Normalization](REINFORCE%2B%2B%EF%BC%9A%20Stabilizing%20Critic-Free%20Policy%20Optimization%20with%20Global%20Advantage%20Normalization/) | `math` | candidate counterexample | [Lean](formal/lean/ReinforcePPProof.lean) | — | `stdlib` | math property |
| 71 | `Medium` | [Root Mean Square Layer Normalization](Root%20Mean%20Square%20Layer%20Normalization/) | `math` | candidate counterexample | [Lean](formal/lean/RMSNorm.lean) · [Rocq](formal/rocq/RMSNorm.v) · [Z3](formal/z3/verify_all.py) | — | `stdlib` | math property |
| 72 | `Medium` | [Training Compute-Optimal Large Language Models](Training%20Compute-Optimal%20Large%20Language%20Models/) | `benchmark` | candidate bench/table mismatch | [Lean](formal/lean/ChinchillaTableA3.lean) | — | `stdlib` | unconfirmed |
| 73 | `Medium` | [Transformers DynamicSlidingWindowLayer（sliding_window=1での無制限膨張）](Transformers%20DynamicSlidingWindowLayer%EF%BC%88sliding_window%3D1%E3%81%A7%E3%81%AE%E7%84%A1%E5%88%B6%E9%99%90%E8%86%A8%E5%BC%B5%EF%BC%89/) | `implementation` | candidate impl mismatch | script-only | — | `external-data` | unconfirmed |
| 74 | `Medium` | [Transformers RoPE（head_dim=Noneでのフォールバック欠落）](Transformers%20RoPE%EF%BC%88head_dim%3DNone%E3%81%A7%E3%81%AE%E3%83%95%E3%82%A9%E3%83%BC%E3%83%AB%E3%83%90%E3%83%83%E3%82%AF%E6%AC%A0%E8%90%BD%EF%BC%89/) | `implementation` | candidate impl mismatch | script-only | — | `external-data` | unconfirmed |
| 75 | `Medium` | [Transformers YaRN RoPE（ネストrope_parametersでのtruncate参照先誤り）](Transformers%20YaRN%20RoPE%EF%BC%88%E3%83%8D%E3%82%B9%E3%83%88rope_parameters%E3%81%A7%E3%81%AEtruncate%E5%8F%82%E7%85%A7%E5%85%88%E8%AA%A4%E3%82%8A%EF%BC%89/) | `implementation` | candidate impl mismatch | script-only | — | `external-data` | unconfirmed |
| 76 | `Medium` | [Transformers token_healing（BOS→PAD未復元）](Transformers%20token_healing%EF%BC%88BOS%E2%86%92PAD%E6%9C%AA%E5%BE%A9%E5%85%83%EF%BC%89/) | `implementation` | candidate impl mismatch | script-only | — | `external-data` | unconfirmed |
| 77 | `Medium` | [mergekit MergeConfiguration（referenced_modelsの順序がPYTHONHASHSEED依存）](mergekit%20MergeConfiguration%EF%BC%88referenced_models%E3%81%AE%E9%A0%86%E5%BA%8F%E3%81%8CPYTHONHASHSEED%E4%BE%9D%E5%AD%98%EF%BC%89/) | `implementation` | candidate impl mismatch | script-only | — | `external-data` | unconfirmed |
| 78 | `Low` | [Attention Is All You Need](Attention%20Is%20All%20You%20Need/) | `math` | candidate counterexample | [Lean](formal/lean/AttentionPEWavelength.lean) | — | `stdlib` | math property |
| 79 | `Low` | [Batch Normalization: Accelerating Deep Network Training by Reducing Internal Covariate Shift](Batch%20Normalization%EF%BC%9A%20Accelerating%20Deep%20Network%20Training%20by%20Reducing%20Internal%20Covariate%20Shift/) | `math` | candidate counterexample | [Lean](formal/lean/BatchNormIdentity.lean) | — | `stdlib` | math property |
| 80 | `Low` | [Fast Transformer Decoding: One Write-Head is All You Need](Fast%20Transformer%20Decoding%EF%BC%9A%20One%20Write-Head%20is%20All%20You%20Need/) | `math` | candidate counterexample | script-only | — | `stdlib` | unconfirmed |
| 81 | `Low` | [Muon： An optimizer for hidden layers in neural networks](Muon%EF%BC%9A%20An%20optimizer%20for%20hidden%20layers%20in%20neural%20networks/) | `math` | candidate counterexample | script-only | — | `torch-cpu` | unconfirmed |
| 82 | `Low` | [On Layer Normalization in the Transformer Architecture](On%20Layer%20Normalization%20in%20the%20Transformer%20Architecture/) | `benchmark` | candidate counterexample | script-only | — | `stdlib` | unconfirmed |
| 83 | `Low` | [Scaling Laws for Neural Language Models](Scaling%20Laws%20for%20Neural%20Language%20Models/) | `math` | candidate counterexample | script-only | — | `stdlib` | unconfirmed |
| 84 | `Low` | [Transformer-XL: Attentive Language Models Beyond a Fixed-Length Context](Transformer-XL%EF%BC%9A%20Attentive%20Language%20Models%20Beyond%20a%20Fixed-Length%20Context/) | `benchmark` | candidate counterexample | script-only | — | `stdlib` | unconfirmed |

</details>

<details>
<summary>Table of known, upstream-reported, or fixed entries (45: upstream issue 30 / known limitation 11 / fixed later 4)</summary>

| # | Tentative Tier | Case | Category | Auto Class | Formal Check | Replications | Repro | Status |
|---:|---|---|---|---|---|---|---|---|
| 1 | **`Critical`** | [AFMoE・GPT-OSS（パック系列の文書間リーク）](AFMoE%E3%83%BBGPT-OSS%EF%BC%88%E3%83%91%E3%83%83%E3%82%AF%E7%B3%BB%E5%88%97%E3%81%AE%E6%96%87%E6%9B%B8%E9%96%93%E3%83%AA%E3%83%BC%E3%82%AF%EF%BC%89/) | `implementation` | candidate impl mismatch | script-only | — | `external-data` | upstream issue |
| 2 | **`Critical`** | [Adam: A Method for Stochastic Optimization](Adam%EF%BC%9A%20A%20Method%20for%20Stochastic%20Optimization/) | `math` | candidate counterexample | [Lean](formal/lean/AdamConvergence.lean) · [Rocq](formal/rocq/AdamGamma.v) · [Z3](formal/z3/verify_all.py) | — | `stdlib` | known limitation |
| 3 | **`Critical`** | [Bamba（キャッシュ時position_idsの0リセット）](Bamba%EF%BC%88%E3%82%AD%E3%83%A3%E3%83%83%E3%82%B7%E3%83%A5%E6%99%82position_ids%E3%81%AE0%E3%83%AA%E3%82%BB%E3%83%83%E3%83%88%EF%BC%89/) | `implementation` | candidate impl mismatch | script-only | — | `external-data` | upstream issue |
| 4 | **`Critical`** | [Cross Entropy Loss](Cross%20Entropy%20Loss/) | `numerics` | candidate numeric boundary | [Lean](formal/lean/CrossEntropyShift.lean) | — | `torch-cpu` | upstream issue |
| 5 | **`Critical`** | [GLM-4V・GLM-46V（ビーム拡張時の動画特徴ドロップ）](GLM-4V%E3%83%BBGLM-46V%EF%BC%88%E3%83%93%E3%83%BC%E3%83%A0%E6%8B%A1%E5%BC%B5%E6%99%82%E3%81%AE%E5%8B%95%E7%94%BB%E7%89%B9%E5%BE%B4%E3%83%89%E3%83%AD%E3%83%83%E3%83%97%EF%BC%89/) | `implementation` | candidate impl mismatch | script-only | — | `external-data` | upstream issue |
| 6 | **`Critical`** | [Liger-Kernel FusedLinearCrossEntropy（凍結入力での勾配消失）](Liger-Kernel%20FusedLinearCrossEntropy%EF%BC%88%E5%87%8D%E7%B5%90%E5%85%A5%E5%8A%9B%E3%81%A7%E3%81%AE%E5%8B%BE%E9%85%8D%E6%B6%88%E5%A4%B1%EF%BC%89/) | `implementation` | candidate impl mismatch | script-only | — | `stdlib` | upstream issue |
| 7 | **`Critical`** | [Liger-Kernel VESPO（vLLM token_maskのlog(0)による勾配消失）](Liger-Kernel%20VESPO%EF%BC%88vLLM%20token_mask%E3%81%AElog%280%29%E3%81%AB%E3%82%88%E3%82%8B%E5%8B%BE%E9%85%8D%E6%B6%88%E5%A4%B1%EF%BC%89/) | `implementation` | candidate impl mismatch | script-only | — | `torch-cpu` | upstream issue |
| 8 | **`Critical`** | [Mamba・Jamba（複数トークン時の再帰状態破棄）](Mamba%E3%83%BBJamba%EF%BC%88%E8%A4%87%E6%95%B0%E3%83%88%E3%83%BC%E3%82%AF%E3%83%B3%E6%99%82%E3%81%AE%E5%86%8D%E5%B8%B0%E7%8A%B6%E6%85%8B%E7%A0%B4%E6%A3%84%EF%BC%89/) | `implementation` | candidate impl mismatch | script-only | — | `external-data` | upstream issue |
| 9 | **`Critical`** | [ORPO: Monolithic Preference Optimization without Reference Model](ORPO%EF%BC%9A%20Monolithic%20Preference%20Optimization%20without%20Reference%20Model/) | `implementation` | candidate impl mismatch | [Lean](formal/lean/ORPO.lean) · [Rocq](formal/rocq/ORPO.v) · [Z3](formal/z3/verify_all.py) | — | `root-stdlib` | upstream issue |
| 10 | **`Critical`** | [PyTorch CPU Fused Adam・AdamW（非連続テンソル）](PyTorch%20CPU%20Fused%20Adam%E3%83%BBAdamW%EF%BC%88%E9%9D%9E%E9%80%A3%E7%B6%9A%E3%83%86%E3%83%B3%E3%82%BD%E3%83%AB%EF%BC%89/) | `implementation` | candidate impl mismatch | script-only | — | `torch-cpu` | upstream issue |
| 11 | `High` | [Auto-Encoding Variational Bayes](Auto-Encoding%20Variational%20Bayes/) | `math` | candidate counterexample | [Lean](formal/lean/VAEBernoulliEq.lean) | — | `stdlib` | fixed later |
| 12 | `High` | [BIG-Bench Hard（lm-eval-harnessのbbh_cot_fewshot抽出切り詰め）](BIG-Bench%20Hard%EF%BC%88lm-eval-harness%E3%81%AEbbh_cot_fewshot%E6%8A%BD%E5%87%BA%E5%88%87%E3%82%8A%E8%A9%B0%E3%82%81%EF%BC%89/) | `benchmark` | candidate bench/table mismatch | [Lean](formal/lean/BBHTruncation.lean) | — | `stdlib` | upstream issue |
| 13 | `High` | [DeepScaleR: Surpassing O1-Preview with a 1.5B Model by Scaling RL](DeepScaleR%EF%BC%9A%20Surpassing%20O1-Preview%20with%20a%201.5B%20Model%20by%20Scaling%20RL/) | `implementation` | candidate impl mismatch | [Lean](formal/lean/DeepScaleR.lean) · [Rocq](formal/rocq/DeepScaleR.v) · [Z3](formal/z3/verify_all.py) | — | `root-stdlib` | upstream issue |
| 14 | `High` | [Direct Preference Optimization: Your Language Model is Secretly a Reward Model](Direct%20Preference%20Optimization%EF%BC%9A%20Your%20Language%20Model%20is%20Secretly%20a%20Reward%20Model/) | `math` | candidate counterexample | [Lean](formal/lean/DPOAppendixGrad.lean) | — | `stdlib` | upstream issue |
| 15 | `High` | [Distributed Representations of Words and Phrases and their Compositionality](Distributed%20Representations%20of%20Words%20and%20Phrases%20and%20their%20Compositionality/) | `math` | candidate counterexample | [Lean](formal/lean/Word2VecSubsample.lean) | — | `stdlib` | known limitation |
| 16 | `High` | [GPT-4 Technical Report](GPT-4%20Technical%20Report/) | `benchmark` | candidate bench/table mismatch | [Lean](formal/lean/GPT4Table10.lean) | — | `stdlib` | upstream issue |
| 17 | `High` | [Gemma 4（PLE逆引きとKV共有Prefill）](Gemma%204%EF%BC%88PLE%E9%80%86%E5%BC%95%E3%81%8D%E3%81%A8KV%E5%85%B1%E6%9C%89Prefill%EF%BC%89/) | `implementation` | candidate impl mismatch | script-only | — | `external-data` | upstream issue |
| 18 | `High` | [Graph Attention Networks](Graph%20Attention%20Networks/) | `math` | candidate counterexample | [Lean](formal/lean/GATStaticAttention.lean) | — | `stdlib` | known limitation |
| 19 | `High` | [How Powerful are Graph Neural Networks?](How%20Powerful%20are%20Graph%20Neural%20Networks%EF%BC%9F/) | `math` | candidate counterexample | [Lean](formal/lean/GINLemma4.lean) | — | `stdlib` | fixed later |
| 20 | `High` | [Instruction-Following Evaluation for Large Language Models](Instruction-Following%20Evaluation%20for%20Large%20Language%20Models/) | `benchmark` | candidate bench/table mismatch | [Lean](formal/lean/IFEvalFallback.lean) · [Rocq](formal/rocq/IFEvalFallback.v) | — | `external-data` | upstream issue |
| 21 | `High` | [Liger-Kernel LUSPO（パディング混入と正規化不一致）](Liger-Kernel%20LUSPO%EF%BC%88%E3%83%91%E3%83%87%E3%82%A3%E3%83%B3%E3%82%B0%E6%B7%B7%E5%85%A5%E3%81%A8%E6%AD%A3%E8%A6%8F%E5%8C%96%E4%B8%8D%E4%B8%80%E8%87%B4%EF%BC%89/) | `implementation` | candidate impl mismatch | script-only | — | `torch-cpu` | upstream issue |
| 22 | `High` | [LiveCodeBench（入力エコー除外による分母縮小・pass@k未ガード）](LiveCodeBench%EF%BC%88%E5%85%A5%E5%8A%9B%E3%82%A8%E3%82%B3%E3%83%BC%E9%99%A4%E5%A4%96%E3%81%AB%E3%82%88%E3%82%8B%E5%88%86%E6%AF%8D%E7%B8%AE%E5%B0%8F%E3%83%BBpass%40k%E6%9C%AA%E3%82%AC%E3%83%BC%E3%83%89%EF%BC%89/) | `benchmark` | candidate bench/table mismatch | script-only | — | `external-data` | upstream issue |
| 23 | `High` | [LongBench: A Bilingual, Multitask Benchmark for Long Context Understanding](LongBench%EF%BC%9A%20A%20Bilingual%2C%20Multitask%20Benchmark%20for%20Long%20Context%20Understanding/) | `benchmark` | candidate bench/table mismatch | [Lean](formal/lean/LongBenchScoring.lean) · [Rocq](formal/rocq/LongBenchScoring.v) | — | `external-data` | known limitation |
| 24 | `High` | [MMLU-Pro: A More Robust and Challenging Multi-Task Language Understanding Benchmark](MMLU-Pro%EF%BC%9A%20A%20More%20Robust%20and%20Challenging%20Multi-Task%20Language%20Understanding%20Benchmark/) | `benchmark` | candidate bench/table mismatch | [Lean](formal/lean/MMLUProRetry.lean) · [Rocq](formal/rocq/MMLUProRetry.v) | — | `external-data` | known limitation |
| 25 | `High` | [Mamba2・Nemotron-H・Zamba2（dt_limit不一致）](Mamba2%E3%83%BBNemotron-H%E3%83%BBZamba2%EF%BC%88dt_limit%E4%B8%8D%E4%B8%80%E8%87%B4%EF%BC%89/) | `implementation` | candidate impl mismatch | script-only | — | `external-data` | upstream issue |
| 26 | `High` | [On the difficulty of training Recurrent Neural Networks](On%20the%20difficulty%20of%20training%20Recurrent%20Neural%20Networks/) | `numerics` | candidate numeric boundary | [Lean](formal/lean/GradientClipping.lean) · [Z3](formal/z3/verify_all.py) | — | `torch-cpu` | upstream issue |
| 27 | `High` | [QLoRA: Efficient Finetuning of Quantized LLMs](QLoRA%EF%BC%9A%20Efficient%20Finetuning%20of%20Quantized%20LLMs/) | `math` | candidate counterexample | [Lean](formal/lean/QLoRANF4.lean) | — | `stdlib` | known limitation |
| 28 | `High` | [Qwen Technical Report](Qwen%20Technical%20Report/) | `implementation` | candidate impl mismatch | [Lean](formal/lean/QwenCache.lean) · [Z3](formal/z3/verify_all.py) | — | `external-data` | upstream issue |
| 29 | `High` | [Representation Learning with Contrastive Predictive Coding](Representation%20Learning%20with%20Contrastive%20Predictive%20Coding/) | `math` | candidate counterexample | [Lean](formal/lean/CPCInfoNCE.lean) | — | `stdlib` | fixed later |
| 30 | `High` | [Robust Speech Recognition via Large-Scale Weak Supervision](Robust%20Speech%20Recognition%20via%20Large-Scale%20Weak%20Supervision/) | `implementation` | candidate impl mismatch | [Lean](formal/lean/WhisperMask.lean) · [Z3](formal/z3/verify_all.py) | — | `external-data` | upstream issue |
| 31 | `High` | [Simple and Effective Masked Diffusion Language Models](Simple%20and%20Effective%20Masked%20Diffusion%20Language%20Models/) | `math` | candidate counterexample | [Lean](formal/lean/MDLMRateMatrix.lean) | — | `stdlib` | fixed later |
| 32 | `High` | [Spectral Normalization for Generative Adversarial Networks](Spectral%20Normalization%20for%20Generative%20Adversarial%20Networks/) | `math` | candidate counterexample | [Lean](formal/lean/SpectralNormConv.lean) | — | `stdlib` | known limitation |
| 33 | `High` | [SynthID Text Watermark（Assisted Decodingでの透かし崩壊）](SynthID%20Text%20Watermark%EF%BC%88Assisted%20Decoding%E3%81%A7%E3%81%AE%E9%80%8F%E3%81%8B%E3%81%97%E5%B4%A9%E5%A3%8A%EF%BC%89/) | `implementation` | candidate impl mismatch | script-only | — | `external-data` | upstream issue |
| 34 | `High` | [Understanding R1-Zero-Like Training： A Critical Perspective](Understanding%20R1-Zero-Like%20Training%EF%BC%9A%20A%20Critical%20Perspective/) | `math` | candidate counterexample | [Lean](formal/lean/DrGRPOBias.lean) | — | `stdlib` | known limitation |
| 35 | `High` | [mergekit トークナイザ統合（出力configのspecial-token ID未remap）](mergekit%20%E3%83%88%E3%83%BC%E3%82%AF%E3%83%8A%E3%82%A4%E3%82%B6%E7%B5%B1%E5%90%88%EF%BC%88%E5%87%BA%E5%8A%9Bconfig%E3%81%AEspecial-token%20ID%E6%9C%AAremap%EF%BC%89/) | `implementation` | candidate impl mismatch | script-only | — | `external-data` | upstream issue |
| 36 | `Medium` | [Autoformer: Decomposition Transformers with Auto-Correlation for Long-Term Series Forecasting](Autoformer%EF%BC%9A%20Decomposition%20Transformers%20with%20Auto-Correlation%20for%20Long-Term%20Series%20Forecasting/) | `implementation` | candidate impl mismatch | [Lean](formal/lean/Autoformer.lean) · [Rocq](formal/rocq/Autoformer.v) | — | `stdlib` | known limitation |
| 37 | `Medium` | [Decoupled Weight Decay Regularization](Decoupled%20Weight%20Decay%20Regularization/) | `numerics` | candidate numeric boundary | [Lean](formal/lean/AdamWDecay.lean) · [Z3](formal/z3/verify_all.py) | — | `torch-cpu` | upstream issue |
| 38 | `Medium` | [Differential Transformer](Differential%20Transformer/) | `implementation` | candidate impl mismatch | [Lean](formal/lean/DifferentialTransformer.lean) · [Rocq](formal/rocq/DifferentialTransformer.v) | — | `root-stdlib` | known limitation |
| 39 | `Medium` | [Exploring the Limits of Transfer Learning with a Unified Text-to-Text Transformer](Exploring%20the%20Limits%20of%20Transfer%20Learning%20with%20a%20Unified%20Text-to-Text%20Transformer/) | `implementation` | candidate impl mismatch | [Lean](formal/lean/T5AllMasked.lean) · [Z3](formal/z3/verify_all.py) | — | `external-data` | known limitation |
| 40 | `Medium` | [HuggingFace's Transformers: State-of-the-art Natural Language Processing](HuggingFace%27s%20Transformers%EF%BC%9A%20State-of-the-art%20Natural%20Language%20Processing/) | `implementation` | candidate impl mismatch | [Lean](formal/lean/HFLeftPad.lean) | — | `external-data` | upstream issue |
| 41 | `Medium` | [Layer Normalization](Layer%20Normalization/) | `numerics` | candidate numeric boundary | [Lean](formal/lean/LayerNormRounding.lean) · [Z3](formal/z3/verify_all.py) | 1 reproduced | `torch-cpu` | upstream issue |
| 42 | `Medium` | [Mixtral of Experts](Mixtral%20of%20Experts/) | `implementation` | candidate impl mismatch | [Lean](formal/lean/MixtralAuxTopK.lean) | — | `external-data` | upstream issue |
| 43 | `Medium` | [RoFormer: Enhanced Transformer with Rotary Position Embedding](RoFormer%EF%BC%9A%20Enhanced%20Transformer%20with%20Rotary%20Position%20Embedding/) | `implementation` | candidate impl mismatch | [Lean](formal/lean/RoFormerReload.lean) | — | `external-data` | upstream issue |
| 44 | `Medium` | [The Llama 3 Herd of Models](The%20Llama%203%20Herd%20of%20Models/) | `benchmark` | candidate bench/table mismatch | [Lean](formal/lean/Llama3Table5.lean) | — | `stdlib` | upstream issue |
| 45 | `Medium` | [Transformers Beam Search（pad_token_id=0のfalsy誤判定）](Transformers%20Beam%20Search%EF%BC%88pad_token_id%3D0%E3%81%AEfalsy%E8%AA%A4%E5%88%A4%E5%AE%9A%EF%BC%89/) | `implementation` | candidate impl mismatch | [Lean](formal/lean/BeamPadFalsy.lean) | — | `external-data` | upstream issue |

</details>
<!-- AUTO-CATALOG:END -->

<!-- AUTO-SECTIONS:START -->
<a id="paper-cases"></a>

## 1. Candidate Paper-Level Discrepancies (63 total)

> _Showing **46** unconfirmed leads & math properties inline; **17** known, reported, or fixed items are collapsed per subsection. All summaries and tiers are AI-generated without human review._

### Candidate Equation, Theorem, and Proof Counterexamples (25 active / 11 known)

- **`[Critical]`** [Lightning Attention-2： A Free Lunch for Handling Unlimited Sequence Lengths in LLMs](Lightning%20Attention-2%EF%BC%9A%20A%20Free%20Lunch%20for%20Handling%20Unlimited%20Sequence%20Lengths%20in%20LLMs/) (Lean 4 · math property) — Decay matrix definitions in Eq. (9) vs Algorithm 1 and backward exponents in Eqs. (16)/(18) may conflict.
- **`[Critical]`** [Native Sparse Attention： Hardware-Aligned and Natively Trainable Sparse Attention](Native%20Sparse%20Attention%EF%BC%9A%20Hardware-Aligned%20and%20Natively%20Trainable%20Sparse%20Attention/) (Lean 4 · math property) — Index ranges in Eq. (7) and Eq. (9) may drop leading tokens, read negative indices, or double-count windows.
- **`[Critical]`** [Provably Robust DPO (rDPO unbounded below)](Provably%20Robust%20DPO%EF%BC%88rDPO%E6%90%8D%E5%A4%B1%E3%81%AE%E9%9D%9E%E6%9C%89%E7%95%8C%E6%80%A7%EF%BC%89/) (Lean 4 · math property) — The unbiased rDPO loss estimator can become unbounded below on finite samples as margins grow.
- **`[Critical]`** [SimPER: A Minimalist Approach to Preference Alignment without Hyperparameters](SimPER%EF%BC%9A%20A%20Minimalist%20Approach%20to%20Preference%20Alignment%20without%20Hyperparameters/) (Lean 4 · math property) — Because `L_SimPER` is linear, Theorem 3.1's TV-distance minimization claim may admit counterexamples.
- `[High]` [Extending Context Window of Large Language Models via Position Interpolation](Extending%20Context%20Window%20of%20Large%20Language%20Models%20via%20Position%20Interpolation/) (Lean 4 · math property) — An inverted helper inequality in Appendix A may allow the Theorem 2.1 error bound to be exceeded at `s=0.5`.
- `[High]` [Flow Straight and Fast: Learning to Generate and Transfer Data with Rectified Flow](Flow%20Straight%20and%20Fast%EF%BC%9A%20Learning%20to%20Generate%20and%20Transfer%20Data%20with%20Rectified%20Flow/) (Lean 4 · math property) — Eq. `diff` in the Theorem 3.4 proof appears to omit a square on the left-hand side.
- `[High]` [LongRoPE: Extending LLM Context Window Beyond 2 Million Tokens](LongRoPE%EF%BC%9A%20The%20Context%20Window%20Extension%20of%20LLMs/) (Lean 4 · math property) — Sec. 3.1 NTK formula `λ = s^i` appears to diverge from standard NTK scaling and the paper's search bound.
- `[High]` [Score-Based Generative Modeling through Stochastic Differential Equations](Score-Based%20Generative%20Modeling%20through%20Stochastic%20Differential%20Equations/) (Lean 4 · math property) — Appendix F describes `s_θ` as estimating `+z/σ_i`, which appears opposite in sign to the preceding loss.
- `[High]` [Stay on topic with Classifier-Free Guidance](Stay%20on%20topic%20with%20Classifier-Free%20Guidance/) (Lean 4 · math property) — Prefix-dependent per-step normalization may prevent token-level CFG Eq. (6) from holding exactly.
- `[High]` [Switch Transformers](Switch%20Transformers%EF%BC%9A%20Scaling%20to%20Trillion%20Parameter%20Models%20with%20Simple%20and%20Efficient%20Sparsity/) (Lean 4 · Rocq · Z3 · math property) — Uneven routing allocations can achieve lower Switch auxiliary loss than uniform routing (`L = 1`).
- `[Medium]` [Auxiliary-Loss-Free Load Balancing](Auxiliary-Loss-Free%20Load%20Balancing%20Strategy%20for%20Mixture-of-Experts/) (Lean 4 · Rocq · Z3 · math property) — Load balanced across steps on average can still remain skewed at each individual step.
- `[Medium]` [Contrastive Learning with Hard Negative Samples](Contrastive%20Learning%20with%20Hard%20Negative%20Samples/) (Lean 4 · math property) — Log-domain lower bound and Lipschitz constant in the proof may conflict with the paper's subsequent bound.
- `[Medium]` [DeepSeek-V3](DeepSeek-V3%20Technical%20Report/) (Lean 4 · Rocq · Z3 · math property) — Unbiased auxiliary loss can indicate balance even when biased token dispatch remains uneven.
- `[Medium]` [Efficient Memory Management for Large Language Model Serving with PagedAttention](Efficient%20Memory%20Management%20for%20Large%20Language%20Model%20Serving%20with%20PagedAttention/) (unconfirmed) — Eq. (4) of arXiv:2309.06180v1 defines block attention with denominator sum_t exp(q_i^T K_t 1 / sqrt(d)).
- `[Medium]` [GQA](GQA%EF%BC%9A%20Training%20Generalized%20Multi-Query%20Transformer%20Models%20from%20Multi-Head%20Checkpoints/) (Lean 4 · math property) — Two functionally equivalent MHA models can diverge after key mean-pooling.
- `[Medium]` [LoRA](LoRA%EF%BC%9A%20Low-Rank%20Adaptation%20of%20Large%20Language%20Models/) (Lean 4 · math property) — Even with identical initial outputs, the first update from `B=0` can depend on `A`'s orientation.
- `[Medium]` [Locally Typical Sampling](Locally%20Typical%20Sampling/) (Lean 4 · math property) — Sec. 3 appears to state convergence to `1 - ε` for the complement of the typical set rather than the set itself.
- `[Medium]` [Proximal Policy Optimization Algorithms](Proximal%20Policy%20Optimization%20Algorithms/) (unconfirmed) — In arXiv:1707.06347v2 Eqs. (10) and (11), the last terms are gamma^(T-t+1) r_{T-1} and (gamma*lambda)^(T-t+1) delta_{T-1}.
- `[Medium]` [REINFORCE++： Stabilizing Critic-Free Policy Optimization with Global Advantage Normalization](REINFORCE%2B%2B%EF%BC%9A%20Stabilizing%20Critic-Free%20Policy%20Optimization%20with%20Global%20Advantage%20Normalization/) (Lean 4 · math property) — Intermediate equalities in Appendix A Step 3 may diverge for small N (even if the main conclusion holds).
- `[Medium]` [RMSNorm](Root%20Mean%20Square%20Layer%20Normalization/) (Lean 4 · Rocq · Z3 · math property) — With a fixed `ε > 0`, strict scale invariance may not hold for small-amplitude inputs.
- `[Low]` [Attention Is All You Need](Attention%20Is%20All%20You%20Need/) (Lean 4 · math property) — Sec. 3.5 wavelength upper bound `10000·2π` may not be attained strictly for finite `d_model`.
- `[Low]` [Batch Normalization: Accelerating Deep Network Training by Reducing Internal Covariate Shift](Batch%20Normalization%EF%BC%9A%20Accelerating%20Deep%20Network%20Training%20by%20Reducing%20Internal%20Covariate%20Shift/) (Lean 4 · math property) — Because Algorithm 1 adds `ε > 0`, Sec. 3.1's `γ`/`β` choice may not recover the exact identity map.
- `[Low]` [Fast Transformer Decoding: One Write-Head is All You Need](Fast%20Transformer%20Decoding%EF%BC%9A%20One%20Write-Head%20is%20All%20You%20Need/) (unconfirmed) — Section 2.4.1 of arXiv:1911.02150v1: the K and V tensors have size bhmk=bn^2.
- `[Low]` [Muon (Uniform(0.5, 1.5) docstring claim)](Muon%EF%BC%9A%20An%20optimizer%20for%20hidden%20layers%20in%20neural%20networks/) (unconfirmed) — Docstring range `Uniform(0.5, 1.5)` may not hold under the optimizer's own 5-step iteration.
- `[Low]` [Scaling Laws for Neural Language Models](Scaling%20Laws%20for%20Neural%20Language%20Models/) (unconfirmed) — Eq. (6.7) of arXiv:2001.08361v1: D(Cmin) approx 4x10^10 tokens * (Cmin/PF-day)^0.26.

<details>
<summary>Known, upstream-reported, or fixed (11: upstream issue 1 / known limitation 6 / fixed later 4)</summary>

- **`[Critical]`** [Adam: A Method for Stochastic Optimization](Adam%EF%BC%9A%20A%20Method%20for%20Stochastic%20Optimization/) (Lean 4 · Rocq · Z3 · known limitation) — Under bounded gradients, Theorem 4.1 and Lemma 10.4 may admit counterexamples in the stated form (known limitation).
- `[High]` [Auto-Encoding Variational Bayes](Auto-Encoding%20Variational%20Bayes/) (Lean 4 · fixed later) — v1 Bernoulli decoder equation may exceed `[0, 1]` and invert a sign term (addressed in a later version).
- `[High]` [Direct Preference Optimization: Your Language Model is Secretly a Reward Model](Direct%20Preference%20Optimization%EF%BC%9A%20Your%20Language%20Model%20is%20Secretly%20a%20Reward%20Model/) (Lean 4 · upstream issue) — Appendix A.4 appears to differentiate an inverted preference loss with complement gradient weights vs Eq. (8).
- `[High]` [Distributed Representations of Words and Phrases and their Compositionality](Distributed%20Representations%20of%20Words%20and%20Phrases%20and%20their%20Compositionality/) (Lean 4 · known limitation) — Subsampling Eq. (5) can yield negative values when word frequency falls below the threshold `t`.
- `[High]` [Graph Attention Networks](Graph%20Attention%20Networks/) (Lean 4 · known limitation) — Eqs. (1)-(2) can yield query-independent key rankings (static attention), a known structural limitation.
- `[High]` [How Powerful are Graph Neural Networks?](How%20Powerful%20are%20Graph%20Neural%20Networks%EF%BC%9F/) (Lean 4 · fixed later) — v1 Lemma 4 construction may fail injectivity without a uniform size bound (narrowed in v2).
- `[High]` [QLoRA: Efficient Finetuning of Quantized LLMs](QLoRA%EF%BC%9A%20Efficient%20Finetuning%20of%20Quantized%20LLMs/) (Lean 4 · known limitation) — Eq. (4) appears singular at `i=0`, and the printed NF4 table may not satisfy equal-occupancy or MSE optimality.
- `[High]` [Representation Learning with Contrastive Predictive Coding](Representation%20Learning%20with%20Contrastive%20Predictive%20Coding/) (Lean 4 · fixed later) — v1 Appendix A.1 pointwise inequality `p(x|c) >= p(x)` may not hold generally (addressed in later versions).
- `[High]` [Simple and Effective Masked Diffusion Language Models](Simple%20and%20Effective%20Masked%20Diffusion%20Language%20Models/) (Lean 4 · fixed later) — v1 Sec. 6 CTMC rate matrix appears to omit `1/α_t` and invert signs vs Eq. (2) (fixed in later versions).
- `[High]` [Spectral Normalization for Generative Adversarial Networks](Spectral%20Normalization%20for%20Generative%20Adversarial%20Networks/) (Lean 4 · known limitation) — Reshaped 2D spectral norm can underestimate the true convolutional operator norm (known limitation).
- `[High]` [Understanding R1-Zero-Like Training： A Critical Perspective](Understanding%20R1-Zero-Like%20Training%EF%BC%9A%20A%20Critical%20Perspective/) (Lean 4 · known limitation) — Including a sample's own reward in the group mean baseline can scale the Appendix Eq. (6) expectation by `1-1/G`.

</details>

### Candidate Paper Table and Arithmetic Discrepancies (16 active / 2 known)

- `[High]` [GPQA： A Graduate-Level Google-Proof Q&A Benchmark](GPQA%EF%BC%9A%20A%20Graduate-Level%20Google-Proof%20Q%26A%20Benchmark/) (Lean 4 · unconfirmed) — Human validator accuracies appear to differ across all 6 matching cells between Table 2 and Table 5.
- `[High]` [Gemma 3 Technical Report](Gemma%203%20Technical%20Report/) (Lean 4 · unconfirmed) — Table 6 and Table 18 appear to report different LiveCodeBench and HiddenMath values for the same models.
- `[High]` [Mistral 7B (Table 2 caption vs NQ)](Mistral%207B/) (Lean 4 · unconfirmed) — Table 2 caption claiming wins on all metrics appears to conflict with the NQ column (28.8 vs 29.0).
- `[High]` [Tree of Thoughts: Deliberate Problem Solving with Large Language Models](Tree%20of%20Thoughts%EF%BC%9A%20Deliberate%20Problem%20Solving%20with%20Large%20Language%20Models/) (Lean 4 · unconfirmed) — Three cells in the Crosswords table appear unattainable as integer counts over the stated denominators.
- `[High]` [WizardLM (GSM8K GRIM test)](WizardLM%EF%BC%9A%20Empowering%20Large%20Pre-Trained%20Language%20Models%20to%20Follow%20Complex%20Instructions/) (Lean 4 · unconfirmed) — Under stated greedy decoding, 24 of 30 two-decimal GSM8K scores appear inconsistent with `k/1319`.
- `[Medium]` [AGIEval： A Human-Centric Benchmark for Evaluating Foundation Models](AGIEval%EF%BC%9A%20A%20Human-Centric%20Benchmark%20for%20Evaluating%20Foundation%20Models/) (Lean 4 · unconfirmed) — Table 2 zero-shot TD-003 average (38.1) appears inconsistent with the 21 displayed task rows (mean 37.67).
- `[Medium]` [Gemini 1.5: Unlocking multimodal understanding across millions of tokens of context](Gemini%201.5%EF%BC%9A%20Unlocking%20multimodal%20understanding%20across%20millions%20of%20tokens%20of%20context/) (Lean 4 · unconfirmed) — Region Acc. Gap cells (9.0 vs 11.6) for Gemini 1.5 Flash and Pro may be swapped in `tab:coco_bias2`.
- `[Medium]` [Gemma 2 (Gemma-2 2B `Average (8)`)](Gemma%202%EF%BC%9A%20Improving%20Open%20Language%20Models%20at%20a%20Practical%20Size/) (Lean 4 · unconfirmed) — Gemma-2 2B printed `Average (8)` of 50.0 appears outside the rounding range of its 8 listed scores (50.125).
- `[Medium]` [InternLM2 Technical Report](InternLM2%20Technical%20Report/) (Lean 4 · unconfirmed) — Table 4 `Ratio(%)` values sum to 99 vs printed Total 100; the 2.17B row prints 8% while 2.17/24.40 is ~8.89%.
- `[Medium]` [Llama 2 (Table 4 `Math` column)](Llama%202%EF%BC%9A%20Open%20Foundation%20and%20Fine-Tuned%20Chat%20Models/) (Lean 4 · unconfirmed) — Table 4 `Math` column appears to list GSM8K-only scores for 7B/13B rather than avg(GSM8K, MATH).
- `[Medium]` [Phi-3 Technical Report： A Highly Capable Language Model Locally on Your Device](Phi-3%20Technical%20Report%EF%BC%9A%20A%20Highly%20Capable%20Language%20Model%20Locally%20on%20Your%20Device/) (Lean 4 · unconfirmed) — Two entries in the p.6 `Average` row appear to differ from the mean of the 20 listed benchmark scores.
- `[Medium]` [Qwen2 Technical Report](Qwen2%20Technical%20Report/) (Lean 4 · unconfirmed) — Table 13 printed average (3.16) for GPT-3.5-Turbo-1106 appears inconsistent with its 10 language scores (3.263).
- `[Medium]` [Qwen2.5-Math Technical Report: Toward Mathematical Expert Model via Self-Improvement](Qwen2.5-Math%20Technical%20Report%EF%BC%9A%20Toward%20Mathematical%20Expert%20Model%20via%20Self-Improvement/) (Lean 4 · unconfirmed) — Table CoT average (62.9) appears to differ from its 7 benchmark cells (63.29), with a 0.1 abstract mismatch.
- `[Medium]` [Training Compute-Optimal Large Language Models](Training%20Compute-Optimal%20Large%20Language%20Models/) (Lean 4 · unconfirmed) — Table A3 175B row FLOPs (`1.26e+24`) appears 10x lower than `6ND` (`1.26e+25`) from its printed token count.
- `[Low]` [On Layer Normalization in the Transformer Architecture](On%20Layer%20Normalization%20in%20the%20Transformer%20Architecture/) (unconfirmed) — Section 4.2 of arXiv:2002.04745v2: Post-LN at 500k updates and Pre-LN at 700k updates to the same loss suggests a 40% speed-up for Pre-LN.
- `[Low]` [Transformer-XL: Attentive Language Models Beyond a Fixed-Length Context](Transformer-XL%EF%BC%9A%20Attentive%20Language%20Models%20Beyond%20a%20Fixed-Length%20Context/) (unconfirmed) — Transformer-XL learns dependency 80% longer than RNNs and 450% longer than vanilla Transformers (single RECL setting, arXiv:1901.02860v3 abstract and Section 4.3).

<details>
<summary>Known, upstream-reported, or fixed (2: upstream issue 2)</summary>

- `[High]` [GPT-4 Technical Report](GPT-4%20Technical%20Report/) (Lean 4 · upstream issue) — Table 10 USA Biolympiad row (3.00% of 150 = 4.5 items; overall = non-contaminated) may be inconsistent.
- `[Medium]` [The Llama 3 Herd of Models](The%20Llama%203%20Herd%20of%20Models/) (Lean 4 · upstream issue) — Table 5 Faulty GPU share (30.1%) appears inconsistent with `148/419` (35.3%), leaving column sum at 94.9%.

</details>

### Candidate Numerical Precision & Boundary Behaviors (5 active / 4 known)

- **`[Critical]`** [PyTorch `F.cosine_similarity` (FP16 default `eps` underflow)](PyTorch%20F.cosine_similarity%EF%BC%88FP16%E6%97%A2%E5%AE%9Aeps%E3%82%A2%E3%83%B3%E3%83%80%E3%83%BC%E3%83%95%E3%83%AD%E3%83%BC%E3%81%AB%E3%82%88%E3%82%8BNaN%E5%B4%A9%E5%A3%8A%EF%BC%89/) (unconfirmed) — Default `eps=1e-8` underflows to `0.0` in FP16, which can produce `NaN` on zero-vector inputs.
- **`[Critical]`** [PyTorch RMSNorm (sum-of-squares overflow)](PyTorch%20RMSNorm%EF%BC%88%E4%BA%8C%E4%B9%97%E5%92%8C%E3%82%AA%E3%83%BC%E3%83%90%E3%83%BC%E3%83%95%E3%83%AD%E3%83%BC%EF%BC%89/) (unconfirmed) — Sum-of-squares overflow on large finite FP32/BF16 inputs can yield silent zero outputs and gradients.
- **`[Critical]`** [SciPy `orthogonal_procrustes` (integer overflow flips rotation to `-I`)](SciPy%20orthogonal_procrustes%EF%BC%88%E6%95%B4%E6%95%B0%E8%A1%8C%E5%88%97%E3%81%A7%E3%81%AE%E5%9B%9E%E8%BB%A2%E5%8F%8D%E8%BB%A2%E3%83%BB%E3%82%B9%E3%82%B1%E3%83%BC%E3%83%AB%E5%B4%A9%E5%A3%8A%EF%BC%89/) (unconfirmed) — Integer matrix multiplication may wrap on overflow, returning `-I` when aligning an `int8` matrix to itself.
- **`[Critical]`** [SciPy `quadratic_assignment` (integer wraparound suboptimal assignment)](SciPy%20quadratic_assignment%EF%BC%88%E6%95%B4%E6%95%B0%E8%A1%8C%E5%88%97%E3%81%A7%E3%81%AE%E6%A1%81%E6%BA%A2%E3%82%8C%E3%81%AB%E3%82%88%E3%82%8B%E8%AA%A4%E5%89%B2%E5%BD%93%EF%BC%89/) (unconfirmed) — Integer objective accumulation may wrap on overflow, returning suboptimal assignments on `uint8` inputs.
- `[Medium]` [Muon (small-gradient scale invariance)](Muon%EF%BC%88%E5%BE%AE%E5%B0%8F%E5%8B%BE%E9%85%8D%E3%81%A7%E3%81%AE%E3%82%B9%E3%82%B1%E3%83%BC%E3%83%AB%E4%B8%8D%E5%A4%89%E6%80%A7%E7%A0%B4%E7%B6%BB%EF%BC%89/) (unconfirmed) — Adding `1e-7` in BF16 can break scale invariance `Ortho(cG) = Ortho(G)` for very small gradients.

<details>
<summary>Known, upstream-reported, or fixed (4: upstream issue 4)</summary>

- **`[Critical]`** [Cross Entropy (implementation notes)](Cross%20Entropy%20Loss/) (Lean 4 · upstream issue) — Under low-precision rounding, a common logit shift can reverse gradients for the same distribution.
- `[High]` [Gradient Clipping](On%20the%20difficulty%20of%20training%20Recurrent%20Neural%20Networks/) (Lean 4 · Z3 · upstream issue) — Intermediate sum-of-squares overflow in FP16 can zero out gradients depending on tensor splitting.
- `[Medium]` [AdamW](Decoupled%20Weight%20Decay%20Regularization/) (Lean 4 · Z3 · upstream issue) — In low precision, small weight-decay steps can round away and leave weights unchanged.
- `[Medium]` [Layer Normalization](Layer%20Normalization/) (Lean 4 · Z3 · upstream issue) — Saved-mean rounding in BF16 backprop can leave non-zero input gradients despite zero-sum outputs.

</details>

<a id="impl-cases"></a>

## 2. Candidate Implementation & Evaluation Harness Discrepancies (66 total)

> _Showing **38** unconfirmed leads inline; **28** known, reported, or fixed items are collapsed per subsection. All entries are AI-generated without human review; verify pinned versions yourself._

### Normalization, Loss, and Optimization (4 active / 2 known)

- **`[Critical]`** [BitNet (inverted weight_scale dequantization)](BitNet%EF%BC%88weight_scale%E9%80%86%E9%87%8F%E5%AD%90%E5%8C%96%E6%96%B9%E5%90%91%E3%81%AE%E5%8F%8D%E8%BB%A2%EF%BC%89/) (unconfirmed) — Legacy `BitLinear` and GGUF F16/F32 converter appear to divide by `weight_scale` instead of multiplying.
- **`[Critical]`** [PyTorch `Wishart.rsample` (inverted flag & backward crash)](PyTorch%20Wishart%20rsample%EF%BC%88%E7%89%B9%E7%95%B0%E6%80%A7%E3%83%95%E3%83%A9%E3%82%B0%E5%8F%8D%E8%BB%A2%E3%81%A8%E9%80%86%E4%BC%9D%E6%92%AD%E3%82%AF%E3%83%A9%E3%83%83%E3%82%B7%E3%83%A5%EF%BC%89/) (unconfirmed) — Inverted validity check in `rsample()` may resample valid draws and raise `RuntimeError` on backward.
- **`[Critical]`** [PyTorch `clip_grad_norm_` (tied-grad sqrt(2) inflation & double scaling)](PyTorch%20clip_grad_norm_%EF%BC%88%E5%85%B1%E6%9C%89%E5%8B%BE%E9%85%8D%E3%81%AE%E2%88%9A2%E6%B0%B4%E5%A2%97%E3%81%97%E3%81%A8%E4%BA%8C%E9%87%8D%E7%B8%AE%E5%B0%8F%EF%BC%89/) (unconfirmed) — Shared `.grad` tensors may inflate the norm by sqrt(2) and apply clipping twice on CPU.
- **`[Critical]`** [bitsandbytes Triton 8-bit Optimizer (Lion/Adagrad decay swap)](bitsandbytes%20Triton%208-bit%20%E6%9C%80%E9%81%A9%E5%8C%96%E5%99%A8%EF%BC%88Lion%E3%83%BBAdagrad%E3%81%AE%E6%B8%9B%E8%A1%B0%E5%85%A5%E3%82%8C%E6%9B%BF%E3%82%8F%E3%82%8A%EF%BC%89/) (Lean 4 · unconfirmed) — `OPTIMIZER_ID == 2` check may swap Lion and Adagrad weight-decay modes in the Triton kernel (related #1992).

<details>
<summary>Known, upstream-reported, or fixed (2: upstream issue 2)</summary>

- **`[Critical]`** [Liger-Kernel FusedLinearCrossEntropy (frozen input)](Liger-Kernel%20FusedLinearCrossEntropy%EF%BC%88%E5%87%8D%E7%B5%90%E5%85%A5%E5%8A%9B%E3%81%A7%E3%81%AE%E5%8B%BE%E9%85%8D%E6%B6%88%E5%A4%B1%EF%BC%89/) (upstream issue) — Gating weight/bias gradients on `_input.requires_grad` may return `None` gradients for frozen features (#1644).
- **`[Critical]`** [PyTorch CPU Fused Adam/AdamW (non-contiguous views)](PyTorch%20CPU%20Fused%20Adam%E3%83%BBAdamW%EF%BC%88%E9%9D%9E%E9%80%A3%E7%B6%9A%E3%83%86%E3%83%B3%E3%82%BD%E3%83%AB%EF%BC%89/) (upstream issue) — Passing non-contiguous views to CPU `fused=True` Adam/AdamW may overwrite unrelated parent elements (#205497).

</details>

### Attention, Positional Encoding, Adaptation, Diffusion, and SAE (13 active / 3 known)

- **`[Critical]`** [BitNet GPU (`wqkv` `weight_scale` misindexing)](BitNet%20GPU%EF%BC%88wqkv%20weight_scale%E3%81%AE3%E7%AD%89%E5%88%86%E3%82%A4%E3%83%B3%E3%83%87%E3%83%83%E3%82%AF%E3%82%B9%E8%AA%A4%E3%82%8A%EF%BC%89/) (Lean 4 · unconfirmed) — CUDA kernel appears to split `wqkv` evenly in thirds instead of `2560/640/640`, potentially mis-scaling rows.
- **`[Critical]`** [Diffusers FlowMatchEuler (`per_token_timesteps` `dt` sign)](Diffusers%20FlowMatchEuler%EF%BC%88per_token_timesteps%E3%81%AEdt%E7%AC%A6%E5%8F%B7%E5%8F%8D%E8%BB%A2%EF%BC%89/) (Lean 4 · unconfirmed) — `per_token_timesteps` branch appears to invert `dt`'s sign, potentially stepping the Euler update backwards.
- **`[Critical]`** [Min-SNR Diffusion (`_predict_xstart_from_v` broadcast)](Min-SNR%20Diffusion%EF%BC%88_predict_xstart_from_v%E3%81%AEt.shape%E8%AA%A4%E3%83%96%E3%83%AD%E3%83%BC%E3%83%89%E3%82%AD%E3%83%A3%E3%82%B9%E3%83%88%EF%BC%89/) (unconfirmed) — Broadcasting with `t.shape` instead of `x_t.shape` may crash on `B != W` or miscompute when `B == W`.
- **`[Critical]`** [PyTorch MultiheadAttention (`need_weights` NaN/0 flip)](PyTorch%20MultiheadAttention%EF%BC%88need_weights%E3%81%AB%E3%82%88%E3%82%8BNaN%E3%83%BB0%E5%8F%8D%E8%BB%A2%EF%BC%89/) (unconfirmed) — Toggling `need_weights` may flip fully-masked rows between `NaN` and `0.0`.
- `[High]` [DeepSeek-V4 (compressed attention under SDPA & padding)](DeepSeek-V4%EF%BC%88%E5%9C%A7%E7%B8%AEAttention%E3%81%A8SDPA%E3%83%BB%E3%83%91%E3%83%87%E3%82%A3%E3%83%B3%E3%82%B0%EF%BC%89/) (unconfirmed) — SDPA path may silently disable compressed attention while compressors ignore padding and offsets.
- `[High]` [Llama 4 (NoPE temperature tuning ignores `position_ids`)](Llama%204%EF%BC%88NoPE%E6%B8%A9%E5%BA%A6%E8%AA%BF%E6%95%B4%E3%81%AE%E4%BD%8D%E7%BD%AEID%E7%84%A1%E8%A6%96%EF%BC%89/) (unconfirmed) — `attn_temperature_tuning` appears to ignore per-row `position_ids` and left padding.
- `[High]` [PEFT DoRA (base-path mismatch with `lora_dropout`)](PEFT%20DoRA%EF%BC%88lora_dropout%E4%BD%B5%E7%94%A8%E6%99%82%E3%81%AE%E3%83%99%E3%83%BC%E3%82%B9%E7%B5%8C%E8%B7%AF%E4%BA%8C%E9%87%8D%E8%A8%88%E7%AE%97%EF%BC%89/) (unconfirmed) — During training with `lora_dropout > 0`, DoRA may add both `base_layer(x_drop)` and `base_layer(x)`.
- `[High]` [SAELens JumpReLU (missing pre-ReLU)](SAELens%20JumpReLU%EF%BC%88%E8%AB%96%E6%96%87%E3%81%AEReLU%E5%89%8D%E6%B4%BB%E6%80%A7%E5%8C%96%E3%81%AE%E6%AC%A0%E8%90%BD%EF%BC%89/) (Lean 4 · unconfirmed) — Omitting Appendix J's `relu(...)` before JumpReLU/Step may zero out threshold gradients at negative inputs.
- `[High]` [Transformers SDPA Backend (`s_aux` silently dropped)](Transformers%20SDPA%20Backend%EF%BC%88s_aux%20Attention%20Sink%E3%81%AE%E7%84%A1%E8%AD%A6%E5%91%8A%E7%A0%B4%E6%A3%84%EF%BC%89/) (unconfirmed) — SDPA backend may silently ignore `s_aux` attention sinks via `**kwargs`.
- `[Medium]` [DeepSeek-V3.2 (DSA Indexer top-k tie-breaking)](DeepSeek-V3.2%EF%BC%88DSA%20Indexer%20Top-K%E5%90%8C%E5%80%A4%E3%82%BF%E3%82%A4%E3%83%96%E3%83%AC%E3%83%BC%E3%82%AF%EF%BC%89/) (unconfirmed) — Frequent zero scores and `topk` tie-breaking may cause logits to diverge across cache/chunking modes.
- `[Medium]` [PEFT OFT/PSoft (Cayley-Neumann off-by-one)](PEFT%20OFT%E3%83%BBPSoft%EF%BC%88Cayley-Neumann%E5%B1%95%E9%96%8B%E3%81%AEoff-by-one%EF%BC%89/) (Lean 4 · unconfirmed) — An off-by-one loop bound may drop one Neumann term, increasing orthogonality error in the tested setup.
- `[Medium]` [Transformers RoPE (missing `or` fallback for `head_dim=None`)](Transformers%20RoPE%EF%BC%88head_dim%3DNone%E3%81%A7%E3%81%AE%E3%83%95%E3%82%A9%E3%83%BC%E3%83%AB%E3%83%90%E3%83%83%E3%82%AF%E6%AC%A0%E8%90%BD%EF%BC%89/) (unconfirmed) — Several RoPE calculators may accept `head_dim=None` without fallback and raise `TypeError`.
- `[Medium]` [Transformers YaRN RoPE (nested `rope_parameters` `truncate` lookup)](Transformers%20YaRN%20RoPE%EF%BC%88%E3%83%8D%E3%82%B9%E3%83%88rope_parameters%E3%81%A7%E3%81%AEtruncate%E5%8F%82%E7%85%A7%E5%85%88%E8%AA%A4%E3%82%8A%EF%BC%89/) (unconfirmed) — `_compute_yarn_parameters` may read `truncate` from top-level config rather than per-layer dicts.

<details>
<summary>Known, upstream-reported, or fixed (3: upstream issue 2 / known limitation 1)</summary>

- **`[Critical]`** [AFMoE / GPT-OSS (packed-sequence cross-doc leak)](AFMoE%E3%83%BBGPT-OSS%EF%BC%88%E3%83%91%E3%83%83%E3%82%AF%E7%B3%BB%E5%88%97%E3%81%AE%E6%96%87%E6%9B%B8%E9%96%93%E3%83%AA%E3%83%BC%E3%82%AF%EF%BC%89/) (upstream issue) — Missing `position_ids` in `mask_kwargs` may leak attention across packed documents (related #51072).
- `[Medium]` [Autoformer](Autoformer%EF%BC%9A%20Decomposition%20Transformers%20with%20Auto-Correlation%20for%20Long-Term%20Series%20Forecasting/) (Lean 4 · Rocq · known limitation) — Training-time lag selection may depend on other series in the same batch, differing from inference.
- `[Medium]` [RoFormer / RoPE](RoFormer%EF%BC%9A%20Enhanced%20Transformer%20with%20Rotary%20Position%20Embedding/) (Lean 4 · upstream issue) — BF16 save/reload may alter non-persistent `inv_freq` dtype and shift rotary frequencies.

</details>

### Multimodal and Audio (3 active / 2 known)

- **`[Critical]`** [Gemma 4 Unified (`forward` vs `generate` vision mask)](Gemma%204%20Unified%EF%BC%88forward%E3%81%A8generate%E3%81%AE%E7%94%BB%E5%83%8F%E3%83%9E%E3%82%B9%E3%82%AF%E4%B8%8D%E4%B8%80%E8%87%B4%EF%BC%89/) (unconfirmed) — `forward()` and `generate()` appear to construct different vision masks, risking future-token leakage.
- **`[Critical]`** [Nemotron ASR Streaming (chunk-0 drop & mask inversion)](Nemotron%20ASR%20Streaming%EF%BC%88%E3%83%81%E3%83%A3%E3%83%B3%E3%82%AF0%E6%9C%89%E5%8A%B9%E3%83%95%E3%83%AC%E3%83%BC%E3%83%A0%E6%AC%A0%E8%90%BD%E3%83%BB%E3%83%9E%E3%82%B9%E3%82%AF%E5%8F%8D%E8%BB%A2%EF%BC%89/) (unconfirmed) — Chunk-0 `output_length` may drop a valid frame and eager `logical_not` may invert the mask to NaN (PR #48817).
- **`[Critical]`** [Phi-4-multimodal (audio encoder mask dropped)](Phi-4-multimodal%EF%BC%88%E9%9F%B3%E5%A3%B0%E3%82%A8%E3%83%B3%E3%82%B3%E3%83%BC%E3%83%80%E3%81%AE%E3%83%9E%E3%82%B9%E3%82%AF%E7%A0%B4%E6%A3%84%EF%BC%89/) (unconfirmed) — Adding boolean `hs_mask` instead of `masked_fill` may leak attention weight onto disallowed keys.

<details>
<summary>Known, upstream-reported, or fixed (2: upstream issue 2)</summary>

- **`[Critical]`** [GLM-4V / GLM-46V (video features dropped on beam expand)](GLM-4V%E3%83%BBGLM-46V%EF%BC%88%E3%83%93%E3%83%BC%E3%83%A0%E6%8B%A1%E5%BC%B5%E6%99%82%E3%81%AE%E5%8B%95%E7%94%BB%E7%89%B9%E5%BE%B4%E3%83%89%E3%83%AD%E3%83%83%E3%83%97%EF%BC%89/) (upstream issue) — Token-ID mismatch during beam expansion may drop video features (#49274).
- `[High]` [Gemma 4 (PLE reverse lookup & KV-shared prefill)](Gemma%204%EF%BC%88PLE%E9%80%86%E5%BC%95%E3%81%8D%E3%81%A8KV%E5%85%B1%E6%9C%89Prefill%EF%BC%89/) (upstream issue) — Unscaled pad rows in PLE lookup and `NoneType` slicing in KV-shared prefill may raise errors (#51857, #51578).

</details>

### Caching, Masking, SSM, and Generation (13 active / 10 known)

- **`[Critical]`** [StaticSlidingWindowLayer (KV corruption after `crop()`)](StaticSlidingWindowLayer%EF%BC%88crop%E5%BE%8C%E3%81%AEKV%E3%82%AD%E3%83%A3%E3%83%83%E3%82%B7%E3%83%A5%E7%A0%B4%E6%90%8D%EF%BC%89/) (unconfirmed) — After the window fills, `crop()` may leave tensor `cumulative_length` stale and corrupt KV slots.
- **`[Critical]`** [Transformers `create_causal_mask` (`is_causal=False` cross-doc leak)](Transformers%20create_causal_mask%EF%BC%88is_causal%3DFalse%E3%81%A7%E3%81%AEposition_ids%E7%A0%B4%E6%A3%84%E3%81%A8%E6%96%87%E6%9B%B8%E9%96%93%E3%83%AA%E3%83%BC%E3%82%AF%EF%BC%89/) (unconfirmed) — `is_causal=False` path may drop `position_ids`, potentially leaking attention across packed documents.
- **`[Critical]`** [Universal Speculative Decoding (LM-head permutation & ID mix)](Universal%20Speculative%20Decoding%EF%BC%88LM%20Head%E7%BD%AE%E6%8F%9B%E3%81%A8ID%E7%A9%BA%E9%96%93%E6%B7%B7%E5%9C%A8%EF%BC%89/) (unconfirmed) — Pruned LM-head permutation and mixed ID spaces may break lossless speculative decoding.
- `[High]` [Top-H Decoding (3-way paper/repo/HF mismatch)](Top-H%20Decoding%EF%BC%9A%20Adapting%20the%20Creativity%20and%20Coherence%20with%20Bounded%20Entropy%20in%20Text%20Generation/) (unconfirmed) — Paper pseudocode, official repo, and Transformers implementation appear to diverge in three ways.
- `[High]` [Transformers Assisted Decoding (`mm_token_type_ids` unextended)](Transformers%20Assisted%20Decoding%EF%BC%88mm_token_type_ids%E6%9C%AA%E6%8B%A1%E5%BC%B5%EF%BC%89/) (unconfirmed) — `_prepare_token_type_ids` may omit `mm_token_type_ids`, causing shape mismatches in assisted decoding.
- `[High]` [Transformers Assisted Decoding (`stop_strings` & Prompt Lookup)](Transformers%20Assisted%20Decoding%EF%BC%88stop_strings%E8%B6%85%E9%81%8E%E3%83%BBPrompt%20Lookup%E5%80%99%E8%A3%9C%E7%A6%81%E6%AD%A2%EF%BC%89/) (unconfirmed) — Prompt Lookup fake logits and mid-block `stop_strings` handling may diverge from plain decoding (#48039).
- `[High]` [Transformers `StopStringCriteria` (mid-token substring false stop)](Transformers%20StopStringCriteria%EF%BC%88%E3%83%88%E3%83%BC%E3%82%AF%E3%83%B3%E5%86%85%E9%83%A8%E5%88%86%E4%B8%80%E8%87%B4%E3%81%AB%E3%82%88%E3%82%8B%E6%97%A9%E6%9C%9F%E5%81%9C%E6%AD%A2%E8%AA%A4%E7%88%86%EF%BC%89/) (unconfirmed) — Missing overlap check may trigger early stopping when a stop string occurs inside a token.
- `[High]` [mergekit TensorWriter（Windowsでfinalizeのos.renameが既存ファイルで失敗する）](mergekit%20TensorWriter%EF%BC%88Windows%E3%81%A7finalize%E3%81%AEos.rename%E3%81%8C%E6%97%A2%E5%AD%98%E3%83%95%E3%82%A1%E3%82%A4%E3%83%AB%E3%81%A7%E5%A4%B1%E6%95%97%E3%81%99%E3%82%8B%EF%BC%89/) (unconfirmed) — TensorWriter.finalize can rewrite an existing output directory on any platform: os.rename('model-1.safetensors', 'model.safetensors') succeeds even when model.safetensors already exists.
- `[High]` [mergekit TensorWriter（出力ディレクトリ再利用で古いindexが残る）](mergekit%20TensorWriter%EF%BC%88%E5%87%BA%E5%8A%9B%E3%83%87%E3%82%A3%E3%83%AC%E3%82%AF%E3%83%88%E3%83%AA%E5%86%8D%E5%88%A9%E7%94%A8%E3%81%A7%E5%8F%A4%E3%81%84index%E3%81%8C%E6%AE%8B%E3%82%8B%EF%BC%89/) (unconfirmed) — Reusing a merge output directory yields one model directory whose consumers agree: after a 2-shard merge followed by a 1-shard merge, both mergekit and Hugging Face loaders read the newly written model.safetensors.
- `[Medium]` [Mamba / Mamba2 (`past_key_values=` silently ignored)](Mamba%E3%83%BBMamba2%EF%BC%88past_key_values%E3%81%AE%E7%84%A1%E8%AD%A6%E5%91%8A%E7%84%A1%E8%A6%96%EF%BC%89/) (unconfirmed) — Legacy `past_key_values=` keyword argument may be ignored without warning on Mamba/Mamba2.
- `[Medium]` [Transformers `DynamicSlidingWindowLayer` (`sliding_window=1` unbounded growth)](Transformers%20DynamicSlidingWindowLayer%EF%BC%88sliding_window%3D1%E3%81%A7%E3%81%AE%E7%84%A1%E5%88%B6%E9%99%90%E8%86%A8%E5%BC%B5%EF%BC%89/) (unconfirmed) — At `sliding_window=1`, slice `[-W+1:]` becomes `[0:]`, potentially failing to truncate cached KV entries.
- `[Medium]` [Transformers `token_healing` (BOS→PAD not restored)](Transformers%20token_healing%EF%BC%88BOS%E2%86%92PAD%E6%9C%AA%E5%BE%A9%E5%85%83%EF%BC%89/) (unconfirmed) — `heal_tokens` may leave BOS replaced by PAD and strip whitespace on rows needing no healing.
- `[Medium]` [mergekit MergeConfiguration（referenced_modelsの順序がPYTHONHASHSEED依存）](mergekit%20MergeConfiguration%EF%BC%88referenced_models%E3%81%AE%E9%A0%86%E5%BA%8F%E3%81%8CPYTHONHASHSEED%E4%BE%9D%E5%AD%98%EF%BC%89/) (unconfirmed) — referenced_models() is deterministic: with base_model unset, the same configuration returns model references in the same order in every process.

<details>
<summary>Known, upstream-reported, or fixed (10: upstream issue 9 / known limitation 1)</summary>

- **`[Critical]`** [Bamba (cached `position_ids` reset to 0)](Bamba%EF%BC%88%E3%82%AD%E3%83%A3%E3%83%83%E3%82%B7%E3%83%A5%E6%99%82position_ids%E3%81%AE0%E3%83%AA%E3%82%BB%E3%83%83%E3%83%88%EF%BC%89/) (upstream issue) — Default cached `position_ids` appears to omit `past_seen_tokens`, resetting RoPE position to 0 (#52145).
- **`[Critical]`** [Mamba / Jamba (multi-token recurrent state dropped)](Mamba%E3%83%BBJamba%EF%BC%88%E8%A4%87%E6%95%B0%E3%83%88%E3%83%BC%E3%82%AF%E3%83%B3%E6%99%82%E3%81%AE%E5%86%8D%E5%B8%B0%E7%8A%B6%E6%85%8B%E7%A0%B4%E6%A3%84%EF%BC%89/) (upstream issue) — Multi-token cached forward may discard existing `recurrent_state` and reset from zero (#50195).
- `[High]` [Mamba2 / Nemotron-H / Zamba2 (`dt_limit` mismatch)](Mamba2%E3%83%BBNemotron-H%E3%83%BBZamba2%EF%BC%88dt_limit%E4%B8%8D%E4%B8%80%E8%87%B4%EF%BC%89/) (upstream issue) — `dt_limit` appears to run only on chunked forward and be skipped during 1-token decoding (#49465, #50187).
- `[High]` [Qwen](Qwen%20Technical%20Report/) (Lean 4 · Z3 · upstream issue) — Appending multiple tokens to the cache without an explicit causal mask may leak later tokens.
- `[High]` [Whisper](Robust%20Speech%20Recognition%20via%20Large-Scale%20Weak%20Supervision/) (Lean 4 · Z3 · upstream issue) — When `q_len < k_len` during cached decoding, the triangular causal mask offset may misalign.
- `[High]` [SynthID Text Watermark (assisted decoding corruption)](SynthID%20Text%20Watermark%EF%BC%88Assisted%20Decoding%E3%81%A7%E3%81%AE%E9%80%8F%E3%81%8B%E3%81%97%E5%B4%A9%E5%A3%8A%EF%BC%89/) (upstream issue) — Rejected speculative draft tokens may advance SynthID's stateful n-gram history (#50051).
- `[High]` [mergekit トークナイザ統合（出力configのspecial-token ID未remap）](mergekit%20%E3%83%88%E3%83%BC%E3%82%AF%E3%83%8A%E3%82%A4%E3%82%B6%E7%B5%B1%E5%90%88%EF%BC%88%E5%87%BA%E5%8A%9Bconfig%E3%81%AEspecial-token%20ID%E6%9C%AAremap%EF%BC%89/) (upstream issue) — When tokenizer_source names another model, the saved output config and output tokenizer agree on special-token IDs because _update_config_vocab updates what is needed after the tokenizer swap.
- `[Medium]` [T5](Exploring%20the%20Limits%20of%20Transfer%20Learning%20with%20a%20Unified%20Text-to-Text%20Transformer/) (Lean 4 · Z3 · known limitation) — In a fully masked row with finite floor values, masked tokens may still influence attention outputs.
- `[Medium]` [Transformers](HuggingFace%27s%20Transformers%EF%BC%9A%20State-of-the-art%20Natural%20Language%20Processing/) (Lean 4 · upstream issue) — With `PAD == EOS`, left padding may trigger `encoder_no_repeat_ngram_size=1` to block EOS.
- `[Medium]` [Transformers Beam Search (`pad_token_id=0` falsy)](Transformers%20Beam%20Search%EF%BC%88pad_token_id%3D0%E3%81%AEfalsy%E8%AA%A4%E5%88%A4%E5%AE%9A%EF%BC%89/) (Lean 4 · upstream issue) — `pad_token_id=0` may evaluate falsy, causing finished beam rows to be padded with EOS (#50857).

</details>

### MoE, Training, and RL (2 active / 6 known)

- **`[Critical]`** [Transformers Whole Word Masking (single-word collapse on ByteLevel BPE)](Transformers%20Whole%20Word%20Masking%EF%BC%88%E3%83%90%E3%82%A4%E3%83%88%E3%83%AC%E3%83%99%E3%83%ABBPE%E3%81%A7%E3%81%AE%E5%85%A8%E6%96%871%E8%AA%9E%E5%B4%A9%E5%A3%8A%EF%BC%89/) (unconfirmed) — Offset-gap word boundary checks may collapse ByteLevel BPE sequences into one word (0% or 100% masked).
- **`[Critical]`** [verl (`rollout_rs` K1 inverted bounds)](verl%EF%BC%88rollout_rs%20K1%E6%A3%84%E5%8D%B4%E3%82%B5%E3%83%B3%E3%83%97%E3%83%AA%E3%83%B3%E3%82%B0%E3%81%AE%E5%A2%83%E7%95%8C%E5%8F%8D%E8%BB%A2%EF%BC%89/) (Lean 4 · unconfirmed) — Comparing `-log_ratio` directly to `[log(lower), log(upper)]` may invert asymmetric rejection bounds.

<details>
<summary>Known, upstream-reported, or fixed (6: upstream issue 5 / known limitation 1)</summary>

- **`[Critical]`** [Liger-Kernel VESPO (unmasked `log(0)` collapse)](Liger-Kernel%20VESPO%EF%BC%88vLLM%20token_mask%E3%81%AElog%280%29%E3%81%AB%E3%82%88%E3%82%8B%E5%8B%BE%E9%85%8D%E6%B6%88%E5%A4%B1%EF%BC%89/) (upstream issue) — Passing masked zero ratios into `log()` may collapse sequence weights and loss near zero (#1783).
- **`[Critical]`** [ORPO](ORPO%EF%BC%9A%20Monolithic%20Preference%20Optimization%20without%20Reference%20Model/) (Lean 4 · Rocq · Z3 · upstream issue) — Unshifted response-mask handling can allow right-side padding to reverse preference order.
- `[High]` [DeepScaleR / verl](DeepScaleR%EF%BC%9A%20Surpassing%20O1-Preview%20with%20a%201.5B%20Model%20by%20Scaling%20RL/) (Lean 4 · Rocq · Z3 · upstream issue) — Computed gradients may depend on how responses are partitioned across dynamic microbatches.
- `[High]` [Liger-Kernel LUSPO (padding leak)](Liger-Kernel%20LUSPO%EF%BC%88%E3%83%91%E3%83%87%E3%82%A3%E3%83%B3%E3%82%B0%E6%B7%B7%E5%85%A5%E3%81%A8%E6%AD%A3%E8%A6%8F%E5%8C%96%E4%B8%8D%E4%B8%80%E8%87%B4%EF%BC%89/) (upstream issue) — LUSPO appears to omit `attention_mask` on `per_token_loss`, potentially leaking padding (#1710).
- `[Medium]` [Differential Transformer](Differential%20Transformer/) (Lean 4 · Rocq · known limitation) — Key repetition layout can change which attention maps are paired for subtraction.
- `[Medium]` [Mixtral of Experts](Mixtral%20of%20Experts/) (Lean 4 · upstream issue) — BF16 rounding can cause the router and auxiliary loss to select different top-k experts.

</details>

### Benchmarks and Scoring (3 active / 5 known)

- **`[Critical]`** [EvalPlus (`Mbpp/164` & `Mbpp/295` special oracles)](EvalPlus%EF%BC%88Mbpp%20164%E3%83%BB295%E3%81%AE%E6%81%92%E7%9C%9F%E5%BC%8F%E3%83%91%E3%82%B9%EF%BC%89/) (Lean 4 · unconfirmed) — Special oracles (`exact_match or True` / constant `0`) may pass incorrect solutions on Mbpp/164 and 295.
- **`[Critical]`** [SimpleQA (`openai/simple-evals` regex inversion)](SimpleQA%EF%BC%88openai%20simple-evals%E3%81%AE%E5%88%A4%E5%AE%9A%E5%8F%8D%E8%BB%A2%EF%BC%89/) (Lean 4 · unconfirmed) — Grader regex `re.search(r'(A|B|C)', ...)` may match letters inside words, inverting grade labels.
- `[High]` [RULER](RULER%EF%BC%9A%20What%27s%20the%20Real%20Context%20Size%20of%20Your%20Long-Context%20Language%20Models%EF%BC%9F/) (Lean 4 · unconfirmed) — Some frequency tasks may be solvable from position patterns alone without counting words.

<details>
<summary>Known, upstream-reported, or fixed (5: upstream issue 3 / known limitation 2)</summary>

- `[High]` [BIG-Bench Hard (`bbh_cot_fewshot` truncation)](BIG-Bench%20Hard%EF%BC%88lm-eval-harness%E3%81%AEbbh_cot_fewshot%E6%8A%BD%E5%87%BA%E5%88%87%E3%82%8A%E8%A9%B0%E3%82%81%EF%BC%89/) (Lean 4 · upstream issue) — Extraction regex requiring a trailing character may truncate answers like `123` to `12` (related #4720).
- `[High]` [IFEval](Instruction-Following%20Evaluation%20for%20Large%20Language%20Models/) (Lean 4 · Rocq · upstream issue) — Outputs whose language cannot be detected may pass strict language-constraint checks.
- `[High]` [LiveCodeBench (echo drop & unguarded `pass@k`)](LiveCodeBench%EF%BC%88%E5%85%A5%E5%8A%9B%E3%82%A8%E3%82%B3%E3%83%BC%E9%99%A4%E5%A4%96%E3%81%AB%E3%82%88%E3%82%8B%E5%88%86%E6%AF%8D%E7%B8%AE%E5%B0%8F%E3%83%BBpass%40k%E6%9C%AA%E3%82%AC%E3%83%BC%E3%83%89%EF%BC%89/) (upstream issue) — Substring filtering may shrink the denominator and unguarded `pass@k` may return `1.0` when `k > n` (#158, #187).
- `[High]` [LongBench](LongBench%EF%BC%9A%20A%20Bilingual%2C%20Multitask%20Benchmark%20for%20Long%20Context%20Understanding/) (Lean 4 · Rocq · known limitation) — Passing the exact gold reference code as prediction can score zero under LongBench's scorer.
- `[High]` [MMLU-Pro](MMLU-Pro%EF%BC%9A%20A%20More%20Robust%20and%20Challenging%20Multi-Task%20Language%20Understanding%20Benchmark/) (Lean 4 · Rocq · known limitation) — The retry-wrong-answers option consults gold labels, which can inflate scores if misused.

</details>
<!-- AUTO-SECTIONS:END -->

<a id="quick-check"></a>

## Verification Scope & Quick Commands

- **Folder layout:** Each folder corresponds to a paper or project title (colons and question marks use fullwidth characters) and includes a `README.md`, `case.json` manifest, reproducer script, matched control, and `verification.svg` plot. Individual write-ups are in Japanese.
- **Automated CI coverage:** `--check-visuals` verifies exact SVG generator reproducibility for the original 24 cases plus SVG safety and embedding across all cases; `--audit-claims` checks all 159 committed evidence SHA-256 checksums, 24 deep numeric assertions, and folder-level invariants. Entries requiring external packages or weights omit large binaries and record SHA-256 checksums alongside pinned reproduction steps in [REPRODUCE.md](REPRODUCE.md).
- **Non-claims:** These are exploratory candidate notes. No entry makes claims about research misconduct, real-world incidence, or published leaderboard rankings.

Requires Python 3.10 or later. Run the baseline check from the repository root:

```sh
python3 scripts/validate.py --check-catalog --check-visuals --audit-claims --check-readme
```

<details>
<summary>Additional verification & automated doc-sync commands (Lean 4 / Rocq / Z3 / PyTorch CPU)</summary>

```sh
python3 scripts/format_docs.py --check                       # check deterministic case README formatting
python3 scripts/update_readme.py --check                     # check README dropdowns & case metadata sync
python3 scripts/check_formal_axioms.py --target lean         # verify Lean 4 proofs (zero sorry / standard axioms only)
python3 scripts/check_formal_axioms.py --target rocq         # verify Rocq/Coq proofs (zero axioms)
python3 formal/z3/verify_all.py                              # independent Z3 SMT cross-check
python3 scripts/validate.py --run-torch --strict-torch-diff  # also run CPU PyTorch reproducers strictly
```

`--run-torch` requires PyTorch; the formal checks require Lean 4, Rocq/Coq, and Z3 respectively. See [REPRODUCE.md](REPRODUCE.md) for pinned versions and external prerequisites.

</details>

> [!CAUTION]
> **Reminder — AI-generated, not human-reviewed, not definitive claims:** All descriptions, reproducers, formal proofs, and tentative impact tiers in this repository were generated by AI without human review. Treat every summary as a lead to verify with the commands above and the primary sources. Corrections via Issue or PR are welcome.

## License

[MIT](LICENSE). Third-party papers, code, and data referenced here remain under their own terms.
