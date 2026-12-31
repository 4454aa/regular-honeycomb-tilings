from pathlib import Path
import json
root=Path(__file__).resolve().parents[1]
idx=json.loads((root/'catalog.json').read_text(encoding='utf-8'))
common='''## Verification / 复现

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
'''
header_en='''<div align="center">

# Regular honeycomb tilings by congruent connected cell unions

[中文](README-zh.md) · [Interactive gallery](index.html) · [Compact proof](proof/compact/result/定理.md) · [Noncompact proof](proof/noncompact/非紧致全谱.md)

![Five-cell straight-chain tiling in {4,5}](2d/h-4-5/n05/preview.svg)

</div>

For a fixed regular face-to-face tessellation T, let S(T) consist of positive integers n for which a face-connected union of n whole cells tiles the space by congruent, grid-preserving images, without overlap in cell interiors. Reflections are allowed.

**Result:** S(T) is the set of all positive integers for the classical Euclidean and hyperbolic compact tessellations, the finite-volume noncompact Coxeter flag chambers (including infinite-faced cells), and the explicitly realizable infinite-volume string-reflection extensions described in the proof. In the infinite-faced class, every prescribed finite face-connected cell shape admits such a tiling.

This is an existence spectrum of sizes, not a classification of all finite-faced brick shapes or a compact-periodic spectrum. A finite patch renders the construction; the proofs establish the infinite covering. The mathematical drafts have been independently audited within the project and their arithmetic checks replayed; they have not been peer reviewed or formally verified.

## Low-dimensional examples

Open the **[offline interactive gallery](index.html)** to pan the complete Euclidean planar tiling, move a hyperbolic tiling by a disk isometry inside the fixed Poincaré boundary, or rotate and isolate actual 3D cells in the Poincaré ball (the four compact hyperbolic honeycombs) or the Klein model (other hyperbolic cases). Hyperbolic planar brick groups are generated on demand from compact Coxeter or periodic-quotient parameters; gray background cells indicate numerical fallback without a claimed brick assignment. The 3D views offer transparency, cell-by-cell colors and an exploded view for inspecting each brick; a separate reference-cell option shows its true faces. Infinite-faced cells are displayed as finite true-face windows in 3D (flag-chamber samples in 2D), not as closed bounded cells. The finite-partition gallery has matching interactive controls. Higher dimensions remain in the proofs.
'''
header_zh='''<div align="center">

# 正堆砌的连通单砖块数谱

[English](README.md) · [交互图录](index.html) · [紧致证明](proof/compact/result/定理.md) · [非紧致证明](proof/noncompact/非紧致全谱.md)

![双曲方格 {4,5} 的五格直链](2d/h-4-5/n05/preview.svg)

</div>

固定正堆砌 T，令 S(T) 为存在某个 n 个完整基本胞经余维一面连接而成的砖，并可用保格刚体全等像严格一重铺满空间的所有正整数 n 的集合。允许反射。

**结论：** 对经典欧氏、双曲紧致正堆砌，有限体积非紧致旗室（包括理想顶点及无限面胞），以及证明中明确可实现的无限体积弦形反射室扩展，S(T) 为全体正整数。无限面胞还有加强结论：给定任意有限胞数面连通形状，均可用自身的全等像铺满。

数量谱是自由选择某种砖形的存在谱，不等同于有限面胞中任意指定砖形均可铺，也不要求紧商周期铺法。图录只展示有限区域内的构造，全空间覆盖由证明给出。证明稿已独立复审并复现算术核验，尚未经同行评审或形式化认证。

## 低维构造图录

点击 **[离线交互图录](index.html)**：欧氏二维密铺根据视口动态生成，可自由平移缩放；双曲二维固定 Poincaré 圆盘，拖曳通过双曲等距变换移动内部图形，按视域动态生成真实全等砖，数值精度不足的远端只显示灰色而不主张归组。四种紧致三维双曲蜂窝采用庞加莱球中的真实曲面，其余三维双曲采用 Klein 模型；灰色背景胞为未归组的有限反射视图，可旋转、调整透明度、独立检查基本胞或将单砖的各胞分色分解。无限面胞仅展示有限真实面窗口（三维）或旗室片段（二维），不会伪装成闭合有界胞。有限份全等分割图录同样支持交互操作。高维保留证明。
'''
def table(lang):
    parts=[]
    groups={}
    for x in idx:
        g=x['slug'].rsplit('/',1)[0];groups.setdefault(g,[]).append(x)
    for d in [2,3]:
        parts.append(f'\n### {d}D\n')
        parts.append('| '+('堆砌 | 胞数 | 构造数 | 图录 |' if lang=='zh' else 'Tessellation | Cells | Cases | Gallery |'))
        parts.append('|---|---|---:|---|')
        for g,xx in groups.items():
            x=xx[0]
            if x['dimension']!=d:continue
            ns=', '.join(map(str,sorted(set(r['n'] for r in xx))))
            geom='H' if '/h-' in g else 'E'
            readme='README-zh.md' if lang=='zh' else 'README.md'
            parts.append(f"| {geom}{d} {x['name']} | {ns} | {len(xx)} | [Gallery]({g}/{readme}) |")
    return '\n'.join(parts)+'\n'
