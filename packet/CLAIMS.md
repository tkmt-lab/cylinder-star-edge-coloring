# Claim-to-evidence concordance

The eight labels below are the theorem labels in the TeX source. Each archived verification records the verdict on the stated range. The published results are numbered as in [Holub et al., arXiv:2005.02864v2](https://arxiv.org/abs/2005.02864v2).

According to our external verification record, the first four columns of the earlier ProbXiv six-colouring at width 13 and height 12 close to a six-colouring. If the two blocks are compatible in the sense of Lemma 2 of Holub et al., repetition and insertion give the positive widths 4a+13b with nonnegative integer coefficients, including 13, 17 and every width from 36. Vertical repetition and restriction then extend the six-colourings to every cylinder height n ≥ 3 at these widths. The grid lower bound gives equality. The checks below apply to the distributed witnesses. Among widths 20 through 35, these widths together with the known even widths and multiples of three leave 23, 31 and 35. The width-23 block covers these three widths. The obstruction at 19 gives the lower bound for the optimal threshold in Conjecture 1. [Colouring table](https://probxiv.com/problems/star-edge-coloring-of-square-grids-2) · [Height-12 family](https://probxiv.com/problems/star-edge-coloring-of-square-grids-3)

## torus-twelve

**Theorem 1, §2.** For every m ≥ 20, χ′st(C_m □ C_12) = 6. Conjecture 2 admits K=20 and a common existential height 12.

The seed check covers width 13, the contained four-column block and the earlier sufficient range starting at 36. The four progressions and the torus part of upper_ge20 cover every width from 20. Theorem 4 of Holub et al. supplies the subgraph lower bound. Both width-19 blind reports concern the obstruction used for Conjecture 1; Conjecture 2 uses only sufficiency.

Evidence: [witnesses/w4.txt](witnesses/w4.txt), [witnesses/w13.txt](witnesses/w13.txt), [witnesses/w21.txt](witnesses/w21.txt), [witnesses/w22.txt](witnesses/w22.txt), [witnesses/w23.txt](witnesses/w23.txt), [formal/Upper20.lean](formal/Upper20.lean), [kernel acceptance](formal/acceptance.json), [formal/build-record.txt](formal/build-record.txt)

Independent verdicts: [reviews/seeds.md](reviews/seeds.md), [reviews/progressions.md](reviews/progressions.md)

Width-19 scope: [reviews/windows.md](reviews/windows.md), [reviews/stars.md](reviews/stars.md)

## cylinder-upper

**Corollary 2, §3.** For all m ≥ 20 and n ≥ 3, χ′st(C_m □ P_n) = 6. Thus (20,3) suffices in Conjecture 1.

Repeat the height-12 tori and restrict to consecutive rows; the cylinder part of upper_ge20 proves the six-colour upper bound. Holub et al., Theorem 4 gives equality. Both blind width-19 reports are used only for the optimality step in Corollary 8.

Evidence: [witnesses/w13.txt](witnesses/w13.txt), [witnesses/w23.txt](witnesses/w23.txt), [formal/Upper20.lean](formal/Upper20.lean), [kernel acceptance](formal/acceptance.json), [formal/build-record.txt](formal/build-record.txt)

Independent verdicts: [reviews/progressions.md](reviews/progressions.md), [reviews/seeds.md](reviews/seeds.md)

Width-19 scope: [reviews/windows.md](reviews/windows.md), [reviews/stars.md](reviews/stars.md)

## fixed-widths

**Proposition 3, §3.** For m ∈ {13,17,23,31,35} and every n ≥ 3, χ′st(C_m □ P_n) = 6.

The first verification covers widths 13 and 17. The second checks the width-23 seed and its extensions to 31 and 35. Vertical repetition, restriction and the published grid lower bound give equality.

Evidence: [witnesses/w13.txt](witnesses/w13.txt), [witnesses/w23.txt](witnesses/w23.txt), [witnesses/w31.txt](witnesses/w31.txt), [witnesses/w35.txt](witnesses/w35.txt), [formal/Upper20.lean](formal/Upper20.lean), [kernel acceptance](formal/acceptance.json)

Independent verdicts: [reviews/seeds.md](reviews/seeds.md), [reviews/progressions.md](reviews/progressions.md)

## eleven

**Proposition 4, §4.** At circumference 11 the index is 6 for heights 3–8 and 7 for every height from 9 onward.

Independent matching-CNF refutation and a checked selector proof exclude height nine. Larger free heights contain that cylinder. Fig. 8(a), the grid lower bound and Theorem 11 of Holub et al. provide the remaining bounds.

Evidence: [height-eight colour string](witnesses/p8.txt), [joined-proof record](width11/assembly.log), [independent replay](width11/independent.log), [width11/free9.cnf](width11/free9.cnf), [width11/verdicts.json](width11/verdicts.json), [width11/representatives.jsonl.gz](width11/representatives.jsonl.gz), [width11/matching.check.txt](width11/matching.check.txt), [witnesses/vertex_cnf.py](witnesses/vertex_cnf.py)

Independent verdicts: [reviews/progressions.md](reviews/progressions.md)

## nineteen-short

**Proposition 5, §4.** At circumference 19 the cylinder has index 6 for every height from 3 through 16.

The progression report checks the 14-row witness. Item (5) of the finite verification confirms the 16-row witness range. Its conditional height-17 verdict supplies no lower bound here.

Evidence: [witnesses/p14.txt](witnesses/p14.txt), [witnesses/p16.txt](witnesses/p16.txt), [reviews/physical-counts.md](reviews/physical-counts.md)

Independent verdicts: [reviews/progressions.md](reviews/progressions.md), [reviews/finite.md](reviews/finite.md)

## nineteen-periodic

**Theorem 6, §5.** For every integer n ≥ 3, C19 □ C_n has no star edge-coloring with at most six colors and its index is 7.

Both blind reports exclude all periodic heights independently, by the window graph and the vertex-star graph respectively. Theorem 11 of Holub et al. supplies seven colours.

Evidence: [windows/results.json](windows/results.json), [windows/certificates.tar.gz](windows/certificates.tar.gz), [stars/counts.json](stars/counts.json), [stars/proofs.tar.gz](stars/proofs.tar.gz)

Independent verdicts: [reviews/windows.md](reviews/windows.md), [reviews/stars.md](reviews/stars.md)

## nineteen-free

**Theorem 7, §6.** There exists an integer N₀ ≥ 3 such that for every N ≥ N₀ the free cylinder C19 □ P_N has no six-coloring and has index 7.

Both blind reports exclude all sufficiently tall free cylinders. Only the window margins yield 163. The 16-row witness bounds the first impossible height from below; its value remains open in [17,163]. Theorem 11 gives seven colours by restriction.

Evidence: [windows/results.json](windows/results.json), [stars/counts.json](stars/counts.json), [witnesses/p16.txt](witnesses/p16.txt)

Independent verdicts: [reviews/windows.md](reviews/windows.md), [reviews/stars.md](reviews/stars.md)

## optimal-threshold

**Corollary 8, §6.** For each fixed finite integer K₂ ≥ 3, the least nonnegative integer K₁ in Conjecture 1 is 20.

Each blind report gives its own sufficient height at width 19, forcing K₁ ≥ 20. For the same fixed K₂ the four progressions and Lean upper bound cover every width from 20. The grid lower bound gives equality.

Evidence: [windows/results.json](windows/results.json), [stars/counts.json](stars/counts.json), [formal/Upper20.lean](formal/Upper20.lean), [kernel acceptance](formal/acceptance.json), [formal/build-record.txt](formal/build-record.txt)

Independent verdicts: [reviews/progressions.md](reviews/progressions.md), [reviews/windows.md](reviews/windows.md), [reviews/stars.md](reviews/stars.md)
