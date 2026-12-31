<div align="center">

# 正堆砌的密铺与全等分割

[English](README.md) · [交互图录](index.html) · [紧致证明](proof/compact/result/定理.md) · [非紧致证明](proof/noncompact/非紧致全谱.md)

![双曲方格 {4,5} 的五格直链](2d/h-4-5/n05/preview.svg)

</div>

本仓库研究如何将正堆砌的基本胞组合成连通且全等的区域，涵盖球面、欧氏与双曲几何，收录数学构造、证明、可视化及验证程序。

## 两条研究主线

| 有限砖块密铺 | 有限份全等分割 |
|---|---|
| 每块砖恰含 **n 个基本胞**，由全等连通砖块密铺整个空间。 | 整个空间恰分为 **n 个全等区域**，每个区域为完整胞的面连通并。 |
| [原交互图录](index.html) | [新全等分割图录](partitions/index.html) |
| [![五胞砖](2d/h-4-5/n05/preview.svg)](index.html) | [![七等分](partitions/hyperbolic/2d/h-4-5/preview.svg)](partitions/index.html#hyperbolic/2d/h-4-5) |

**有限份全等分割：** [完整整数谱与证明](partitions/README-zh.md) · [球面、欧氏、双曲交互图录](partitions/index.html)。球面谱为总胞数的正因子，欧氏二维谱依格型而定，双曲二维谱由顶点价判定，经典欧氏和双曲三维以上为全部正整数。

## 有限砖块密铺



固定正堆砌 T，令 S(T) 为存在某个 n 个完整基本胞经余维一面连接而成的砖，并可用保格刚体全等像严格一重铺满空间的所有正整数 n 的集合。允许反射。

**结论：** 对经典欧氏、双曲紧致正堆砌，有限体积非紧致旗室（包括理想顶点及无限面胞），以及证明中明确可实现的无限体积弦形反射室扩展，S(T) 为全体正整数。无限面胞还有加强结论：给定任意有限胞数面连通形状，均可用自身的全等像铺满。

数量谱是自由选择某种砖形的存在谱，不等同于有限面胞中任意指定砖形均可铺，也不要求紧商周期铺法。图录只展示有限区域内的构造，全空间覆盖由证明给出。证明稿已独立复审并复现算术核验，尚未经同行评审或形式化认证。

## 低维构造图录

点击 **[离线交互图录](index.html)**：欧氏二维密铺根据视口动态生成，可自由平移缩放；双曲二维固定 Poincaré 圆盘，拖曳通过双曲等距变换移动内部图形，按视域动态生成真实全等砖，数值精度不足的远端只显示灰色而不主张归组。四种紧致三维双曲蜂窝采用庞加莱球中的真实曲面，其余三维双曲采用 Klein 模型；灰色背景胞为未归组的有限反射视图，可旋转、调整透明度、独立检查基本胞或将单砖的各胞分色分解。无限面胞仅展示有限真实面窗口（三维）或旗室片段（二维），不会伪装成闭合有界胞。有限份全等分割图录同样支持交互操作。高维保留证明。

### 2D

| 堆砌 | 胞数 | 构造数 | 图录 |
|---|---|---:|---|
| E2 {3,6} | 2, 3, 4, 5, 6 | 5 | [Gallery](2d/e-3-6/README-zh.md) |
| E2 {4,4} | 2, 3, 4, 5, 6 | 5 | [Gallery](2d/e-4-4/README-zh.md) |
| E2 {6,3} | 2, 3, 4, 5, 6 | 5 | [Gallery](2d/e-6-3/README-zh.md) |
| H2 {3,7} | 2, 3, 4, 5, 6 | 5 | [Gallery](2d/h-3-7/README-zh.md) |
| H2 {4,5} | 2, 3, 4, 5, 6, 7, 8 | 26 | [Gallery](2d/h-4-5/README-zh.md) |
| H2 {5,4} | 2, 3, 4, 5, 6 | 5 | [Gallery](2d/h-5-4/README-zh.md) |
| H2 {6,4} | 2, 3, 4, 5, 6 | 5 | [Gallery](2d/h-6-4/README-zh.md) |
| H2 {7,3} | 2, 3, 4, 5, 6 | 5 | [Gallery](2d/h-7-3/README-zh.md) |
| H2 {3,∞} | 2, 3, 4, 5, 6 | 5 | [Gallery](2d/h-3-inf/README-zh.md) |
| H2 {4,∞} | 2, 3, 4, 5, 6 | 5 | [Gallery](2d/h-4-inf/README-zh.md) |
| H2 {5,∞} | 2, 3, 4, 5, 6 | 5 | [Gallery](2d/h-5-inf/README-zh.md) |
| H2 {∞,3} | 2, 3, 4 | 3 | [Gallery](2d/h-inf-3/README-zh.md) |
| H2 {∞,4} | 2, 3, 4 | 3 | [Gallery](2d/h-inf-4/README-zh.md) |
| H2 {∞,∞} | 2, 3, 4 | 3 | [Gallery](2d/h-inf-inf/README-zh.md) |

### 3D

| 堆砌 | 胞数 | 构造数 | 图录 |
|---|---|---:|---|
| E3 {4,3,4} | 2, 3, 4, 5, 6 | 5 | [Gallery](3d/e-4-3-4/README-zh.md) |
| H3 {3,5,3} | 2, 3, 4, 5, 6 | 5 | [Gallery](3d/h-3-5-3/README-zh.md) |
| H3 {4,3,5} | 2, 3, 4, 5, 6 | 5 | [Gallery](3d/h-4-3-5/README-zh.md) |
| H3 {5,3,4} | 2, 3, 4, 5, 6 | 5 | [Gallery](3d/h-5-3-4/README-zh.md) |
| H3 {5,3,5} | 2, 3, 4, 5, 6 | 5 | [Gallery](3d/h-5-3-5/README-zh.md) |
| H3 {3,3,6} | 2, 3, 4, 5, 6 | 5 | [Gallery](3d/h-3-3-6/README-zh.md) |
| H3 {3,4,4} | 2, 3, 4, 5, 6 | 5 | [Gallery](3d/h-3-4-4/README-zh.md) |
| H3 {4,3,6} | 2, 3, 4, 5, 6 | 5 | [Gallery](3d/h-4-3-6/README-zh.md) |
| H3 {5,3,6} | 2, 3, 4, 5, 6 | 5 | [Gallery](3d/h-5-3-6/README-zh.md) |
| H3 {4,4,3} | 2, 3, 4 | 3 | [Gallery](3d/h-4-4-3/README-zh.md) |
| H3 {6,3,3} | 2, 3, 4 | 3 | [Gallery](3d/h-6-3-3/README-zh.md) |
| H3 {6,3,4} | 2, 3, 4 | 3 | [Gallery](3d/h-6-3-4/README-zh.md) |
| H3 {6,3,5} | 2, 3, 4 | 3 | [Gallery](3d/h-6-3-5/README-zh.md) |
| H3 {3,6,3} | 2, 3, 4 | 3 | [Gallery](3d/h-3-6-3/README-zh.md) |
| H3 {4,4,4} | 2, 3, 4 | 3 | [Gallery](3d/h-4-4-4/README-zh.md) |
| H3 {6,3,6} | 2, 3, 4 | 3 | [Gallery](3d/h-6-3-6/README-zh.md) |

## 证明与核验

- [紧致全谱：径向后继及四维单纯形](proof/compact/result/定理.md)
- [欧氏高维：D₄ 与 triality](proof/compact/input/正堆砌块数谱研究/README.md)
- [四维有限匹配算法](proof/compact/result/有限构造.md)
- [紧致证明独立复审](proof/review/审稿记录.md)
- [非紧致全谱](proof/noncompact/非紧致全谱.md)
- [无限体积与实现范围](proof/noncompact/无限体积和实现范围.md)
- [方格直链与周期性](proof/compact/result/直链与周期性.md)

三层原始证明材料分别解压到 `proof/compact`、`proof/review` 和 `proof/noncompact`；`proof/compact/input` 是完整的原计算数据及历史核验器。旧文件中的未解状态只对应当时版本，主结论以当前终审证明为准。原始压缩包仍在上级目录。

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
