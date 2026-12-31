<div align="center">

# Finite Congruent Partitions of Regular Tessellations

[中文](README-zh.md) · [Interactive gallery](index.html) · [Finite-brick tilings](../README.md)

[![Seven-part partition of {4,5}](hyperbolic/2d/h-4-5/preview.svg)](index.html#hyperbolic/2d/h-4-5)

</div>

A fixed regular face-to-face tessellation is partitioned into exactly **n** nonempty, face-connected, congruent regions. Each region is a union of whole cells; each cell belongs to exactly one region. The congruences preserve the tessellation. Connectivity means adjacency across codimension-one faces, not mere contact at vertices.

This differs from the other topic in the repository, where **n** is the number of cells inside a finite brick and arbitrarily many copies tile the space.

## Complete spectra

Let D(N) denote the positive divisors of N, and P(q) the least odd prime factor of q (infinity if it has none).

| Geometry | Preserving orientation only | Reflections allowed |
|---|---|---|
| Finite spherical regular tessellation, N cells | D(N) | D(N) |
| Euclidean square grid {4,4} | 1, 2, 4 | 1, 2, 4, 8 |
| Euclidean triangular / hexagonal grids | 1, 2, 3, 6 | 1, 2, 3, 4, 6, 12 |
| Hyperbolic plane {p,q}, finite q | 1, all positive even integers, all integers ≥ P(q) | Same |
| Hyperbolic plane {p,∞} | 1, 2 | Same |
| Euclidean dimension ≥ 3 | All positive integers | Same |
| Classical hyperbolic dimension ≥ 3 | All positive integers | Same |

Here the spherical theorem concerns the boundary of an ordinary convex regular polytope, with congruences acting on its entire boundary complex. It does not concern cuts through a solid polytope's interior. Hyperbolic results include the classical convex single-cover tessellations with finite-volume flag simplices, including ideal vertices and infinite-faced cells; **p = ∞ is allowed** in both planar rows. Star honeycombs and multiple covers are outside this statement.

## Gallery

[Higher-dimensional classification and exact spectra](higher-dimensional/README.md).

[Open the interactive gallery](index.html). The number selector lists displayed constructions, not the full infinite spectrum. All finite spherical divisors and all planar Euclidean spectra are visualized. Hyperbolic planar examples use numerical finite Poincaré windows of proven constructions; grid edges and region boundaries can be toggled separately. Spherical 4-polytopes use projection of their actual facet-adjacency graphs, not falsely flattened solids. The three-dimensional Euclidean example includes a layer cutaway; hyperbolic three-dimensional views explicitly distinguish certified samples from analytic spines; the four compact honeycombs use the Poincaré ball with curved cell faces and optional unclassified reflected context. Higher-dimensional results are represented through exact classification and proofs rather than misleading perspective pictures.

| Example | View | Example | View |
|---|---|---|---|
| Dodecahedron | [![Dodecahedron](spherical/2d/s-5-3/preview.svg)](index.html#spherical/2d/s-5-3) | 600-cell adjacency | [![600-cell](spherical/3d/s-3-3-5/preview.svg)](index.html#spherical/3d/s-3-3-5) |
| Square grid | [![Square](euclidean/2d/e-4-4/preview.svg)](index.html#euclidean/2d/e-4-4) | Cubic grid section | [![Cube section](euclidean/3d/e-4-3-4/preview.svg)](index.html#euclidean/3d/e-4-3-4) |
| {4,5} partition | [![Seven parts](hyperbolic/2d/h-4-5/preview.svg)](index.html#hyperbolic/2d/h-4-5) | {3,7} partition | [![Triangular grid](hyperbolic/2d/h-3-7/preview.svg)](index.html#hyperbolic/2d/h-3-7) |
| Infinite-sided {∞,3} | [![Infinite-sided cells](hyperbolic/2d/h-inf-3/preview.svg)](index.html#hyperbolic/2d/h-inf-3) | {3,4,4} certified paths | [![Paths](hyperbolic/3d/h-3-4-4/preview.svg)](index.html#hyperbolic/3d/h-3-4-4) |

## Proofs and reproducibility

- [Unified Euclidean and compact hyperbolic spectrum (Chinese)](proof/connected-partition-spectrum.md): planar boundary trees, free products and closed words; constructive planar spines and higher-dimensional graph extension.
- [Infinite-sided and noncompact hyperbolic extension (Chinese)](proof/noncompact-extension.md): Klein compactification, periodic paths, exact flag-matrix certificates.
- [Finite spherical spectrum (Chinese)](proof/spherical-spectrum.md): three ordinary infinite families and all exceptional cases.
- [Boundary versus solid subdivisions (Chinese)](proof/radial-filling-notes.md): geometric definitions and radial extension.

The mathematical proofs are not claimed as Lean-formalized. The following standard-library Python scripts check their finite certificates and arithmetic identities, rather than substituting finite enumeration for the general proof.

```sh
python partitions/certificates/verify_fixed_tessellation_spectrum.py
python partitions/certificates/verify_paracompact.py
python partitions/certificates/verify_spherical_spectrum.py
```

Rebuild the visual gallery from the repository root using Python 3.10+, NumPy, SciPy and Shapely (existing Coxeter geometry code is reused):

```sh
python partitions/tools/build_spherical.py
python partitions/tools/build_euclidean.py
python partitions/tools/build_hyperbolic2.py
python partitions/tools/build_hyperbolic3.py
python partitions/tools/build_h344_partition_patch.py
python partitions/tools/pack_seed_meshes.py
python partitions/tools/build_catalog.py
```

The full mathematical spectrum is independent of the finite visual windows. The gallery only includes numerical windows that passed their consistency checks. The higher-dimensional proof covers all ordinary spherical families, all ordinary Euclidean regular tessellations, and the four compact H3 examples and 18 noncompact H3–H5 types (along with compact H4 types).
