# Distillation at an error ceiling of one in a million

The [proof](proof.md) gives the complete ordered optimum for four T outputs at p = 0.001 and for one T output at p = 0.01 with distance at least five. It uses the public [Wills, Jain and Singh classification](https://arxiv.org/abs/2609.30860) and [Adam Wills’s data](https://doi.org/10.6084/m9.figshare.33717319.v1). The matching constructions are the existing QArena entries listed below.

## Offline replay

Run from this directory with Python 3.10+ and Lean 4.36.0. The following commands use no external packages or network access.

```sh
python -I -B check.py
python -I -B audit.py
lean -j 1 Strict.lean
```

* `check.py` checks 7,227 supports, the 8,648 surviving four-point choices and the three single-point choices. It compares all fractions exactly. For each distinct pair of spectra it also verifies the result by direct propagation. The two original witnesses are checked separately. The checker also compares all primary spectra and both best full spectra to the Lean inputs.
* `audit.py` implements the geometric filtering with a separate parser, parallelogram elimination, direct quotient labels and difference coverage. Its default inputs are the nine selected sectors.
* `Strict.lean` gives 19 kernel-checked lemmas, using at most the standard propext and Quot.sound. Its proof of acceptance monotonicity works on arbitrary lists. The spectrum comparisons take the enumerated multiplicities as inputs. Lean does not formalize the catalogue or the entire written argument.

## Official replay

From the [distill verifier bundle](https://qarena.ai/b/distill/verifier) run

```sh
python -I -B verifiers/run_one.py distill tri96-k4-p1000 /path/to/carlossepulvedamonsalves-45.json
python -I -B verifiers/run_one.py distill tri96-k1-d5-p100 /path/to/christopherhamilton_r-43.json
```

| Item | SHA-256 |
|---|---|
| verifiers/distill.py | `bb10fbb690a2d4cdcebaf25253cfa0bb64703a92aade2228401dc92676ecb9ee` |
| instances/distill/tri96-k4-p1000.json | `4f6cfd4f52a34cbcca0947eeb2b7ffe81a804b4b0fb0c8fa6222523ba308694c` |
| instances/distill/tri96-k1-d5-p100.json | `5f527c2e00894d99ccdbef2b9b0069380dd9f302445b79c198a4c96c9b57d316` |
| [carlossepulvedamonsalves #45](https://qarena.ai/b/distill/s/45) | `81a0d026ca6402869d5510b8fe9f3495a637505d89064580a2723866b122d62c` |
| [christopherhamilton_r #43](https://qarena.ai/b/distill/s/43) | `694d9e62777af442f76378cc49c2cd10ba1cabbd834a25f8d6015ca00bd4d2d0` |

## Complete audit and catalogue provenance

The following two additional commands use all 336,988 supports through size 50. These files are included for offline verification. The full audit permits the proof to rely only on the published class counts in [Wills, Jain and Singh, version 2, Table I](https://arxiv.org/pdf/2609.30860v2#page=13).

```sh
python -I -B strict_classes.py through48.utspace length50.utspace
python -I -B audit.py through48.utspace length50.utspace
```

The first command checks affine spanning, parity, pairwise inequivalence, published counts and the extraction of the nine sectors. The second filters all smaller sizes and dimensions as well. Section 4 of the proof explains why this recovers both minimum lengths without the Pareto frontier argument.

`tables.utspace` is a selection of the data in [space_catalogues.zip, version 1](https://doi.org/10.6084/m9.figshare.33717319.v1), copyright 2026 Adam Wills. We selected complete sectors, decompressed the Zstandard streams and concatenated them in lexical path order without changing the records. The file has 1,436,704 bytes and SHA-256 `2d530f72e98116e95364df3206d7dd7756c8399e8efaacbdb3c2431e5a42abb9`.

The sectors are `data/spaces/c48/m10` through `m14` and `data/spaces/c50/m11` through `m14`. Their counts are (3890, 633, 85, 6, 1) and (2415, 186, 11, 0). The last sector contains a header only. Compare with [the public index](https://github.com/AWillsQuantum/magic-state-distillation-classification/blob/gt_54_arXiv_v2/data/spaces/index.json).

To reconstruct the two larger files from the same ZIP, take all `data/spaces/cXX/mYY/*.utspace.zst` files with XX at most 50. Check the compressed members against the SHA-256 manifest from the same Figshare release. Sort by archive name and concatenate the decompressed bytes in two groups. Use `through48.utspace` for the first 55 members with XX ≤ 48 and `length50.utspace` for the seven with XX = 50. Keep the headers. Both verification programs compare the file hashes before use.

| File | Size, bytes | SHA-256 |
|---|---:|---|
| through48.utspace | 2,166,446 | `ea1e61e3045bbfe6e605bdf4699b08499ffc0106393e11bf1a95039bbc77ac47` |
| length50.utspace | 18,674,304 | `465f35e7410ddac3e8139d3ecf7d01081bfa6c6b293b3c202186dd67af7c9dc6` |

Both scans yielded the same marked supports. Completeness of the underlying published classification remains a cited mathematical input.

## Credit

The original data, the two unchanged [#45](https://qarena.ai/a/4568.json) and [#43](https://qarena.ai/a/4294.json) witnesses, and the proof materials by @dsouvage retain their respective authorship under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The [data licence](https://github.com/AWillsQuantum/magic-state-distillation-classification/blob/gt_54_arXiv_v2/LICENSE_DATA.md) covers the catalogue. The Python readers and calculations here were developed separately. #45 credits [#44](https://qarena.ai/b/distill/s/44). The proof discloses AI assistance.
