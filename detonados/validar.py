from pathlib import Path
from datetime import datetime
import os, shutil
os.environ['CHECKPOINT_ATLAS']='1'
import gerar
from . import biblioteca as b
root=b.site.parent/'previas/chrono-snes/web'
gerar.SAIDA=str(root)
b.assets(root/'detonados')
gerar.escrever('/detonados/', b.central(gerar.SITE))
gerar.escrever('/', '<a href="/detonados/">Detonados</a>')
import re
assert set(b.games)==set(b.renderers)
assert len(set(g['key'] for g in b.games.values()))==len(b.games)
for slug,g in b.games.items():
    html=gerar.pagina_post({'slug':slug},[])
    for rel in re.findall(r'/(images/[^"]+)"',html):
        dest=root/rel
        dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(b.site/'static'/rel,dest)
    assert html.count('class="stage"')==g['count']
    assert 'data:image' not in html and '%%' not in html
    gerar.escrever(g['url'],html)
assert '/detonados/' in gerar.sitemap([])
assert ('Detonados','/detonados/') in gerar.MENU
gerar.escrever('busca.json',gerar.indice_busca([]))
gerar.escrever('_redirects','')
bad=gerar.checar_links()
print(bad)
with (root.parent/'execucoes.log').open('a',encoding='utf8') as log:
    print(datetime.now(),'Teste das rotas',bad,file=log)
assert not bad
