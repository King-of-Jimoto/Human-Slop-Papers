# Distributed Representations of Words and Phrases and their Compositionality（サブサンプリング確率の負値）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**word2vecのサブサンプリング式 Eq.(5) は、閾値未満の全語彙に対して負の「確率」を返す。**

[原論文](https://arxiv.org/abs/1310.4546) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 数式・証明 (`math`) | `High` | 既知の制約 | `stdlib` | [Lean 4](../formal/lean/Word2VecSubsample.lean) | `arXiv:1310.4546v1; Sec.2.3 Eq.(5)` |

> [!NOTE]
> **既知の制約・議論あり:** このケースは論文・実装上の既知の制約または先行研究で議論されている性質です。
<!-- AUTO-CASE-META:END -->

Sec.2.3 Eq.(5)は語 `w_i` を破棄する確率を

`P(w_i) = 1 − √(t / f(w_i))`　（`t ≈ 10⁻⁵`、`f` はコーパス中の相対頻度）

と定義する。しかし `f(w_i) < t` となる全ての語で `√(t/f) > 1` となり、**P は負になる**。`t=10⁻⁵` での実測値：

| f/t | 0.01 | 0.1 | 0.25 | 0.5 | 1 | 4 | 100 |
|---|---|---|---|---|---|---|---|
| P | −9 | −2.162 | −1 | −0.414 | 0 | 0.5 | 0.9 |

二分法により P=0 の根は `f* = t` に一致する。Zipf語彙では `f < t` の語が**タイプ数の69〜92%**（`N=10^8, V=30k` で `69.38%`、`N=10^9, V=50k〜100k` で `82.45%〜92.35%`）を占めるため、これは限界的な境界ケースではない。

なお実際のサンプリングで `P < 0` となっても単語が複製・増幅されるわけではなく「一切破棄されない（保持率 1）」を意味し、また `f ↦ √(t·f)` は単調増加であるため頻度順位が逆転することもない。ただし文字通りの式 Eq.(5) 自体は `f < t` で `[0, 1]` を逸脱するため確率としてそのままでは成立せず、C 実装（`word2vec.c`）では保持確率 `P_keep(w_i) = √(t/f) + t/f`（`f ≤ t` で `> 1`）と乱数比較する形、または `max(0, 1 − √(t/f))` によるクランプが必要になる。

対照的に `f ≥ t` では P は正しい `[0,1)` の確率となる（`f=4t → 0.5`、`f=100t → 0.9`）。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

- **形式検証（Lean 4）:** [Lean 4](../formal/lean/Word2VecSubsample.lean)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** The subsampling scheme discards word w\_i with probability P(w\_i) = 1 - sqrt(t/f(w\_i)) (Sec. 2.3, Eq. 5), presented directly as a valid discard probability over all corpus frequencies.
- **修正・成立条件:** Eq.(5) is negative for every word with f(w\_i) &lt; t (sqrt(t/f) &gt; 1), which accounts for 69-92% of types in Zipf vocabularies (69.38% at V=30k; 82.45%-92.35% at V=50k-100k). A negative discard probability simply means the word is never discarded (effective keep=1; it does not boost rare words or reverse frequency ranking since sqrt(t\*f) is strictly increasing in f). A valid probability requires clamping P = max(0, 1 - sqrt(t/f)), whereas the reference C implementation word2vec.c uses keep probability sqrt(t/f) + t/f (exceeding 1 for f &lt; t).
- **数値確認:** With t=1e-5, Eq.(5) gives P = -9 at f=t/100, -2.162 at f=t/10, -1 at f=t/4 and -0.414 at f=t/2: negative for every f &lt; t (69.38% of Zipf types at N=1e8, V=30k; 82.45%-92.35% at N=1e9, V=50k-100k), so not a probability.
- **対照条件:** For f &gt;= t, Eq.(5) stays in \[0,1): P=0 at f=t, 0.5 at f=4t, 0.9 at f=100t, 0.968 at f=1000t; the bisection root of P is exactly f\* = t.
- **データ整合性:** Exact assertions check the perfect-square cases (-1 at f=t/4, -9 at f=t/100, 0.5 at f=4t), verify that word2vec.c keep probability sqrt(t/f) + t/f &gt; 1 for f &lt; t (never discarded), and confirm sqrt(t\*f) remains strictly increasing in f (ranking preserved).
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** [Lean 4](../formal/lean/Word2VecSubsample.lean)
- **固定参照:** `arXiv:1310.4546v1; Sec.2.3 Eq.(5)`（[出典](https://arxiv.org/abs/1310.4546)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
