<div align="center">

# 正堆砌的有限份连通全等分割

[English](README.md) · [交互图录](index.html) · [有限砖块密铺](../README-zh.md)

[![{4,5} 七等分](hyperbolic/2d/h-4-5/preview.svg)](index.html#hyperbolic/2d/h-4-5)

</div>

固定正堆砌，将整个空间恰好分为 **n** 个非空、面连通、全等的区域，每份都是完整基本胞的并，每个胞恰好归属于一份，全等变换保持原堆砌。面连通要求通过余维一公共面相邻，而不是仅在顶点接触。

这与本仓库的另一条主线不同：有限砖块密铺中的 **n** 是每块砖的胞数，砖块可以有无穷多个；这里的 **n** 是整个空间的区域数。

## 完整整数谱

记 D(N) 为 N 的全部正因子，P(q) 为 q 的最小奇素因子（若不存在，取无穷大）。

| 几何 | 仅保向 | 允许反射 |
|---|---|---|
| 有限球面正堆砌，共 N 胞 | D(N) | D(N) |
| 欧氏正方格 {4,4} | 1、2、4 | 1、2、4、8 |
| 欧氏三角格、六角格 | 1、2、3、6 | 1、2、3、4、6、12 |
| 双曲二维 {p,q}，q 有限 | 1、全部正偶数、不小于 P(q) 的正整数 | 同左 |
| 双曲二维 {p,∞} | 1、2 | 同左 |
| 欧氏三维及以上 | 全部正整数 | 同左 |
| 经典双曲三维及以上 | 全部正整数 | 同左 |

球面情形指普通凸正多胞体的边界整胞分组，不是穿过实体内部的自由切割。双曲情形涵盖经典凸、一重、有限体积旗单形的正堆砌，包括理想顶点和无限面胞；二维两行均允许 p=∞。星形、重覆盖等不在本定理范围。

## 可视化

二维双曲图按旗室反射在固定圆盘内动态生成；不同颜色的可见投影面积不代表双曲面积。默认右侧对照同一个全等区域原型，左侧按照真实分割着色，二等分以半转中心取景。三维用完整真实胞或明确标注的有限真实面窗口。

[高维经典分类和完整整数谱](higher-dimensional/README.md)。

[打开交互图录](index.html)，可以选择格型、份数、区域、细格网与粗分界。球面全部有限因子、欧氏二维全部份数均有展示；双曲二维以通过数值窗口核验的典型构造为例。四维多胞体使用真实胞邻接图的投影，明确区分投影和原空间；三维立方格提供剖切和单份隔离，双曲三维区分精确周期路径证书与解析骨架示意；四种紧致蜂窝使用庞加莱球真实曲面，灰色背景胞不代表已归组。高维以完整分类、严格参数构造及证书为主，不用误导性的伪实体图。有限的视窗并非整个无穷区域。

| 示例 | 展示 | 示例 | 展示 |
|---|---|---|---|
| 正十二面体 | [![正十二面体](spherical/2d/s-5-3/preview.svg)](index.html#spherical/2d/s-5-3) | 600胞体邻接图 | [![600胞体](spherical/3d/s-3-3-5/preview.svg)](index.html#spherical/3d/s-3-3-5) |
| 欧氏正方格 | [![正方格](euclidean/2d/e-4-4/preview.svg)](index.html#euclidean/2d/e-4-4) | 立方格剖面 | [![立方格](euclidean/3d/e-4-3-4/preview.svg)](index.html#euclidean/3d/e-4-3-4) |
| 双曲 {4,5} 七分 | [![七分](hyperbolic/2d/h-4-5/preview.svg)](index.html#hyperbolic/2d/h-4-5) | 双曲 {3,7} | [![三角格](hyperbolic/2d/h-3-7/preview.svg)](index.html#hyperbolic/2d/h-3-7) |
| 无限边胞 {∞,3} | [![无限边胞](hyperbolic/2d/h-inf-3/preview.svg)](index.html#hyperbolic/2d/h-inf-3) | {3,4,4} 周期路径 | [![路径](hyperbolic/3d/h-3-4-4/preview.svg)](index.html#hyperbolic/3d/h-3-4-4) |

## 证明

- [固定正堆砌的有限连通全等分割整数谱](proof/connected-partition-spectrum.md)：分界树、自由积闭合词、脊线构造、等变图扩展。
- [无限边胞与非紧致正双曲蜂窝补遗](proof/noncompact-extension.md)：Klein 紧化、周期种子以及有限旗词证书。
- [有限球面正堆砌的整胞连通全等分割谱](proof/spherical-spectrum.md)：通用族和全部例外。
- [整胞分组与实体等分的几何含义](proof/radial-filling-notes.md)：边界复形、实体内部和径向填充的区别。

未进行 Lean 形式化。有限证书和算术检查不替代正文的一般性证明。

从仓库根目录运行（Python 3.10+）：

```bash
python partitions/certificates/verify_fixed_tessellation_spectrum.py
python partitions/certificates/verify_paracompact.py
python partitions/certificates/verify_spherical_spectrum.py
```

重建图录另需 NumPy、SciPy、Shapely：

```bash
python partitions/tools/build_spherical.py
python partitions/tools/build_euclidean.py
python partitions/tools/build_hyperbolic2.py
python partitions/tools/build_hyperbolic3.py
python partitions/tools/build_h344_partition_patch.py
python partitions/tools/pack_seed_meshes.py
python partitions/tools/build_catalog.py
```

有限图录用于直观呈现，不是全部无限谱的计算枚举；完整整数谱见上述证明。
