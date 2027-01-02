from .atlas import read, maps, extras, seo, base, field
from base64 import b64encode
from html import escape
import json

site=base.parent
slug='detonado-chrono-trigger-snes'
games={slug:dict(title='Chrono Trigger',platform='Super Nintendo',year=1995,url='/post/'+slug+'/',key='ultimo-ct-snes-v1',image='/images/posts/chrono-trigger-castelo-magus.jpg',count=read('rota.txt').count('@')+read('rota2.txt').count('@')+read('rota3.txt').count('@'))}
games['detonado-turma-da-monica-em-o-resgate-master-system']=dict(title='Turma da Mônica em O Resgate',platform='Master System',year=1993,url='/post/detonado-turma-da-monica-em-o-resgate-master-system/',key='ouc.turma-resgate.sms.v1',image='/guias-ilustrados/turma-da-monica-ms/caixa.jpg',count=5)

def hub(local=False, publicados=(), smw=None):
    sections=''
    if not local:
        url='/post/detonado-sonic-3-e-knuckles-mega-drive/'
        sections+=f"""<div class="shelf"><h4>Mega Drive</h4><div class="game" data-url="{url}" data-key="uc.s3k.v1"><img src="/img/dicas/sonic-3-knuckles/abertura.jpg" alt="Super Sonic e Tails"><div><small>Mega Drive • 1994</small><h2>Sonic 3 &amp; Knuckles</h2><span>14 zonas</span><progress max="14" value="0"></progress><a class="action" href="{url}#rota">Começar ▶</a> <a href="{url}#finais">Checklist</a></div></div></div>"""
        if 'detonado-streets-of-rage-2-mega-drive' in publicados:
            url='/post/detonado-streets-of-rage-2-mega-drive/'
            card=f"""<div class="game" data-url="{url}" data-key="ouc.sor2.md.1"><img src="/images/streets-of-rage-2.png" alt="Streets of Rage 2"><div><small>Mega Drive • 1992</small><h2>Streets of Rage 2</h2><span>32 trechos • 17 extras</span><progress max="32" value="0"></progress><a class="action" href="{url}#f1">Começar ▶</a> <a href="{url}#vidas">Vidas e códigos</a> <a href="{url}#chefes">Chefes</a></div></div>"""
            sections=sections.replace('<h4>Mega Drive</h4>', '<h4>Mega Drive</h4>'+card, 1)
        if 'detonado-streets-of-rage-mega-drive' in publicados:
            url='/post/detonado-streets-of-rage-mega-drive/'
            card=f"""<div class="game" data-url="{url}" data-key="ouc.sor1.md.1"><img src="/images/streets-of-rage.png" alt="Streets of Rage"><div><small>Mega Drive • 1991</small><h2>Streets of Rage</h2><span>32 trechos • 19 extras</span><progress max="32" value="0"></progress><a class="action" href="{url}#f1">Começar ▶</a> <a href="{url}#finais">Simular finais</a> <a href="{url}#chefes">Chefes</a></div></div>"""
            sections=sections.replace('<h4>Mega Drive</h4>', '<h4>Mega Drive</h4>'+card, 1)
        url='/post/detonado-sonic-cd-sega-cd/'
        sections+=f"""<div class="shelf"><h4>Sega CD</h4><div class="game" data-url="{url}" data-key="ouc.soniccd.v1"><img src="/img/dicas/sonic-cd/titulo.png" alt="Sonic CD"><div><small>Sega CD • 1993</small><h2>Sonic CD</h2><span>21 atos</span><progress max="21" value="0"></progress><a class="action" href="{url}#ficha">Começar ▶</a> <a href="{url}#fim">Checklist</a></div></div></div>"""
        rondo='detonado-castlevania-rondo-of-blood-pc-engine'
        if rondo in publicados:
            url=f'/post/{rondo}/'
            sections+=f"""<div class="shelf"><h4>PC Engine</h4><div class="game" data-url="{url}" data-key="ouc.rondo.pce.1"><img src="/images/posts/rondo-pce-capa.jpg" alt="Castlevania Rondo of Blood"><div><small>Super CD-ROM² • 1993</small><h2>Castlevania: Rondo of Blood</h2><span>13 fases • 4 resgates • 12 confrontos</span><progress max="29" value="0"></progress><a class="action" href="{url}#f0">Começar ▶</a> <a href="{url}#mapa">Rotas</a> <a href="{url}#revisao">100%</a></div></div></div>"""
        if 'detonado-bonks-adventure-pc-engine' in publicados:
            url='/post/detonado-bonks-adventure-pc-engine/'
            card=f"""<div class="game" data-url="{url}" data-key="ouc.bonk.pce.1"><img src="/images/posts/bonk-pce-boxart.jpg" alt="Capa de Bonk’s Adventure"><div><small>HuCard • 1989</small><h2>Bonk’s Adventure</h2><span>31 etapas • 37 entradas de bônus</span><progress max="31" value="0"></progress><a class="action" href="{url}#f11">Começar ▶</a> <a href="{url}#mapa">Mapa</a> <a href="{url}#segredos">Segredos</a></div></div>"""
            if rondo in publicados:
                sections=sections.replace('<h4>PC Engine</h4>', '<h4>PC Engine</h4>'+card, 1)
            else:
                sections+='<div class="shelf"><h4>PC Engine</h4>'+card+'</div>'
        if 'detonado-ys-book-i-ii-pc-engine-cd' in publicados:
            url='/post/detonado-ys-book-i-ii-pc-engine-cd/'
            card=f"""<div class="game" data-url="{url}" data-key="ouc.ys.pce.1"><img src="/images/posts/ys-pce-boxart.jpg" alt="Capa de Ys Book I &amp; II"><div><small>PC Engine CD • 1989</small><h2>Ys Book I &amp; II</h2><span>57 etapas • 14 chefes</span><progress max="57" value="0"></progress><a class="action" href="{url}#minea">Começar ▶</a> <a href="{url}#rance">Livro II</a> <a href="{url}#mapa">Mapas</a></div></div>"""
            if '<h4>PC Engine</h4>' in sections:
                sections=sections.replace('<h4>PC Engine</h4>', '<h4>PC Engine</h4>'+card, 1)
            else:
                sections+='<div class="shelf"><h4>PC Engine</h4>'+card+'</div>'
        if 'detonado-the-legendary-axe-pc-engine' in publicados:
            url='/post/detonado-the-legendary-axe-pc-engine/'
            card=f"""<div class="game" data-url="{url}" data-key="ouc.axe.pce.1"><img src="/images/posts/axe-pce-boxart.jpg" alt="Capa de The Legendary Axe"><div><small>HuCard • 1988</small><h2>The Legendary Axe</h2><span>20 etapas • 17 extras</span><progress max="20" value="0"></progress><a class="action" href="{url}#e1">Começar ▶</a> <a href="{url}#segredos">Segredos</a> <a href="{url}#mapa">Fortaleza</a></div></div>"""
            if '<h4>PC Engine</h4>' in sections:
                sections=sections.replace('<h4>PC Engine</h4>', '<h4>PC Engine</h4>'+card, 1)
            else:
                sections+='<div class="shelf"><h4>PC Engine</h4>'+card+'</div>'
        if 'detonado-splatterhouse-pc-engine' in publicados:
            url='/post/detonado-splatterhouse-pc-engine/'
            card=f"""<div class="game" data-url="{url}" data-key="ouc.splatter.pce.1"><img src="/images/posts/splatter-pce-boxart.jpg" alt="Capa de Splatterhouse"><div><small>HuCard • 1990</small><h2>Splatterhouse</h2><span>24 etapas • 19 extras</span><progress max="24" value="0"></progress><a class="action" href="{url}#e1">Começar ▶</a> <a href="{url}#segredos">Segredos</a> <a href="{url}#mapa">Rotas</a></div></div>"""
            if '<h4>PC Engine</h4>' in sections:
                sections=sections.replace('<h4>PC Engine</h4>', '<h4>PC Engine</h4>'+card, 1)
            else:
                sections+='<div class="shelf"><h4>PC Engine</h4>'+card+'</div>'
        if 'detonado-golden-axe-warrior-master-system' in publicados:
            url='/post/detonado-golden-axe-warrior-master-system/'
            card=f"""<div class="game" data-url="{url}" data-key="ouc.gaw.ms.v1"><img src="/guias-ilustrados/golden-axe-warrior-ms/boxart.jpg" alt="Golden Axe Warrior"><div><small>Master System • 1991</small><h2>Golden Axe Warrior</h2><span>0 de 10 labirintos</span><progress max="10" value="0"></progress><a class="action" href="{url}#lab1">Começar ▶</a> <a href="{url}#checklist">Checklist</a></div></div>"""
            if '<h4>Master System</h4>' in sections:
                sections=sections.replace('<h4>Master System</h4>','<h4>Master System</h4>'+card,1)
            else:
                sections+='<div class="shelf"><h4>Master System</h4>'+card+'</div>'
        gba=''
        if 'detonado-pokemon-firered-leafgreen' in publicados:
            url='/post/detonado-pokemon-firered-leafgreen/'
            gba+=f"""<div class="game" data-url="{url}" data-key="ouc.frlg.1"><img src="/img/dicas/pokemon-frlg/capa6.png" alt="Charizard"><div><small>GBA • 2004</small><h2>Pokémon FireRed e LeafGreen</h2><span>40 etapas</span><progress max="40" value="0"></progress><a class="action" href="{url}#start">Começar ▶</a> <a href="{url}#dex">Pokédex</a></div></div>"""
        if 'detonado-pokemon-emerald' in publicados:
            url='/post/detonado-pokemon-emerald/'
            gba+=f"""<div class="game" data-url="{url}" data-key="ouc.emerald.1"><img src="/img/dicas/pokemon-emerald/capa384.png" alt="Rayquaza"><div><small>GBA • 2004</small><h2>Pokémon Emerald</h2><span>43 etapas</span><progress max="43" value="0"></progress><a class="action" href="{url}#start">Começar ▶</a> <a href="{url}#dex">Pokédex</a> <a href="{url}#front">Battle Frontier</a></div></div>"""
        if gba:
            sections+=f'<div class="shelf"><h4>Game Boy Advance</h4>{gba}</div>'
        if 'detonado-pokemon-crystal' in publicados:
            url='/post/detonado-pokemon-crystal/'
            sections+=f"""<div class="shelf"><h4>Game Boy Color</h4><div class="game" data-url="{url}" data-key="ouc.crystal.1"><img src="/img/dicas/pokemon-crystal/capa245.png" alt="Suicune"><div><small>GBC • 2000</small><h2>Pokémon Crystal</h2><span>53 etapas</span><progress max="53" value="0"></progress><a class="action" href="{url}#start">Começar ▶</a> <a href="{url}#dex">Pokédex</a> <a href="{url}#plano">Red</a></div></div></div>"""
        if 'detonado-pokemon-yellow' in publicados:
            url='/post/detonado-pokemon-yellow/'
            sections+=f"""<div class="shelf"><h4>Game Boy</h4><div class="game" data-url="{url}" data-key="ouc.yellow.1"><img src="/img/dicas/pokemon-yellow/capa25.png" alt="Pikachu"><div><small>GB • 1998</small><h2>Pokémon Yellow</h2><span>53 etapas</span><progress max="45" value="0"></progress><a class="action" href="{url}#start">Começar ▶</a> <a href="{url}#dex">Pokédex</a> <a href="{url}#trio">Iniciais</a></div></div></div>"""
        if 'detonado-pokemon-platinum' in publicados:
            url='/post/detonado-pokemon-platinum/'
            sections+=f"""<div class="shelf"><h4>Nintendo DS</h4><div class="game" data-url="{url}" data-key="ouc.platinum.1"><img src="/img/dicas/pokemon-platinum/capa.png" alt="Giratina"><div><small>DS • 2008</small><h2>Pokémon Platinum</h2><span>49 etapas</span><progress max="49" value="0"></progress><a class="action" href="{url}#start">Começar ▶</a> <a href="{url}#dex">Pokédex</a> <a href="{url}#puzzles">Mundo Distorcido</a></div></div></div>"""
        if 'detonado-alex-kidd-in-miracle-world-master-system' in publicados:
            url='/post/detonado-alex-kidd-in-miracle-world-master-system/'
            sections+=f"""<div class="shelf"><h4>Master System</h4><div class="game" data-url="{url}" data-key="ouc.ak.mw.ms.v1"><img src="/guias-ilustrados/alex-kidd-ms/boxart.jpg" alt="Alex Kidd in Miracle World"><div><small>Master System • 1986</small><h2>Alex Kidd in Miracle World</h2><span>17 fases</span><progress max="17" value="0"></progress><a class="action" href="{url}#f1">Começar ▶</a> <a href="{url}#janken">Jokenpô</a> <a href="{url}#coroa">Coroa</a></div></div></div>"""
        if 'detonado-castle-of-illusion-master-system' in publicados:
            url='/post/detonado-castle-of-illusion-master-system/'
            sections=sections.removesuffix('</div>') if 'detonado-alex-kidd-in-miracle-world-master-system' in publicados else sections+'<div class="shelf"><h4>Master System</h4>'
            sections+=f"""<div class="game" data-url="{url}" data-key="ouc.castle.ms.v1"><img src="/guias-ilustrados/castle-of-illusion-ms/boxart.jpg" alt="Castle of Illusion"><div><small>Master System • 1990</small><h2>Castle of Illusion</h2><span>6 fases</span><progress max="6" value="0"></progress><a class="action" href="{url}#f1">Começar ▶</a> <a href="{url}#gemas">7 joias</a> <a href="{url}#f6">Mizrabel</a></div></div></div>"""
        if 'detonado-sonic-the-hedgehog-master-system' in publicados:
            url='/post/detonado-sonic-the-hedgehog-master-system/'
            sections=sections.removesuffix('</div>') if {'detonado-alex-kidd-in-miracle-world-master-system','detonado-castle-of-illusion-master-system'} & publicados else sections+'<div class="shelf"><h4>Master System</h4>'
            sections+=f"""<div class="game" data-url="{url}" data-key="ouc.sonic1.sms.v1"><img src="/guias-ilustrados/sonic-ms/boxart.jpg" alt="Sonic the Hedgehog"><div><small>Master System • 1991</small><h2>Sonic the Hedgehog</h2><span>6 fases</span><progress max="6" value="0"></progress><a class="action" href="{url}#f1">Começar ▶</a> <a href="{url}#gemas">6 esmeraldas</a> <a href="{url}#p6-9">Robotnik</a></div></div></div>"""
        sotn = 'detonado-castlevania-symphony-of-the-night-ps1'
        ps1 = {'detonado-silent-hill-ps1', 'detonado-dino-crisis-2-ps1', 'detonado-dino-crisis-ps1', 'detonado-resident-evil-1-ps1', 'detonado-resident-evil-3-nemesis-ps1', 'detonado-resident-evil-2-ps1', 'detonado-mega-man-x4-ps1', sotn}.intersection(publicados)
        if ps1:
            sections+='<div class="shelf"><h4>PlayStation</h4>'
        if 'detonado-resident-evil-2-ps1' in publicados:
            url='/post/detonado-resident-evil-2-ps1/'
            sections+=f"""<div class="game" data-url="{url}" data-key="ouc.re2.ps1.v1"><img src="/img/dicas/resident-evil-2/steam0.jpg" alt="Resident Evil 2"><div><small>PS1 • 1998</small><h2>Resident Evil 2</h2><span>4 campanhas</span><progress max="30" value="0"></progress><a class="action" href="{url}#campanha">Começar ▶</a> <a href="{url}#puzzles">Puzzles</a></div></div>"""
        if 'detonado-dino-crisis-ps1' in publicados:
            url='/post/detonado-dino-crisis-ps1/'
            sections+=f"""<div class="game" data-url="{url}" data-key="ouc.dino.ps1.1"><img src="/images/posts/dino-ps1-boxart.jpg" alt="Dino Crisis"><div><small>PS1 • 1999</small><h2>Dino Crisis</h2><span>47 etapas • 3 finais</span><progress max="47" value="0"></progress><a class="action" href="{url}#e1">Começar ▶</a> <a href="{url}#puzzles">Puzzles</a> <a href="{url}#finais">Finais</a></div></div>"""
        if 'detonado-silent-hill-ps1' in publicados:
            url='/post/detonado-silent-hill-ps1/'
            sections+=f"""<div class="game" data-url="{url}" data-key="ouc.sh1.ps1.v1"><img src="/images/posts/silent-hill-ps1-boxart.jpg" alt="Silent Hill"><div><small>PS1 • 1999</small><h2>Silent Hill</h2><span>60 etapas • 5 finais</span><progress max="60" value="0"></progress><a class="action" href="{url}#e1">Começar ▶</a> <a href="{url}#puzzles">Puzzles</a> <a href="{url}#finais">Finais</a></div></div>"""
        if 'detonado-dino-crisis-2-ps1' in publicados:
            url='/post/detonado-dino-crisis-2-ps1/'
            sections+=f"""<div class="game" data-url="{url}" data-key="ouc.dino2.ps1.1"><img src="/images/posts/dino2-ps1-steam0.jpg" alt="Dino Crisis 2"><div><small>PS1 • 2000</small><h2>Dino Crisis 2</h2><span>45 etapas • 11 fichas</span><progress max="45" value="0"></progress><a class="action" href="{url}#e1">Começar ▶</a> <a href="{url}#puzzles">Puzzles</a> <a href="{url}#fichas">Dino Files</a></div></div>"""
        if 'detonado-resident-evil-1-ps1' in publicados:
            url='/post/detonado-resident-evil-1-ps1/'
            sections+=f"""<div class="game" data-url="{url}" data-key="ouc.re1.ps1.1"><img src="/images/posts/re1-ps1-boxart.jpg" alt="Resident Evil"><div><small>PS1 • 1996</small><h2>Resident Evil</h2><span>47 etapas por campanha</span><progress max="47" value="0"></progress><a class="action" href="{url}#e1">Começar ▶</a> <a href="{url}#atalhos">Puzzles</a> <a href="{url}#finais">Finais</a></div></div>"""
        if 'detonado-resident-evil-3-nemesis-ps1' in publicados:
            url='/post/detonado-resident-evil-3-nemesis-ps1/'
            sections+=f"""<div class="game" data-url="{url}" data-key="ouc.re3.ps1.1"><img src="/images/posts/re3-ps1-boxart.jpg" alt="Resident Evil 3 Nemesis"><div><small>PS1 • 1999</small><h2>Resident Evil 3 Nemesis</h2><span>40 etapas • 10 decisões</span><progress max="40" value="0"></progress><a class="action" href="{url}#e1">Começar ▶</a> <a href="{url}#puzzles">Puzzles</a> <a href="{url}#mapa">Escolhas</a></div></div>"""
        if 'detonado-mega-man-x4-ps1' in publicados:
            url='/post/detonado-mega-man-x4-ps1/'
            sections+=f"""<div class="game" data-url="{url}" data-key="ouc.mmx4.ps1.1"><img src="/images/posts/mega-man-x4-guia.jpg" alt="Mega Man X4"><div><small>PS1 • 1997</small><h2>Mega Man X4</h2><span>2 campanhas</span><progress max="72" value="0"></progress><a class="action" href="{url}#start">Começar ▶</a> <a href="{url}#mapa">Chefes</a> <a href="{url}#codigos">Códigos</a></div></div>"""
        if sotn in publicados:
            url=f'/post/{sotn}/'
            sections+=f"""<div class="game" data-url="{url}" data-key="ouc.sotn.ps1.1"><img src="/images/posts/symphony-ps1-guia.jpg" alt="Castlevania Symphony of the Night"><div><small>PS1 • 1997</small><h2>Castlevania: Symphony of the Night</h2><span>30 etapas</span><progress max="30" value="0"></progress><a class="action" href="{url}#start">Começar ▶</a> <a href="{url}#mapa">Mapas</a> <a href="{url}#finais">Finais</a></div></div>"""
        if ps1:
            sections+='</div>'
        if 'detonado-silent-hill-2-ps2' in publicados:
            url='/post/detonado-silent-hill-2-ps2/'
            sections+=f"""<div class="shelf"><h4>PlayStation 2</h4><div class="game" data-url="{url}" data-key="ouc.sh2.ps2.v1"><img src="/images/posts/silent-hill-2-ps2-boxart.jpg" alt="Silent Hill 2"><div><small>PS2 • 2001</small><h2>Silent Hill 2</h2><span>76 etapas • 6 finais</span><progress max="76" value="0"></progress><a class="action" href="{url}#e1">Começar ▶</a> <a href="{url}#puzzles">Puzzles</a> <a href="{url}#finais">Finais</a></div></div></div>"""
        if 'detonado-ducktales-nes' in publicados:
            url='/post/detonado-ducktales-nes/'
            sections+=f"""<div class="shelf"><h4>Nintendo (NES)</h4><div class="game" data-url="{url}" data-key="ouc.ducktales.nes.1"><img src="/guias-ilustrados/ducktales-nes/boxart.jpg" alt="DuckTales do NES"><div><small>NES • 1989</small><h2>DuckTales</h2><span>23 trechos • 21 segredos</span><progress max="23" value="0"></progress><a class="action" href="{url}#inicio">Começar ▶</a> <a href="{url}#joias">Segredos</a> <a href="{url}#finais">Finais</a> <a href="{url}#musica">The Moon</a></div></div></div>"""
        if 'detonado-sonic-mania' in publicados:
            url='/post/detonado-sonic-mania/'
            sections+=f"""<div class="shelf"><h4>Multiplataforma</h4><div class="game" data-url="{url}" data-key="ouc.mania.v1"><img src="/img/dicas/sonic-mania/steam0.jpg" alt="Sonic Mania"><div><small>Multiplataforma • 2017</small><h2>Sonic Mania</h2><span>24 atos</span><progress max="24" value="0"></progress><a class="action" href="{url}#rota">Começar ▶</a> <a href="{url}#fases">Fases</a></div></div></div>"""
    for console in sorted({x['platform'] for x in games.values()}):
        sections+=f'<div class="shelf"><h4>{escape(console)}</h4>'
        if 'detonado-turma-da-monica-em-o-resgate-master-system' in publicados:
            url='/post/detonado-turma-da-monica-em-o-resgate-master-system/'
            card=f"""<div class=\"game\" data-url=\"{url}\" data-key=\"ouc.turma-resgate.sms.v1\"><img src=\"/guias-ilustrados/turma-da-monica-ms/caixa.jpg\" alt=\"Turma da Mônica em O Resgate\"><div><small>Master System • 1993</small><h2>Turma da Mônica em O Resgate</h2><span>5 capítulos • 7 corações</span><progress max=\"5\" value=\"0\"></progress><a class=\"action\" href=\"{url}#f1\">Começar ▶</a> <a href=\"{url}#gemas\">Corações</a> <a href=\"{url}#senhas\">Senhas</a></div></div>"""
            if {'detonado-alex-kidd-in-miracle-world-master-system','detonado-castle-of-illusion-master-system'} & publicados:
                sections=sections.removesuffix('</div>')+card+'</div>'
            else:
                sections+='<div class=\"shelf\"><h4>Master System</h4>'+card+'</div>'
        if console == 'Super Nintendo' and 'detonado-aladdin-snes' in publicados:
            url='/post/detonado-aladdin-snes/'
            sections+=f"""<div class="game" data-url="{url}" data-key="ouc.aladdin.snes.1"><img src="/guias-ilustrados/aladdin-snes/0.png" alt="Aladdin da Capcom para Super Nintendo"><div><small>Super Nintendo • 1993</small><h2>Aladdin</h2><span>21 trechos • 70 diamantes</span><progress max="21" value="0"></progress><a class="action" href="{url}#inicio">Começar ▶</a> <a href="{url}#joias">Diamantes</a> <a href="{url}#senhas">Senhas</a></div></div>"""
        if console == 'Super Nintendo' and 'detonado-the-magical-quest-snes' in publicados:
            url='/post/detonado-the-magical-quest-snes/'
            sections+=f"""<div class="game" data-url="{url}" data-key="ouc.magicalquest.snes.1"><img src="/guias-ilustrados/the-magical-quest-snes/boxart.jpg" alt="The Magical Quest Starring Mickey Mouse para Super Nintendo"><div><small>Super Nintendo • 1992</small><h2>The Magical Quest Starring Mickey Mouse</h2><span>22 trechos • 18 segredos</span><progress max="22" value="0"></progress><a class="action" href="{url}#inicio">Começar ▶</a> <a href="{url}#joias">Segredos</a> <a href="{url}#chefes">Chefes</a></div></div>"""
        if console == 'Super Nintendo' and 'detonado-the-great-circus-mystery-snes' in publicados:
            url='/post/detonado-the-great-circus-mystery-snes/'
            sections+=f"""<div class="game" data-url="{url}" data-key="ouc.greatcircus.snes.1"><img src="/guias-ilustrados/the-great-circus-mystery-snes/boxart.jpg" alt="The Great Circus Mystery para Super Nintendo"><div><small>Super Nintendo • 1994</small><h2>The Great Circus Mystery Starring Mickey &amp; Minnie</h2><span>25 trechos • 17 segredos</span><progress max="25" value="0"></progress><a class="action" href="{url}#inicio">Começar ▶</a> <a href="{url}#joias">Segredos</a> <a href="{url}#senhas">Senhas</a></div></div>"""
        if console == 'Super Nintendo' and 'detonado-magical-quest-3-snes' in publicados:
            url='/post/detonado-magical-quest-3-snes/'
            sections+=f"""<div class="game" data-url="{url}" data-key="ouc.magicalquest3.snes.1"><img src="/guias-ilustrados/magical-quest-3-snes/boxart.png" alt="Caixa japonesa de Magical Quest 3 para Super Famicom" style="object-fit:contain"><div><small>Super Nintendo • 1995</small><h2>Magical Quest 3 Starring Mickey &amp; Donald</h2><span>28 trechos • 19 segredos</span><progress max="28" value="0"></progress><a class="action" href="{url}#inicio">Começar ▶</a> <a href="{url}#joias">Segredos</a> <a href="{url}#senhas">Senhas</a></div></div>"""
        if console == 'Super Nintendo' and 'detonado-bonkers-snes' in publicados:
            url='/post/detonado-bonkers-snes/'
            sections+=f"""<div class="game" data-url="{url}" data-key="ouc.bonkers.snes.1"><img src="/guias-ilustrados/bonkers-snes/Boxarts.png" alt="Bonkers do Super Nintendo"><div><small>Super Nintendo • 1994</small><h2>Bonkers</h2><span>22 trechos • 23 segredos</span><progress max="22" value="0"></progress><a class="action" href="{url}#inicio">Começar ▶</a> <a href="{url}#joias">Segredos</a> <a href="{url}#energia">Corações</a> <a href="{url}#chefes">Chefes</a></div></div>"""
        if console == 'Super Nintendo' and 'detonado-goof-troop-snes' in publicados:
            url='/post/detonado-goof-troop-snes/'
            sections+=f"""<div class="game" data-url="{url}" data-key="ouc.goof.snes.1"><img src="/guias-ilustrados/goof-troop/box0.png" alt="Goof Troop do Super Nintendo"><div><small>Super Nintendo • 1993</small><h2>Goof Troop</h2><span>41 etapas • 5 fases</span><progress max="41" value="0"></progress><a class="action" href="{url}#inicio">Começar ▶</a> <a href="{url}#mapa">Mapas</a> <a href="{url}#senhas">Senhas</a></div></div>"""
        if console == 'Super Nintendo' and 'detonado-super-mario-rpg-snes' in publicados:
            url='/post/detonado-super-mario-rpg-snes/'
            sections+=f"""<div class="game" data-url="{url}" data-key="ouc.smrpg.snes.1"><img src="/images/posts/super-mario-rpg-estrela.jpg" alt="Mario com a primeira estrela"><div><small>Super Nintendo • 1996</small><h2>Super Mario RPG</h2><span>28 etapas • 39 baús</span><progress max="28" value="0"></progress><a class="action" href="{url}#start">Começar ▶</a> <a href="{url}#mapa">Mapas</a> <a href="{url}#baus">Baús</a></div></div>"""
        if console == 'Super Nintendo' and 'detonado-donkey-kong-country-2-snes' in publicados:
            url='/post/detonado-donkey-kong-country-2-snes/'
            sections+=f"""<div class="game" data-url="{url}" data-key="ouc.dkc2.snes.1"><img src="/images/posts/donkey-kong-country-2-snes-titulo-screen.jpg" alt="Donkey Kong Country 2"><div><small>Super Nintendo • 1995</small><h2>Donkey Kong Country 2</h2><span>39 fases</span><progress max="39" value="0"></progress><a class="action" href="{url}#start">Começar ▶</a> <a href="{url}#mapa">Mapas</a> <a href="{url}#audit">102%</a></div></div>"""
        if console == 'Super Nintendo' and 'detonado-mega-man-x3-snes' in publicados:
            url='/post/detonado-mega-man-x3-snes/'
            sections+=f"""<div class="game" data-url="{url}" data-key="ouc.mmx3.snes.1"><img src="/images/posts/mega-man-x3-guia.jpg" alt="Mega Man X3"><div><small>Super Nintendo • 1995</small><h2>Mega Man X3</h2><span>38 objetivos</span><progress max="38" value="0"></progress><a class="action" href="{url}#start">Começar ▶</a> <a href="{url}#chips">Chips</a> <a href="{url}#mapa">Chefes</a> <a href="{url}#senhas">Passwords</a></div></div>"""
        if console == 'Super Nintendo' and 'detonado-mega-man-x2-snes' in publicados:
            url='/post/detonado-mega-man-x2-snes/'
            sections+=f"""<div class="game" data-url="{url}" data-key="ouc.mmx2.snes.1"><img src="/images/posts/mega-man-x2-guia.jpg" alt="Mega Man X2"><div><small>Super Nintendo • 1994</small><h2>Mega Man X2</h2><span>34 objetivos</span><progress max="34" value="0"></progress><a class="action" href="{url}#start">Começar ▶</a> <a href="{url}#zero">Zero</a> <a href="{url}#mapa">Chefes</a> <a href="{url}#senhas">Passwords</a></div></div>"""
        if console == 'Super Nintendo' and 'detonado-mega-man-x-snes' in publicados:
            url='/post/detonado-mega-man-x-snes/'
            sections+=f"""<div class="game" data-url="{url}" data-key="ouc.mmx.snes.1"><img src="/images/posts/mega-man-x-snes-boxart.jpg" alt="Mega Man X"><div><small>Super Nintendo • 1993</small><h2>Mega Man X</h2><span>30 objetivos</span><progress max="30" value="0"></progress><a class="action" href="{url}#start">Começar ▶</a> <a href="{url}#mapa">Chefes</a> <a href="{url}#senhas">Passwords</a></div></div>"""
        if console == 'Super Nintendo' and 'detonado-donkey-kong-country-3-snes' in publicados:
            url='/post/detonado-donkey-kong-country-3-snes/'
            sections+=f"""<div class="game" data-url="{url}" data-key="ouc.dkc3.snes.1."><img src="/images/donkey-kong-country-3-a-historia-completa.jpg" alt="Donkey Kong Country 3"><div><small>Super Nintendo • 1996</small><h2>Donkey Kong Country 3</h2><span>40 fases</span><progress max="40" value="0"></progress><a class="action" href="{url}#start">Começar ▶</a> <a href="{url}#mapa">Mapas</a> <a href="{url}#codigo">105%</a></div></div>"""
        if console == 'Super Nintendo' and 'detonado-super-metroid-snes' in publicados:
            url='/post/detonado-super-metroid-snes/'
            sections+=f"""<div class="game" data-url="{url}" data-key="ouc.supermetroid.1"><img src="/images/posts/super-metroid-snes-titulo-screen.jpg" alt="Super Metroid"><div><small>Super Nintendo • 1994</small><h2>Super Metroid</h2><span>48 etapas</span><progress max="48" value="0"></progress><a class="action" href="{url}#start">Começar ▶</a> <a href="{url}#mapa">Mapas</a> <a href="{url}#fim">100%</a></div></div>"""
        if console == 'Super Nintendo' and 'detonado-donkey-kong-country-snes' in publicados:
            url='/post/detonado-donkey-kong-country-snes/'
            sections+=f"""<div class="game" data-url="{url}" data-key="ouc.dkc.snes.v1"><img src="/images/posts/donkey-kong-country-snes-titulo-screen.jpg" alt="Donkey Kong Country"><div><small>Super Nintendo • 1994</small><h2>Donkey Kong Country</h2><span>101%</span><progress max="101" value="0"></progress><a class="action" href="{url}#mapa">Começar ▶</a> <a href="{url}#audit">Travei em 100%</a></div></div>"""
        if smw and console == 'Super Nintendo':
            url=f'/post/{smw}/'
            sections+=f"""<div class="game" data-url="{url}" data-key="ouc.smw.snes.v1"><img src="/images/posts/super-mario-world-snes-titulo-screen.jpg" alt="Super Mario World"><div><small>Super Nintendo • 1990</small><h2>Super Mario World</h2><span>96 saídas</span><progress max="96" value="0"></progress><a class="action" href="{url}#mapa">Começar ▶</a> <a href="{url}#audit">Travei em 95</a></div></div>"""
        for game in games.values():
            if local and game is not games[slug]: continue
            if game['platform']!=console: continue
            link='' if local else game['url']
            img='' if local else 'src="'+game['image']+'"'
            sections+=f"""<div class="game" data-url="{link}" data-key="{game['key']}"><img {img} alt="{game['title']}"><div><small>{console} • {game['year']}</small><h2>{game['title']}</h2><span>{game['count']} etapas</span><progress max="{game['count']}" value="0"></progress><a class="action" href="{link}#c1">Começar ▶</a> <a href="{link}#lista">Checklist</a></div></div>"""
        sections+='</div>'
    return '<div id="hub" '+('hidden' if local else '')+'><small>Biblioteca • O Último Checkpoint</small><h1>Central de <b>detonados</b></h1><p>Escolha um jogo ou retome a primeira etapa pendente. As marcações ficam neste navegador.</p><input type="search" aria-label="Filtrar jogos" placeholder="Jogo ou console…">'+sections+'<p hidden id="nothing">Nenhum detonado encontrado.</p></div>'

