# ColBERT: Efficient and Effective Passage Search via Contextualized Late Interaction over BERT

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**Table 4のm=48行（4 bytes/dimで54 GiBs）は他行との比例関係（約107 GiBs）と両立しない可能性がある。**

[原論文](https://arxiv.org/abs/2004.12832) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| ベンチマーク・表 (`benchmark`) | `Low` | 未確認（未報告候補） | `stdlib` | スクリプト中心 | `arXiv:2004.12832v2` |
<!-- AUTO-CASE-META:END -->

Khattab & Zaharia (`arXiv:2004.12832v2`) Table 4 の re-rank 行は同じ MS MARCO 埋め込みの保存量であり、Space は次元 m × Bytes/Dim に比例するはずである。

1. **数値反例:** 基準行 m=128、4 bytes、286 GiBs から比例計算すると、m=48、4 bytes の行は 286×48/128 = 107.25 GiBs になるはずだが、印刷値は54 GiBsで約半分である。逆に54 GiBsは 286×48/128×2/4 = 53.625 と一致し、Bytes/Dim が2の場合の値である。Bytes/Dim と Space のどちらか一方が誤記であり、論文だけでは特定できない。
2. **対照条件:** 他の re-rank 行は同じ比例計算に一致する（m=128、2 bytes は143 GiBsで印刷値143、m=24、2 bytes は26.8125で印刷値27）。
3. **修正:** 「Bytes/Dim=4なら約107 GiBs、54 GiBsならBytes/Dim=2」のいずれか。既報 errata は見つからなかった。

![Verification plot](verification.svg)

## 範囲と限界

印刷された数値・主張の内部不整合として記録し、実装や実験結果への影響は主張しない。不正の主張もしない。

## 検証資料

- 再現スクリプト: [reproduce.py](reproduce.py)（Python 3 標準ライブラリのみ、決定的）
- 実行出力: [expected.txt](expected.txt)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** Table 4 of arXiv:2004.12832v2: Re-rank Cosine with m=48 and 4 Bytes/Dim takes 54 GiBs, alongside m=128/4 bytes at 286 GiBs.
- **修正・成立条件:** Either Bytes/Dim=4 and Space is about 107 GiBs, or Space=54 GiBs and Bytes/Dim is 2; the printed row cannot have both. No author errata found. Formalization is out of scope because this is table arithmetic.
- **数値確認:** Table 4 re-rank rows store the same MS MARCO embeddings, so Space should scale with dimension m times Bytes/Dim. From the m=128, 4 bytes row (286 GiBs), the m=48, 4 bytes row should be 286\*48/128=107.25 GiBs, but Table 4 prints 54 GiBs, about half. Conversely 54 GiBs matches 2 bytes/dim: 286\*48/128\*2/4=53.625. One of the two cells (Bytes/Dim or Space) is wrong; the paper does not say which.
- **対照条件:** Other re-rank rows follow the same proportionality: m=128, 2 bytes gives 286/2=143 GiBs (printed 143) and m=24, 2 bytes gives 26.8125 (printed 27).
- **データ整合性:** Proportionality recomputed from printed Table 4 rows; punctuation filtering (Section 3.2) does not depend on m or storage precision.
- **再現コマンド:** `python3 reproduce.py` / 比較基準: `expected.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `arXiv:2004.12832v2`（[出典](https://arxiv.org/abs/2004.12832)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
