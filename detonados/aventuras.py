from .atlas import read,base,escape,field
from base64 import b64encode
import json
from pathlib import Path
from .almanaque import upgrade

def build(folder=None, *, game=None, domain=None):
    site=base.parent
    pages=[]
    for z in [True,False]:
        code='zelda' if z else 'terranigma'
        if game and game['code']!=code: continue
        title='The Legend of Zelda: A Link to the Past' if z else 'Terranigma'
        data=read(code+'.txt').strip().splitlines()
        year='1991 • Japão / 1992 • EUA' if z else '1995 • Japão / 1996 • Europa'
        team='Nintendo EAD • Nintendo' if z else 'Quintet • Enix no Japão e Nintendo na Europa'
        art='ZELDA<br><b>A LINK TO THE PAST</b>' if z else 'TERRA<b>NIGMA</b>'
        src='https://zeldauniverse.net/guides/a-link-to-the-past/walkthrough/' if z else 'https://shrines.rpgclassics.com/snes/terranigma/windex.shtml'
        ref='Zelda Universe' if z else 'RPGClassics'
        intro='Da primeira noite de chuva à flecha de prata. Encontre o objeto de cada templo e saiba quando atravessar o espelho.' if z else 'De Crysta ao fim do mundo. Siga as pistas para restaurar os continentes, reunir as cinco pedras e voltar para casa.'
        extra='''Garrafa • compre na praça de Kakariko por 100 rupees
Garrafa • porta dos fundos da taverna
Garrafa • nade sob a ponte a leste da casa e fale com o homem
Garrafa • leve o baú da ferraria escura ao homem na entrada do deserto depois de reunir os ferreiros
Magic Powder • entregue o cogumelo do bosque à bruxa e volte à loja
Meia magia • martele a estaca junto à ferraria, caia no poço e use o pó no altar
Magic Cape • corra contra a lápide cercada de pedras escuras no cemitério
Cane of Byrna • caia da saliência ao sul do portal da montanha e atravesse os espinhos com a capa
Quake • jogue uma placa no círculo de pedras do lago a nordeste no mundo escuro
Bombos • use o espelho no penhasco ao sul do deserto e leia o monólito
Ether • atravesse a ponte à esquerda da torre de Hera e leia a pedra
Bug Net • visite o menino doente de Kakariko com uma garrafa
Magic Boomerang • jogue o bumerangue na fonte da cachoeira perto de Zora e diga a verdade
Ice Rod • exploda a parede no nordeste do lago Hylia
Flippers • guarde 500 rupees para Zora
Tempered Sword • reúna os dois ferreiros e pague pela melhoria
Golden Sword • ofereça a espada temperada à fada da pirâmide
Silver Arrows • ofereça o arco à mesma fada''' if z else '''Mu • restaure a ilha antes de abandonar o submundo
Polinésia • explore os desvios antes de deixar Crysta
GrassPin • converse com a árvore após derrotar Parasite
Ra Armor • visite a loja de Evegreen após restaurar as plantas
Magirock • pegue o cristal sobre a ponte do Colorado
Magirock • prédio noroeste de Liotto
Magirock • vença o minijogo Cream-a-cat em Liotto
Waterpin • fale com as sereias depois de vencer o peixe
Enbu Pike • desembarque em Mu após conseguir o barco
Sea Mail • explore a caverna do polo sul
Speed Shoes • ilha a noroeste da Austrália
Starstone • aldeia de gelo na Groenlândia
Starstone • complete o resgate nos esgotos de Neotokio
Starstone • aceite uma taça em Astarica
Starstone • fale com o cientista no topo de Airsrock
Starstone • entrada escondida no nordeste do Saara
Airfield Plans • visite Will na casa a nordeste de Freedom depois da reconstrução de Nirlake
Hero Armor • confira a armadura ao despertar em Storkolm'''
        imgs={1:('zelda-a-link-to-the-past-snes-gameplay-01','Link em Hyrule'),5:('07','A espada no bosque'),6:('09','O outro lado do espelho'),14:('12','A pirâmide'),15:('11','Ganon')} if z else {1:('terranigma-snes-cartucho-esquecido-crysta','A aldeia de Crysta'),17:('terranigma-snes-cartucho-esquecido-chefe','O combate na água'),18:('terranigma-snes-cartucho-esquecido-mapa-mundi','Navegação pelo mundo')}
        def asset(path,kind='image/jpeg'):
            if game:
                if kind=='font/ttf': return '/detonados/pixel.ttf'
                return '/'+path.relative_to(site/'static').as_posix()
            return 'data:'+kind+';base64,'+b64encode(path.read_bytes()).decode()
        def picture(i):
            name,label=imgs[i]
            sub='historias/zelda-a-link-to-the-past-a-historia-completa/' if name.isdigit() else 'posts/'
            return asset(site/'static/images'/sub/(name+'.jpg'))
        nav=body=loot=best=''
        for n,line in enumerate(data,1):
            h,a,b,c,item,*steps=line.split('|')
            assert len(steps)==3
            name,loc=item.split(' • ')
            nav+=f'<a href="#c{n}"><b>{n:02}</b> {h}</a>'
            body+=f'<article id="c{n}"><small>Etapa {n:02} / {len(data)}</small><h2>{h}</h2><div class="path">{a} → {b} → {c}</div>'
            if n==len(data):body+='<details class="guard"><summary>Revelar o confronto final</summary>'
            body+='<details><summary>Mapa de rota e objetivo</summary><div class="diagram">'+''.join(f'<div><span><b>{j}</b>{v}</span><em>{hint}</em></div>' for j,(v,hint) in enumerate([(a,'Partida'),(b,'Passagem'),(c,'Destino')],1))+f'</div><strong>{item}</strong></details>'
            if n in imgs:
                id='hero' if n==1 else 'img'+str(n)
                body+=f'<figure><button class="photo"><img id="{id}" src="{picture(n)}" alt="{imgs[n][1]}"></button><figcaption>{imgs[n][1]} · ampliar ↗</figcaption></figure>'
            for j,t in enumerate(steps,1):
                if j==3:body+=f'<section><small>Último trecho</small><h3>{c}</h3><p>{t}</p></section>'
                else:body+=f'<div class="step"><b>0{j}</b><span>{t}</span></div>'
            if n==len(data):body+='</details>'
            body+=f'<label><input type="checkbox" class="stage" value="c{n}"> Concluí esta etapa</label></article>'
            loot+=f'<tr><td><a href="#c{n}">{name}</a></td><td>{loc}</td></tr>'
            if n in ([2,3,4,5,6,7,8,9,11,12,13,15] if z else [2,3,4,5,6,7,8,9,10,11,15,23]):
                best+=f'<details><summary>{c}</summary><p>{steps[-1]}</p><a href="#c{n}">Abrir etapa {n}</a></details>'
        s=read('modelo.html')
        s=s[:s.index('<div class="tag">')]+f'<div class="tag">DETONADO • SNES • {year[:4]}</div><h1>{art}</h1><p>{intro}</p>'+s[s.index('<a class="action"'):]
        s=s[:s.index('<h4>Almanaque')]+f'<a href="#lista">Checklist de extras</a><a href="#itens">Itens e objetivos</a><a href="#chefes">Chefes</a><h4>Campanha</h4>{nav}<a href="#fontes">Referências</a>'+s[s.index('<p hidden id="empty">'):]
        vid='https://www.youtube.com/@o_ultimocheckpoint/search?query=zelda' if z else 'https://www.youtube.com/watch?v=c7HmyDcNX9Y'
        cta='Procurar Zelda no canal' if z else 'Assistir ao vídeo de Terranigma'
        manual='Use a versão americana do SNES. No mapa, confira o número do cristal antes de cruzar o portal. A chave grande abre o baú especial e as fechaduras grandes da mesma dungeon.' if z else 'Usamos a versão europeia em inglês. Abra a caixa e equipe o item no espaço ativo antes de falar com o personagem. Na loja de magia, os Magirocks usados em anéis voltam depois que a magia se esgota.'
        main=f"""<main><article id="ficha"><small>Ficha técnica • Super Nintendo</small><h2>{title}</h2><p>{team}<br>{year}<br>{'Ação e aventura' if z else 'RPG de ação'} • 1 jogador</p><p>{manual}</p><div class="quick"><a href="#lista">Extras</a><a href="#itens">Itens</a><a href="#chefes">Chefes</a><a href="{vid}">▶ {cta}</a></div><p class="note">O navegador guarda as etapas neste arquivo. A busca também encontra spoilers.</p></article>{body}
        <article id="lista"><h2>Checklist de extras</h2><strong id="done"></strong><progress id="bar"></progress><button id="pending">Mostrar pendências</button><details open><summary>Itens e desvios</summary>{''.join(field('bonus',x) for x in extra.splitlines())}</details></article>
        <article id="itens"><h2>Itens e objetivos</h2><table><tbody>{loot}</tbody></table></article><article id="chefes"><h2>Chefes</h2>{best}</article>
        <article id="fontes"><h2>Referências</h2><a href="{src}">{ref} • detonado</a><p>Imagens do acervo editorial de O Último Checkpoint. Direitos dos respectivos proprietários.</p><details><summary>Pixelify Sans</summary><pre>%%license%%</pre></details></article>"""
        s=s[:s.index('<main>')]+main+s[s.index('</main>'):]
        js="""const tasks=all('.task'),bonus=key+'-extras'
        let checked=[],hide=false
        try{checked=JSON.parse(localStorage.getItem(bonus))||[]}catch{}
        function update(){let a=tasks.filter(t=>t.checked).map(t=>t.value)
        $('#done').textContent=a.length+' de '+tasks.length+' extras'
        $('#bar').max=tasks.length;$('#bar').value=a.length
        tasks.forEach(t=>t.parentElement.hidden=hide&&t.checked)
        try{localStorage.setItem(bonus,JSON.stringify(a))}catch{}}
        tasks.forEach(t=>{t.checked=checked.includes(t.value);t.onchange=update})
        $('#pending').onclick=()=>{hide=!hide;$('#pending').textContent=hide?'Ver todos':'Mostrar pendências';update()}
        update()"""
        css=read('atlas.css')+'h1{font-size:clamp(38px,6vw,82px)}h1 b{color:' + ('#9be6a3;font-size:.56em' if z else '#64deec')+'} #bar{display:block} #centralLink{font-size:13px}'
        s=s.replace("$('.game img').src=$('#hero').src",'').replace('Chrono Trigger',title).replace('#finais','#lista').replace('Ver finais','Ver extras').replace('Ficha, comandos e equipe','Ficha técnica').replace('>Detonados</a></header>','>Central</a></header>')
        for k,v in dict(meta='<meta name="robots" content="noindex"><meta name="description" content="'+intro+'">',font=asset(site/'fontes/PixelifySans.ttf','font/ttf'),sheet=css,start='#topo',central='Central.html',hub='',num=str(len(data)),license=escape((site/'fontes/OFL-PixelifySans.txt').read_text('utf8')),key='checkpoint-'+code+'-snes',scripts=js).items():s=s.replace('%%'+k+'%%',v)
        assert '%%' not in s
        s=upgrade(code,s)
        if game:
            url=domain+game['url']
            image=domain+game['image']
            schema={'@context':'https://schema.org','@type':'Article','headline':'Detonado de '+title,'inLanguage':'pt-BR','mainEntityOfPage':url,'description':intro,'image':image,'author':{'@type':'Organization','name':'O Último Checkpoint','url':domain+'/'}}
            meta=f'<link rel="canonical" href="{url}"><meta property="og:type" content="article"><meta property="og:title" content="Detonado de {title}"><meta property="og:url" content="{url}"><meta property="og:image" content="{image}"><meta property="og:description" content="{intro}"><script type="application/ld+json">{json.dumps(schema)}</script>'
            return s.replace('<meta name="robots" content="noindex">',meta).replace('Central.html','/detonados/').replace('href="#topo"><b>⚑','href="/"><b>⚑')
        (folder/(code+'.html')).write_text(s,'utf8')
        pages.append(f'<div class="game"><img src="{picture(1)}" alt="{title}"><div><small>Super Nintendo • {year[:4]}</small><h2>{title}</h2><p>{len(data)} etapas • {len(extra.splitlines())} extras</p><a class="action" href="{code}.html">Abrir detonado ▶</a></div></div>')
    (folder/'Central.html').write_text(s[:s.index('<header')].replace(title,'Central')+'<div id="hub"><small>O Último Checkpoint • Prévia SNES</small><h1>Central de <b>Detonados</b></h1>'+''.join(pages)+'</div></html>','utf8')
if __name__=='__main__':
    from datetime import datetime
    folder=sitefolder=base.parents[1]/'aventuras'
    folder.mkdir(exist_ok=True)
    build(folder)
    with (folder/'execucoes.log').open('a') as f:print(datetime.now(),'Zelda e Terranigma',file=f)
