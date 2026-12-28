from pathlib import Path
import argparse,json
p=argparse.ArgumentParser()
p.add_argument('base',type=Path);p.add_argument('output',type=Path)
a=p.parse_args()
root=Path(__file__).resolve().parent/'src'
base=a.base.read_text(encoding='utf-8')
def once(old,new):
    global base
    if base.count(old)!=1: raise ValueError('Expected exactly one insertion point: '+old)
    base=base.replace(old,new,1)
r=json.loads((root/'registry.json').read_text(encoding='utf-8'))
data=json.dumps(r,ensure_ascii=True,separators=(',',':')).replace('<','\\u003c')
lesson=json.dumps(json.loads((root/'office-handoff.json').read_text()),ensure_ascii=True,separators=(',',':')).replace('<','\\u003c')
once('</style>',(root/'bridge.css').read_text()+'</style>')
once('<body>','<body>\n'+(root/'bridge.html').read_text())
once('</body>','<script>\nconst HOME_REGISTRY='+data+';\n'+'const OFFICE_LESSON='+lesson+';\npresets.push(OFFICE_LESSON);sessions.push(C.load(OFFICE_LESSON));current=sessions.length-1;home();\n'+(root/'bridge.js').read_text()+'</script>\n</body>')
with a.output.open('x',encoding='utf-8',newline='\n') as f:f.write(base)
