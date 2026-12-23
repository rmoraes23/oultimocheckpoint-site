from pathlib import Path
from html import escape
from hashlib import sha1
import json
base=Path(__file__).resolve().parent

def read(file):
    return (base/file).read_text(encoding="utf8")

def ident(group,text):
    return group+sha1(text.encode()).hexdigest()[:12]

def field(group,label):
    return f'<label><input class="task" type="checkbox" value="{ident(group,label)}"><span>{escape(label)}</span></label>'

def panel(title,body,cls=""):
    return f'<details class="{cls}"><summary>{title}</summary>{body}</details>'

def maps():
    result={}
    for line in read("mapas.txt").splitlines():
        n,name,*paths=line.split('|')
        branches={int(i):[a,b] for i,a,b in (paths[6:9],paths[9:12])}
        diagram='<div class="diagram">'
        for j,point in enumerate(paths[:6],1):
            diagram+=f'<div><span><b>{j}</b>{escape(point)}</span>'
            if j in branches:
                a,b=branches[j]
                diagram+=f'<em>{escape(a)}<strong>{escape(b)}</strong></em>'
            diagram+='</div>'
        result[int(n)]=panel('Mapa de rota • '+name,diagram+'</div><p class="note">Leia de cima para baixo. Os ramos indicam desvios ou pistas, sem escala. <a href="#atlas">Ver plantas externas ↗</a></p>')
    return result

def table(file,head,group):
    data={}
    for line in read(file).splitlines():
        key,*row=line.split('|')
        data.setdefault(key,[]).append(row)
    block=''
    for key,rows in data.items():
        html='<table><thead><tr>'+''.join(f'<th>{h}</th>' for h in head)+'</tr></thead><tbody>'
        for row in rows:
            html+='<tr>'
            for i,v in enumerate(row):
                cell=field('eq',v) if i==0 and group=='gear' else escape(v)
                html+=f'<td data-label="{head[i]}">{cell}</td>'
            html+='</tr>'
        block+=panel(f'{key} · {len(rows)}',html+'</tbody></table>','filtergroup')
    return block

def extras():
    secrets=''
    for part in read('segredos.txt').split('@')[1:]:
        tag,*items=part.strip().splitlines()
        secrets+=panel(f'{tag} · {len(items)}',''.join(field("sec",x) for x in items),'filtergroup')
    endings=''.join(field('end',s.split('|')[0]) for s in read('finais.txt').strip().splitlines()[:-1])
    output=''
    for slug,title,txt,content in [
        ('atlas','Atlas de dungeons','Abra um esquema para localizar o próximo desvio. Para conferir o desenho das salas, veja os mapas externos do FantasyAnime.','<p><a href="https://fantasyanime.com/squaresoft/ctmaps_dungeon1.htm">Plantas A–F ↗</a> · <a href="https://fantasyanime.com/squaresoft/ctmaps_dungeon2.htm">Plantas G–Z ↗</a> · <a href="https://fantasyanime.com/squaresoft/ctmaps_area.htm">Cidades e áreas ↗</a></p><div class="quick">'+''.join(f'<a href="#map{n}">{n} · {escape(x.split(" • ")[1].split("<")[0])}</a>' for n,x in maps().items())+'</div>'),
        ('bestiario','Bestiário','Busque o inimigo ou a região. O traço indica dado ausente ou nenhuma fraqueza registrada. Em lutas com partes, confira a estratégia do capítulo antes de somar recompensas. Os nomes podem variar por tradução.',table('bestiario.txt',['Inimigo','HP','Fraqueza','EXP','G','TP'],'beast')),
        ('arsenal','Equipamentos','Armas mostram usuário e ataque. Elmos e armaduras mostram defesa. Acessórios mostram o efeito. Marque as peças que já obteve, inclusive formas anteriores de uma arma.',table('equipamento.txt',['Peça','Atributo','Onde obter'],'gear')),
        ('segredos','Segredos por era','Abra a região antes de sair dela. Charm é a técnica de Ayla que rouba itens. Itens agrupados contam como uma tarefa.',secrets),
        ('lista','Checklist de 100%','O cartucho não tem medidor oficial. Aqui, 100% significa concluir todas as metas desta edição ao longo de uma ou mais partidas. Não exige manter itens incompatíveis no mesmo inventário. Não conta todas as variações de cena.','<div id="total"></div><button id="pending">Mostrar somente pendências</button>'+panel('Finais de vitória',endings)+'<p>Marque as etapas no fim de cada capítulo. Para conferir o restante, abra <a href="#arsenal">equipamentos</a> e <a href="#segredos">segredos</a>.</p>'),
        ('videos','Mais SNES no canal','Dois vídeos do O Último Checkpoint para assistir entre partidas. São especiais sobre o console.','<div class="quick"><a href="https://www.youtube.com/watch?v=vxLeZ7_fxyU">▶ Os 10 jogos mais difíceis de zerar no Super Nintendo</a><a href="https://www.youtube.com/watch?v=hlNx83PcfJU">▶ Jogos de Super Nintendo que pareciam impossíveis</a></div>')]:
        search='<input type="search" class="local" placeholder="Filtrar nesta seção…" aria-label="Filtrar '+title+'"><p class="note" aria-live="polite"></p>' if 'filtergroup' in content else ''
        output+=f'<article id="{slug}"><small>Almanaque • SNES</small><h2>{title}</h2><p>{txt}</p>{search}{content}</article>'
    return output

def seo(game,domain):
    url=domain+game['url']
    desc='Detonado de Chrono Trigger do SNES em português. Veja como resolver os puzzles, encontrar baús, vencer Lavos e desbloquear os 12 finais de vitória.'
    img=domain+'/images/posts/chrono-trigger-capa.jpg'
    data={'@context':'https://schema.org','@type':'Article','headline':'Detonado de Chrono Trigger (SNES)','inLanguage':'pt-BR','mainEntityOfPage':url,'description':desc,'image':img,'author':{'@type':'Organization','name':'O Último Checkpoint','url':domain+'/'}}
    return f'<link rel="canonical" href="{url}"><meta name="description" content="{desc}"><meta property="og:url" content="{url}"><meta property="og:title" content="Detonado de Chrono Trigger (SNES)"><meta property="og:image" content="{img}"><meta property="og:type" content="article"><meta property="og:description" content="{desc}"><script type="application/ld+json">{json.dumps(data)}</script>'
