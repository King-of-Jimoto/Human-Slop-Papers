# Fast Transformer Decoding: One Write-Head is All You Need

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**§2.4.1 の `bhmk=bn^2` は論文自身の仮定の下では誤りで、正しくは `bnd` の可能性がある。**

[原論文](https://arxiv.org/abs/1911.02150) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 数式・証明 (`math`) | `Low` | 未確認（未報告候補） | `stdlib` | スクリプト中心 | `arXiv:1911.02150v1` |
<!-- AUTO-CASE-META:END -->

Shazeer (`arXiv:1911.02150v1`) §2.4.1 は `K` と `V` テンソルのサイズを `bhmk=bn^2` と書いている。§2.3.1 の仮定は `m=n`、`k=v=d/h`、`n<=d` なので、`bhmk = bh*n*(d/h) = bnd` であり、`bn^2` と等しいのは `d=n` のときだけである。

1. **数値反例:** 実験設定 `b=1,h=8,n=m=128,k=128,d=1024` では `bhmk=131072`、`bn^2=16384` で8倍（`=d/n`）ずれる。`bnd=131072` が一致する。
2. **対照条件:** `n=d=1024` では `bhmk=1048576=bn^2` となり、印刷式はこの境界でのみ成り立つ。論文の総メモリ式 `Theta(bn^2 d + n d^2)` とも修正値の方が整合する。

![Verification plot](verification.svg)

## 範囲と限界

動機付けの解析中のタイポであり、導出される比やMQAの改善倍率への影響は主張しない。著者 errata は見つからなかった。

## 検証資料

- 再現スクリプト: [reproduce.py](reproduce.py)（Python 3 標準ライブラリのみ、決定的）
- 実行出力: [expected.txt](expected.txt)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** Section 2.4.1 of arXiv:1911.02150v1: the K and V tensors have size bhmk=bn^2.
- **修正・成立条件:** Under m=n and k=d/h, each of K and V has size bhmk=bnd; bn^2 is correct only when d=n. Formalization is out of scope because this is shape arithmetic.
- **数値確認:** Section 2.4.1 says K and V tensors have size bhmk=bn^2. Under the paper's assumptions m=n, k=v=d/h, bhmk=bnd, equal to bn^2 only if d=n. At the experimental setting b=1,h=8,n=m=128,k=128,d=1024: bhmk=131072 but bn^2=16384, off by 8x (=d/n); bnd=131072 matches.
- **対照条件:** At n=d=1024 (h=8,k=128): bhmk=1048576=bn^2, so the printed equality holds only at that boundary. The paper's total-memory formula Theta(bn^2 d + n d^2) is consistent with the corrected bnd.
- **データ整合性:** Integer arithmetic on shapes stated in the paper; boundary control included.
- **再現コマンド:** `python3 reproduce.py` / 比較基準: `expected.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `arXiv:1911.02150v1`（[出典](https://arxiv.org/abs/1911.02150)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
