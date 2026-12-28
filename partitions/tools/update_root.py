from pathlib import Path
P=Path(__file__).resolve().parents[2]
en=P/'README.md';zh=P/'README-zh.md'
E=en.read_text(encoding='utf-8');Z=zh.read_text(encoding='utf-8')
if '## Two complementary problems' not in E:
    lines=E.splitlines()
    i=next(i for i,x in enumerate(lines) if x.startswith('# '))
    lines[i]='# Tilings and Partitions of Regular Honeycombs'
    E='\n'.join(lines)+'\n'
    pos=E.index('For a fixed regular face-to-face')
    intro='''This repository explores how the cells of a regular tessellation can be grouped into connected, congruent regions. It covers spherical, Euclidean, and hyperbolic geometries, with constructions, proofs, visualizations, and verification scripts.

## Two complementary problems

| Finite-brick tilings | Finite congruent partitions |
|---|---|
| Each brick consists of exactly **n cells**; congruent bricks tile the entire space. | The entire space is divided into exactly **n regions**, each a connected whole-cell union. |
| [Original interactive gallery](index.html) | [New interactive partition gallery](partitions/index.html) |
| [![Five-cell tiling](2d/h-4-5/n05/preview.svg)](index.html) | [![Seven-part partition](partitions/hyperbolic/2d/h-4-5/preview.svg)](partitions/index.html#hyperbolic/2d/h-4-5) |

**Finite congruent partitions:** [complete spectrum & proofs](partitions/README.md) · [spherical, Euclidean and hyperbolic gallery](partitions/index.html). In particular, spherical spectra are all divisors of the number of cells; Euclidean planar spectra are finite and depend on the grid; hyperbolic planar spectra depend on the vertex valence; all positive integers occur in classical Euclidean and hyperbolic dimensions at least three.

## Finite-brick tilings

'''
    E=E[:pos]+intro+E[pos:];en.write_text(E,encoding='utf-8')
if '## 两条研究主线' not in Z:
    lines=Z.splitlines();i=next(i for i,x in enumerate(lines) if x.startswith('# '));lines[i]='# 正堆砌的密铺与全等分割';Z='\n'.join(lines)+'\n'
    close=Z.index('</div>')+len('</div>')
    intro='''

本仓库研究如何将正堆砌的基本胞组合成连通且全等的区域，涵盖球面、欧氏与双曲几何，收录数学构造、证明、可视化及验证程序。

## 两条研究主线

| 有限砖块密铺 | 有限份全等分割 |
|---|---|
| 每块砖恰含 **n 个基本胞**，由全等连通砖块密铺整个空间。 | 整个空间恰分为 **n 个全等区域**，每个区域为完整胞的面连通并。 |
| [原交互图录](index.html) | [新全等分割图录](partitions/index.html) |
| [![五胞砖](2d/h-4-5/n05/preview.svg)](index.html) | [![七等分](partitions/hyperbolic/2d/h-4-5/preview.svg)](partitions/index.html#hyperbolic/2d/h-4-5) |

**有限份全等分割：** [完整整数谱与证明](partitions/README-zh.md) · [球面、欧氏、双曲交互图录](partitions/index.html)。球面谱为总胞数的正因子，欧氏二维谱依格型而定，双曲二维谱由顶点价判定，经典欧氏和双曲三维以上为全部正整数。

## 有限砖块密铺

'''
    Z=Z[:close]+intro+Z[close:];zh.write_text(Z,encoding='utf-8')
# Keep existing gallery and its paths unchanged, add explicit second entry.
for f in [P/'index.html',P/'tools'/'gallery.html']:
    s=f.read_text(encoding='utf-8-sig')
    if 'href="partitions/index.html"' not in s:
        k=s.lower().find('<body')
        if k>=0:
            k=s.find('>',k)+1
            s=s[:k]+'<div style="padding:8px 16px;background:white;border-bottom:1px solid #d9e0e3;font:13px system-ui"><a href="partitions/index.html" style="color:#16798b">Finite congruent partitions / 有限份全等分割 →</a></div>'+s[k:]
            f.write_text(s,encoding='utf-8')
print('Root bilingual entry points updated.')
