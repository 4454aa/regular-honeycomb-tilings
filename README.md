<div align="center">

# Tilings and Partitions of Regular Honeycombs

[中文](README-zh.md) · [Interactive gallery](index.html) · [Compact proof](proof/compact/result/定理.md) · [Noncompact proof](proof/noncompact/非紧致全谱.md)

![Five-cell straight-chain tiling in {4,5}](2d/h-4-5/n05/preview.svg)

</div>

This repository explores how the cells of a regular tessellation can be grouped into connected, congruent regions. It covers spherical, Euclidean, and hyperbolic geometries, with constructions, proofs, visualizations, and verification scripts.

## Two complementary problems

| Finite-brick tilings | Finite congruent partitions |
|---|---|
| Each brick consists of exactly **n cells**; congruent bricks tile the entire space. | The entire space is divided into exactly **n regions**, each a connected whole-cell union. |
| [Original interactive gallery](index.html) | [New interactive partition gallery](partitions/index.html) |
| [![Five-cell tiling](2d/h-4-5/n05/preview.svg)](index.html) | [![Seven-part partition](partitions/hyperbolic/2d/h-4-5/preview.svg)](partitions/index.html#hyperbolic/2d/h-4-5) |

**Finite congruent partitions:** [complete spectrum & proofs](partitions/README.md) · [spherical, Euclidean and hyperbolic gallery](partitions/index.html). In particular, spherical spectra are all divisors of the number of cells; Euclidean planar spectra are finite and depend on the grid; hyperbolic planar spectra depend on the vertex valence; all positive integers occur in classical Euclidean and hyperbolic dimensions at least three.

## Finite-brick tilings

For a fixed regular face-to-face tessellation T, let S(T) consist of positive integers n for which a face-connected union of n whole cells tiles the space by congruent, grid-preserving images, without overlap in cell interiors. Reflections are allowed.

**Result:** S(T) is the set of all positive integers for the classical Euclidean and hyperbolic compact tessellations, the finite-volume noncompact Coxeter flag chambers (including infinite-faced cells), and the explicitly realizable infinite-volume string-reflection extensions described in the proof. In the infinite-faced class, every prescribed finite face-connected cell shape admits such a tiling.

This is an existence spectrum of sizes, not a classification of all finite-faced brick shapes or a compact-periodic spectrum. A finite patch renders the construction; the proofs establish the infinite covering. The mathematical drafts have been independently audited within the project and their arithmetic checks replayed; they have not been peer reviewed or formally verified.

## Low-dimensional examples

Open the **[offline interactive gallery](index.html)** to pan the complete Euclidean planar tiling, move a hyperbolic tiling by a disk isometry inside the fixed Poincaré boundary, or rotate and isolate actual 3D cells in the Poincaré ball (the four compact hyperbolic honeycombs) or the Klein model (other hyperbolic cases). Hyperbolic planar brick groups are generated on demand from compact Coxeter or periodic-quotient parameters; gray background cells indicate numerical fallback without a claimed brick assignment. The 3D views offer transparency, cell-by-cell colors and an exploded view for inspecting each brick; a separate reference-cell option shows its true faces. Infinite-faced cells are displayed as finite true-face windows in 3D (flag-chamber samples in 2D), not as closed bounded cells. The finite-partition gallery has matching interactive controls. Higher dimensions remain in the proofs.

### 2D

| Tessellation | Cells | Cases | Gallery |
|---|---|---:|---|
| E2 {3,6} | 2, 3, 4, 5, 6 | 5 | [Gallery](2d/e-3-6/README.md) |
| E2 {4,4} | 2, 3, 4, 5, 6 | 5 | [Gallery](2d/e-4-4/README.md) |
| E2 {6,3} | 2, 3, 4, 5, 6 | 5 | [Gallery](2d/e-6-3/README.md) |
| H2 {3,7} | 2, 3, 4, 5, 6 | 5 | [Gallery](2d/h-3-7/README.md) |
| H2 {4,5} | 2, 3, 4, 5, 6, 7, 8 | 26 | [Gallery](2d/h-4-5/README.md) |
| H2 {5,4} | 2, 3, 4, 5, 6 | 5 | [Gallery](2d/h-5-4/README.md) |
| H2 {6,4} | 2, 3, 4, 5, 6 | 5 | [Gallery](2d/h-6-4/README.md) |
| H2 {7,3} | 2, 3, 4, 5, 6 | 5 | [Gallery](2d/h-7-3/README.md) |
| H2 {3,∞} | 2, 3, 4, 5, 6 | 5 | [Gallery](2d/h-3-inf/README.md) |
| H2 {4,∞} | 2, 3, 4, 5, 6 | 5 | [Gallery](2d/h-4-inf/README.md) |
| H2 {5,∞} | 2, 3, 4, 5, 6 | 5 | [Gallery](2d/h-5-inf/README.md) |
| H2 {∞,3} | 2, 3, 4 | 3 | [Gallery](2d/h-inf-3/README.md) |
| H2 {∞,4} | 2, 3, 4 | 3 | [Gallery](2d/h-inf-4/README.md) |
| H2 {∞,∞} | 2, 3, 4 | 3 | [Gallery](2d/h-inf-inf/README.md) |

### 3D

| Tessellation | Cells | Cases | Gallery |
|---|---|---:|---|
| E3 {4,3,4} | 2, 3, 4, 5, 6 | 5 | [Gallery](3d/e-4-3-4/README.md) |
| H3 {3,5,3} | 2, 3, 4, 5, 6 | 5 | [Gallery](3d/h-3-5-3/README.md) |
| H3 {4,3,5} | 2, 3, 4, 5, 6 | 5 | [Gallery](3d/h-4-3-5/README.md) |
| H3 {5,3,4} | 2, 3, 4, 5, 6 | 5 | [Gallery](3d/h-5-3-4/README.md) |
| H3 {5,3,5} | 2, 3, 4, 5, 6 | 5 | [Gallery](3d/h-5-3-5/README.md) |
| H3 {3,3,6} | 2, 3, 4, 5, 6 | 5 | [Gallery](3d/h-3-3-6/README.md) |
| H3 {3,4,4} | 2, 3, 4, 5, 6 | 5 | [Gallery](3d/h-3-4-4/README.md) |
| H3 {4,3,6} | 2, 3, 4, 5, 6 | 5 | [Gallery](3d/h-4-3-6/README.md) |
| H3 {5,3,6} | 2, 3, 4, 5, 6 | 5 | [Gallery](3d/h-5-3-6/README.md) |
| H3 {4,4,3} | 2, 3, 4 | 3 | [Gallery](3d/h-4-4-3/README.md) |
| H3 {6,3,3} | 2, 3, 4 | 3 | [Gallery](3d/h-6-3-3/README.md) |
| H3 {6,3,4} | 2, 3, 4 | 3 | [Gallery](3d/h-6-3-4/README.md) |
| H3 {6,3,5} | 2, 3, 4 | 3 | [Gallery](3d/h-6-3-5/README.md) |
| H3 {3,6,3} | 2, 3, 4 | 3 | [Gallery](3d/h-3-6-3/README.md) |
| H3 {4,4,4} | 2, 3, 4 | 3 | [Gallery](3d/h-4-4-4/README.md) |
| H3 {6,3,6} | 2, 3, 4 | 3 | [Gallery](3d/h-6-3-6/README.md) |

## Proofs

- [Compact tessellations](proof/compact/result/定理.md): radial successor rule and four-dimensional simplex.
- [Euclidean cases, including D₄ triality](proof/compact/input/正堆砌块数谱研究/README.md).
- [Finite matching algorithm](proof/compact/result/有限构造.md).
- [Independent audit](proof/review/审稿记录.md).
- [Noncompact spectrum](proof/noncompact/非紧致全谱.md) and [geometric realization scope](proof/noncompact/无限体积和实现范围.md).
- [Straight chains and compact quotient restrictions](proof/compact/result/直链与周期性.md).

The original Chinese proof files, exact scripts and all archived input data are kept in the three proof directories. The archived reports may describe the earlier incomplete stage; the current statement is the one in the final audit and extension.

## Verification / 复现

Use Python 3.10+ and install NumPy and SymPy. The proof files and input certificates are preserved byte-for-byte; the exact verification does not depend on the visualization.

```bash
python -B tools/verify_bundle.py
python -B tools/build_visualizations.py
python -B tools/build_h45_catalog.py
python -B tools/compact_hyperbolic_runtime.py
python -B tools/rebuild_3d_cells.py
python -B tools/pack_3d_geometry.py
python -B tools/build_gallery.py
python -B tools/build_readmes.py
```

The optional `python -B tools/verify_bundle.py --legacy` replays the archived search certificates. The historical {4,5} exhaustive-search subtree is ignored by Git and can be restored from the original source ZIP; all files needed by the default checks are tracked. 