library_js="""
function showLibrary(){
 const box=document.querySelector('#hub input')
 let shown=0
 for(let card of document.querySelectorAll('.game')){
  let max=card.querySelector('progress').max
  let ids=[]
  const dkc3=card.dataset.key==='ouc.dkc3.snes.1.'
  let saveKey=card.dataset.key
  try{
   if(dkc3)saveKey+=localStorage.getItem(saveKey+'last')||'normal'
   ids=JSON.parse(localStorage.getItem(saveKey))||[]
  }catch{}
  if(saveKey==='ouc.gaw.ms.v1'){
   const data=ids&&typeof ids==='object'&&!Array.isArray(ids)?ids:{}
   let n=0,next=0
   for(let i=1;i<=10;i++)if(data['lab'+i])n++;else if(!next)next=i
   card.querySelector('progress').value=n
   card.querySelector('span').textContent=n+' de 10 labirintos'
   const link=card.querySelector('a.action')
   link.href=card.dataset.url+(next?'#lab'+next:'#checklist')
   link.textContent=next?(n?'Retomar ▶':'Começar ▶'):'Rever checklist ▶'
   card.hidden=!card.textContent.toLowerCase().includes(box.value.trim().toLowerCase())
   if(!card.hidden)shown++
   continue
  }
  if(saveKey==='ouc.sor1.md.1'||saveKey==='ouc.sor2.md.1'){
   const limite=saveKey==='ouc.sor1.md.1'?19:17
   const done=new Set(Array.isArray(ids.done)?ids.done:[])
   let n=0,extras=0,next=0
   for(let i=1;i<=max;i++)if(done.has('r'+i))n++;else if(!next)next=i
   for(let i=1;i<=limite;i++)if(done.has('x'+i))extras++
   card.querySelector('progress').value=n
   card.querySelector('span').textContent=n+'/'+max+' trechos • '+extras+'/'+limite+' extras'
   const link=card.querySelector('a.action')
   link.href=card.dataset.url+(next?(n?'#p'+next:'#f1'):'#extras')
   link.textContent=next?(n?'Continuar ▶':'Começar ▶'):'Revisar extras'
   card.hidden=!card.textContent.toLowerCase().includes(box.value.trim().toLowerCase())
   if(!card.hidden)shown++
   continue
  }
  const frlg=card.dataset.key==='ouc.frlg.1'
  const goof=card.dataset.key==='ouc.goof.snes.1'
  const aladdin=card.dataset.key==='ouc.aladdin.snes.1'
  const mickey=card.dataset.key==='ouc.magicalquest.snes.1'
  const circus=card.dataset.key==='ouc.greatcircus.snes.1'
  const quest3=card.dataset.key==='ouc.magicalquest3.snes.1'
  const ducks=card.dataset.key==='ouc.ducktales.nes.1'
  const bonkers=card.dataset.key==='ouc.bonkers.snes.1'
  const totalExtras=bonkers?23:ducks?21:quest3?19:circus?17:mickey?18:70
  let rubis=0
  if(aladdin||mickey||circus||quest3||ducks||bonkers){
   const marcas=new Set(Array.isArray(ids.done)?ids.done:[])
   for(let i=1;i<=totalExtras;i++)if(marcas.has('g'+i))rubis++
   ids=Array.from({length:max},(_,i)=>marcas.has('r'+(i+1))?'c'+(i+1):'')
  }
  let goofSteps=[]
  if(goof){
   const done=new Set(Array.isArray(ids.done)?ids.done:[])
   goofSteps=[7,7,8,11,11].flatMap((size,i)=>Array.from({length:size},(_,j)=>'r'+(i+1)+'-'+(j+1))).filter(k=>!['r4-6','r4-7','r4-8'].includes(k))
   ids=goofSteps.map((id,i)=>done.has(id)?'c'+(i+1):'')
  }
  const smrpg=card.dataset.key==='ouc.smrpg.snes.1'
  let chests=0
  if(smrpg){
   const done=new Set(Array.isArray(ids.done)?ids.done:[])
   for(let i=1;i<=39;i++)if(done.has('b'+i))chests++
   ids=Array.from({length:max},(_,i)=>done.has('s'+(i+1))?'c'+(i+1):'')
  }
  const singleGame=['ouc.emerald.1','ouc.crystal.1','ouc.yellow.1','ouc.platinum.1','ouc.supermetroid.1'].includes(card.dataset.key)
  const mmx4=card.dataset.key==='ouc.mmx4.ps1.1'
  const sotn=card.dataset.key==='ouc.sotn.ps1.1'
  const sotnStep=i=>i<=17?'N'+i:'I'+(i-17)
  const rooms=sotn&&Array.isArray(ids.map)?ids.map.length:0
  if(sotn){
   const steps=new Set(Array.isArray(ids.steps)?ids.steps:[])
   ids=Array.from({length:max},(_,i)=>steps.has(sotnStep(i+1))?'c'+(i+1):'')
  }
  const x4Count=k=>Array.isArray(ids[k])?ids[k].length:0
  const x4X=mmx4?x4Count('X'):0, x4Z=mmx4?x4Count('Z'):0
  if(mmx4)ids=Array.from({length:x4X+x4Z},(_,i)=>'c'+(i+1))
  const mmx=['ouc.mmx.snes.1','ouc.mmx2.snes.1','ouc.mmx3.snes.1'].includes(card.dataset.key)
  if(mmx)ids=Array.isArray(ids.done)?ids.done.map((_,i)=>'c'+(i+1)):[]
  const leaf=frlg&&ids.v==='L'
  if(frlg||singleGame){
   const marks=singleGame?ids.done:ids[leaf?'L':'F']?.done
   ids=Array.isArray(marks)?marks.filter(x=>/^s[0-9]+$/.test(x)).map(x=>'c'+x.slice(1)):[]
  }
  const re2=card.dataset.key==='ouc.re2.ps1.v1'
  let route,steps
  if(re2){
   const campaigns={"LA":[1,2,3,8,9,11,12,13,16,18,19,20,22,23,24,27,29,30,31,33,35,38,39,40,41,43,46,47,49,51],"CB":[4,5,6,7,8,10,11,15,16,19,21,22,25,26,27,29,30,32,34,37,38,39,40,42,44,45,46,48,53,54,55,56],"CA":[1,2,3,8,11,12,13,16,17,18,19,21,22,26,27,29,30,32,33,36,38,39,40,41,43,46,47,50,51],"LB":[4,5,6,7,8,9,11,14,16,19,20,22,23,24,27,28,29,30,31,34,35,38,39,40,42,44,45,46,48,52,54,55,56]}
   route=Object.hasOwn(campaigns,ids.active)?ids.active:'LA'
   steps=campaigns[route]
   max=card.querySelector('progress').max=steps.length
   const checked=new Set(Array.isArray(ids.done?.[route])?ids.done[route]:[])
   ids=steps.map((id,i)=>checked.has('etapa'+id)?'c'+(i+1):'')
  }
  const dkc2=card.dataset.key==='ouc.dkc2.snes.1'
  if(dkc2||dkc3)ids=Array.isArray(ids.done)?ids.done.filter(k=>/^f[0-9]+$/.test(k)).map(k=>'c'+k.slice(1)):[]
  const dkc=card.dataset.key==='ouc.dkc.snes.v1'
  // 33 fases, 67 salas e K. Rool. Os seis chefes regionais ficam fora da porcentagem.
  if(dkc)ids=Array.isArray(ids.marks)?ids.marks.slice(0,101).map((done,i)=>done?'c'+(i+1):''):[]
  const smw=card.dataset.key==='ouc.smw.snes.v1'
  if(smw)ids=Array.isArray(ids.exits)?ids.exits.map((done,i)=>done?'c'+(i+1):''):[]
  const sonic=card.dataset.key==='uc.s3k.v1'
  const mania=card.dataset.key==='ouc.mania.v1'
  if(mania){
   const acts=ids.routes?.[ids.hero]?.acts
   ids=Array.isArray(acts)?acts.map((done,i)=>done?'c'+(i+1):''):[]
  }
  const cd=card.dataset.key==='ouc.soniccd.v1'
  if(cd){
   const checked=new Set(Array.isArray(ids.checked)?ids.checked:[])
   ids=[]
   for(let i=0;i<7;i++){
    const acts=['a'+(2*i),'a'+(2*i+1),'b'+i]
    acts.forEach((id,j)=>{if(checked.has(id))ids.push('c'+(3*i+j+1))})
   }
  }
  if(sonic){
   const hero=ids.hero||'s'
   max=card.querySelector('progress').max=({s:14,t:13,k:12})[hero]||14
   ids=(ids.profiles?.[hero]?.done||[]).map(i=>'c'+(i+1))
  }
  const rondo=card.dataset.key==='ouc.rondo.pce.1'
  const ordemRondo='f0 f1 wyvern maria f2 lobo f3 minotauro f4 dullahan f5 morte f6 shaft annette f7 fantasma f8 dracula serpente f2p golem tera f3p dogether iris f4p carmilla f5p'.split(' ')
  if(rondo){
   const marcas=new Set(Array.isArray(ids.done)?ids.done:[])
   ids=ordemRondo.map((id,i)=>marcas.has(id)?'c'+(i+1):'').filter(Boolean)
  }
  const bonk=card.dataset.key==='ouc.bonk.pce.1'
  let proximaBonk
  if(bonk){
   const ordem='f11 f12 f13 f14 huey f21 f22 f23 f24 f25 f26 f27 gladdis f31 f32 f33 f34 f35 kongo f41 pedro f51 f52 f53 f54 f55 queda ovos revanche trator drool'.split(' ')
   const marcas=new Set(Array.isArray(ids.done)?ids.done:[])
   proximaBonk=ordem.find(k=>!marcas.has(k)&&!(ids.hero==='Ir direto'&&['f33','f34'].includes(k)))
   ids=ordem.map((k,i)=>marcas.has(k)?'c'+(i+1):'').filter(Boolean)
  }
  const castle=['ouc.castle.ms.v1','ouc.sonic1.sms.v1'].includes(card.dataset.key)
  const alex=castle||card.dataset.key==='ouc.ak.mw.ms.v1'
  if(alex)ids=(Array.isArray(ids)?ids:[]).filter(k=>/^ok[0-9]+$/.test(k)).map(k=>'c'+k.slice(2))
  const silentHill=['ouc.sh1.ps1.v1','ouc.sh2.ps2.v1'].includes(card.dataset.key)
  if(silentHill)ids=(Array.isArray(ids)?ids:[]).filter(k=>/^t[0-9]+$/.test(k)).map(k=>'c'+k.slice(1))
  const dino2=card.dataset.key==='ouc.dino2.ps1.1'
  const dino=dino2||card.dataset.key==='ouc.dino.ps1.1'
  const re1=card.dataset.key==='ouc.re1.ps1.1'
  const campanhaRE=re1 && ids.atual==='C'?'C':'J'
  if(re1||dino){
   const checks=dino?ids:(ids[campanhaRE]||{})
   ids=Object.keys(checks).filter(k=>/^t[0-9]+$/.test(k)&&checks[k]).map(k=>'c'+k.slice(1))
  }
  const etapasE=['ouc.re3.ps1.1','ouc.axe.pce.1','ouc.splatter.pce.1'].includes(card.dataset.key)
  if(etapasE)ids=(Array.isArray(ids.done)?ids.done:[]).filter(k=>/^e[0-9]+$/.test(k)).map(k=>'c'+k.slice(1))
  const ys=card.dataset.key==='ouc.ys.pce.1'
  let proximaYs
  if(ys){
   const ordem='minea vaso zeptic reaper feena mascara sino marfim centopeia sara mina1 mina2 roda vampiro goban anel prisao prata foices martelo pedra espelhos lair armadura twin amuleto fact rance moondoria estatuas picareta grifo luz cura porao ponte sapatos gelo kudo folha tarf rosto ramia senha calice refugio pendente drager keith agua morcegos torre orbe cleria dalles gaita darm'.split(' ')
   const marcas=new Set(Array.isArray(ids.done)?ids.done:[])
   proximaYs=ordem.slice(ids.hero==='Livro II'?ordem.indexOf('rance'):0).find(k=>!marcas.has(k))
   ids=ordem.map((k,i)=>marcas.has(k)?'c'+(i+1):'').filter(Boolean)
  }
  let n=0,next=0
  for(let j=1;j<=max;j++)if(ids.includes('c'+j))n++;else if(!next)next=j
  card.querySelector('span').textContent=n+' de '+max+' etapas'
  card.querySelector('progress').value=n
  const a=card.querySelector('a')
  a.href=card.dataset.url+(next?'#c'+next:'#lista')
  if(alex){
   card.querySelector('span').textContent=n+' de '+max+' fases'
   a.href=card.dataset.url+(next?'#f'+next:castle?'#gemas':'#coroa')
  }
  if(silentHill||dino)a.href=card.dataset.url+(next?'#e'+next:(dino2?'#fichas':'#finais'))
  if(re1){
   card.querySelector('span').textContent=(campanhaRE==='J'?'Jill':'Chris')+' • '+n+' de 47 etapas'
   a.href=card.dataset.url+(next?'#e'+next:'#finais')
  }
  if(etapasE)a.href=card.dataset.url+(next?'#e'+next:'#lista')
  if(ys)a.href=card.dataset.url+'#'+(proximaYs||'lista')
  if(bonk){
   a.href=card.dataset.url+'#'+(proximaBonk||'lista')
   if(!proximaBonk)a.textContent='Conferir lista'
  }
  if(rondo){
   a.href=card.dataset.url+'#'+(ordemRondo[next-1]||'revisao')
   card.querySelector('span').textContent=n+'/29 objetivos'
  }
  if(mmx){
   a.href=card.dataset.url+'#start'
   card.querySelector('span').textContent=n+' de '+max+' objetivos'
  }
  if(dkc2||dkc3){
   a.href=card.dataset.url+(!next?'#audit':n?'#f'+next:'#start')
   card.querySelector('span').textContent=n+' de '+max+' fases'
  }
  if(sonic)a.href=card.dataset.url+(next?'#rota':'#finais')
  if(cd){
   a.href=card.dataset.url+(next?'#ficha':'#fim')
   card.querySelector('span').textContent=n+' de '+max+' atos'
  }
  if(mania){
   a.href=card.dataset.url+(next?'#rota':'#fim')
   card.querySelector('span').textContent=n+' de '+max+' atos'
  }
  if(smw){
   a.href=card.dataset.url+(next&&n?'#s'+next:'#mapa')
   card.querySelector('span').textContent=n+' de '+max+' saídas'
  }
  a.textContent=!next?'Ver metas ▶':n?'Retomar '+next+' ▶':'Começar ▶'
  if(aladdin||mickey||circus||quest3||ducks||bonkers){
   card.querySelector('span').textContent=n+'/'+max+' trechos • '+rubis+'/'+totalExtras+(aladdin?' diamantes':' segredos')
   a.href=card.dataset.url+(next?(n?'#r'+next:'#inicio'):(rubis<totalExtras?'#joias':'#backup'))
   a.textContent=!next?'Conferir ▶':n?'Retomar ▶':'Começar ▶'
  }
  if(goof){
   a.href=card.dataset.url+(!next?'#backup':n?'#'+goofSteps[next-1]:'#inicio')
   a.textContent=!next?'Conferir ▶':n?'Retomar ▶':'Começar ▶'
  }
  if(smrpg){
   card.querySelector('span').textContent=n+'/28 etapas • '+chests+'/39 baús'
   const route=Array.from({length:28},(_,i)=>i+1).find(i=>i!==9&&i!==10&&!ids.includes('c'+i))||next
   a.href=card.dataset.url+(route?(n?'#s'+route:'#start'):(chests<39?'#baus':'#backup'))
   a.textContent=!route?'Conferir ▶':n?'Retomar ▶':'Começar ▶'
  }
  if(sotn){
   card.querySelector('span').textContent=n+'/30 etapas • '+rooms+'/1890 no mapa'
   a.href=card.dataset.url+(!next?'#audit':n?'#'+sotnStep(next):'#start')
   a.textContent=!next?'Conferir mapa ▶':n?'Retomar ▶':'Começar ▶'
  }
  if(mmx4){
   card.querySelector('span').textContent='X '+x4X+'/38 • Zero '+x4Z+'/34'
   a.href=card.dataset.url+'#start'
   a.textContent=n===72?'Revisar ▶':n?'Retomar ▶':'Começar ▶'
  }
  if(frlg||singleGame){
   const prefix=singleGame?'':(leaf?'LeafGreen':'FireRed')+' • '
   card.querySelector('span').textContent=prefix+n+' de '+max+' etapas'
   a.href=card.dataset.url+(!next?'#fim':n?'#s'+next:'#start')
  }
  if(re2){
   const name=(route[0]==='L'?'Leon ':'Claire ')+route[1]
   card.querySelector('span').textContent=name+' • '+n+' de '+max+' etapas'
   a.href=card.dataset.url+(n&&next?'#etapa'+steps[next-1]:'#campanha')
   a.textContent=!next?'Trocar rota ▶':n?'Retomar ▶':'Começar ▶'
  }
  if(dkc){
   const alvo=!n||!next?'mapa':next<=33?'f'+next:next<=100?'b'+(next-33):'final'
   a.href=card.dataset.url+'#'+alvo
   a.textContent=!next?'Ver ficha ▶':n?'Retomar ▶':'Começar ▶'
   card.querySelector('span').textContent=n+'% de 101%'
  }
  card.hidden=!card.textContent.toLowerCase().includes(box.value.trim().toLowerCase())
  if(!card.hidden)shown++
 }
 document.querySelectorAll('.shelf').forEach(d=>d.hidden=!d.querySelector('.game:not([hidden])'))
 document.querySelector('#nothing').hidden=!!shown
}
document.querySelector('#hub input').oninput=showLibrary
window.addEventListener('storage',showLibrary)
"""

