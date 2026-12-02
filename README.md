# The sharp circumference threshold for six-colour star edge-colourings of cylindrical grids

**Tatsuhiko Takimoto**

Version 1.0.0 — 2026-12-03. DOI: —.

A star edge-colouring is a proper edge-colouring in which every simple four-edge path and every four-cycle uses at least three colours. The [paper](packet/paper.pdf) ([LaTeX source](packet/paper.tex)) shows that every cylinder of circumference at least 20 and height at least 3 has star chromatic index six, and that for each fixed finite integer height threshold of at least three, 20 is the least nonnegative integer circumference threshold in Conjecture 1 of Holub, Lužar, Mihaliková, Mockovčiaková and Soták.

1. For every m ≥ 20, χ′st(C_m □ C_12) = 6. Conjecture 2 admits K=20 and a common existential height 12.
2. For all m ≥ 20 and n ≥ 3, χ′st(C_m □ P_n) = 6. Thus (20,3) suffices in Conjecture 1.
3. For m ∈ {13,17,23,31,35} and every n ≥ 3, χ′st(C_m □ P_n) = 6.
4. At circumference 11 the index is 6 for heights 3–8 and 7 for every height from 9 onward.
5. At circumference 19 the cylinder has index 6 for every height from 3 through 16.
6. For every integer n ≥ 3, C19 □ C_n has no star edge-coloring with at most six colors and its index is 7.
7. There exists an integer N₀ ≥ 3 such that for every N ≥ N₀ the free cylinder C19 □ P_N has no six-coloring and has index 7.
8. For each fixed finite integer K₂ ≥ 3, the least nonnegative integer K₁ in Conjecture 1 is 20.

According to our external verification record, the first four columns of an earlier ProbXiv six-colouring at height 12 and width 13 close to a six-colouring. If the two blocks are compatible in the sense of Lemma 2 of Holub et al., repetition and insertion give all positive widths 4a+13b for nonnegative integers a and b, including every width from 36. The paper cites this material and states the compatibility condition; see [`packet/README.md`](packet/README.md) and Section 1 of the paper.

Not claimed: the first impossible free height at circumference 19 (it lies between 17 and 163 inclusive), all-height torus classifications at other circumferences (a separate paper), Conjecture 3, and priority over the published literature. See [`packet/NOT-CLAIMED.md`](packet/NOT-CLAIMED.md).

## Contents

- [`packet/`](packet/): the distributed packet, unchanged: paper, witnesses, certificates, Lean sources with their build receipt, [claims](packet/claims.json) ([claim concordance](packet/CLAIMS.md)), [computational appendix](packet/APPENDIX.md), [reviews](packet/reviews/), and a [Japanese README](packet/README.ja.md).

## Reproduce

The commands are in [`packet/VERIFY.md`](packet/VERIFY.md). Run them from `packet/` on x86-64 Linux:

```bash
set -eu
python3 -B verify_manifest.py
work=$(mktemp -d)
cp -R . "$work/regenerated"
python3 -B "$work/regenerated/tables.py" --write
cmp paper.tex "$work/regenerated/paper.tex"
sh "$work/regenerated/build.sh" "$work/typeset"
cmp paper.pdf "$work/typeset/paper.pdf"
python3 -B replay.py
python3 -B windows/enumerate.py
python3 -B stars/enumerate.py
python3 -B stars/replay.py
python3 -B formal/verify_receipt.py
python3 -B verify_manifest.py
```

They check every packet file against `packet/MANIFEST.json`, regenerate the tables and rebuild the byte-identical PDF, replay the colourings, selector records and window certificates, rebuild the width-19 band libraries, replay the vertex-star proofs with two checkers, and match the Lean sources to the recorded kernel build. The PDF rebuild needs Debian 13 pdfTeX 1.40.26 and the system Python with pikepdf and fontTools; the other checks use Python 3.12 with NumPy and GNU C++17.

[`.github/workflows/verify.yml`](.github/workflows/verify.yml) runs all fourteen commands in two jobs: the table and PDF rebuild in a Debian 13 container, and the computational replays on Ubuntu 24.04 with its system Python 3.12. The workflow does not recompile the Lean sources; [`packet/formal/README.md`](packet/formal/README.md) gives the kernel build procedure (Lean 4.35.0).

## Authorship and AI assistance

Tatsuhiko Takimoto takes responsibility for the text and its mathematical claims. AI tools assisted with implementation and checking of the finite computations, and an AI-assisted search found colourings at heights 15 and 16 for circumference 19. Claude reviewed the scope of the width-19 conclusion. Codex drafted and revised the manuscript, generated its tables and tested the reproduction commands (see “Methods and authorship” in the paper).

## License

Code and CI: Apache-2.0. Article, original text and data: CC BY 4.0. See [LICENSE](LICENSE), [packet/LICENSE](packet/LICENSE) and the full license texts [Apache-2.0.txt](Apache-2.0.txt), [CC-BY-4.0.txt](CC-BY-4.0.txt). The bundled `packet/tools/cake_lpr` checker and the fonts embedded in the PDF keep their own terms. Cited third-party publications are not redistributed.
