from pathlib import Path
from html import escape as e
import json,re
root=Path(__file__).resolve().parent
def read(n):return (root/n).read_text('utf8')
def section(file,code):
    return read(file).split('@'+code+'\n')[1].split('@')[0].strip().splitlines()
def source(url,text):return f'<a href="{url}" target="_blank" rel="noopener">{text} ↗</a>'
def card(anchor,title,body):return f'<article id="{anchor}"><small>ALMANAQUE • SNES</small><h2>{title}</h2>{body}</article>'
def search(label):return f'<input class="lookup" type="search" placeholder="{label}" aria-label="{label}"><p class="note" aria-live="polite"></p>'
def table(head,rows):
    return '<table><thead><tr>'+''.join(f'<th>{x}</th>' for x in head)+'</tr></thead><tbody>'+''.join('<tr class="record">'+''.join(f'<td data-label="{h}">{v}</td>' for h,v in zip(head,r))+'</tr>' for r in rows)+'</tbody></table>'
def upgrade(code,s):
    z=code=='zelda'
    maps=section('rotas.txt',code)
    items=section('coleta.txt',code)
    title='Pedaços de coração' if z else 'Magirocks'
    total=24 if z else 96
    mlink=source('https://www.snesmaps.com/maps/ZeldaALinkToThePast/ZeldaALinkToThePastDungeonMapSelect.html' if z else 'https://fantasyanime.com/legacy/terran_maps.htm','Ver coleção de plantas externas')
    index=''
    route=[]
    for n,line in enumerate(maps,1):
        path,*parts=line.split('|')
        points=path.split('>')
        branches={int(v.split(':')[0]):v.split(':')[1] for v in parts}
        assert max(branches)<=len(points)
        diagram='<div class="diagram trail">'
        for j,point in enumerate(points,1):
            diagram+=f'<div><span><b>{j}</b>{point}</span>'
            if j in branches:diagram+=f'<em>{branches[j]}</em>'
            diagram+='</div>'
        count=sum((int((x.split('|')+['1'])[3]) for x in items if x.startswith(str(n)+'|')))
        shortcut=f'<a class="jump" href="#coleta" data-ch="{n}">{title} desta etapa · {count} ↓</a>' if count else ''
        route.append(f'<details id="rota{n}"><summary>Mapa de rota • {len(points)} pontos</summary><p class="note">Siga a linha dourada. As ramificações indicam desvios e ações. Esquema sem escala.</p>{diagram}</div>{shortcut}<p>{mlink}</p></details>')
        index+=f'<a href="#rota{n}">{n:02} · {points[0]} → {points[-1]}</a>'
    it=iter(route)
    s,num=re.subn('<details><summary>Mapa de rota e objetivo.*?</details>',lambda m:next(it)+re.search('<strong>.*?</strong>',m.group())[0],s)
    assert num==len(maps)
    atlas=card('mapas','Rotas por etapa','<p>Abra a etapa em que travou. O número de cada mapa acompanha o índice da campanha. '+mlink+'</p><div class="quick">'+index+'</div>')
    info='Cada quatro pedaços formam um coração. Os 24 rendem seis corações além dos recipientes dos chefes. A ordem sugerida evita viagens extras.' if z else 'Roteiro da versão europeia. As linhas de pins contam o lote inteiro recebido. A pedra do prédio da Quintet em Neotokio é exclusiva da versão japonesa e fica fora do total. O objetivo aqui é registrar aquisições, mesmo quando você já usou a magia.'
    if not z:info+='<aside><strong>Antes de acionar o terceiro altar de Zue</strong>Procure o cristal no leito que ainda está seco, sob o quarto altar. Em Freedom diga a verdade a Bell sobre Amanda. Em Neotokio confira as casas antes de concluir o laboratório de Beruga.</aside>'
    coll=f'<p>{info}</p><strong id="score"></strong><progress id="meter" max="{total}" value="0"></progress><button id="faltam">Só pendentes</button> <button id="todos">Ver todas as etapas</button>'+search('Buscar local ou pista')
    pos=0
    for i,line in enumerate(items):
        a,place,hint,*multi=line.split('|')
        units=int(multi[0]) if multi else 1
        mark=f'{pos+1:02}' if units==1 else f'{pos+1:02}–{pos+units:02}'
        pos+=units
        coll+=f'<div class="record pick" data-n="{a}"><label><input type="checkbox" data-units="{units}" value="{i}"><span><strong>{mark} · {place}</strong>{hint}</span></label><a href="#rota{a}">Etapa {a} ↗</a></div>'
    assert total==pos,pos
    atlas+=card('coleta',title,coll)
    rows=json.loads(read('fichas.json'))[code]
    data=[]
    if z:
        hints={'Anti-Fairy':'Use Magic Powder para obter uma fada.','Buzz Blob':'Evite encostar a espada sem proteção. Use o bumerangue primeiro.','Terrorpin':'Vire com o martelo antes de bater.','Eyegore (Red)':'Flecha no olho aberto.','Goriya (Red)':'Dispare e mova Link para alinhar o alvo à flecha.','Freezor':'Fire Rod ou Bombos.','Stalfos Knight':'Use bomba quando ele desmontar.','Helmasaur':'Ataque pelo lado desprotegido.','Wallmaster':'Saia da sombra antes que a mão caia.','Gibdo':'Use fogo para queimar as faixas.','Bari (Blue)':'Espere a descarga acabar.','Bari (Red)':'Afaste-se quando se dividir.','Deadrock':'Petrifique e passe ao lado.','Lynel':'Ataque de longe antes de cruzar a linha de tiro.','Chain Chomp':'Contorne pelo limite da corrente.','Beamos':'Use pilares como cobertura.','Thief':'Evite o contato para não espalhar os recursos.'}
        for name,h,*damage in rows:
            if name=='Hoarder' and any(r[0]=='Hoarder' for r in data):continue
            life=int(h)
            strikes=['—' if life==255 or not 0<d<249 else str((life+d-1)//d) for d in damage]
            data.append([name,'∞' if life==255 else h,*strikes,hints.get(name,'Desvie.' if life==255 else '·')])
        bout='<p>As quatro colunas estimam golpes normais para derrotar cada alvo vulnerável, sem giro nem projétil. ∞ indica obstáculo ou inimigo invulnerável. O traço significa que a lâmina não causa dano direto. As dicas têm prioridade quando há escudo ou uma fase especial.</p><select id="sword" aria-label="Comparar espadas"><option value="0">Comparar as quatro espadas</option><option value="3">Espada inicial</option><option value="4">Master Sword</option><option value="5">Temperada</option><option value="6">Dourada</option></select>'+search('Ex. Terrorpin, Armos, Lynel')+table(['Alvo','HP','Inicial','Master','Temp.','Ouro','Tática'],data)
        refs=[('https://www.zeldadungeon.net/wiki/A_Link_to_the_Past_Enemy_Details','Zelda Dungeon • dano e HP'),('https://www.zeldacavern.net/a-link-to-the-past/hearts','Zelda Cavern • corações')]
    else:
        for name,area,h,xp,g,tip in rows:
            data.append([name,area.replace('Underworld','Submundo'),h,xp,g,tip])
        bout='<p>Busque pela região ou pelo nome. EXP é a experiência de combate. O traço indica informação indisponível. Confira a região antes de comparar variantes do mesmo monstro.</p>'+search('Ex. Zue, Guardner, Sylvain')+table(['Inimigo','Área','HP','EXP','Gemas','Tática'],data).replace('>?</td>','>—</td>').replace('>n/a</td>','>—</td>')
        gear=json.loads(read('equip.json'))
        for r in gear:
            if not r[2]:r[2]={'Ring Mail':22,'Vest Armor':29,'Soul Armor':48}[r[1]]
        atlas+=card('arsenal','Armas e armaduras','<p>O valor é o ataque da arma ou a defesa da armadura. Não descarte a RocSpear ao encontrar uma arma mais forte. Você ainda precisa dela para romper rochas em Grecliff.</p>'+search('Buscar equipamento ou região')+table(['Tipo','Nome','Valor','Onde obter'],gear))
        refs=[('https://shrines.rpgclassics.com/snes/terranigma/'+k+'.shtml','RPGClassics • '+v) for k,v in [('weapons','armas'),('armor','armaduras'),('magirocks','Magirocks'),('enemies','inimigos')]]+[('https://www.terraearth.com/terranigma/magirocks/','TerraEarth • cristais')]
    atlas+=card('feras','Bestiário',bout)
    nav=[('mapas','Mapas'),('coleta',title),('feras','Bestiário')]+([] if z else [('arsenal','Equipamentos')])
    block=''.join(f'<a href="#{a}">{b}</a>' for a,b in nav)
    s=s.replace('<a href="#lista">',block+'<a href="#lista">').replace('<article id="fontes">',atlas+'<article id="fontes">').replace('<h2>Referências</h2>','<h2>Referências</h2><div class="quick">'+''.join(source(*x) for x in refs)+mlink+'</div>')
    s=s.replace('</style>',read('consulta.css')+'</style>').replace('</script></html>',read('consulta.js')+'</script></html>')
    s=s.replace('Checklist de extras','Extras da campanha').replace('O navegador guarda','A lista de '+title.lower()+' tem contador próprio. O navegador guarda')
    return s