def group_readmes():
    groups={}
    for x in idx:groups.setdefault(x['slug'].rsplit('/',1)[0],[]).append(x)
    for g,xx in groups.items():
        name=xx[0]['name'];d=xx[0]['dimension'];q=root/g
        for lan in ('zh','en'):
            zh=lan=='zh'
            lines=[f'# {name}', '', ('[返回图录](../../README-zh.md) · [交互页](../../index.html#'+xx[0]['slug']+')' if zh else '[Back to gallery](../../README.md) · [Interactive view](../../index.html#'+xx[0]['slug']+')'),'']
            if g=='2d/h-4-5':
                lines+=['## '+('认证砖形' if zh else 'Certified brick shapes'),'',
                    ('紧商证书涵盖 1–7 格共 110 种砖形；6 格和 7 格的图录是已有认证子集，并非全分类。另有径向定理给出的任意长度直链示例。' if zh else 'The compact-quotient certificates cover 110 shapes of sizes 1–7, with incomplete classifications for sizes 6 and 7. The radial theorem gives arbitrary-length bars.'),'']
                for n,count in enumerate([1,1,2,5,16,30,55],1):lines.append(f'- [{n} · {count} shapes](shapes-n{n:02d}.svg)')
                lines+=['','[Certificates](certificates/)','']
            lines+=['## '+('构造展示' if zh else 'Construction examples'),'']
            for row in sorted(xx,key=lambda r:(r['n'],r['method'])):
                loc=row['slug'].rsplit('/',1)[-1]
                lines += [f'### n = {row["n"]} · {row["method"]}','',f'[![n = {row["n"]}]({loc}/preview.svg)]({loc}/demo.html)','',f'[SVG]({loc}/preview.svg) · [JSON]({loc}/geometry.json) · [Demo]({loc}/demo.html)','']
            (q/('README-zh.md' if zh else 'README.md')).write_text('\n'.join(lines),encoding='utf-8')
group_readmes()
proof_zh='''## 证明与核验

- [紧致全谱：径向后继及四维单纯形](proof/compact/result/定理.md)
- [欧氏高维：D₄ 与 triality](proof/compact/input/正堆砌块数谱研究/README.md)
- [四维有限匹配算法](proof/compact/result/有限构造.md)
- [紧致证明独立复审](proof/review/审稿记录.md)
- [非紧致全谱](proof/noncompact/非紧致全谱.md)
- [无限体积与实现范围](proof/noncompact/无限体积和实现范围.md)
- [方格直链与周期性](proof/compact/result/直链与周期性.md)

三层原始证明材料分别解压到 `proof/compact`、`proof/review` 和 `proof/noncompact`；`proof/compact/input` 是完整的原计算数据及历史核验器。旧文件中的未解状态只对应当时版本，主结论以当前终审证明为准。原始压缩包仍在上级目录。
'''
proof_en='''## Proofs

- [Compact tessellations](proof/compact/result/定理.md): radial successor rule and four-dimensional simplex.
- [Euclidean cases, including D₄ triality](proof/compact/input/正堆砌块数谱研究/README.md).
- [Finite matching algorithm](proof/compact/result/有限构造.md).
- [Independent audit](proof/review/审稿记录.md).
- [Noncompact spectrum](proof/noncompact/非紧致全谱.md) and [geometric realization scope](proof/noncompact/无限体积和实现范围.md).
- [Straight chains and compact quotient restrictions](proof/compact/result/直链与周期性.md).

The original Chinese proof files, exact scripts and all archived input data are kept in the three proof directories. The archived reports may describe the earlier incomplete stage; the current statement is the one in the final audit and extension.
'''
(root/'README.md').write_text(header_en+table('en')+'\n'+proof_en+'\n'+common,encoding='utf-8')
(root/'README-zh.md').write_text(header_zh+table('zh')+'\n'+proof_zh+'\n'+common,encoding='utf-8')



