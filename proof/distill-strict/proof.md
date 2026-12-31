# Optimal costs for two one-round T-state factories

**QArena distill** · @dsouvage · revised 30 December 2026

These lower bounds match the complete ordered scores of two public constructions under the [QArena verifier](https://qarena.ai/b/distill/verifier). The first entry refines [christopherhamilton_r’s #44](https://qarena.ai/b/distill/s/44), as credited by its submitter.

| Ranked instance and construction | Cost | Conditional error | Inputs | Rank |
|---|---|---|---|---|
| [tri96-k4-p1000, carlossepulvedamonsalves #45](https://qarena.ai/b/distill/s/45) | 11.495057377649 | 1.37529444177 × 10⁻⁷ | 44 | 11 |
| [tri96-k1-d5-p100, christopherhamilton_r #43](https://qarena.ai/b/distill/s/43) | 80.180663499677 | 1.91759077460 × 10⁻⁷ | 49 | 12 |

The table rounds for display. Section 5 gives exact expressions. The proof uses published finite classifications. The companion computations compare all surviving scores exactly.

## 1. Distinct columns, distance and acceptance

Let k be four or one and let the independent input error rate p be 1/1000 or 1/100, respectively. Take the binary sum of the failed columns. A run is accepted when the sum belongs to D, the subspace spanned by the k logical unit vectors. It has a logical error if this sum is nonzero. Write A for acceptance and B for the probability of sum zero. The objectives are n/(kA), 1−B/A, n, rank, in that order. Both instances require 1−B/A ≤ 10⁻⁶.

The one-output instance explicitly excludes harmful accepted errors of weights one through four. For four outputs, suppose a harmful accepted error of weight at most two exists. Adding it pairs the accepted patterns without fixed points. At least one member of every pair is bad and their probability ratio is at most 999². Hence the conditional error is at least 1/(1+999²), strictly above the threshold. The four-output instance thus requires distance at least three.

Discard zero input columns and cancel equal pairs, leaving m distinct nonzero columns. All parity conditions of degree at most three are unchanged. The distance constraints remain true since a harmful error on the retained positions would have worked before deletion. A basis selected from the remaining stabilizer rows gives exactly the same test. The logical rows are still independent of each other and the stabilizers since their mutual dot-product matrix is the identity and they are orthogonal to the stabilizers. At least one stabilizer is necessary because some logical bit survives and single errors on nonzero columns cannot be accepted.

Adding an independent input cannot raise A. To see this, generate each earlier error by activating its bit independently with probability 2p and giving active bits fair values. For each active set the stabilizer sum is uniform on a subspace. After averaging, zero is still a most likely sum. Adding another column mixes the mass at zero with the mass at a translate, which proves the assertion. The Lean proof uses an independent integer recurrence. We do not assume that deleting inputs preserves the numerical error ceiling. We bound acceptance over the larger class subject only to distance and parity.

## 2. Length and rank reduction

When m ≥ M, choose any M of the remaining columns. No single error on them is accepted. No pair is accepted either, since distinct columns cannot have zero sum and a nonzero accepted sum would violate distance. Consequently, for q = 1−p,

    A ≤ 1 − M p q^(M−1) − binom(M,2) p² q^(M−2).

Use M = 45 for four outputs and 50 for one. The corresponding lower bounds on cost are 11.767909… and 80.798504… . They strictly exceed the target costs. This deals with all larger instances including those with repeated columns.

For a short route to the remaining lengths, use [Wills, Jain and Singh, Classification of Generalised Triorthogonal Codes through Length 54, version 2, pp. 2 and 15, Table II](https://arxiv.org/pdf/2609.30860v2#page=15). Their N is the full row count and their distance is the minimum weight of an accepted harmful error. Our reduced matrices are members of their class, with output T to the fourth tensor power or T by the overlap parities. They have distinct nonzero columns. Their classification includes every output class through the indicated length and excludes distances beyond five in this range. The wider calculation in Section 4 also proves these length and rank restrictions directly using only their counts of unital spaces.

For four T outputs at distance at least three the first possible m is 44, with N ≥ 11 there. For one T output at distance at least five it is 49, with N ≥ 12 there. This use of a Pareto frontier only rules out smaller m or N at that length. A protocol with a worse footprint can still have superior acceptance. All such possibilities are included below.

## 3. From a protocol to the support catalogue

Append the k logical unit vectors as a marked set P, giving a set S of size 48 or 50. Neither duplicates nor zero occur, since every original column has nonzero stabilizer part. Every monomial of degree at most three sums to zero on S modulo two. In particular, the new row weights are even and the constant monomial works since both sizes are even. These conditions are invariant under affine coordinate changes.

Use coordinates on the affine span of S, of dimension d. The affine functions evaluated on S form a unital triorthogonal space of dimension d+1 with distinct columns. The linear span of the original augmented columns has dimension N, since the original rows were independent. Hence d+1 ≥ N. We use the [published support catalogue](https://doi.org/10.6084/m9.figshare.33717319.v1) for all affine classes of size 48 with d ≥ 10 and of size 50 with d ≥ 11. These are mathematical supports of the full augmented rows. Their labels can be changed by an affine map, so the location of the original physical zero relative to this affine span must still be determined.

The packaged records include every sector in those ranges. Coordinate-permutation classes of these spaces correspond to affine-equivalence classes of the supports. A generator matrix with columns (1,x) admits precisely affine changes of x when we require its first row to stay all ones, because affine spanning gives full row rank. Conversely an affine change preserves the space.

The complete audit uses only the number of classes at each size from [Table I, p. 13](https://arxiv.org/pdf/2609.30860v2#page=13). For each supplied support, `strict_classes.py` verifies all monomial sums through degree three, full affine span and distinctness of its points. It then proves pairwise inequivalence by computing affine invariants. It checks 336,988 supports through size 50 and their totals at each size, and recovers the exact file used by the shorter calculation.

The first invariant consists of the size, dimension and multiset of positive pair-difference multiplicities μ, defined in Section 4. Within each tied group the checker then compares these additional invariants in sequence.

1. For each support point x, take the multiset of μ(x+y) for y in S, setting μ(0) to zero. Keep the multiset of these lists over x.
2. Take all weights of affine functions on S with multiplicity.
3. Take the dimension of the space of restrictions to S of polynomials of degree at most two. Affine substitution preserves this space.
4. Repeat the first pointwise comparison with x ranging over the whole affine span.
5. For each affine hyperplane meeting S in at most half its points, take the multiset of positive pair-difference multiplicities inside the intersection. Keep the multiset over the hyperplanes. Including the constant-zero function gives one additional empty intersection for every support.

Every affine bijection permutes the directions, points and hyperplanes involved. Therefore inequivalent invariant values certify inequivalence of the supports. The last step separates every remaining tie. This verifies completeness of the supplied representatives conditional on the published counts alone.

## 4. Marking outputs and locating the origin

Write μ(v) for the number of unordered pairs of different points of S with difference v. Addition in all labels is XOR. The next filters depend only on affine data.

### Four outputs

Let a,b,c,e be the marked points and r their sum. In the original coordinates the points are the four logical units, so they are affinely independent. The direction space E of their affine span has eight elements, namely zero, the six pair sums and r.

Each marked pair difference has multiplicity one. Another pair with the same difference could only be another marked pair, a mixed pair or two physical inputs. The first would give dependence, the second would put a physical input in D, and the third would be a harmful accepted error of weight two. Likewise μ(r)=0. The checker forms the graph whose edges have unique differences, enumerates unordered four-cliques and checks the remaining direction r. This yields 8,648 marked sets on 16 supports, all of dimension ten.

Modulo E, the 44 physical points give different nonzero labels after shifting by a. In every retained case, their pair differences cover every nonzero coset of E in the direction space of S. The checker verifies this by expanding all cosets, and the audit does it by eliminating three independent directions.

If the original physical zero were in the affine span of S, then D would lie in its direction space. D contains E with index two. Some pair of physical inputs would have difference in the other coset of E inside D, again violating the distance. Thus the origin is outside the affine span.

### One output

Write a for the marked point. It cannot be in a parallelogram in S, since the other three points would sum to a and give a harmful accepted triple. Equivalently all 49 pair directions incident to a have multiplicity one. Exactly three marked supports pass.

| Affine dimension | Zero-based index at size 50 | Marked label |
|---|---|---|
| 11 | 521 | 553 |
| 12 | 36 | 80 |
| 13 | 0 | 162 |

Let Y consist of the other points shifted by a. Form the set U containing zero and all sums of two different elements of Y. In each case U+U exhausts the direction space. If the physical zero were in the affine span, the nonzero difference between it and a would equal a sum of two or four distinct elements of Y, after cancelling common terms. An even sum is unaffected by shifting by a. This would give an accepted harmful pair or quadruple. Again the physical origin is outside.

### Wider audit

To avoid the preliminary Pareto argument entirely, start from the bounds m ≤ 44 or m ≤ 49. Append the logical units and, if needed to make the size even, one zero. All monomial sums through degree three vanish on the resulting distinct set. Its size is at most 48 or 50, respectively. The pair filters remain necessary. In the four-output test a pair involving that zero cannot supply an E direction. In the one-output test a parallelogram containing the appended zero and a gives a harmful pair.

The complete `audit.py` scan finds the same 8,648 four-point and three one-point survivors described above. They occur only at sizes 48 and 50, respectively. The same origin exclusions apply even with the extra zero present. In the four-output quotient a pair involving the appended zero cannot realize the extra D coset since that would put a physical input inside D. In the one-output calculation a sum using the appended zero just drops that term. Thus the physical origin must be outside the affine span, which rules out an appended zero. The lengths are exactly 44 and 49, and the ranks are d+1 as claimed.

## 5. Comparing all remaining scores

When the physical zero is outside the affine span, the linear span has dimension d+1. The full row combinations correspond bijectively to affine functions on the d-dimensional labels. Stabilizer combinations correspond to functions vanishing at the marked points. For each function count the ones on physical inputs only. Let U(z) and V(z) sum z raised to these weights over stabilizer and full combinations, respectively. With z=1−2p,

    A = U(z) / 2^(d+1−k),     B = V(z) / 2^(d+1).

Indeed, the parity-zero indicator is the average of the signs over all combinations of the tested rows, and an independent error contributes mean sign 1−2p. The checker also computes each profile directly by propagating integer masses. It lifts each point x to (x,1) and accepts exactly the span of the lifted marked points.

For four outputs we obtain 19 distinct pairs of spectra with 11 distinct acceptance probabilities. The greatest acceptance occurs in 24 marked sets from size 48, dimension 10, index 3825, all with the same full spectrum. Its U is

    1 + z^8 + z^12 + 3z^16 + 22z^20 + 64z^22 + 27z^24 + 9z^28.

For V the nonzero weight multiplicities up to the midpoint are

    0:1, 7:2, 8:1, 12:1, 13:6, 14:18, 15:26, 16:36, 17:72,
    18:96, 19:152, 20:217, 21:254, 22:284.

Reflect the weights below 22 about 22, retaining their coefficients. The next cost is approximately 11.495057424507. The small gap is decided by integer comparison.

For one output the greatest acceptance belongs to the dimension-11 case. Its U is

    1 + 5z^8 + 115z^16 + 1671z^24 + 256z^32.

The second half of V comes from complementing each word, giving V(z) = U(z) + z^49 U(1/z). The other two costs are approximately 80.180679388405 and 80.180687332771.

In both instances the maximal A is attained by the credited construction and the corresponding conditional error is within the ceiling. At maximal A the complete tuple is fixed. Reintroducing any deleted inputs cannot raise A and strictly increases n, so cannot tie the best cost. This proves optimality of all four fields.

## 6. Verification scope and credit

The Python programs implement the finite classification filters and score comparisons. Strict.lean proves acceptance monotonicity for the integer error recurrence, checks pair and length inequalities and compares all primary spectra plus the winning error fractions. Published classification completeness, the geometric reduction and the exhaustive programs remain separate components of the argument.

The underlying classifications are due to Adam Wills, Shubham P. Jain and Shraddha Singh. The included data are a subset of Adam Wills’s [Figshare catalogue](https://doi.org/10.6084/m9.figshare.33717319.v1), with changes described in README.md. Construction credit stays with the submitters and their cited predecessors. OpenAI Codex assisted in developing, implementing and checking the argument. These results concern the stated QArena models and claim no new physical protocol.