def central(domain, publicados=(), smw=None):
    css=read('modelo.html').split('<style>')[1].split('</style>')[0].replace('%%font%%','/detonados/pixel.ttf')
    return f"""<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Central de Detonados | O Último Checkpoint</title><link rel="canonical" href="{domain}/detonados/"><meta name="description" content="Detonados em português por console, com mapas de rota, chefes, itens secretos e progresso salvo no navegador."><style>{css}{read('atlas.css')}</style><header><a href="/">⚑ O Último <b>Checkpoint</b></a></header>{hub(publicados=publicados, smw=smw)}<script>{library_js}window.addEventListener('pageshow',showLibrary);showLibrary()</script></html>"""

def chrono_trigger(domain,local=False):
    game=games[slug]
    def data(path,mime):
        return 'data:'+mime+';base64,'+b64encode(path.read_bytes()).decode()
    def pic(name):
        if (base/(name+'.webp')).is_file():
            return data(base/(name+'.webp'),'image/webp') if local else '/detonados/'+name+'.webp'
        path='/images/posts/chrono-trigger-'+name+'.jpg'
        return data(site/('static'+path),'image/jpeg') if local else path
    def photo(name,alt):
        code='hero' if name=='castelo-magus' else name
        return f'<figure><button class="photo" aria-label="Ampliar {alt}"><img id="{code}" src="{pic(name)}" alt="{alt}"></button><figcaption>{alt} · ampliar ↗</figcaption></figure>'
    diagrams=maps()
    shots={5:('arris','Arris Dome • o acesso ao subsolo'),15:('castelo','O corredor do castelo de Magus'),20:('algetty','O refúgio de Algetty'),26:('sol','Son of Sun • proteja o grupo contra fogo'),30:('omen','Black Omen • batalha contra os Panels')}
    raw='\n'.join(read(x) for x in ['rota.txt','rota2.txt','rota3.txt'])
    chapters=raw.strip().split('@')[1:]
    nav=body=''
    imgs={15:('castelo-magus','O encontro com Magus'),18:('epoch','Epoch, as asas do tempo'),21:('ocean-palace','Ocean Palace'),31:('lavos','O dia de Lavos')}
    bosses=0
    for n,c in enumerate(chapters,1):
        top,*lines=escape(c.strip()).splitlines()
        era,title,route=top.split('|')
        id=f'c{n}'
        if n in [1,8,16,23,24,30]:
            nav+='<h4>'+{1:'Primeiros portais',8:'A espada lendária',16:'O reino de Zeal',23:'O ovo do tempo',24:'Missões opcionais',30:'Reta final'}[n]+'</h4>'
        nav+=f'<a href="#{id}"><b>{n:02}</b> {title}</a>'
        optional=next((s[1:] for s in lines if s.startswith('?')),'')
        body+=f'<article id="{id}"><small>{n:02} &nbsp; / &nbsp; {era} &nbsp; {optional}</small><h2>{title}</h2>'
        spoiler='!spoiler' in lines
        if spoiler:body+='<details class="guard"><summary>Revelar trecho com spoilers</summary>'
        body+='<div class="path">'+route.replace('&gt;', '<b> → </b>')+'</div>'
        if n in diagrams:body+=diagrams[n].replace('<details ',f'<details id="map{n}" ',1)
        if n in shots:body+=photo(*shots[n])
        if n==26:body+=photo('ilha','Vista aérea durante a viagem com a Epoch')
        if n in imgs:body+=photo(*imgs[n])
        i=0
        for line in lines:
            if not line or line.startswith('?') or line=='!spoiler':continue
            if line.startswith('+'):
                a,b=line[1:].split('|')
                body+=f'<aside><strong>★ &nbsp; {a}</strong>{b}</aside>'
            elif line.startswith('!'):
                bosses+=1
                a,b,t,d,r=line[1:].split('|')
                body+=f'<section><small>⚔ &nbsp; CHEFE</small><h3>{a}</h3><strong>{"Alvo" if b.startswith(("Rosto","6 acertos")) else "HP"} &nbsp; {b}</strong><div>Equipe sugerida &nbsp;·&nbsp; {t}</div><p>{d}</p><footer>◆ &nbsp; {r}</footer></section>'
            else:
                i+=1
                body+=f'<div class="step"><b>{i:02}</b><span>{line}</span></div>'
        if spoiler:body+='</details>'
        body+=f'<label><input type="checkbox" class="stage" value="{id}"> Concluí esta etapa</label></article>'
    ends=''
    for line in read('finais.txt').strip().splitlines():
        name,desc=line.split('|')
        ends+=f'<p><strong>{name}</strong>{desc}</p>'
    out=read('modelo.html')
    font=data(site/'fontes/PixelifySans.ttf','font/ttf') if local else '/detonados/pixel.ttf'
    for k,v in dict(nav=nav,body=body,ends=ends,grupo=photo('grupo','O grupo de Chrono Trigger'),font=font,license=escape((site/'fontes/OFL-PixelifySans.txt').read_text('utf8')),num=str(len(chapters)),boss=str(bosses),hub=hub(True),central='#central' if local else '/detonados/',atlas=extras(),sheet=read('atlas.css'),scripts=library_js+read('atlas.js'),meta=seo(game,domain),start='#topo' if local else '/',key=game['key']).items():
        out=out.replace('%%'+k+'%%',v)
    assert '%%' not in out
    return out

