from pathlib import Path
import json
root=Path(__file__).resolve().parents[1]
idx=json.loads((root/'catalog.json').read_text(encoding='utf-8'))
# Each construction can be loaded on demand, even in a file:// browser.
for x in idx:
    q=root/x['slug']; raw=(q/'geometry.json').read_text(encoding='utf-8')
    (q/'geometry.js').write_text('window.__GEOMETRY__='+raw+';',encoding='utf-8')
template=(root/'tools/gallery.html').read_text(encoding='utf-8-sig')
assert template.count('__DATA__')==1
(root/'index.html').write_text(template.replace('__DATA__',json.dumps(idx,ensure_ascii=False,separators=(',',':'),allow_nan=False).replace('</','<\\/')),encoding='utf-8')
print('gallery',len(idx),(root/'index.html').stat().st_size)
