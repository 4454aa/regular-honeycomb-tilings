# Classical classification and complete spectra / 经典分类与完整整数谱

Every row below admits every positive number of face-connected, orientation-preserving whole-cell regions, unless a finite cell count is specified. / 除给定有限胞数的球面行外，以下均可任意正整数等分。

## Spherical / 球面

| Regular polytope | Boundary dimension | Number of cells | Parts |
|---|---:|---:|---|
| Regular m-gon | 1 | m | divisors of m |
| d-simplex | d−1 | d+1 | divisors of d+1 |
| d-cube | d−1 | 2d | divisors of 2d |
| d-cross-polytope | d−1 | 2^d | divisors of 2^d |
| Dodecahedron | 2 | 12 | divisors of 12 |
| Icosahedron | 2 | 20 | divisors of 20 |
| 24-cell | 3 | 24 | divisors of 24 |
| 120-cell | 3 | 120 | divisors of 120 |
| 600-cell | 3 | 600 | divisors of 600 |

## Euclidean / 欧氏 d ≥ 3

All ordinary Euclidean regular honeycombs: all positive integers. The proof uses a periodic translational symmetry and separated connected seed paths.

## Hyperbolic / 双曲 d ≥ 3

| Dimension | Flag type | Schläfli symbols | Parts |
|---:|---|---|---|
| 3 | Both ideal / 两端理想 | {3,6,3}, {4,4,4}, {6,3,6} | All positive integers |
| 3 | Ideal cell centres / 理想胞心 | {4,4,3}, {6,3,3}, {6,3,4}, {6,3,5} | All positive integers |
| 3 | Compact / 紧致 | {3,5,3}, {4,3,5}, {5,3,4}, {5,3,5} | All positive integers |
| 3 | Ideal vertices / 理想顶点 | {3,3,6}, {3,4,4}, {4,3,6}, {5,3,6} | All positive integers |
| 4 | Ideal cell centres / 理想胞心 | {4,3,4,3} | All positive integers |
| 4 | Compact / 紧致 | {3,3,3,5}, {4,3,3,5}, {5,3,3,3}, {5,3,3,4}, {5,3,3,5} | All positive integers |
| 4 | Ideal vertices / 理想顶点 | {3,4,3,4} | All positive integers |
| 5 | Both ideal / 两端理想 | {3,3,4,3,3}, {3,4,3,3,4}, {4,3,3,4,3} | All positive integers |
| 5 | Ideal cell centres / 理想胞心 | {3,4,3,3,3} | All positive integers |
| 5 | Ideal vertices / 理想顶点 | {3,3,3,4,3} | All positive integers |

The classification concerns convex regular Coxeter flag simplices of finite volume. No higher-dimensional finite-volume regular hyperbolic type occurs beyond dimension five. See [Coxeter (1954)](https://www.mathunion.org/fileadmin/ICM/Proceedings/ICM1954.3/ICM1954.3.ocr.pdf#page=168).

## Proof and verification / 证明与验证

- [General proof / 统一证明](../proof/connected-partition-spectrum.md)
- [Noncompact extension / 非紧致补遗](../proof/noncompact-extension.md)
- [Spherical proof / 球面证明](../proof/spherical-spectrum.md)
- [Exact classifier and path certificates](../certificates/verify_paracompact.py)
- [Spherical certificates](../certificates/verify_spherical_spectrum.py)

[Return to interactive gallery](../index.html)