renderers={slug:chrono_trigger}
from . import aventuras
for code,which,title,year,image in [
    ('zelda','detonado-zelda-a-link-to-the-past-snes','The Legend of Zelda: A Link to the Past',1991,'zelda-a-link-to-the-past-snes-gameplay-01'),
    ('terranigma','detonado-terranigma-snes','Terranigma',1995,'terranigma-snes-cartucho-esquecido-crysta')]:
    entry=dict(code=code,title=title,platform='Super Nintendo',year=year,url='/post/'+which+'/',key='checkpoint-'+code+'-snes',image='/images/posts/'+image+'.jpg',count=len(read(code+'.txt').strip().splitlines()))
    games[which]=entry
    renderers[which]=lambda domain,local=False,g=entry: aventuras.build(game=g,domain=domain)

def render(which,domain,local=False):
    return renderers[which](domain,local)

def assets(path):
    import shutil
    path.mkdir(exist_ok=True,parents=True)
    for src in base.glob('*.webp'): shutil.copyfile(src,path/src.name)
    shutil.copyfile(site/'fontes/PixelifySans.ttf',path/'pixel.ttf')

if __name__=='__main__':
    from datetime import datetime
    dest=site.parent/'previas/chrono-snes'
    dest.mkdir(exist_ok=True,parents=True)
    domain='https://www.oultimocheckpoint.com.br'
    page=render(slug,domain,True)
    (dest/'Chrono-Trigger-Atlas.html').write_text(page,'utf8')
    with (dest/'execucoes.log').open('a',encoding='utf8') as log:
        print(datetime.now(),'Atlas',len(page),'bytes de texto',file=log)
