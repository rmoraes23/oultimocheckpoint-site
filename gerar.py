"""Gera o site estatico de O Ultimo Checkpoint em ./publico
Conteudo:
  conteudo/posts/*.json   posts (importados do Wix ou novos)
  ../posts/dica-*.txt     posts de Dicas (TITULO:/TEXTO:)
Uso: python gerar.py"""
import json, os, re, glob, shutil, html, unicodedata
from datetime import date
from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__))
BLOG = os.path.dirname(AQUI)
SAIDA = os.path.join(AQUI, 'publico')
SHORTS = os.path.join(BLOG, '..', 'shorts-gameplay', 'saida')
SITE = 'https://www.oultimocheckpoint.com.br'
ATLAS = os.getenv('CHECKPOINT_ATLAS', '1') == '1'
if ATLAS:
    from detonados import biblioteca
YOUTUBE = 'https://www.youtube.com/@o_ultimocheckpoint'
ADSENSE = 'ca-pub-4787770968608170'  # ID do AdSense, ex.: 'ca-pub-1234567890123456'. Vazio = sem anúncios.
ADS_HEAD = (f'<meta name="google-adsense-account" content="{ADSENSE}"><script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={ADSENSE}" crossorigin="anonymous"></script>' if ADSENSE else '')

CATEGORIAS = {
    'review': ('Review', 'Análises de clássicos com ficha técnica, história e nota.'),
    'dicas': ('Dicas', 'Segredos, códigos e truques dos jogos que marcaram época.'),
    'cartucho-esquecido': ('Cartucho Esquecido', 'Jogos que ficaram fora do radar e merecem ser lembrados.'),
    'historias': ('Histórias', 'A história por trás dos games e das empresas.'),
    'listas': ('Listas', 'Seleções de jogos para cada momento: curtos, esquecidos, para jogar a dois.'),
}
CANAL_ID = 'UCprtQO7hmIF7GStn6zCsXgA'
MENU = [('Início', '/'), ('Vídeos', '/videos/'), ('Calendário gamer', '/calendario-gamer/'), ('Quiz', '/quiz/'), ('Ranking', '/melhores/'), ('Consoles', '/consoles/'), ('Séries', '/franquias/'), ('Review', '/categoria/review/'), ('Dicas', '/categoria/dicas/'),
        ('Cartucho Esquecido', '/categoria/cartucho-esquecido/'), ('Histórias', '/categoria/historias/'),
        ('Listas', '/categoria/listas/')]

def esc(s): return html.escape(s, quote=True)

def slugify(s):
    s = unicodedata.normalize('NFKD', s.lower()).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')[:70].strip('-')

def data_br(iso):
    meses = 'jan fev mar abr mai jun jul ago set out nov dez'.split()
    a, m, d = iso.split('-'); return f'{int(d)} {meses[int(m)-1]} {a}'

def leitura(htm):
    return max(1, round(len(re.sub('<[^>]+>', ' ', htm).split()) / 200))

# ---------- conteúdo ----------
def capa_vertical_para_card(origem, destino):
    """Recorta a parte central (TV) de uma capa vertical 1080x1920 para 1200x750."""
    if os.path.exists(destino): return
    im = Image.open(origem).convert('RGB')
    w, h = im.size; ch = int(w * 750 / 1200); top = int(h * 0.30)
    im.crop((0, top, w, top + ch)).resize((1200, 750), Image.LANCZOS).save(destino, quality=88)

DICA_CAPA = {'super-mario-world': 'super-mario-world', 'sonic-2': 'sonic-the-hedgehog-2',
             'super-mario-bros-3': 'super-mario-bros-3', 'super-metroid': 'super-metroid',
             'super-castlevania-iv': 'super-castlevania-iv'}

def carregar_dicas():
    posts = []
    os.makedirs(os.path.join(AQUI, 'static', 'img', 'dicas'), exist_ok=True)
    for i, f in enumerate(sorted(glob.glob(os.path.join(AQUI, 'conteudo', 'dicas', 'dica-*.txt')))):
        bruto = open(f, encoding='utf8').read()
        titulo = re.search(r'T[ÍI]TULO:\s*(.+)', bruto).group(1).strip()
        texto = bruto.split('TEXTO:', 1)[1].strip()
        partes, corpo = texto.split('\n\n'), []
        for bloco in partes:
            linhas = [l.strip() for l in bloco.strip().split('\n') if l.strip()]
            if not linhas: continue
            if re.match(r'^(\d+\.|Dica extra|Como usar|De onde veio|Onde funciona|Curiosidade|Por que vale)', linhas[0]) and len(linhas) > 1:
                corpo.append(f'<h2>{esc(linhas[0])}</h2>'); linhas = linhas[1:]
            elif re.match(r'^(\d+\.|De onde veio|Onde funciona|Curiosidade|Como usar)', linhas[0]):
                corpo.append(f'<h2>{esc(linhas[0])}</h2>'); continue
            if all(l.startswith('- ') for l in linhas):
                corpo.append('<ul>' + ''.join(f'<li>{esc(l[2:])}</li>' for l in linhas) + '</ul>')
            else:
                corpo.append('<p>' + '<br>'.join(_inline(l) if '](/post/' in l else esc(l) for l in linhas) + '</p>')
        chave = re.sub(r'^dica-\d+-', '', os.path.basename(f)[:-4])
        capa = '/img/quarto.jpg'
        if chave in DICA_CAPA:
            origem = os.path.join(SHORTS, DICA_CAPA[chave] + '-capa.jpg')
            pronta = os.path.join(AQUI, 'static', 'img', 'dicas', chave + '.jpg')
            if os.path.exists(origem):
                capa_vertical_para_card(origem, pronta)
            if os.path.exists(pronta):
                capa = f'/img/dicas/{chave}.jpg'
        posts.append({'titulo': titulo, 'slug': slugify(titulo), 'data': f'2026-11-18', 'ordem': i,
                      'categoria': 'dicas', 'dica': chave, 'ano': ANO_DICA.get(chave, ''), 'capa': capa, 'resumo': partes[0].strip()[:200],
                      'html': '\n'.join(corpo)})
    return posts

# ---------- posts em Markdown (conteudo/posts/*.md) ----------
def _inline(t):
    t = esc(t)
    t = re.sub(r'!\[([^\]]*)\]\(([^)\s]+)\)', r'<img src="\2" alt="\1" loading="lazy">', t)
    # links de afiliado (Mercado Livre, Shopee, Instant Gaming) levam rel="sponsored"
    t = re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', lambda m: f'<a href="{m.group(2)}" target="_blank" rel="'
               + ('sponsored noopener' if re.search(r'meli\.la|s\.shopee|shope\.ee|instant-gaming', m.group(2)) else 'noopener')
               + f'">{m.group(1)}</a>', t)
    t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
    t = re.sub(r'(?<![\w*])\*(?!\s)(.+?)\*(?!\w)', r'<em>\1</em>', t)
    return t

def _tabela(linhas):
    cel = lambda l: [c.strip() for c in l.strip().strip('|').split('|')]
    cab, corpo = cel(linhas[0]), [cel(l) for l in linhas[1:] if not re.match(r'^\|?[\s:|-]+\|?$', l.strip())]
    h = ''.join(f'<th>{_inline(c)}</th>' for c in cab)
    b = ''.join('<tr>' + ''.join(f'<td>{_inline(c)}</td>' for c in r) + '</tr>' for r in corpo)
    return f'<div class="tabela"><table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'

def markdown(md):
    out, par, lista, tab = [], [], None, []
    def fecha():
        nonlocal lista
        if par: out.append('<p>' + '<br>'.join(_inline(l) for l in par) + '</p>'); par.clear()
        if lista: out.append(f'</{lista}>'); lista = None
        if tab: out.append(_tabela(tab)); tab.clear()
    for linha in md.splitlines():
        s = linha.strip()
        if not s: fecha(); continue
        if s.startswith('|') and s.endswith('|'):
            if not tab: fecha()
            tab.append(s); continue
        if tab: fecha()
        if re.match(r'^(-{3,}|\*{3,})$', s):
            fecha(); out.append('<hr>'); continue
        m = re.match(r'^(#{1,4})\s+(.*)', s)
        if m:
            fecha(); n = max(2, len(m.group(1))); out.append(f'<h{n}>{_inline(m.group(2))}</h{n}>'); continue
        m = re.match(r'^([-*]|\d+\.)\s+(.*)', s)
        if m:
            if par: fecha()
            tipo = 'ol' if m.group(1)[0].isdigit() else 'ul'
            if lista != tipo:
                if lista: out.append(f'</{lista}>')
                out.append(f'<{tipo}>'); lista = tipo
            out.append(f'<li>{_inline(m.group(2))}</li>'); continue
        if s.startswith('>'):
            fecha(); out.append(f'<blockquote>{_inline(s.lstrip("> "))}</blockquote>'); continue
        m = re.match(r'^!\[([^\]]*)\]\(([^)\s]+)\)$', s)
        if m:
            fecha(); alt, src = m.group(1), m.group(2)
            fig = f'<figure><img src="{src}" alt="{esc(alt)}" loading="lazy">'
            if alt.strip(): fig += f'<figcaption>{esc(alt)}</figcaption>'
            out.append(fig + '</figure>'); continue
        if lista: out.append(f'</{lista}>'); lista = None
        par.append(s)
    fecha()
    html = '\n'.join(out)
    if '<p>:::spoiler' in html:
        def spoiler(m):
            titulo = m[1] or 'Da quinta fase ao final'
            return (f'<details class="spoiler-post"><summary style="cursor:pointer;color:inherit;font-weight:bold">'
                    f'{titulo} • abrir spoilers</summary>{m[2]}</details>')
        html = re.sub(r'<p>:::spoiler(?: ([^<]+))?</p>(.*?)<p>:::fim</p>', spoiler, html, flags=re.S)
    return html

def _frontmatter(txt):
    m = re.match(r'^---\s*\n(.*?)\n---\s*\n(.*)$', txt, re.S)
    if not m: return {}, txt
    meta = {}
    for l in m.group(1).splitlines():
        if ':' not in l: continue
        k, v = l.split(':', 1); v = v.strip()
        if v.startswith('['):
            meta[k.strip()] = [x.strip().strip('"\'') for x in v.strip('[]').split(',') if x.strip()]
        else:
            meta[k.strip()] = v.strip('"\'')
    return meta, m.group(2)

def categoria_por_tags(tags):
    t = ' '.join(tags).lower()
    if 'dica' in t: return 'dicas'
    if 'cartucho esquecido' in t: return 'cartucho-esquecido'
    if 'hist' in t and 'análise' not in t and 'analise' not in t: return 'historias'
    return 'review'

def carregar_agenda_expandidas():
    """conteudo/expandidas/agenda.json: {"slug": "AAAA-MM-DD"}. Ao meio-dia (Brasília) da data, conteudo/expandidas/<slug>.md
    substitui conteudo/posts/<slug>.md no build. Posts importados do Wix (.json) trocam por conteudo/expandidas/<slug>.json.
    Chaves que começam com "_" são comentários."""
    pasta = os.path.join(AQUI, 'conteudo', 'expandidas')
    arq = os.path.join(pasta, 'agenda.json')
    bruta = json.load(open(arq, encoding='utf8')) if os.path.exists(arq) else {}
    agenda = {}
    for slug, data in bruta.items():
        if slug.startswith('_'): continue
        ext = '.json' if os.path.exists(os.path.join(AQUI, 'conteudo', 'posts', slug + '.json')) else '.md'
        if not os.path.exists(os.path.join(pasta, slug + ext)):
            print(f'aviso: agenda das expandidas cita {slug}, mas não existe conteudo/expandidas/{slug}{ext}'); continue
        if not os.path.exists(os.path.join(AQUI, 'conteudo', 'posts', slug + ext)):
            print(f'aviso: expandida {slug} não tem versão curta em conteudo/posts/{slug}{ext} com o mesmo nome, então nunca entra no ar'); continue
        try:
            date.fromisoformat(str(data)[:10])
        except ValueError:
            print(f'aviso: data inválida para a expandida {slug} ({data!r}); continua no ar a versão curta'); continue
        agenda[slug] = str(data)[:10]
    for f in sorted(glob.glob(os.path.join(pasta, '*.md')) + glob.glob(os.path.join(pasta, '*.json'))):
        slug, ext = os.path.splitext(os.path.basename(f))
        if slug != 'agenda' and slug not in bruta:
            print(f'aviso: conteudo/expandidas/{slug}{ext} não está em agenda.json, fica fora do ar')
    return agenda

def carregar_md(agenda_exp):
    posts = []
    for f in glob.glob(os.path.join(AQUI, 'conteudo', 'posts', '*.md')):
        slug_f = os.path.basename(f)[:-3]
        with open(f, encoding='utf8') as entrada:
            meta, corpo = _frontmatter(entrada.read())
        identidade = {k: meta[k] for k in ('jogo', 'franquia', 'guia') if meta.get(k)}
        exp = os.path.join(AQUI, 'conteudo', 'expandidas', slug_f + '.md')
        if slug_f in agenda_exp and os.path.exists(exp):
            if ja_publicado({'data': agenda_exp[slug_f]}):
                # versão expandida entra no ar na data marcada: mesmo slug (mesma URL) e mesma data de publicação da curta
                data_curta = meta.get('date')
                with open(exp, encoding='utf8') as entrada:
                    meta, corpo = _frontmatter(entrada.read())
                if data_curta:
                    if meta.get('date') and meta['date'][:10] != data_curta[:10]:
                        print(f'aviso: expandida {slug_f} tem date {meta["date"]}, mantida a da curta ({data_curta})')
                    meta['date'] = data_curta
                print('expandida no ar', agenda_exp[slug_f], slug_f)
            else:
                print('expandida agendada', agenda_exp[slug_f], slug_f)
        titulo = meta.get('title') or os.path.basename(f)[:-3]
        tags = meta.get('tags', [])
        if isinstance(tags, str): tags = [tags]
        identidade.update({k: meta[k] for k in ('jogo', 'franquia', 'guia') if meta.get(k)})
        categoria = meta.get('category') or categoria_por_tags(tags)
        categoria = {'analise': 'review', 'analises': 'review', 'historia': 'historias',
                     'historias': 'historias', 'reviews': 'review'}.get(slugify(categoria), categoria)
        if categoria in ('detonado', 'detonados'):
            tags = list(dict.fromkeys(tags + ['Detonado']))
        if eh_detonado(slug_f, titulo, tags) and not (ATLAS and slug_f in biblioteca.games):
            categoria = 'dicas'
            if not identidade.get('guia'):
                for nome in (slug_f, slug_f.removeprefix('detonado-'), slugify(identidade.get('jogo') or nome_acervo(titulo))):
                    if nome and os.path.isfile(os.path.join(AQUI, 'conteudo', 'dicas', nome + '.html')):
                        identidade['guia'] = nome + '.html'
                        break
        if identidade.get('guia'):
            if not re.fullmatch(r'[\w-]+\.html', identidade['guia']):
                raise ValueError(f"Nome de guia inválido em {slug_f}")
            categoria = 'dicas'
        capa = meta.get('coverImage', '')
        htm = markdown(corpo)
        if slug_f == 'como-ligar-super-nintendo-e-mega-drive-em-tv-4k-sem-lag':
            htm = re.sub(r'(<a href="#[^"]+") target="_blank"', r'\1', htm)
        texto = [re.sub('<[^>]+>', '', x) for x in re.findall(r'<p>(.*?)</p>', htm)]
        posts.append({'titulo': titulo, 'slug': os.path.basename(f)[:-3], 'data': meta.get('date', date.today().isoformat()),
                      'hora_publicacao': meta.get('publishHour', HORA_PUBLICACAO),
                      **({'atualizado': meta['updated']} if meta.get('updated') else {}),
                      **identidade, 'categoria': categoria, 'capa': capa,
                      'resumo': (meta.get('description') or next((x for x in texto if len(x) > 60), ''))[:220],
                      'console': meta.get('console', ''), 'youtube': meta.get('youtube', ''), 'origem': meta.get('origem', ''), 'nota': meta.get('rating', ''), 'ano': meta.get('year', ''), 'dev': meta.get('developer', ''), 'genero': meta.get('genre', ''), 'tags': tags, 'html': htm})
    return posts

HORA_PUBLICACAO = 12  # posts com data futura só aparecem a partir do meio-dia (Brasília) do dia marcado

def agora():
    """Hora atual. Para conferir como o site fica em outra data: SIMULAR_DATA=2026-12-20 python gerar.py
    (ou 2026-12-20T11:59; horário de Brasília). Só muda quais posts e expandidas já estão no ar."""
    from datetime import datetime, timezone, timedelta
    sim = os.environ.get('SIMULAR_DATA', '').strip()
    if not sim: return datetime.now(timezone.utc)
    d = datetime.fromisoformat(sim if 'T' in sim else sim + 'T23:59')
    return d.replace(tzinfo=timezone(timedelta(hours=-3))) if d.tzinfo is None else d

def ja_publicado(p):
    from datetime import datetime, timezone, timedelta
    try:
        hora = str(p.get('hora_publicacao', HORA_PUBLICACAO))
        hora = int(hora) if hora in {str(h) for h in range(24)} else HORA_PUBLICACAO
        quando = datetime.fromisoformat(p['data'][:10]).replace(hour=hora, tzinfo=timezone(timedelta(hours=-3)))
    except ValueError:
        return True
    return agora() >= quando

# nomes únicos de console (as páginas /console/ dependem disso)
CONSOLE_ALIAS = {'snes': 'Super Nintendo', 'super nes': 'Super Nintendo', 'super nintendo (snes)': 'Super Nintendo',
                 'nes': 'NES', 'nintendo (nes)': 'NES', 'nintendinho': 'NES', 'genesis': 'Mega Drive',
                 'mega drive (genesis)': 'Mega Drive', 'n64': 'Nintendo 64', 'ps1': 'PlayStation', 'playstation (ps1)': 'PlayStation'}
ANO_DICA = {'super-mario-world': '1990', 'sonic-2': '1992', 'super-mario-bros-3': '1988', 'super-metroid': '1994', 'super-castlevania-iv': '1991'}
CONSOLE_DICA = {'super-mario-world': 'Super Nintendo', 'sonic-2': 'Mega Drive', 'super-mario-bros-3': 'NES',
                'super-metroid': 'Super Nintendo', 'super-castlevania-iv': 'Super Nintendo', 'konami-code': 'NES'}
CONSOLE_NO_TITULO = [(r'super nintendo|\bsnes\b', 'Super Nintendo'), (r'\bnes\b|nintendinho', 'NES'), (r'mega drive|genesis', 'Mega Drive'),
                     (r'game boy', 'Game Boy'), (r'nintendo 64|\bn64\b', 'Nintendo 64'), (r'playstation|\bps1\b', 'PlayStation')]

# o site usa um nome só para o console da Nintendo de 16 bits: "Super Nintendo" (título, tags, ficha e páginas).
# "SNES" no meio do texto corrido continua valendo; só os rótulos são trocados.
NOME_SNES = 'Super Nintendo'
TAG_ALIAS = {'snes': NOME_SNES, 'super nes': NOME_SNES, 'super nintendo (snes)': NOME_SNES, 'nintendo (nes)': 'NES'}

def unifica_snes(p):
    t = p['titulo'].replace('Super Nintendo (SNES)', NOME_SNES)
    p['titulo'] = re.sub(r'\((?:SNES|Super NES)\)', f'({NOME_SNES})', t)
    tags = []
    for x in p.get('tags', []):
        x = TAG_ALIAS.get(x.strip().lower(), x)
        if x and x not in tags: tags.append(x)
    p['tags'] = tags
    p['html'] = p['html'].replace('Super Nintendo (SNES)', NOME_SNES)
    p['resumo'] = p.get('resumo', '').replace('Super Nintendo (SNES)', NOME_SNES)

def console_de(p):
    c = (p.get('console') or '').strip()
    if c: return CONSOLE_ALIAS.get(c.lower(), c)
    if p.get('dica'): return CONSOLE_DICA.get(p['dica'], '')
    for padrao, nome in CONSOLE_NO_TITULO:
        if re.search(padrao, p['titulo'], re.I): return nome
    return ''

def atualizar_guia_smw(posts):
    # Mantém o slug gerado pela dica original. Uma única decisão controla guia, análise e Central.
    agenda = {'data': '2027-01-18', 'hora_publicacao': 12}
    if not ja_publicado(agenda):
        return
    dica = next((p for p in posts if p.get('dica') == 'super-mario-world'), None)
    if not dica:
        return
    dica.update(guia='super-mario-world.html', atualizado=agenda['data'],
                titulo='Super Mario World (SNES) — detonado completo com as 96 saídas',
                resumo='Marque as 96 saídas de Super Mario World, encontre os caminhos secretos da Star Road e descubra qual fase ficou faltando no seu arquivo.')
    for p in posts:
        if p['slug'] == 'super-mario-world-snes':
            link = (f'<p>Faltou uma saída no seu arquivo? No <a href="/post/{dica["slug"]}/">'
                    'detonado de Super Mario World com as 96 saídas</a>, você pode marcar cada caminho '
                    'e conferir quais traves da Star World ainda faltam.</p>')
            fim = p['html'].find('</p>', p['html'].find('Somando tudo, são 96 saídas'))
            pos = fim + 4 if fim >= 0 else len(p['html'])
            p['html'] = p['html'][:pos] + link + p['html'][pos:]
            p['atualizado'] = agenda['data']


def vincular_detonado_dkc3(posts):
    por_slug = {p['slug']: p for p in posts}
    guia = por_slug.get('detonado-donkey-kong-country-3-snes')
    if guia:
        url = f'/post/{guia["slug"]}/'
        inserir_links_de_guia(por_slug, guia, {
            'donkey-kong-country-3-snes': (
                'ficam pra quem começar um arquivo novo',
                f'Já começou a caçada? No <a href="{url}#mapa">detonado de Donkey Kong Country 3 com mapas interativos</a>, dá pra marcar as moedas DK, conferir os bônus que faltam e acompanhar os 15 pássaros-banana.'),
            'donkey-kong-country-3-a-historia-completa': (
                'Quem libertasse todos os',
                f'Faltou um filhote para libertar a Rainha? No <a href="{url}#aves">detonado de Donkey Kong Country 3</a>, você pode marcar os 15 pássaros-banana e conferir quais cavernas e trocas com os ursos ainda faltam.'),
        })


def vincular_detonado_dkc2(posts):
    por_slug = {p['slug']: p for p in posts}
    guia = por_slug.get('detonado-donkey-kong-country-2-snes')
    if guia:
        url = f'/post/{guia["slug"]}/'
        inserir_links_de_guia(por_slug, guia, {
            'donkey-kong-country-2-snes': (
                'Cada fase ainda esconde uma moeda DK',
                f'Faltou uma moeda DK? Abra os <a href="{url}#mapa">mapas de Donkey Kong Country 2</a> e marque as fases que já completou para descobrir onde procurar.'),
            'donkey-kong-country-2-a-historia-completa': (
                'DK estava preso no',
                f'Quer enfrentar K. Rool de novo e ver o outro final? Veja <a href="{url}#portas">como abrir as cinco entradas do Lost World em Donkey Kong Country 2</a>.'),
        })


def vincular_detonado_metroid(posts):
    por_slug = {p['slug']: p for p in posts}
    guia = por_slug.get('detonado-super-metroid-snes')
    if not guia:
        return
    url = f'/post/{guia["slug"]}/'
    links = {
        'super-metroid-snes': (
            'O jogo quer que você se perca',
            f'Faltou aquele último 1%? Abra o <a href="{url}#mapa">mapa interativo de Super Metroid</a> e marque os itens que você já pegou.'),
        'super-metroid-a-historia-completa': (
            'Cada um guardava uma estátua',
            f'Travou em um dos quatro guardiões? O <a href="{url}#chefes">detonado de Super Metroid para SNES</a> mostra como vencer cada um e abrir o caminho para Tourian.'),
    }
    inserir_links_de_guia(por_slug, guia, links)


def vincular_detonado_dkc(posts):
    por_slug = {p['slug']: p for p in posts}
    guia = por_slug.get('detonado-donkey-kong-country-snes')
    if not guia:
        return
    url = f'/post/{guia["slug"]}/'
    links = {
        'donkey-kong-country-snes': (
            'Terminar Donkey Kong Country',
            f'Seu arquivo parou em 100%? Use o <a href="{url}#audit">guia das 67 salas bônus de Donkey Kong Country</a> para descobrir qual entrada ficou para trás.'),
        'donkey-kong-country-a-historia-completa': (
            'Minas, cipós, geleiras',
            f'Quer refazer a viagem da dupla até o navio? O <a href="{url}#ilha">detonado de Donkey Kong Country para SNES</a> mostra o caminho pelas 33 fases da ilha e como vencer cada chefe.'),
    }
    inserir_links_de_guia(por_slug, guia, links)


def inserir_links_de_guia(por_slug, guia, links):
    for slug, (trecho, link) in links.items():
        artigo = por_slug.get(slug)
        if not artigo:
            continue
        html = artigo['html']
        inicio = html.find(trecho)
        fim = html.find('</p>', inicio) if inicio >= 0 else -1
        pos = fim + 4 if fim >= 0 else len(html)
        artigo['html'] = html[:pos] + '<p>' + link + '</p>' + html[pos:]
        artigo['atualizado'] = max(artigo.get('atualizado', artigo['data']), guia['data'])


def carregar_json(agenda_exp):
    """Posts importados do Wix. Com a data da agenda vencida, texto e resumo vêm de conteudo/expandidas/<slug>.json; o resto fica igual."""
    posts = []
    for f in glob.glob(os.path.join(AQUI, 'conteudo', 'posts', '*.json')):
        p = json.load(open(f, encoding='utf8'))
        nome = os.path.basename(f)[:-5]
        if nome in agenda_exp:
            if ja_publicado({'data': agenda_exp[nome]}):
                exp = json.load(open(os.path.join(AQUI, 'conteudo', 'expandidas', nome + '.json'), encoding='utf8'))
                p['html'], p['resumo'] = exp['html'], exp['resumo']
                print('expandida no ar', agenda_exp[nome], nome)
            else:
                print('expandida agendada', agenda_exp[nome], nome)
        posts.append(p)
    return posts

def carregar():
    agenda_exp = carregar_agenda_expandidas()
    posts = carregar_json(agenda_exp)
    posts = [p for p in posts if not p['slug'].startswith('bem-vindo')]
    posts += carregar_dicas() + carregar_md(agenda_exp)
    agendados = sorted((p['data'], p['titulo']) for p in posts if not ja_publicado(p))
    for d, t in agendados: print('agendado', d, t)
    posts = [p for p in posts if ja_publicado(p)]
    atualizar_guia_smw(posts)
    vincular_detonado_dkc(posts)
    vincular_detonado_metroid(posts)
    vincular_detonado_dkc2(posts)
    vincular_detonado_dkc3(posts)
    for p in posts:
        p['resumo'] = re.sub(r'[*️]+', '', p.get('resumo', '')).strip()
        if 'Ficha T' in p['resumo']:  # resumo do Wix começa pela ficha técnica: usa o 1º parágrafo do texto
            pars = [re.sub('<[^>]+>', '', x).strip() for x in re.findall(r'<p>(.*?)</p>', p['html'])]
            pars = [x for x in pars if len(x) > 80]
            if pars: p['resumo'] = pars[0][:220]
        p['console'] = console_de(p)
        unifica_snes(p)
        if not p.get('nota'):
            m = re.search(r'Avalia\w+ (?:Retr\w+|Cr\w+tica):?\s*Nota\s+([A-F][+-]?)', re.sub('<[^>]+>', '', p['html']))
            if m: p['nota'] = m.group(1)
        if p['titulo'].lower().startswith('cartucho esquecido'): p['categoria'] = 'cartucho-esquecido'
        p['min'] = leitura(p['html'])
    posts.sort(key=lambda p: (p['data'], -p.get('ordem', 0)), reverse=True)
    organizar_acervo(posts)
    return posts


GTAG_ID = 'GTM-M459GLPG'
CONSENTIMENTO = """<div id="cookies" hidden><p>Usamos cookies do Google Analytics para saber quantas pessoas visitam o site. Você aceita?</p>
<div><button class="btn cheio" data-ok="1">ACEITAR</button><button class="btn" data-ok="0">RECUSAR</button></div></div>
<script>(function(){var k='cookies-ok',v=localStorage.getItem(k),c=document.getElementById('cookies');
function ga(){var s=document.createElement('script');s.async=1;s.src='https://www.googletagmanager.com/gtm.js?id=""" + GTAG_ID + """';document.head.appendChild(s);
window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments)}gtag('js',new Date());}
if(v==='1')ga();else if(v===null)c.hidden=false;
c.addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;localStorage.setItem(k,b.dataset.ok);c.hidden=true;if(b.dataset.ok==='1')ga();});})();</script>"""
# ---------- layout ----------
CSS = open(os.path.join(AQUI, 'estilo.css'), encoding='utf8').read()
CSS_ACERVO = """
.acervo-jogos{margin:26px 0;min-width:0;color:#f4f0fa;overflow-wrap:anywhere}
.acervo-jogos h3{font:700 19px/1.4 Inter,Arial,sans-serif;color:#ffd16e;margin:20px 0 8px}
.acervo-jogos ul{margin:0 0 14px;padding:0;list-style:none}
.acervo-jogos li{margin:0;padding:0;border-bottom:1px solid #363440}
.acervo-jogos li a{display:block;padding:11px 4px;font:600 15px/1.55 Inter,Arial,sans-serif;color:#f4f0fa;text-decoration:none}
.acervo-jogos li a:hover,.acervo-jogos li a:focus-visible{color:#ffd16e;text-decoration:underline}
.acervo-jogos li a span{color:#76e1db;font:700 13px/1.5 Inter,Arial,sans-serif;margin-right:7px}
.acervo-jogos details{background:#1d1b27;border:1px solid #383549;border-radius:8px;margin:10px 0;padding:0 14px}
.acervo-jogos details details{background:transparent;border:0;border-top:1px solid #393545;margin:0;padding:0}
.acervo-jogos details summary{cursor:pointer;color:#ffd16e;font:700 16px/1.5 Inter,Arial,sans-serif;padding:13px 0}
.acervo-jogos details details summary{color:#ece7fa;font-size:15px}
"""
CSS += CSS_ACERVO

def curto(t):
    """Título para mostrar na página: sem o sufixo de SEO e sem o console repetido. O <title> continua completo."""
    t = re.sub(r'\s+-\s+Análise Retrô.*$', '', t)
    return t.replace('Nintendo (NES)', 'NES')

if ATLAS:
    MENU.insert(2, ('Detonados', '/detonados/'))

def pagina(titulo, corpo, desc='', ativo='/', og_img='/img/quarto.jpg', caminho='/', extra_head='', og_tipo='website'):
    menu = ''.join(f'<a href="{u}"{" class=on" if u == ativo else ""}>{n}</a>' for n, u in MENU)
    titulo_full = f'{titulo} | O Último Checkpoint' if titulo else 'O Último Checkpoint — jogos retrô, reviews e dicas'
    desc = desc or 'Reviews, dicas, histórias e curiosidades de jogos clássicos do Super Nintendo, Mega Drive, NES e muito mais.'
    canon = f'<link rel="canonical" href="{SITE}{caminho}">' if caminho else ''
    return f'''<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(titulo_full)}</title><meta name="description" content="{esc(desc)}">
{canon}
<meta property="og:title" content="{esc(titulo_full)}"><meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{SITE}{og_img}"><meta property="og:type" content="{og_tipo}"><meta name="twitter:card" content="summary_large_image">{extra_head}
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Anton&family=Pixelify+Sans:wght@500;700&family=Inter:wght@400;600;700&display=swap" rel="stylesheet">
<link rel="alternate" type="application/rss+xml" title="O Último Checkpoint" href="/rss.xml">
<!-- gerado em {date.today().isoformat()} --><link rel="icon" href="/img/favicon.png">{ADS_HEAD}<style>{CSS}</style></head><body>
<header><div class="wrap top"><a class="logo" href="/"><img src="/img/selo.png" alt=""><span><small>O ÚLTIMO</small>CHECKPOINT</span></a>
<div class="acoes"><a class="btn sorteio" href="/aleatorio/" aria-label="Jogo aleatório" title="Jogo aleatório">🎲</a><a class="btn busca" href="/busca/" aria-label="Buscar">⌕ BUSCAR</a><a class="btn cheio" href="{YOUTUBE}" target="_blank" rel="noopener">INSCREVA-SE</a></div></div>
<div class="wrap"><nav>{menu}</nav></div></header>
<main class="wrap">{corpo}</main>
<footer><div class="wrap rod"><div><div class="logo"><img src="/img/selo.png" alt=""><span><small>O ÚLTIMO</small>CHECKPOINT</span></div>
<p>Salve o seu jogo e até a próxima viagem no tempo.</p></div>
<div class="links"><a href="{YOUTUBE}" target="_blank" rel="noopener">YouTube</a><a href="{INSTAGRAM}" target="_blank" rel="noopener">Instagram</a><a href="{AFILIADO}" target="_blank" rel="sponsored noopener">Jogos com desconto</a><a href="/rss.xml">RSS</a><a href="/franquias/">Séries</a><a href="/revista/">Revista</a><a href="/sobre/">Sobre</a><a href="/como-avaliamos/">Como avaliamos</a><a href="/contato/">Contato</a><a href="/politica-de-privacidade/">Privacidade</a></div>
<p class="legal">Todos os jogos e marcas citados pertencem aos seus respectivos donos. © {date.today().year} O Último Checkpoint.</p></div></footer>
{CONSENTIMENTO}</body></html>'''

def selo(p):
    return f'<span class="nota">NOTA {esc(p["nota"])}</span>' if p.get('nota') else ''

def ficha_curta(p):
    partes = [x for x in (p.get('console'), p.get('ano'), p.get('dev'), p.get('genero')) if x and x != 'Vários']
    nota = f' <span class="nota inline">NOTA {esc(p["nota"])}</span>' if p.get('nota') else ''
    return (' · ' + ' · '.join(esc(x) for x in partes) if partes else '') + nota

def card(p, vertical=False):
    nome = CATEGORIAS[p['categoria']][0]
    dados = f' data-console="{esc(p.get("console") or "")}" data-nota="{NOTA_NUM.get(p.get("nota"), "")}"'
    return f'''<a class="card" href="/post/{p["slug"]}/"{dados}><div class="img"><img src="{p["capa"] or "/img/quarto.jpg"}" alt="" loading="lazy"></div>
<div class="txt"><span class="tag">{nome.upper()}</span><h3>{esc(curto(p["titulo"]))}</h3><small>{data_br(p["data"])} · {p["min"]} min de leitura</small></div>{selo(p)}</a>'''

def ticker(posts):
    itens = ' ★ '.join(esc(p['titulo'].upper()) for p in posts[:6])
    return f'<div class="ticker"><div>★ {itens} ★ {itens} ★</div></div>'

def secao(titulo, posts, link=None, direita='VER TUDO'):
    if not posts: return ''
    mais = f'<a class="mais" href="{link}">{direita}</a>' if link else f'<span class="mais">{direita}</span>' if direita != 'VER TUDO' else ''
    return f'<section class="sec"><div class="cab"><h2>{titulo}</h2>{mais}</div><div class="grade">{"".join(card(p) for p in posts)}</div></section>'

def bloco_youtube():
    return f'''<section class="sec yt"><div><h2>Assista no <em>canal</em></h2>
<p>Vídeos novos toda semana sobre jogos clássicos, curiosidades e histórias dos games.</p>
<a class="btn cheio ler" href="{YOUTUBE}" target="_blank" rel="noopener">INSCREVA-SE</a></div>
<img src="/img/quarto.jpg" alt="O quarto retrô do canal O Último Checkpoint" loading="lazy"></section>'''

def carrossel(destaques):
    slides = ''.join(f'''<a class="slide{" on" if i == 0 else ""}" href="/post/{p["slug"]}/"><img src="{p["capa"] or "/img/quarto.jpg"}" alt=""{"" if i == 0 else " loading=lazy"}>
<div class="sobre"><span class="tag">{CATEGORIAS[p["categoria"]][0].upper()}</span> <small>{data_br(p["data"])} · {p["min"]} min</small><h1>{esc(curto(p["titulo"]))}</h1>
<p>{esc(p["resumo"][:170])}</p></div></a>''' for i, p in enumerate(destaques))
    n = len(destaques)
    dots = ''.join(f'<button class="hs-dot{" on" if i == 0 else ""}" data-i="{i}" aria-label="Ir para o slide {i + 1}"></button>' for i in range(n))
    return f'''<section class="hero-slider"><div class="slides">{slides}</div><div class="hs-cont"><b>01</b> / {n:02d}</div>
<div class="hs-dots">{dots}</div>
<button class="hs-ant" aria-label="Anterior">‹</button><button class="hs-prox" aria-label="Próximo">›</button></section>
<script>(function(){{var s=document.querySelectorAll('.slide'),c=document.querySelector('.hs-cont b'),d=document.querySelectorAll('.hs-dot'),sl=document.querySelector('.hero-slider'),i=0,t;
function vai(k){{s[i].classList.remove('on');d[i].classList.remove('on');i=(k+s.length)%s.length;s[i].classList.add('on');d[i].classList.add('on');c.textContent=String(i+1).padStart(2,'0');reinicia()}}
function reinicia(){{clearInterval(t);t=setInterval(function(){{vai(i+1)}},7000)}}
document.querySelector('.hs-ant').onclick=function(){{vai(i-1)}};document.querySelector('.hs-prox').onclick=function(){{vai(i+1)}};
d.forEach(function(b,j){{b.onclick=function(){{vai(j)}}}});
sl.addEventListener('mouseenter',function(){{clearInterval(t)}});sl.addEventListener('mouseleave',reinicia);reinicia()}})();</script>'''

def mosaico(posts):
    if len(posts) < 3: return ''
    g, resto = posts[0], posts[1:5]
    grande = f'''<a class="mo-g" href="/post/{g["slug"]}/"><img src="{g["capa"]}" alt="" loading="lazy"><div class="sobre"><span class="tag">{CATEGORIAS[g["categoria"]][0].upper()}</span>
<h3>{esc(curto(g["titulo"]))}</h3><small>{data_br(g["data"])}</small></div>{selo(g)}</a>'''
    peq = ''.join(f'''<a class="mo-p" href="/post/{p["slug"]}/"><img src="{p["capa"]}" alt="" loading="lazy"><div class="sobre"><span class="tag">{CATEGORIAS[p["categoria"]][0].upper()}</span>
<h3>{esc(curto(p["titulo"]))}</h3></div>{selo(p)}</a>''' for p in resto)
    return f'<section class="sec mosaic"><div class="cab"><h2>DESTAQUES</h2></div><div class="mo-grade">{grande}<div class="mo-lado">{peq}</div></div></section>'

TIKTOK = 'https://www.tiktok.com/@oultimocheckpoint_'
FACEBOOK = 'https://www.facebook.com/profile.php?id=61596147265465'
# capas dos carrosséis no Instagram: (imagem em /img/insta/, slug do post no site ou '')
INSTA = [('zelda', 'zelda-a-link-to-the-past-a-historia-completa'), ('megaman-x', 'mega-man-x-a-historia-completa'),
         ('super-metroid', 'super-metroid-a-historia-completa'), ('dkc3', 'donkey-kong-country-3-a-historia-completa'),
         ('dkc2', 'donkey-kong-country-2-a-historia-completa'), ('dkc', '')]

def titulo_destacado(t):
    # destaca em âmbar a parte depois dos dois-pontos (ou a última palavra)
    t = esc(t)
    if ':' in t:
        a, b = t.split(':', 1); return f'{a}:<em>{b}</em>'
    return t

def lista_recentes(posts, total):
    linhas = ''.join(f'''<a class="rec{' oculto' if i >= 8 else ''}" href="/post/{p["slug"]}/"><div class="rec-data">{p["data"][8:10]}/{p["data"][5:7]}</div>
<div class="rec-img"><img src="{p["capa"] or "/img/quarto.jpg"}" alt="" loading="lazy"></div>
<div class="rec-txt"><span class="tag">{CATEGORIAS[p["categoria"]][0].upper()}</span> <small>{p["min"]} min de leitura</small>
<h3>{titulo_destacado(curto(p["titulo"]))}</h3><p>{esc(p["resumo"][:150])}</p></div>{selo(p)}</a>''' for i, p in enumerate(posts))
    botao = '<button class="btn mais-rec">CARREGAR MAIS ▼</button>' if len(posts) > 8 else ''
    js = ('<script>(function(){var b=document.querySelector(".mais-rec");if(!b)return;b.onclick=function(){'
          'var o=document.querySelectorAll(".rec.oculto");for(var i=0;i<8&&i<o.length;i++)o[i].classList.remove("oculto");'
          'if(o.length<=8)b.remove()}})();</script>') if botao else ''
    return (f'<div class="cab"><h2>MATÉRIAS RECENTES</h2><span class="mais">{total} PUBLICADAS</span></div>'
            f'<div class="rec-lista">{linhas}</div>{botao}{js}')

def form_newsletter():
    # TODO: plugar provedor de newsletter (ex.: Buttondown ou Mailchimp) — action="#" é placeholder e não envia nada
    return ('<!-- TODO: plugar provedor de newsletter (ex.: Buttondown ou Mailchimp) — action="#" é placeholder e não envia nada -->'
            '<form class="nl-form" action="#" method="post"><input type="email" name="email" placeholder="Seu melhor e-mail" required aria-label="Seu e-mail">'
            '<button class="btn cheio" type="submit">ASSINAR</button></form>')

SCRIPT_PROGRESSO = ('<div id="progresso-leitura"></div><script>(function(){var b=document.getElementById("progresso-leitura");'
                    'function u(){var h=document.documentElement,s=h.scrollTop,m=h.scrollHeight-h.clientHeight;'
                    'b.style.width=(m>0?100*s/m:0)+"%"}addEventListener("scroll",u,{passive:true});u()})();</script>')

def lateral(posts):
    from datetime import datetime, timezone, timedelta
    revs = [p for p in posts if p['categoria'] == 'review' and p.get('nota')][:5]
    r = ''.join(f'''<a class="lt-rev" href="/post/{p["slug"]}/"><img src="{p["capa"] or "/img/quarto.jpg"}" alt="" loading="lazy">
<span><b>{esc(curto(p["titulo"]))}</b><small>{esc(p.get("console") or "")}</small></span><em>{esc(p["nota"])}</em></a>''' for p in revs)
    hoje = datetime.now(timezone(timedelta(hours=-3))).date().isoformat()
    cal = json.load(open(os.path.join(AQUI, 'conteudo', 'calendario.json'), encoding='utf8'))
    prox = [l for l in cal['lancamentos'] if l[0] >= hoje][:5]
    lanc = ''.join(f'<li><b>{l[0][8:10]}/{l[0][5:7]}</b><span>{esc(l[1])}<small>{esc(l[2])}</small></span></li>' for l in prox)
    redes = [('▶', 'YouTube', YOUTUBE), ('◎', 'Instagram', INSTAGRAM), ('♪', 'TikTok', TIKTOK), ('f', 'Facebook', FACEBOOK)]
    com = ''.join(f'<a href="{u}" target="_blank" rel="noopener"><i>{ic}</i>{n}</a>' for ic, n, u in redes)
    return (f'<aside class="lateral"><div class="lt-box"><div class="lt-cab">REVIEWS <a href="/categoria/review/">VER TODAS</a></div>{r}</div>'
            f'<div class="lt-box"><div class="lt-cab">PRÓXIMOS LANÇAMENTOS</div><ul class="lt-lanc">{lanc}</ul>'
            f'<a class="btn lt-btn" href="/calendario-gamer/">CALENDÁRIO COMPLETO</a></div>'
            f'<div class="lt-box"><div class="lt-cab">COMUNIDADE</div><div class="lt-redes">{com}</div></div>'
            f'<div class="lt-box"><div class="lt-cab">NEWSLETTER</div><p>Receba as matérias por e-mail. Sem spam.</p>{form_newsletter()}</div></aside>')

def bloco_instagram(posts):
    no_ar = {p['slug'] for p in posts}
    itens = ''.join(f'<a href="{"/post/" + s + "/" if s in no_ar else INSTAGRAM}"{"" if s in no_ar else " target=_blank rel=noopener"}>'
                    f'<img src="/img/insta/{img}.jpg" alt="Carrossel: a história completa" loading="lazy"></a>' for img, s in INSTA)
    return (f'<section class="sec insta"><div class="cab"><h2>HISTÓRIAS NO INSTAGRAM</h2><span class="mais">@OULTIMOCHECKPOINT_</span></div>'
            f'<div class="ig-grade">{itens}</div><div class="acoes-sh"><a class="btn cheio" href="{INSTAGRAM}" target="_blank" rel="noopener">SEGUIR NO INSTAGRAM</a></div></section>')

def hoje_na_historia(posts):
    """faixa com o aniversário de hoje (ou o próximo), escolhido no navegador para mudar todo dia sem rebuild"""
    cal = json.load(open(os.path.join(AQUI, 'conteudo', 'calendario.json'), encoding='utf8'))
    itens = []
    for md, ano, txt, *b in cal['aniversarios']:
        busca = b[0] if b else ''
        p = next((p for p in posts if busca and re.search(busca, p['titulo'], re.I)), None)
        itens.append([md, ano, txt, f'/post/{p["slug"]}/' if p else ''])
    dados = json.dumps(sorted(itens), ensure_ascii=False)
    return ('<section class="hoje"><span class="hj-tag">HOJE NA HISTÓRIA</span><span class="hj-txt"></span><a class="hj-link" hidden>LER</a></section>'
            '<script>(function(){var A=' + dados + ',d=new Date(Date.now()-3*36e5),m=("0"+(d.getUTCMonth()+1)).slice(-2)+"-"+("0"+d.getUTCDate()).slice(-2),'
            'y=d.getUTCFullYear(),h=A.filter(function(a){return a[0]==m}),tag=document.querySelector(".hj-tag"),e,pre;'
            'if(h.length){e=h[Math.floor(Math.random()*h.length)];pre="Há "+(y-e[1])+" anos: "}'
            'else{e=A.find(function(a){return a[0]>m})||A[0];tag.textContent="EM BREVE NA HISTÓRIA";'
            'var ya=e[0]>m?y:y+1;pre=e[0].slice(3)+"/"+e[0].slice(0,2)+", "+(ya-e[1])+" anos: "}'
            'document.querySelector(".hj-txt").textContent=pre+e[2]+" ("+e[1]+")";'
            'if(e[3]){var l=document.querySelector(".hj-link");l.href=e[3];l.hidden=false}})();</script>')

def bloco_quiz_home():
    return ('<section class="sec wpp quiz-home"><div><h2>Adivinhe o jogo <em>pelo pixel</em></h2>'
            '<p>A imagem começa toda quadriculada e vai ficando nítida. Quanto antes você acertar, mais pontos. Clássicos de Super Nintendo, Mega Drive, NES e GBA.</p>'
            '<a class="btn cheio ler" href="/quiz/">JOGAR</a></div><img src="/img/quiz/capa.jpg" alt="Imagem pixelada de um jogo clássico" loading="lazy"></section>')

QUIZ_JS = open(os.path.join(AQUI, 'modelos', 'quiz.js'), encoding='utf8').read()

def pagina_quiz():
    dados = open(os.path.join(AQUI, 'conteudo', 'quiz.json'), encoding='utf8').read()
    corpo = ('<div class="breadcrumb"><a href="/">HOME</a> › <span>QUIZ</span></div><section class="sec quiz">'
             '<div class="topo-cat"><h1>Adivinhe o jogo pelo pixel</h1>'
             '<p>10 rodadas. A imagem começa quadriculada: acerte logo de cara e ganhe 5 pontos. Cada erro ou cada "mais nítido" vale um ponto a menos.</p></div>'
             '<div class="qz"><div class="qz-topo"><span class="qz-rod"></span><span class="qz-pts"></span></div>'
             '<canvas class="qz-tela" width="640" height="480"></canvas><div class="qz-info"></div><div class="qz-opcoes"></div>'
             '<div class="qz-acoes"><button class="btn qz-nitido">MAIS NÍTIDO ▲</button><button class="btn cheio qz-prox" hidden>PRÓXIMO</button></div>'
             '<div class="qz-fim" hidden><h2></h2><p></p><div class="acoes-sh"><button class="btn cheio qz-denovo">JOGAR DE NOVO</button>'
             '<button class="btn qz-share">COMPARTILHAR</button><a class="btn" href="' + YOUTUBE + '/shorts" target="_blank" rel="noopener">QUIZ NO YOUTUBE</a></div></div></div></section>'
             '<script>var QUIZ=' + dados + ';' + QUIZ_JS + '</script>')
    return pagina('Quiz: adivinhe o jogo pelo pixel', corpo, 'Quiz de games retrô: adivinhe o jogo clássico pela imagem pixelada. Super Nintendo, Mega Drive, NES e Game Boy Advance.', '/quiz/', caminho='/quiz/')

def home(posts):
    materias = [p for p in posts if p['categoria'] != 'dicas']
    destaques = materias[:5]
    notas = sorted([p for p in posts if p.get('nota') and p not in destaques], key=lambda p: (p['nota'].rstrip('+-'), -len(p['nota']), p['data']))
    por = lambda c, n=4: [p for p in posts if p['categoria'] == c][:n]
    pool = notas + [p for p in materias[5:] if p not in notas]
    corpo = (ticker(posts) + carrossel(destaques) + hoje_na_historia(posts) + mosaico(pool[:5]) + bloco_shorts()
             + '<section class="sec rec-wrap"><div>' + lista_recentes(materias[:32], len(posts))  # da mais nova para a mais antiga, mesmo repetindo o carrossel e o mosaico
             + '</div>' + lateral(posts) + '</section>' + bloco_revista_home()
             + secao('DICAS', por('dicas'), '/categoria/dicas/')
             + secao('CARTUCHO ESQUECIDO', por('cartucho-esquecido'), '/categoria/cartucho-esquecido/')
             + bloco_quiz_home() + bloco_instagram(posts) + bloco_afiliado() + bloco_youtube())
    return pagina('', corpo, extra_head=LD_SITE)

def revista_dados():
    """conteudo/revista.json: edições da Revista Checkpoint (a mais nova primeiro)."""
    return json.load(open(os.path.join(AQUI, 'conteudo', 'revista.json'), encoding='utf8'))

def bloco_revista_home():
    ed = revista_dados()['edicoes'][0]
    n, imp = esc(ed['numero']), ed.get('impressa', {})
    extra = ' Também impressa.' if imp.get('uiclap') or imp.get('clube_de_autores') else ''
    return f'''<section class="sec wpp revista-home"><div><h2>Revista <em>Checkpoint</em> Nº {n}</h2>
<p>A revista do canal, no estilo das revistas de videogame dos anos 90: {esc(ed['resumo_home'])} {ed['paginas']} páginas, grátis em PDF.{extra}</p>
<a class="btn cheio ler" href="/revista/{esc(ed['pdf'])}" download>BAIXAR PDF</a> <a class="btn ler" href="/revista/">VER A REVISTA</a></div>
<a href="/revista/"><img src="/revista/{esc(ed['capa'])}" alt="Capa da revista Checkpoint Nº {n}" loading="lazy"></a></section>'''

def pagina_categoria(cat, posts):
    nome, desc = CATEGORIAS[cat]
    lista = [p for p in posts if p['categoria'] == cat]
    grade = ''.join(card(p) for p in lista) or '<p class="vazio">Em breve novos posts por aqui.</p>'
    filtro = cat in ('review', 'cartucho-esquecido') and len(lista) > 1
    corpo = (f'<div class="breadcrumb"><a href="/">HOME</a> › <span>{nome.upper()}</span></div><section class="sec archive"><div class="topo-cat">'
             f'<h1>{nome}</h1><p>{desc}</p><span class="itens">{len(lista)} {"ITEM" if len(lista) == 1 else "ITENS"}</span></div>{barra_filtro(lista) if filtro else ''}<div class="grade">{grade}</div></section>'
             + (FILTRO_JS if filtro else ''))
    return pagina(nome, corpo, desc, f'/categoria/{cat}/', caminho=f'/categoria/{cat}/')

def video_ou_capa(p):
    if p.get('youtube'):
        return (f'<div class="video"><iframe src="https://www.youtube-nocookie.com/embed/{p["youtube"]}" title="{esc(p["titulo"])}" '
                'allow="accelerometer; encrypted-media; gyroscope; picture-in-picture" allowfullscreen loading="lazy"></iframe></div>')
    return f'<img class="capa" src="{p["capa"] or "/img/quarto.jpg"}" alt="">'

NOTA_ROTULO = {'A+': ('OBRA-PRIMA', 'top'), 'A': ('EXCELENTE', 'top'), 'A-': ('EXCELENTE', 'top'), 'B+': ('MUITO BOM', 'bom'),
               'B': ('BOM', 'bom'), 'B-': ('BOM', 'bom'), 'C+': ('RAZOÁVEL', 'med'), 'C': ('RAZOÁVEL', 'med'), 'C-': ('FRACO', 'med'),
               'D': ('RUIM', 'ruim'), 'F': ('PÉSSIMO', 'ruim')}

def com_ancoras(htm):
    itens = []
    def troca(m):
        txt = re.sub('<[^>]+>', '', m.group(1)).strip()
        txt_limpo = re.sub(r'^[^\wÀ-ú]+', '', txt).strip()
        ancora = slugify(txt_limpo) or f's{len(itens)}'
        itens.append((ancora, txt_limpo))
        return f'<h2 id="{ancora}">{m.group(1)}</h2>'
    return re.sub(r'<h2>(.*?)</h2>', troca, htm), itens

def caixa_nota(p):
    if not p.get('nota'): return ''
    rot, cls = NOTA_ROTULO.get(p['nota'], ('NOTA', 'bom'))
    veredito = re.search(r'<blockquote>(.*?)</blockquote>', p['html'], re.S)
    frase = html.unescape(re.sub('<[^>]+>', '', veredito.group(1))).strip().strip('"“”') if veredito else p['resumo']
    # mesma conta do JSON-LD (ld_post): a nota em número fica visível na página, como o Google pede para review snippets
    num = f' · {str(NOTA_NUM[p["nota"]]).replace(".", ",")}/10' if p['nota'] in NOTA_NUM else ''
    return (f'<section class="review-box rb-{cls}"><div class="rb-nota">{esc(p["nota"])}</div><div><span class="rb-rot">{rot}</span>'
            f'<span class="rb-kick">REVIEW O ÚLTIMO CHECKPOINT{num}</span><p>{esc(frase)}</p></div></section>')

def barra_compartilhar(p):
    from urllib.parse import quote
    u = quote(f'{SITE}/post/{p["slug"]}/', safe=''); t = quote(p['titulo'], safe='')
    redes = [('✕', 'X / TWITTER', f'https://twitter.com/intent/tweet?url={u}&text={t}'), ('f', 'FACEBOOK', f'https://www.facebook.com/sharer/sharer.php?u={u}'),
             ('◉', 'WHATSAPP', f'https://api.whatsapp.com/send?text={t}%20{u}'), ('✈', 'TELEGRAM', f'https://t.me/share/url?url={u}&text={t}'),
             ('◆', 'REDDIT', f'https://www.reddit.com/submit?url={u}&title={t}')]
    bts = ''.join(f'<a href="{l}" target="_blank" rel="noopener"><b>{i}</b>{n}</a>' for i, n, l in redes)
    return (f'<div class="share-bar"><div class="sb-head">COMPARTILHE ESTA MATÉRIA</div><div class="sb-bts">{bts}'
            f'<button onclick="navigator.clipboard.writeText(location.href);this.lastChild.textContent=\'COPIADO!\'"><b>⎘</b><span>COPIAR LINK</span></button></div></div>')

def linha_tags(p):
    tags = [x for x in p.get('tags', []) if x] or [x for x in (p.get('console'), CATEGORIAS[p['categoria']][0]) if x and x != 'Vários']
    return '<div class="tags-row">' + ''.join(f'<a href="/busca/?q={esc(x)}">#{esc(x)}</a>' for x in tags) + '</div>'

TOTAL_POSTS = [0]

def bio_autor():
    return (f'<aside class="author-bio"><div class="ab-av"><img src="/img/autor-chibi.webp" alt="" width="64" height="64"></div><div><div class="ab-kick">SOBRE O AUTOR</div><b>Raoni Moraes</b>'
            f'<div class="ab-role">Criador do O Último Checkpoint · {TOTAL_POSTS[0]} matérias</div><p>Joga videogame desde a era da locadora e escreve sobre os clássicos que marcaram a gente — '
            f'reviews, curiosidades e nostalgia, direto de um quarto retrô com TV de tubo.</p><div class="ab-acoes"><a class="btn" href="/sobre/">SOBRE O CANAL</a>'
            f'<a class="btn cheio" href="{YOUTUBE}" target="_blank" rel="noopener">SEGUIR</a></div></div></aside>')

def ficha_card(htm):
    m = re.search(r'(<h2 id="[^"]*">[^<]*Ficha [Tt]écnica</h2>\s*<ul>.*?</ul>)', htm, re.S)
    if m:
        htm = htm.replace(m.group(1), '<div class="ficha-card">' + m.group(1) + '</div>', 1)
    return htm

def ler_json(nome, padrao):
    arq = os.path.join(AQUI, 'conteudo', nome)
    return json.load(open(arq, encoding='utf8')) if os.path.exists(arq) else padrao

# ---------- "Onde jogar hoje" (conteudo/onde-jogar.json) ----------
ONDE_JOGAR = {k: v for k, v in ler_json('onde-jogar.json', {}).items() if not k.startswith('_')}

def caixa_onde_jogar(p):
    itens = ONDE_JOGAR.get(p['slug'])
    if not itens: return ''
    lis = ''.join((f'<li><a href="{esc(i["link"])}" target="_blank" rel="noopener">{esc(i["onde"])}</a></li>' if i.get('link') else f'<li>{esc(i["onde"])}</li>')
                  for i in itens)
    loja = (f'<a class="btn cheio" href="{AFILIADO}" target="_blank" rel="sponsored noopener">VER PREÇO COM DESCONTO</a>'
            '<small>Link de afiliado da Instant Gaming: comprando por ele você ajuda o canal sem pagar nada a mais.</small>') if any(i.get('chave') for i in itens) else ''
    return f'<section class="onde-jogar"><div class="oj-cab">🎮 ONDE JOGAR HOJE</div><ul>{lis}</ul>{loja}</section>'

# ---------- páginas de franquia (conteudo/franquias.json) ----------
FRANQUIAS = ler_json('franquias.json', {}).get('series', [])
SERIES_ATIVAS = {}  # slug -> (série, posts); preenchido no main(), só séries com 2 ou mais matérias no ar

def franquia_de(p):
    alvo = p['titulo'] + ' ' + p['slug'].replace('-', ' ')
    for f in FRANQUIAS:
        if re.search(f['padrao'], alvo, re.I): return f
    return None

def montar_series(posts):
    SERIES_ATIVAS.clear()
    for f in FRANQUIAS:
        lista = [p for p in posts if franquia_de(p) is f]
        if len(lista) >= 2:
            SERIES_ATIVAS[f['slug']] = (f, sorted(lista, key=lambda p: (p.get('ano') or '9999', p['categoria'] != 'review', p['data'])))

def link_serie(p):
    f = franquia_de(p)
    return f'<a class="tag serie" href="/franquia/{f["slug"]}/">SÉRIE {esc(f["nome"]).upper()}</a> ' if f and f['slug'] in SERIES_ATIVAS else ''

def item_franquia(p):
    cons = (' · ' + esc(p['console'])) if p.get('console') and p['console'] != 'Vários' else ''
    return (f'<a class="fr-item" href="/post/{p["slug"]}/"><span class="fr-ano">{esc(p.get("ano") or "")}</span>'
            f'<img src="{p["capa"] or "/img/quarto.jpg"}" alt="" loading="lazy"><span class="fr-txt"><small>{esc(CATEGORIAS[p["categoria"]][0].upper())}{cons}</small>'
            f'<b>{esc(curto(p["titulo"]))}</b></span>{selo(p)}</a>')

def pagina_franquia(f, lista):
    corpo = (f'<div class="breadcrumb"><a href="/">HOME</a> › <a href="/franquias/">SÉRIES</a> › <span>{esc(f["nome"]).upper()}</span></div><section class="sec archive">'
             f'<div class="topo-cat"><h1>{esc(f["nome"])}</h1><p>{esc(f.get("desc", ""))}</p><span class="itens">{len(lista)} MATÉRIAS, EM ORDEM DE LANÇAMENTO</span></div>'
             f'<div class="fr-lista">{"".join(item_franquia(p) for p in lista)}</div></section>')
    return pagina(f'{f["nome"]}: todos os jogos da série', corpo, f'{f["nome"]} no O Último Checkpoint: reviews, notas e histórias dos jogos da série, em ordem de lançamento.',
                  '/franquias/', lista[0]['capa'] or '/img/quarto.jpg', f'/franquia/{f["slug"]}/')

def pagina_franquias():
    itens = ''.join(f'<a class="lk" href="/franquia/{s}/"><span class="ic">▶</span><span><b>{esc(f["nome"])}</b><small>{len(l)} matérias</small></span></a>'
                    for s, (f, l) in sorted(SERIES_ATIVAS.items(), key=lambda kv: -len(kv[1][1])))
    corpo = f'<section class="sec"><div class="topo-cat"><h1>Séries</h1><p>As franquias clássicas com todos os jogos que já passaram por aqui, em ordem de lançamento.</p></div><div class="lista-consoles">{itens}</div></section>'
    return pagina('Séries de games clássicos', corpo, 'Mega Man, Castlevania, Donkey Kong Country, Zelda e outras séries clássicas: reviews e histórias em ordem de lançamento.', '/franquias/', caminho='/franquias/')

# ---------- comentários com Giscus (conteudo/comentarios.json) ----------
COMENTARIOS = ler_json('comentarios.json', {})
def comentarios_ligados():
    return all(COMENTARIOS.get(k) for k in ('repo', 'repo_id', 'categoria', 'categoria_id'))

def bloco_comentarios():
    if not comentarios_ligados(): return ''
    c = COMENTARIOS
    return (f'<section class="comentarios" id="comentarios"><h3>Comentários</h3><p>Jogou esse na época? Conta aqui. Para comentar é só entrar com uma conta do GitHub.</p>'
            f'<script src="https://giscus.app/client.js" data-repo="{esc(c["repo"])}" data-repo-id="{esc(c["repo_id"])}" data-category="{esc(c["categoria"])}" '
            f'data-category-id="{esc(c["categoria_id"])}" data-mapping="pathname" data-strict="1" data-reactions-enabled="1" data-emit-metadata="0" '
            f'data-input-position="top" data-theme="{esc(c.get("tema") or "dark")}" data-lang="pt" data-loading="lazy" crossorigin="anonymous" async></script></section>')

# ---------- jogo aleatório (/aleatorio/) ----------
def pagina_aleatorio(posts):
    urls = [f'/post/{p["slug"]}/' for p in posts if p['categoria'] in ('review', 'cartucho-esquecido')]
    corpo = ('<section class="sec"><div class="topo-cat"><h1>Jogo aleatório</h1><p>Sorteando um clássico para você...</p>'
             '<a class="btn cheio" href="/categoria/review/">VER TODAS AS REVIEWS</a></div></section>'
             f'<script>(function(){{var u={json.dumps(urls)};location.replace(u[Math.floor(Math.random()*u.length)]);}})();</script>')
    return pagina('Jogo aleatório', corpo, 'Sorteia uma review de jogo retrô do O Último Checkpoint.', '/categoria/review/', caminho='/aleatorio/',
                  extra_head='<meta name="robots" content="noindex">')

# ---------- filtro das reviews por console e nota ----------
FILTRO_JS = r"""<script>(function(){var g=document.querySelector('.grade'),cs=[].slice.call(g.children),fc=document.getElementById('f-console'),
fn=document.getElementById('f-nota'),fo=document.getElementById('f-ordem'),tot=document.querySelector('.topo-cat .itens');
cs.forEach(function(c,i){c.dataset.i=i});var q=new URLSearchParams(location.search);
if(q.get('console'))fc.value=q.get('console');if(q.get('nota'))fn.value=q.get('nota');if(q.get('ordem'))fo.value=q.get('ordem');
function aplica(){var n=0,min=+fn.value;cs.slice().sort(function(a,b){return fo.value==='nota'?(+b.dataset.nota||0)-(+a.dataset.nota||0)||a.dataset.i-b.dataset.i:a.dataset.i-b.dataset.i})
.forEach(function(c){var ok=(!fc.value||c.dataset.console===fc.value)&&(!min||(+c.dataset.nota||0)>=min);c.hidden=!ok;if(ok)n++;g.appendChild(c)});
tot.textContent=n+(n===1?' ITEM':' ITENS');var p=new URLSearchParams();if(fc.value)p.set('console',fc.value);if(min)p.set('nota',min);if(fo.value!=='data')p.set('ordem',fo.value);
history.replaceState(null,'',p.toString()?'?'+p:location.pathname)}
[fc,fn,fo].forEach(function(e){e.addEventListener('change',aplica)});aplica();})();</script>"""

def barra_filtro(lista):
    cons = sorted({p['console'] for p in lista if p.get('console') and p['console'] != 'Vários'})
    opc = ''.join(f'<option value="{esc(c)}">{esc(c)}</option>' for c in cons)
    return ('<div class="filtros"><label>CONSOLE <select id="f-console"><option value="">Todos</option>' + opc + '</select></label>'
            '<label>NOTA <select id="f-nota"><option value="0">Todas</option><option value="9">A- ou mais</option><option value="8">B ou mais</option>'
            '<option value="7">C+ ou mais</option></select></label><label>ORDEM <select id="f-ordem"><option value="data">Mais recentes</option>'
            '<option value="nota">Maior nota</option></select></label><a class="btn" href="/aleatorio/">🎲 JOGO ALEATÓRIO</a></div>')

TITULOS_GUIAS = {
    'pokemon-frlg.html': 'Pokémon FireRed e LeafGreen',
    'pokemon-emerald.html': 'Pokémon Emerald',
    'pokemon-crystal.html': 'Pokémon Crystal',
    'pokemon-yellow.html': 'Pokémon Yellow',
    'pokemon-platinum.html': 'Pokémon Platinum',
    'donkey-kong-country.html': 'Donkey Kong Country',
    'donkey-kong-country-2.html': 'Donkey Kong Country 2',
    'donkey-kong-country-3.html': 'Donkey Kong Country 3',
    'sonic-1.html': 'Sonic the Hedgehog',
    'sonic-2.html': 'Sonic the Hedgehog 2',
    'sonic-3-knuckles.html': 'Sonic 3 & Knuckles',
    'hyper-sonic.html': 'Como virar Hyper Sonic',
    'sonic-cd.html': 'Sonic CD',
    'sonic-mania.html': 'Sonic Mania',
    'super-mario-world.html': 'Super Mario World',
    'super-metroid.html': 'Super Metroid',
    'resident-evil-2.html': 'Resident Evil 2',
}


def arquivo_guia(p):
    return p.get('guia') or {
        'detonado-donkey-kong-country-snes': 'donkey-kong-country.html',
        'detonado-super-metroid-snes': 'super-metroid.html',
        'detonado-donkey-kong-country-2-snes': 'donkey-kong-country-2.html',
        'detonado-donkey-kong-country-3-snes': 'donkey-kong-country-3.html',
        'detonado-pokemon-firered-leafgreen': 'pokemon-frlg.html',
        'detonado-pokemon-emerald': 'pokemon-emerald.html',
        'detonado-pokemon-crystal': 'pokemon-crystal.html',
        'detonado-pokemon-yellow': 'pokemon-yellow.html',
        'detonado-pokemon-platinum': 'pokemon-platinum.html',
        'detonado-resident-evil-2-ps1': 'resident-evil-2.html',
        'detonado-sonic-mania': 'sonic-mania.html',
        'detonado-sonic-cd-sega-cd': 'sonic-cd.html',
        'detonado-sonic-3-e-knuckles-mega-drive': 'sonic-3-knuckles.html',
        'sonic-1-no-mega-drive-codigos-esmeraldas-e-final-verdadeiro': 'sonic-1.html',
        'como-virar-hyper-sonic-em-sonic-3-e-knuckles': 'hyper-sonic.html',
        'sonic-2-o-codigo-de-selecao-de-fases-e-como-virar-super-sonic': 'sonic-2.html',
    }.get(p['slug'])


def destinos_texto(texto):
    return set(re.findall(r'''href=["'](?:https?://(?:www\.)?oultimocheckpoint\.com\.br)?/post/([\w-]+)(?=[/#?"'])''', texto))


def eh_detonado(slug, titulo, tags):
    return (slug.startswith('detonado-') or bool(re.match(r'^detonado\b', titulo, re.I))
            or any(t.casefold() == 'detonado' for t in tags))


def nome_acervo(titulo):
    nome = nome_do_jogo(titulo)
    nome = re.sub(r'^(?:detonado|guia|análise|história|a história)(?: complet[oa])?(?: d[aeo])?[\s:–—-]+', '', nome, flags=re.I)
    nome = re.split(r'\s+[–—]\s+|[:,]\s+(?:a )?(?:história completa|detonado|análise)\b', nome, flags=re.I)[0]
    return nome.strip() or titulo


def chave_jogo(nome):
    chave = slugify(nome).removeprefix('the-legend-of-')
    return re.sub(r'^sonic-the-hedgehog(?=-|$)', 'sonic', chave)


def dados_acervo(p):
    if '_acervo' not in p:
        p['_acervo'] = identificar_acervo(p)
    return p['_acervo']


def organizar_acervo(posts):
    # Só títulos já publicados podem criar associações na página de outro jogo.
    grupos = {}
    for p in posts:
        dados = identificar_acervo(p)
        p['_acervo'] = dados
        if dados:
            grupos.setdefault(dados[0], []).append(p)
    series = {}
    for jogo, itens in grupos.items():
        nomes = [p['franquia'] for p in itens if p.get('franquia')]
        nomes += [p['_acervo'][1] for p in itens if p['_acervo'][1]]
        if nomes:
            series[jogo] = nomes[0]
    for jogo in grupos:
        base = re.sub(r'-(?:[2-9]|[1-9]\d+|ii|iii|iv|v|vi|vii|viii|ix|x)$', '', jogo)
        if base != jogo and base in grupos:
            nome = series.get(base) or series.get(jogo) or grupos[base][0]['_acervo'][3]
            series.setdefault(base, nome)
            series.setdefault(jogo, nome)
    for jogo, itens in grupos.items():
        for p in itens:
            chave, _, tipo, titulo, guia = p['_acervo']
            p['_acervo'] = chave, series.get(jogo), tipo, titulo, guia


def identificar_acervo(p):
    slug = p['slug']
    arquivo = arquivo_guia(p)
    guia = TITULOS_GUIAS.get(arquivo)
    if ATLAS and slug in biblioteca.games:
        guia = biblioteca.games[slug]['title']
    detonado = eh_detonado(slug, p['titulo'], p.get('tags', []))
    if guia or arquivo or detonado:
        tipo = 'Detonado' if detonado or arquivo == 'super-mario-world.html' else 'Guia'
        titulo = guia or nome_acervo(p['titulo'])
    elif p['categoria'] in ('review', 'cartucho-esquecido', 'historias'):
        tipo = {'review': 'Análise', 'cartucho-esquecido': 'Cartucho Esquecido', 'historias': 'História'}[p['categoria']]
        titulo = nome_acervo(p['titulo'])
        if slug == 'terranigma-snes-cartucho-esquecido':
            titulo = 'Terranigma'
    elif p.get('dica') in ('super-metroid', 'super-mario-bros-3', 'super-castlevania-iv'):
        tipo, titulo = 'Dica', p['titulo']
    else:
        return None
    titulo = p.get('jogo') or titulo
    jogo = chave_jogo(p.get('jogo') or p.get('dica') or titulo)
    serie = p.get('franquia') or (franquia_de(p) or {}).get('nome')
    if not serie:
        for inicio, nome in (('contra', 'Contra'), ('pokemon', 'Pokémon'), ('sonic', 'Sonic'),
                             ('resident-evil', 'Resident Evil'), ('final-fantasy', 'Final Fantasy')):
            if jogo == inicio or jogo.startswith(inicio + '-') or (inicio == 'sonic' and arquivo == 'hyper-sonic.html'):
                serie = nome
                break
    return jogo, serie, tipo, titulo, tipo in ('Detonado', 'Guia')


# Destacar apenas os artigos desta seleção que já estiverem publicados.
TERROR_PLAYSTATION = {
    'detonado-silent-hill-2-ps2', 'silent-hill-2-a-historia-completa',
    'detonado-silent-hill-ps1', 'silent-hill-a-historia-completa',
    'detonado-dino-crisis-2-ps1', 'dino-crisis-2-a-historia-completa',
    'detonado-dino-crisis-ps1', 'dino-crisis-a-historia-completa',
    'detonado-resident-evil-1-ps1', 'resident-evil-1-a-historia-completa',
    'detonado-resident-evil-2-ps1', 'resident-evil-2-a-historia-completa',
    'detonado-resident-evil-3-nemesis-ps1', 'resident-evil-3-nemesis-a-historia-completa',
}


def terror_relacionado(origem, destino):
    return (origem in TERROR_PLAYSTATION and destino in TERROR_PLAYSTATION
            and any((serie in origem) != (serie in destino)
                    for serie in ('dino-crisis', 'silent-hill', 'resident-evil')))


def acervo_relacionado(atual, posts, existentes, cards=()):
    dados = dados_acervo(atual)
    if not dados:
        return ''
    jogo, serie, _, _, em_guia = dados
    diretos, franquia, consoles, terror = [], [], {}, []
    for p in posts:
        slug = p['slug']
        if slug == atual['slug'] or slug in existentes:
            continue
        info = dados_acervo(p)
        if not info:
            continue
        alvo, familia, tipo, titulo, guia = info
        if terror_relacionado(atual['slug'], slug):
            terror.append((titulo, tipo, slug))
            continue
        if em_guia and guia and (arquivo_guia(atual) or (ATLAS and atual['slug'] in biblioteca.games)):
            continue
        if alvo == jogo:
            grupo = diretos
        elif serie and familia and slugify(familia) == slugify(serie):
            grupo = franquia
        elif slug in cards or tipo == 'Dica':
            continue
        else:
            console = p.get('console') or 'Vários'
            grupo = consoles.setdefault(console, [])
        grupo.append((titulo, tipo, slug))

    def lista(itens):
        return '<ul>' + ''.join(
            f'<li><a href="/post/{esc(slug)}/"><span>{esc(tipo)}</span> {esc(titulo)}</a></li>'
            for titulo, tipo, slug in sorted(itens)) + '</ul>'
    partes = []
    if diretos:
        partes.append('<h3>Sobre este jogo</h3>' + lista(diretos))
    if franquia:
        partes.append(f'<h3>Mais de {esc(serie)}</h3>' + lista(franquia))
    if terror:
        partes.append('<h3>Terror no PlayStation</h3>' + lista(terror))
    if consoles:
        rotulo = 'Análises e histórias por console' if em_guia and (arquivo_guia(atual) or (ATLAS and atual['slug'] in biblioteca.games)) else 'Análises, histórias e guias por console'
        grupos = ''.join(f'<details><summary>{esc(c)} ({len(itens)})</summary>{lista(itens)}</details>'
                         for c, itens in sorted(consoles.items(), key=lambda par: (par[0] != atual.get('console'), par[0])))
        partes.append(f'<details><summary>{rotulo}</summary>{grupos}</details>')
    return '<div class="acervo-jogos">' + ''.join(partes) + '</div>' if partes else ''


def interligar_guias(pagina, atual, posts):
    # A lista já passou pelo filtro de publicação, inclusive a troca da dica de Mario.
    mesmo_jogo, por_console = [], {}
    serie = dados_acervo(atual)[1]
    existentes = destinos_texto(pagina)
    acervo = acervo_relacionado(atual, posts, existentes)
    for outro in posts:
        slug = outro['slug']
        if slug == atual['slug'] or slug in existentes:
            continue
        if terror_relacionado(atual['slug'], slug):
            continue
        info = dados_acervo(outro)
        if not info or not info[4]:
            continue
        _, familia, _, titulo, _ = info
        console = outro['console'] or 'Vários'
        destaque = serie and familia and slugify(serie) == slugify(familia)
        texto = f'{titulo} · {console}' if destaque else titulo
        item = f'<li><a href="/post/{esc(slug)}/">{esc(texto)}</a></li>'
        grupo = mesmo_jogo if destaque else por_console.setdefault(console, [])
        grupo.append((titulo, item))

    def lista(itens):
        return '<ul>' + ''.join(item for _, item in sorted(itens)) + '</ul>'

    blocos = []
    if mesmo_jogo:
        blocos.append(f'<h3>Mais guias de {esc(serie)}</h3>' + lista(mesmo_jogo))
    if por_console:
        grupos = ''.join(f'<h4>{esc(c)}</h4>' + lista(por_console[c]) for c in sorted(por_console))
        blocos.append('<details><summary>Outros detonados por console</summary>' + grupos + '</details>')
    if not blocos and not acervo:
        return pagina
    bloco = '<div class="guias-relacionados">' + ''.join(blocos) + '</div>' + acervo
    if acervo:
        if '</style>' in pagina:
            pagina = pagina.replace('</style>', CSS_ACERVO + '</style>', 1)
        else:
            bloco = '<style>' + CSS_ACERVO + '</style>' + bloco
    pos = pagina.rfind('</main>')
    if pos == -1:
        pos = pagina.rfind('</body>')
    if pos == -1:
        pos = len(pagina)
    if not (ATLAS and atual['slug'] in biblioteca.games):
        rodape = pagina.rfind('<footer', 0, pos)
        if rodape >= 0:
            pos = rodape
    return pagina[:pos] + bloco + pagina[pos:]


def pagina_post(p, posts):
    from pathlib import Path
    guia_interativo = arquivo_guia(p)
    revista = Path(AQUI) / 'conteudo/revistas' / (p['slug'] + '.html')
    if guia_interativo or (p['categoria'] == 'historias' and revista.is_file()):
        arquivo = Path(AQUI) / 'conteudo/dicas' / guia_interativo if guia_interativo else revista
        guia = arquivo.read_text('utf8')
        url = SITE + '/post/' + p['slug'] + '/'
        meta = (f'<link rel="canonical" href="{url}"><meta property="og:url" content="{url}">'
                f'<meta property="og:title" content="{esc(p["titulo"])}"><meta property="og:type" content="article">'
                f'<meta property="og:image" content="{SITE}{p["capa"]}"><meta property="og:description" content="{esc(p["resumo"])}">')
        publicados = {post['slug'] for post in posts}
        guia = re.sub(r'<!-- se publicado ([\w-]+) -->(.*?)<!-- fim publicado -->',
                      lambda m: m[2] if m[1] in publicados else '', guia, flags=re.S)
        guia = interligar_guias(guia, p, posts)
        return guia.replace('<!-- META -->', meta + ld_post(p, p['capa']))
    if ATLAS and p['slug'] in biblioteca.games:
        return interligar_guias(biblioteca.render(p['slug'],SITE), p, posts)
    mesmo = [x for x in posts if x is not p and p.get('console') and p['console'] != 'Vários' and x.get('console') == p['console']]
    rel = (mesmo + [x for x in posts if x['categoria'] == p['categoria'] and x is not p and x not in mesmo])[:4]
    nome = CATEGORIAS[p['categoria']][0]
    htm, toc = com_ancoras(p['html'])
    htm = ficha_card(htm)
    if '<p>:::armario-re2</p>' in htm:
        armario = (Path(AQUI) / 'modelos/armario-re2.html').read_text('utf8')
        htm = htm.replace('<p>:::armario-re2</p>', armario)
    acervo = ''
    dados = dados_acervo(p)
    if dados:
        if p['slug'] == 'aladdin-mega-drive' and any(x['slug'] == 'detonado-aladdin-snes' for x in posts):
            guia_snes = '<p>Jogando a versão da Capcom? Consulte o <a href="/post/detonado-aladdin-snes/">detonado de Aladdin do Super Nintendo</a> com as sete senhas e a localização dos 70 diamantes vermelhos.</p>'
            trecho = re.search(r'(?i)(?:A versão de Super Nintendo foi feita pela Capcom|No mesmo ano de 1993, a Capcom lançou).*?</(?:ul|p)>', htm, re.S)
            pos = trecho.end() if trecho else len(htm)
            htm = htm[:pos] + guia_snes + htm[pos:]
        existentes = destinos_texto(htm)
        candidatos = mesmo or [x for x in posts if x['categoria'] == p['categoria'] and x is not p]
        rel = []
        for candidato in candidatos:
            info = dados_acervo(candidato)
            if candidato['slug'] in existentes or (info and (dados[0] == info[0] or (dados[1] and dados[1] == info[1]))):
                continue
            rel.append(candidato)
            if len(rel) == 4:
                break
        acervo = acervo_relacionado(p, posts, existentes, {x['slug'] for x in rel})
    indice = ''.join(f'<li><a href="#{a}"><span>{i:02d}</span>{esc(x)}</a></li>' for i, (a, x) in enumerate(toc, 1))
    lado = f'<aside class="aside-single"><div class="as-head">NESTA MATÉRIA</div><ol class="toc">{indice}</ol></aside>' if len(toc) > 1 else ''
    detalhes = ' · '.join(esc(x) for x in (p.get('console'), p.get('ano'), p.get('dev')) if x and x != 'Vários')
    sobre = 'MAIS DE ' + (esc(p['console']).upper() if mesmo else nome.upper())
    hero_txt = (f'<div class="ah-txt"><span class="ah-cat">{link_console(p) or nome.upper()}{link_serie(p)}</span><h1>{esc(curto(p["titulo"]))}</h1>'
                f'<div class="meta-bar"><span class="mb-av"><img src="/img/autor-chibi.webp" alt="" width="34" height="34"></span><b>por Raoni Moraes</b><span>{data_br(p["data"])} · {p["min"]} min de leitura{(" · " + detalhes) if detalhes else ""}</span>{selo(p)}</div></div>')
    if p.get('youtube'):
        hero = f'<section class="article-hero"><div class="ah-media">{video_ou_capa(p)}<a class="tag ah-tag" href="/categoria/{p["categoria"]}/">{nome.upper()}</a></div>{hero_txt}</section>'
    else:
        hero = f'<section class="article-hero hero-overlay"><div class="ah-media">{video_ou_capa(p)}<a class="tag ah-tag" href="/categoria/{p["categoria"]}/">{nome.upper()}</a>{hero_txt}</div></section>'
    corpo = SCRIPT_PROGRESSO + f'''<div class="breadcrumb"><a href="/">HOME</a> › <a href="/categoria/{p["categoria"]}/">{nome.upper()}</a> › <span>{esc(curto(p["titulo"]))}</span></div>
{hero}
<div class="article-wrap"><article class="post"><div class="conteudo">{htm}</div>
{caixa_nota(p)}{caixa_onde_jogar(p)}{acervo}{barra_compartilhar(p)}{linha_tags(p)}{bio_autor()}{bloco_comentarios()}
<div class="cta"><p>Gostou? Tem vídeo novo toda semana no canal.</p><a class="btn cheio" href="{YOUTUBE}" target="_blank" rel="noopener">INSCREVA-SE NO YOUTUBE</a></div>
<div class="nl-post"><h3>Receba as matérias por e-mail</h3><p>As novidades do blog, direto na sua caixa de entrada. Sem spam.</p>{form_newsletter()}</div>
</article>{lado}</div>
{secao("LEIA TAMBÉM", rel, f"/console/{slugify(p['console'])}/" if mesmo else f"/categoria/{p['categoria']}/", sobre)}'''
    og = gerar_og(p)
    return pagina(p['titulo'], corpo, p['resumo'][:155], f'/categoria/{p["categoria"]}/', og, f'/post/{p["slug"]}/', ld_post(p, og), 'article')

def botoes_compra(imp):
    """Botões da versão impressa; link vazio no revista.json = botão escondido."""
    lojas = [('uiclap', 'COMPRAR NA UICLAP'), ('clube_de_autores', 'COMPRAR NO CLUBE DE AUTORES')]
    bts = ' '.join(f'<a class="btn" href="{esc(imp[k])}" target="_blank" rel="noopener">{rot}</a>' for k, rot in lojas if imp.get(k))
    if not bts: return ''
    preco = f' · {esc(imp["preco"])}' if imp.get('preco') else ''
    return f'<div class="comprar" id="comprar" style="margin:14px 0"><span class="tag">VERSÃO IMPRESSA{preco}</span><p>{bts}</p></div>'

def pagina_revista():
    dados = revista_dados()
    eds = dados['edicoes']
    ed = eds[0]
    base, n = '/revista/', esc(ed['numero'])
    tam = os.path.getsize(os.path.join(AQUI, 'static', 'revista', ed['pdf'])) / 1e6
    miolo = ''.join(f'<img src="{base}{esc(a)}" alt="Página da revista" loading="lazy" style="width:100%;border-radius:6px">' for a in ed.get('amostras', []))
    itens = ''.join(f'<li>{esc(m)}</li>' for m in ed.get('materias', []))
    corpo = f'''<section class="sec"><div class="topo-cat"><h1>Revista Checkpoint</h1><p>{esc(dados.get('apresentacao', ''))}</p></div>
<div style="display:flex;flex-wrap:wrap;gap:28px;align-items:flex-start">
<a href="{base}{esc(ed['pdf'])}" style="flex:0 1 340px"><img src="{base}{esc(ed['capa'])}" alt="Capa da revista Checkpoint Nº {n}" style="width:100%;border-radius:6px;box-shadow:0 8px 30px rgba(0,0,0,.4)"></a>
<div style="flex:1 1 300px"><span class="tag">Nº {n} · {esc(ed['mes'])} · {ed['paginas']} PÁGINAS</span>
<h2>{esc(ed['titulo'])}</h2>
<ul>{itens}</ul>
<p><a class="btn cheio" href="{base}{esc(ed['pdf'])}" download>BAIXAR PDF ({tam:.0f} MB)</a> <a class="btn" href="{base}{esc(ed['pdf'])}" target="_blank">LER NO NAVEGADOR</a></p>
{botoes_compra(ed.get('impressa', {}))}</div></div>
<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px;margin-top:32px">{miolo}</div>'''
    if len(eds) > 1:   # edições anteriores
        cards = ''.join(f'''<div style="text-align:center"><a href="{base}{esc(e['pdf'])}"><img src="{base}{esc(e['capa'])}" alt="Capa da revista Checkpoint Nº {esc(e['numero'])}" loading="lazy" style="width:100%;border-radius:6px"></a>
<p><b>Nº {esc(e['numero'])}</b> · {esc(e['mes'])}<br><a class="btn" href="{base}{esc(e['pdf'])}" download>PDF</a> {botoes_compra(e.get('impressa', {})).replace(' id="comprar"', '')}</p></div>''' for e in eds[1:])
        corpo += f'<h2 style="margin-top:40px">Edições anteriores</h2><div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:20px">{cards}</div>'
    corpo += '</section>'
    desc = f'Revista Checkpoint Nº {ed["numero"]} grátis em PDF: {ed["resumo_home"]}'
    return pagina('Revista Checkpoint', corpo, desc, '/revista/', og_img=f'{base}{ed["capa"]}', caminho='/revista/')

REDES = [
    ('▶', 'YouTube', 'Vídeos e documentários retrô', YOUTUBE),
    ('♪', 'TikTok', 'Cortes e curiosidades', 'https://www.tiktok.com/@oultimocheckpoint_'),
    ('◎', 'Instagram', 'Reels e carrosséis', 'https://www.instagram.com/oultimocheckpoint_/'),
    ('f', 'Facebook', 'Página do canal', 'https://www.facebook.com/profile.php?id=61596147265465'),
]

def pagina_links(posts):
    ult = next((p for p in posts if p['categoria'] != 'dicas'), posts[0])
    botoes = f'<a class="lk destaque" href="/post/{ult["slug"]}/"><span class="ic">★</span><span><b>Novo no blog</b><small>{esc(ult["titulo"])}</small></span></a>'
    botoes += '<a class="lk" href="/"><span class="ic">⌂</span><span><b>Blog do canal</b><small>Reviews, dicas e histórias</small></span></a>'
    botoes += ''.join(f'<a class="lk" href="{u}" target="_blank" rel="noopener"><span class="ic">{i}</span><span><b>{n}</b><small>{d}</small></span></a>' for i, n, d, u in REDES)
    botoes += f'<a class="lk" href="{AFILIADO}" target="_blank" rel="sponsored noopener"><span class="ic">%</span><span><b>Jogos com desconto</b><small>Instant Gaming (link de afiliado)</small></span></a>'
    css = CSS + """
body.links{background:var(--bg) url(/img/quarto.jpg) center/cover fixed}
.lkwrap{max-width:460px;margin:0 auto;padding:44px 18px;min-height:100vh;background:rgba(14,13,18,.86)}
.lkwrap .logo{justify-content:center;font-size:30px;margin:10px 0 14px}.lkwrap .logo img{width:56px;height:56px}
.lkwrap p.sub{text-align:center;color:var(--sub);margin-bottom:26px}
.lk{display:flex;gap:14px;align-items:center;background:var(--card);border:2px solid #2b2733;border-radius:10px;padding:14px 16px;margin-bottom:12px;transition:.15s}
.lk:hover{border-color:var(--ambar);transform:translateY(-2px)}
.lk .ic{width:42px;height:42px;flex:none;border-radius:8px;background:var(--ambar);color:#111;display:grid;place-items:center;font-weight:700;font-size:18px}
.lk b{display:block;font-family:var(--pix);font-size:16px;margin-bottom:6px}
.lk small{color:var(--sub);font-size:14px;font-family:Inter,sans-serif;line-height:1.35;display:block}
.lkwrap p.sub{font-family:Inter,sans-serif;font-size:14px}
.lk.destaque{border-color:var(--ciano)} .lk.destaque .ic{background:var(--ciano)}
.lkwrap footer{border:0;margin-top:24px;padding:0;text-align:center}
"""
    return f'''<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Links | O Último Checkpoint</title><meta name="description" content="Todos os links do O Último Checkpoint: YouTube, TikTok, Instagram, Facebook e blog.">
<meta property="og:title" content="O Último Checkpoint — links"><meta property="og:image" content="{SITE}/img/quarto.jpg">
<link href="https://fonts.googleapis.com/css2?family=Anton&family=Pixelify+Sans:wght@500;700&family=Inter:wght@400;600;700&display=swap" rel="stylesheet">
<link rel="icon" href="/img/favicon.png">{ADS_HEAD}<style>{css}</style></head><body class="links"><div class="lkwrap">
<a class="logo" href="/"><img src="/img/selo.png" alt=""><span><small>O ÚLTIMO</small>CHECKPOINT</span></a><p class="sub">Jogos retrô, nostalgia e histórias dos games. Salve o seu jogo!</p>
{botoes}<footer>oultimocheckpoint.com.br</footer></div>{CONSENTIMENTO}</body></html>'''

def link_console(p):
    return f'<a class="tag" href="/console/{slugify(p["console"])}/">{esc(p["console"])}</a> ' if p.get('console') and p['console'] != 'Vários' else ''

def consoles(posts):
    c = {}
    for p in posts:
        if p.get('console') and p['console'] != 'Vários': c.setdefault(p['console'], []).append(p)
    return dict(sorted(c.items(), key=lambda kv: -len(kv[1])))

def pagina_consoles(posts):
    itens = ''.join(f'<a class="lk" href="/console/{slugify(n)}/"><span class="ic">▶</span><span><b>{esc(n)}</b><small>{len(l)} matéria{"s" if len(l) > 1 else ""}</small></span></a>' for n, l in consoles(posts).items())
    corpo = f'<section class="sec"><div class="topo-cat"><h1>Consoles</h1><p>Escolha o videogame e veja tudo o que já saiu sobre ele.</p></div><div class="lista-consoles">{itens}</div></section>'
    return pagina('Consoles', corpo, 'Reviews e histórias de jogos retrô separados por console: Super Nintendo, Mega Drive, NES e mais.', '/consoles/', caminho='/consoles/')

def pagina_console(nome, lista):
    s = slugify(nome)
    corpo = f'<section class="sec"><div class="topo-cat"><h1>{esc(nome)}</h1><p>Reviews, histórias e curiosidades de jogos de {esc(nome)}.</p></div><div class="grade">{"".join(card(p) for p in lista)}</div></section>'
    return pagina(nome, corpo, f'Reviews, histórias e curiosidades de jogos de {nome} no O Último Checkpoint.', '/consoles/', caminho=f'/console/{s}/')

def indice_busca(posts):
    return json.dumps([{'t': p['titulo'], 'u': f'/post/{p["slug"]}/', 'c': p.get('console', ''), 'g': CATEGORIAS[p['categoria']][0],
                        'r': p['resumo'][:160], 'i': p['capa']} for p in posts], ensure_ascii=False)

BUSCA_JS = r"""<script>
const tira=s=>s.normalize('NFD').replace(/[̀-ͯ]/g,'').toLowerCase();
const esc=s=>s.replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
let dados=[];const q=document.getElementById('q'),res=document.getElementById('res');
function mostra(){const t=tira(q.value.trim()).split(/\s+/).filter(Boolean);
 const l=t.length?dados.filter(d=>{const b=tira(d.t+' '+d.c+' '+d.g+' '+d.r);return t.every(x=>b.includes(x))}):[];
 res.innerHTML=l.map(d=>`<a class="card" href="${d.u}"><div class="img"><img src="${d.i||'/img/quarto.jpg'}" alt="" loading="lazy"></div><div class="txt"><span class="tag">${esc(d.g.toUpperCase())}</span><h3>${esc(d.t)}</h3><small>${esc(d.c)}</small></div></a>`).join('')||(t.length?'<p class="vazio">Nada encontrado. Tente outro nome.</p>':'');
 history.replaceState(null,'',t.length?'?q='+encodeURIComponent(q.value):location.pathname)}
fetch('/busca.json').then(r=>r.json()).then(j=>{dados=j;q.value=new URLSearchParams(location.search).get('q')||'';mostra()});
q.addEventListener('input',mostra);
</script>"""

def pagina_busca():
    corpo = ('<section class="sec"><div class="topo-cat"><h1>Buscar no blog</h1>'
             '<input id="q" type="search" placeholder="Nome do jogo, console, assunto..." autofocus></div><div class="grade" id="res"></div></section>' + BUSCA_JS)
    return pagina('Buscar', corpo, 'Busque reviews, dicas e histórias de jogos retrô.', '/busca/', caminho='/busca/', extra_head='<meta name="robots" content="noindex">')

def pagina_texto(titulo, caminho, html_corpo, desc):
    corpo = (f'<div class="breadcrumb"><a href="/">HOME</a> › <span>{titulo.upper()}</span></div><article class="post institucional">'
             f'<h1>{titulo}</h1><div class="conteudo">{html_corpo}</div></article>')
    return pagina(titulo, corpo, desc, caminho, caminho=caminho)

def paginas_institucionais():
    redes = ''.join(f'<li><a href="{u}" target="_blank" rel="noopener">{n}</a> — {d}</li>' for _, n, d, u in REDES)
    sobre = f"""<p>O <b>O Último Checkpoint</b> é um canal e blog de jogos retrô feito pelo <b>Raoni Moraes</b>, direto de um quarto com TV de tubo, cartuchos espalhados e a vontade de contar as histórias dos jogos que marcaram a nossa infância.</p>
<p>Aqui você encontra reviews de clássicos, dicas e códigos de locadora, histórias de bastidores e listas para quem quer descobrir (ou redescobrir) jogos do Super Nintendo, Mega Drive, NES, Nintendo 64, PlayStation e muito mais. O canal também tem a série <b>Fora do Radar</b>, de jogos esquecidos que merecem uma segunda chance, e o quadro <b>Cartucho Esquecido</b>, sobre clássicos que quase ninguém jogou no Brasil.</p>
<h2>Quem escreve</h2><p>Todos os textos são escritos e revisados pelo Raoni, que joga (ou rejoga) cada título antes de escrever sobre ele. Fatos de bastidores são conferidos em mais de uma fonte antes da publicação. Os critérios das notas estão em <a href="/como-avaliamos/">Como avaliamos</a>. As imagens de capas e telas vêm do ScreenScraper.fr e os vídeos de gameplay, do World of Longplays, sempre com crédito. Jogos e marcas citados pertencem aos seus respectivos donos; este é um site de fãs, sem vínculo com Nintendo, Sega, Sony ou qualquer outra empresa.</p>
<h2>Onde acompanhar</h2><ul>{redes}</ul>"""
    contato = f"""<p>Quer sugerir um jogo, mandar uma correção, propor parceria ou só bater um papo sobre videogame?</p>
<p>E-mail: <a href="mailto:contato@oultimocheckpoint.com.br"><b>contato@oultimocheckpoint.com.br</b></a> — respondemos em até 3 dias úteis.</p>
<p>Também dá para falar com a gente pelo direct do <a href="{INSTAGRAM}" target="_blank" rel="noopener">Instagram @oultimocheckpoint_</a>. E lemos todos os comentários no <a href="{YOUTUBE}" target="_blank" rel="noopener">YouTube</a>.</p>
<h2>Outras redes</h2><ul>{redes}</ul>"""
    priv = f"""<p>Última atualização: {data_br(date.today().isoformat())}.</p>
<p>Esta política explica quais dados o site <b>oultimocheckpoint.com.br</b> coleta e como eles são usados, de acordo com a Lei Geral de Proteção de Dados (LGPD, Lei 13.709/2018).</p>
<h2>1. Dados que coletamos</h2><ul><li><b>Estatísticas de visita sem cookies:</b> usamos o Cloudflare Web Analytics, que conta visitas de forma agregada, sem cookies e sem identificar você.</li>
<li><b>Google Analytics (só com o seu consentimento):</b> se você clicar em "Aceitar" no aviso de cookies, o Google Analytics registra dados como páginas visitadas, tempo no site, tipo de aparelho e região aproximada. Se clicar em "Recusar", ele não é carregado.</li>
<li><b>Vídeos incorporados:</b> os vídeos do YouTube usam o modo de privacidade avançada (youtube-nocookie.com).</li></ul>
<h2>2. Para que usamos</h2><p>Apenas para entender quais conteúdos interessam mais aos leitores e melhorar o site. Não vendemos nem compartilhamos dados pessoais.</p>
<h2>3. Links de afiliado</h2><p>Alguns links do site (como os da Instant Gaming, do Mercado Livre e da Shopee) são de afiliado: se você comprar por eles, o canal pode receber uma comissão, sem custo extra para você. Links de afiliado são marcados como publicidade e não influenciam as notas nem as opiniões das reviews.</p>
<h2>4. Publicidade e cookies do Google AdSense</h2><p>Este site exibe (ou está em processo de aprovação para exibir) anúncios do Google AdSense. Fornecedores terceiros, incluindo o Google, usam cookies para exibir anúncios com base nas visitas anteriores do usuário a este e a outros sites.</p>
<ul><li>O uso de cookies de publicidade pelo Google permite que ele e seus parceiros exibam anúncios com base na sua navegação.</li>
<li>Você pode desativar a publicidade personalizada nas <a href="https://adssettings.google.com" target="_blank" rel="noopener">Configurações de anúncios do Google</a>.</li>
<li>Outros fornecedores e redes de anúncios também podem usar cookies para medir e exibir anúncios neste site. Você pode gerenciar cookies de terceiros em <a href="https://www.aboutads.info/choices/" target="_blank" rel="noopener">aboutads.info</a>.</li>
<li>Mais detalhes sobre como o Google usa dados de sites parceiros: <a href="https://policies.google.com/technologies/partner-sites" target="_blank" rel="noopener">policies.google.com/technologies/partner-sites</a>.</li></ul>
<h2>5. Seus direitos</h2><p>Você pode mudar sua escolha sobre cookies a qualquer momento <a href="#" onclick="localStorage.removeItem('cookies-ok');location.reload();return false">clicando aqui</a>, e pode pedir informações ou a exclusão de dados pelo nosso <a href="/contato/">contato</a>.</p>
<h2>6. Serviços de terceiros</h2><ul><li>Cloudflare (hospedagem e estatísticas)</li><li>Google Analytics (estatísticas, com consentimento)</li><li>Google AdSense (publicidade)</li><li>YouTube (vídeos incorporados)</li>""" + ("<li>Giscus (comentários nos posts, guardados nas Discussions do GitHub; só quem entra com a conta do GitHub para comentar é identificado)</li>" if comentarios_ligados() else "") + """</ul>"""
    metodo = """<p>Toda review do O Último Checkpoint segue o mesmo processo. Esta página explica como escolhemos os jogos, como chegamos à nota e de onde vêm as imagens e os dados.</p>
<h2>1. A gente joga antes de escrever</h2><p>Nenhuma review é escrita a partir de resumo de outros sites. O Raoni joga (ou rejoga) o título antes de escrever, de preferência até o fim, e anota o que funciona, o que envelheceu e o que só fazia sentido na época da locadora. Quando um jogo não foi terminado, o texto diz isso.</p>
<h2>2. Como chegamos à nota</h2><p>A nota é dada em letras, como no boletim da escola, e vale para quem vai jogar <b>hoje</b>, não só para a memória afetiva. Pesam quatro coisas:</p>
<ul><li><b>Jogabilidade:</b> controle, ritmo e se o jogo ainda é divertido sem a nostalgia.</li>
<li><b>Design:</b> fases, chefes, progressão e dificuldade justa (ou injusta).</li>
<li><b>Apresentação:</b> gráficos e música para o que o console conseguia fazer.</li>
<li><b>Importância:</b> o que o jogo trouxe de novo e o quanto influenciou quem veio depois.</li></ul>
<p>A escala vai de <b>A+</b> (obra-prima, joga hoje sem desconto) a <b>F</b> (só por curiosidade histórica). Nos resultados de busca, a letra vira número: A+ = 10, A = 9,5, A- = 9, B+ = 8,5, B = 8, e assim por diante.</p>
<h2>3. Fatos conferidos</h2><p>Datas, vendas e histórias de bastidores são conferidas em mais de uma fonte antes de entrar no texto. Quando uma informação é contestada ou só aparece em uma fonte, o texto avisa. Tempos de jogo, como no <a href="/post/jogos-de-super-nintendo-que-mais-demoram-para-zerar/">ranking dos jogos mais longos do Super Nintendo</a>, vêm do HowLongToBeat, com a data da consulta.</p>
<h2>4. Imagens e vídeos</h2><p>Capas e telas vêm do ScreenScraper.fr; trechos de gameplay, do World of Longplays; os créditos ficam no fim de cada post. Jogos e marcas pertencem aos seus donos, e o site não tem vínculo com nenhuma empresa de games.</p>
<h2>5. Afiliados não mudam a nota</h2><p>Alguns posts têm links de afiliado. Se você compra por eles, o canal ganha uma pequena comissão, sem custo extra para você. Esses links são marcados como publicidade e são colocados depois que o texto e a nota estão prontos: nenhuma empresa paga por review nem vê o texto antes.</p>
<h2>6. Correções</h2><p>Errou, a gente corrige. Se você encontrou um dado errado, mande pelo <a href="/contato/">contato</a>: o texto é atualizado e a correção fica registrada no próprio post quando ela muda alguma conclusão.</p>"""
    return [('/como-avaliamos/', pagina_texto('Como avaliamos os jogos', '/como-avaliamos/', metodo, 'Como o O Último Checkpoint escolhe, joga e dá nota aos jogos retrô: critérios, escala de notas, fontes e política de afiliados.')),
            ('/sobre/', pagina_texto('Sobre o canal', '/sobre/', sobre, 'Conheça o O Último Checkpoint: canal e blog de jogos retrô.')),
            ('/contato/', pagina_texto('Contato', '/contato/', contato, 'Fale com o O Último Checkpoint.')),
            ('/politica-de-privacidade/', pagina_texto('Política de privacidade', '/politica-de-privacidade/', priv, 'Como o site O Último Checkpoint trata seus dados.'))]


MESES = ['janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho', 'julho', 'agosto', 'setembro', 'outubro', 'novembro', 'dezembro']

def pagina_calendario(posts=()):
    import calendar
    from datetime import datetime, timezone, timedelta
    d = json.load(open(os.path.join(AQUI, 'conteudo', 'calendario.json'), encoding='utf8'))
    hoje = datetime.now(timezone(timedelta(hours=-3))).date()
    def materia(busca, titulo=''):
        # busca explícita (5º campo do json) ou, para lançamentos, o próprio nome do jogo
        if not busca and titulo: busca = re.escape(re.split(r'[:–(]', titulo)[0].strip())
        if not busca: return None
        return next((p for p in posts if re.search(busca, p['titulo'], re.I)), None)
    def eventos_do_mes(ano, mes):
        ev = {}
        for data, tit, plat, tipo, *b in d['lancamentos']:
            a, m, dia = map(int, data.split('-'))
            if (a, m) == (ano, mes): ev.setdefault(dia, []).append(('JOGO', tit, plat, tipo, materia(b[0] if b else '', tit)))
        for md, ano_orig, txt, *b in d['aniversarios']:
            m, dia = map(int, md.split('-'))
            if m == mes: ev.setdefault(dia, []).append(('RETRÔ', txt, f'{ano - ano_orig} anos ({ano_orig})', '', materia(b[0] if b else '')))
        return ev
    blocos = []
    for k in range(2):
        mes = (hoje.month - 1 + k) % 12 + 1; ano = hoje.year + (hoje.month - 1 + k) // 12
        ev = eventos_do_mes(ano, mes)
        cel = ''.join('<div class="cd vazio"></div>' for _ in range((calendar.monthrange(ano, mes)[0] + 1) % 7))
        for dia in range(1, calendar.monthrange(ano, mes)[1] + 1):
            itens = ''.join((f'<a class="ce {"jogo" if t == "JOGO" else "retro"}" href="/post/{mt["slug"]}/">{esc(x)}</a>' if mt else f'<span class="ce {"jogo" if t == "JOGO" else "retro"}">{esc(x)}</span>') for t, x, _, _, mt in ev.get(dia, []))
            cls = ' hoje' if (ano, mes, dia) == (hoje.year, hoje.month, hoje.day) else (' passado' if (ano, mes, dia) < (hoje.year, hoje.month, hoje.day) else '')
            cel += f'<div class="cd{cls}"><b>{dia}</b>{itens}</div>'
        lista = ''.join(f'<li class="{"retro" if t != "JOGO" else "jogo"}"><span class="cl-data">{dia:02d}/{mes:02d}</span><span class="tag">{t}</span><div><b>{esc(x)}</b><small>{esc(p)}{" · " + esc(tp) if tp else ""}</small></div>{f'<a class="btn cl-ler" href="/post/{mt["slug"]}/">LEIA A MATÉRIA</a>' if mt else ''}</li>'
                        for dia in sorted(ev) for t, x, p, tp, mt in ev[dia])
        if k == 0:
            aniv = [(dia, x, p, mt) for dia in sorted(ev) for t, x, p, _, mt in ev[dia] if t != 'JOGO']
            if aniv:
                blocos.append('<section class="sec cal"><div class="cab"><h2>🎂 ANIVERSARIANTES DE ' + MESES[mes - 1].upper() + '</h2>'
                              f'<span class="mais">{len(aniv)} DATAS</span></div><ul class="cal-lista">'
                              + ''.join(f'<li class="retro{" hoje" if dia == hoje.day else ""}"><span class="cl-data">{dia:02d}/{mes:02d}</span><span class="tag">{esc(p.split(" (")[0].upper())}</span><div><b>{esc(x)}</b><small>{"É HOJE! · " if dia == hoje.day else ""}{esc(p)}</small></div>'
                                        + (f'<a class="btn cl-ler" href="/post/{mt["slug"]}/">LEIA A MATÉRIA</a>' if mt else '') + '</li>' for dia, x, p, mt in aniv)
                              + '</ul></section>')
        blocos.append(f'''<section class="sec cal"><div class="cab"><h2>{MESES[mes - 1].upper()} DE {ano}</h2><span class="mais">{len([1 for v in ev.values() for e in v if e[0] == "JOGO"])} LANÇAMENTOS</span></div>
<div class="cal-grid"><div class="cs">DOM</div><div class="cs">SEG</div><div class="cs">TER</div><div class="cs">QUA</div><div class="cs">QUI</div><div class="cs">SEX</div><div class="cs">SÁB</div>{cel}</div>
<ul class="cal-lista">{lista or '<li>Nenhum evento cadastrado.</li>'}</ul></section>''')
    corpo = (f'<div class="breadcrumb"><a href="/">HOME</a> › <span>CALENDÁRIO GAMER</span></div><div class="topo-cat"><h1>Calendário gamer</h1>'
             f'<p>Os lançamentos de jogos do mês e as datas que marcaram a história dos videogames. <span class="leg jogo">JOGO</span> lançamento · <span class="leg retro">RETRÔ</span> aniversário.</p></div>'
             + ''.join(blocos) + f'<p class="fonte">{esc(d["fonte"])}</p>')
    return pagina('Calendário gamer', corpo, 'Calendário de lançamentos de jogos e aniversários dos clássicos dos videogames.', '/calendario-gamer/', caminho='/calendario-gamer/')


NOTA_NUM = {'A+': 10, 'A': 9.5, 'A-': 9, 'B+': 8.5, 'B': 8, 'B-': 7.5, 'C+': 7, 'C': 6.5, 'C-': 6, 'D+': 5.5, 'D': 5, 'D-': 4.5, 'F': 3}

def json_ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False).replace('</', '<\\/') + '</script>'

ORG = {'@type': 'Organization', 'name': 'O Último Checkpoint', 'url': SITE, 'logo': SITE + '/img/favicon.png',
       'sameAs': ['https://www.youtube.com/@o_ultimocheckpoint', 'https://www.instagram.com/oultimocheckpoint_/', 'https://www.tiktok.com/@oultimocheckpoint_']}

def nome_do_jogo(titulo):
    t = re.sub(r'^cartucho esquecido:\s*', '', titulo, flags=re.I)
    return re.split(r'\s*\(|\s+-\s+|\s+\|', t)[0].strip()

def ld_post(p, og):
    url = f'{SITE}/post/{p["slug"]}/'
    base = {'@context': 'https://schema.org', 'headline': p['titulo'][:110], 'image': [SITE + og], 'datePublished': p['data'][:10],
            'dateModified': p.get('atualizado', p['data'])[:10], 'author': {'@type': 'Person', 'name': 'Raoni Moraes', 'url': SITE + '/sobre/'}, 'publisher': ORG, 'mainEntityOfPage': url, 'description': p['resumo'][:200], 'inLanguage': 'pt-BR'}
    if p.get('nota') in NOTA_NUM:
        item = {'@type': 'VideoGame', 'name': nome_do_jogo(p['titulo'])}
        if p.get('console') and p['console'] != 'Vários': item['gamePlatform'] = p['console']
        if p.get('dev'): item['author'] = {'@type': 'Organization', 'name': p['dev']}
        if p.get('ano'): item['datePublished'] = str(p['ano'])[:4]
        base.update({'@type': 'Review', 'name': p['titulo'], 'itemReviewed': item,
                     'reviewRating': {'@type': 'Rating', 'ratingValue': NOTA_NUM[p['nota']], 'bestRating': 10, 'worstRating': 0}})
    else:
        base['@type'] = 'BlogPosting'
    trilha = {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': 'Início', 'item': SITE + '/'},
        {'@type': 'ListItem', 'position': 2, 'name': CATEGORIAS[p['categoria']][0], 'item': f'{SITE}/categoria/{p["categoria"]}/'},
        {'@type': 'ListItem', 'position': 3, 'name': p['titulo'], 'item': url}]}
    return json_ld(base) + json_ld(trilha)

LD_SITE = json_ld({'@context': 'https://schema.org', '@type': 'WebSite', 'name': 'O Último Checkpoint', 'url': SITE + '/', 'inLanguage': 'pt-BR',
                   'potentialAction': {'@type': 'SearchAction', 'target': SITE + '/busca/?q={q}', 'query-input': 'required name=q'}}) + json_ld({'@context': 'https://schema.org', **ORG})

def gerar_og(p):
    """Imagem de compartilhamento 1200x630 com o título do post."""
    from PIL import ImageFilter, ImageDraw, ImageFont, ImageEnhance
    destino = os.path.join(SAIDA, 'og', p['slug'] + '.jpg')
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    capa = os.path.join(SAIDA, (p.get('capa') or '/img/quarto.jpg').lstrip('/'))
    if not os.path.exists(capa): capa = os.path.join(SAIDA, 'img', 'quarto.jpg')
    W, H = 1200, 630
    im = Image.open(capa).convert('RGB')
    esc_ = max(W / im.width, H / im.height)
    fundo = im.resize((int(im.width * esc_) + 1, int(im.height * esc_) + 1))
    fundo = fundo.crop(((fundo.width - W) // 2, (fundo.height - H) // 2, (fundo.width - W) // 2 + W, (fundo.height - H) // 2 + H))
    fundo = ImageEnhance.Brightness(fundo.filter(ImageFilter.GaussianBlur(18))).enhance(0.35)
    lado = im.copy(); lado.thumbnail((440, 500))
    fundo.paste(lado, (W - lado.width - 50, (H - 70 - lado.height) // 2))
    d = ImageDraw.Draw(fundo)
    fonte = os.path.join(AQUI, 'fontes', 'PixelifySans.ttf')
    f_tag, f_tit, f_marca = ImageFont.truetype(fonte, 26), ImageFont.truetype(fonte, 58), ImageFont.truetype(fonte, 30)
    ambar, ciano = (242, 169, 59), (92, 225, 230)
    tag = CATEGORIAS[p['categoria']][0].upper() + (f'  ·  {p["console"].upper()}' if p.get('console') and p['console'] != 'Vários' else '')
    d.rectangle((50, 50, 50 + d.textlength(tag, font=f_tag) + 28, 94), fill=(43, 32, 65)); d.text((64, 55), tag, font=f_tag, fill=ciano)
    largura = W - lado.width - 150
    linhas, atual = [], ''
    for w in p['titulo'].split():
        teste = (atual + ' ' + w).strip()
        if d.textlength(teste, font=f_tit) <= largura: atual = teste
        else: linhas.append(atual); atual = w
    linhas.append(atual)
    if len(linhas) > 6: linhas = linhas[:6]; linhas[-1] = linhas[-1].rstrip('.,:;') + '…'
    y = 125
    for l in linhas: d.text((50, y), l, font=f_tit, fill=(245, 242, 250)); y += 66
    d.rectangle((0, H - 70, W, H), fill=ambar)
    d.text((50, H - 56), 'O ÚLTIMO CHECKPOINT', font=f_marca, fill=(17, 17, 17))
    site = 'oultimocheckpoint.com.br'
    d.text((W - 50 - d.textlength(site, font=f_tag), H - 52), site, font=f_tag, fill=(17, 17, 17))
    if p.get('nota'):
        n = 'NOTA ' + p['nota']; x = W - lado.width - 50
        d.rectangle((x, 30, x + d.textlength(n, font=f_marca) + 30, 78), fill=ambar); d.text((x + 15, 37), n, font=f_marca, fill=(17, 17, 17))
    fundo.save(destino, quality=86)
    return f'/og/{p["slug"]}.jpg'

def pagina_ranking(posts):
    com_nota = sorted([p for p in posts if p.get('nota') in NOTA_NUM], key=lambda p: (-NOTA_NUM[p['nota']], p['titulo']))
    def lista(ps):
        out = ''
        for i, p in enumerate(ps, 1):
            info = esc(p.get('console') or '') + (' · ' + esc(str(p['ano'])) if p.get('ano') else '')
            out += (f'<a class="rk" href="/post/{p["slug"]}/"><span class="rk-pos">{i:02d}</span><img src="{p["capa"]}" alt="" loading="lazy">'
                    f'<div><b>{esc(nome_do_jogo(p["titulo"]))}</b><small>{info}</small></div><span class="rk-nota">{esc(p["nota"])}</span></a>')
        return out
    por_console = {}
    for p in com_nota:
        if p.get('console'): por_console.setdefault(p['console'], []).append(p)
    blocos = ''.join(f'<section class="sec"><div class="cab"><h2>TOP {esc(c.upper())}</h2><a class="mais" href="/console/{slugify(c)}/">{len(ps)} JOGOS</a></div><div class="rk-lista">{lista(ps[:10])}</div></section>'
                     for c, ps in sorted(por_console.items(), key=lambda kv: -len(kv[1])) if len(ps) >= 2)
    corpo = (f'<div class="breadcrumb"><a href="/">HOME</a> › <span>RANKING</span></div><div class="topo-cat"><h1>Os melhores jogos retrô</h1>'
             f'<p>Todos os jogos que já analisamos, do maior para o menor, pela nota das nossas reviews. A lista cresce a cada review nova.</p><span class="itens">{len(com_nota)} JOGOS AVALIADOS</span></div>'
             f'<section class="sec"><div class="cab"><h2>RANKING GERAL</h2></div><div class="rk-lista">{lista(com_nota)}</div></section>{blocos}')
    return pagina('Ranking: os melhores jogos retrô', corpo, 'Ranking dos melhores jogos retrô pelas notas das reviews do O Último Checkpoint.', '/melhores/', caminho='/melhores/')


def pagina_404(posts):
    corpo = ('<section class="sec erro"><div class="topo-cat"><span class="tag">ERRO 404</span><h1>GAME OVER</h1>'
             '<p>Essa página não existe (ou mudou de endereço). Mas o jogo continua: tente a busca ou volte para o início.</p>'
             '<p><a class="btn cheio" href="/">CONTINUAR</a> <a class="btn" href="/busca/">BUSCAR</a></p></div></section>'
             + secao('MATÉRIAS RECENTES', [p for p in posts if p['categoria'] != 'dicas'][:4]))
    return pagina('Página não encontrada', corpo, caminho=None, extra_head='<meta name="robots" content="noindex">')

YT_SHORTS = []
INSTAGRAM = 'https://www.instagram.com/oultimocheckpoint_/'
AFILIADO = 'https://www.instant-gaming.com/?igr=oultimocheckpoint'

def bloco_shorts():
    retro = [v for v in YT_SHORTS if not re.search(r'alanzoka|gta', v['titulo'], re.I)][:5]
    if not retro: return ''
    itens = ''.join(f'<a class="sh" href="https://www.youtube.com/shorts/{v["id"]}" target="_blank" rel="noopener"><img src="https://i.ytimg.com/vi/{v["id"]}/hqdefault.jpg" alt="{esc(v["titulo"])}" loading="lazy"></a>' for v in retro)
    return (f'<section class="sec shorts"><div class="cab"><h2>ÚLTIMOS SHORTS</h2></div>'
            f'<div class="faixa">{itens}</div><div class="acoes-sh"><a class="btn cheio" href="{INSTAGRAM}" target="_blank" rel="noopener">SEGUIR NO INSTAGRAM</a>'
            f'<a class="btn" href="{YOUTUBE}/shorts" target="_blank" rel="noopener">VER TODOS NO YOUTUBE</a></div></section>')

def bloco_afiliado():
    return (f'<section class="sec afil"><div><h2>Jogos com <em>desconto</em></h2>'
            f'<p>Compre suas chaves de jogos na Instant Gaming com preço menor que nas lojas oficiais. Comprando pelo nosso link, você ajuda o canal sem pagar nada a mais.</p>'
            f'<a class="btn cheio ler" href="{AFILIADO}" target="_blank" rel="sponsored noopener">VER OFERTAS</a><small>Link de afiliado.</small></div></section>')

def carregar_videos():
    """Vídeos longos do canal (sem Shorts), pelo feed RSS do YouTube; guarda cópia para builds sem internet."""
    import urllib.request, xml.etree.ElementTree as ET
    cache = os.path.join(AQUI, 'conteudo', 'videos.json')
    antigos = json.load(open(cache, encoding='utf8')) if os.path.exists(cache) else []
    try:
        xml = urllib.request.urlopen(f'https://www.youtube.com/feeds/videos.xml?channel_id={CANAL_ID}', timeout=20).read()
        ns = {'a': 'http://www.w3.org/2005/Atom', 'yt': 'http://www.youtube.com/xml/schemas/2015', 'm': 'http://search.yahoo.com/mrss/'}
        novos = []
        for e in ET.fromstring(xml).findall('a:entry', ns):
            if '/shorts/' in e.find('a:link', ns).get('href'):
                YT_SHORTS.append({'id': e.find('yt:videoId', ns).text, 'titulo': e.find('a:title', ns).text})
                continue
            novos.append({'id': e.find('yt:videoId', ns).text, 'titulo': e.find('a:title', ns).text, 'data': e.find('a:published', ns).text[:10]})
        vistos = {v['id'] for v in novos}
        videos = novos + [v for v in antigos if v['id'] not in vistos]
        json.dump(videos, open(cache, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    except Exception as ex:
        print('feed do YouTube indisponível, usando cópia:', ex)
        videos = antigos
    return sorted(videos, key=lambda v: v['data'], reverse=True)

def pagina_videos(videos):
    if not videos:
        return pagina('Vídeos', '<section class="sec"><p class="vazio">Em breve.</p></section>', ativo='/videos/', caminho='/videos/')
    d = videos[0]
    destaque = (f'<div class="video"><iframe src="https://www.youtube-nocookie.com/embed/{d["id"]}" title="{esc(d["titulo"])}" '
                f'allow="accelerometer; encrypted-media; gyroscope; picture-in-picture" allowfullscreen loading="lazy"></iframe></div>'
                f'<h2 class="vtit">{esc(d["titulo"])}</h2><small>{data_br(d["data"])}</small>')
    grade = ''.join(f'<a class="card" href="https://www.youtube.com/watch?v={v["id"]}" target="_blank" rel="noopener"><div class="img"><img src="https://i.ytimg.com/vi/{v["id"]}/hqdefault.jpg" alt="" loading="lazy"></div>'
                    f'<div class="txt"><span class="tag">VÍDEO</span><h3>{esc(v["titulo"])}</h3><small>{data_br(v["data"])}</small></div></a>' for v in videos[1:])
    corpo = (f'<section class="sec"><div class="topo-cat"><h1>Vídeos do canal</h1><p>O vídeo mais recente e os anteriores. A página se atualiza sozinha quando sai vídeo novo.</p></div>{destaque}</section>'
             + (f'<section class="sec"><div class="cab"><h2>ANTERIORES</h2></div><div class="grade">{grade}</div></section>' if grade else ''))
    return pagina('Vídeos', corpo, 'Vídeos do canal O Último Checkpoint: documentários, listas e histórias de jogos retrô.', '/videos/', caminho='/videos/')

def para_webp():
    """Cria .webp das imagens de /images e troca o src nas páginas (og:image continua jpg/png)."""
    trocas = {}
    for f in glob.glob(os.path.join(SAIDA, 'images', '**', '*.*'), recursive=True):
        if not f.lower().endswith(('.jpg', '.jpeg', '.png')): continue
        w = os.path.splitext(f)[0] + '.webp'
        try:
            im = Image.open(f)
            if im.mode not in ('RGB', 'RGBA'): im = im.convert('RGBA')
            im.save(w, 'WEBP', quality=80, method=4)
        except Exception:
            continue
        if os.path.getsize(w) < os.path.getsize(f):
            rel = '/' + os.path.relpath(f, SAIDA).replace(os.sep, '/')
            trocas[rel] = os.path.splitext(rel)[0] + '.webp'
        else:
            os.remove(w)
    alvos = glob.glob(os.path.join(SAIDA, '**', '*.html'), recursive=True) + [os.path.join(SAIDA, 'busca.json')]
    for h in alvos:
        t = open(h, encoding='utf8').read()
        n = re.sub(r'(src="|"i": ")(/images/[^"]+)"', lambda m: f'{m.group(1)}{trocas.get(m.group(2), m.group(2))}"', t)
        if n != t: open(h, 'w', encoding='utf8').write(n)
    print(len(trocas), 'imagens em WebP')

def rss(posts):
    itens = ''.join(f'<item><title>{esc(p["titulo"])}</title><link>{SITE}/post/{p["slug"]}/</link><guid>{SITE}/post/{p["slug"]}/</guid><pubDate>{p["data"]}</pubDate><description>{esc(p["resumo"])}</description></item>' for p in posts[:20])
    return f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>O Último Checkpoint</title><link>{SITE}</link><description>Jogos retrô, reviews e dicas</description>{itens}</channel></rss>'

def sitemap(posts):
    urls = ['/', '/melhores/', '/calendario-gamer/', '/quiz/', '/sobre/', '/como-avaliamos/', '/contato/', '/politica-de-privacidade/', '/revista/', '/videos/', '/consoles/', '/franquias/'] + [f'/franquia/{s}/' for s in SERIES_ATIVAS] + [f'/console/{slugify(n)}/' for n in consoles(posts)] + [f'/categoria/{c}/' for c in CATEGORIAS] + [f'/post/{p["slug"]}/' for p in posts]
    if ATLAS: urls.append('/detonados/')
    return '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>{SITE}{u}</loc></url>' for u in urls) + '</urlset>'

def checar_links():
    """Confere se todo link/imagem interno das páginas geradas aponta para um arquivo que existe em publico/.
    Links externos não são testados (o build não depende de internet). Devolve {destino: {páginas}}."""
    from urllib.parse import unquote, urljoin
    def existe(caminho):
        f = os.path.join(SAIDA, unquote(caminho).lstrip('/'))
        return os.path.isfile(f) or os.path.isfile(os.path.join(f, 'index.html'))
    quebrados = {}
    def confere(pagina, url):
        if url.startswith(SITE): url = url[len(SITE):] or '/'
        if not url or '${' in url or re.match(r'^([a-z][a-z0-9+.-]*:|//|#)', url, re.I): return  # externo, âncora ou template JS
        caminho = urljoin(pagina, url).split('#')[0].split('?')[0]
        if not existe(caminho): quebrados.setdefault(caminho, set()).add(pagina)
    for h in glob.glob(os.path.join(SAIDA, '**', '*.html'), recursive=True):
        rel = '/' + os.path.relpath(h, SAIDA).replace(os.sep, '/')
        pagina = rel[:-len('index.html')] if rel.endswith('/index.html') else rel
        for attr, url in re.findall(r'\b(href|src|content)="([^"]+)"', open(h, encoding='utf8').read()):
            if attr == 'content' and not url.startswith(('/', SITE)): continue  # meta content só conta se for caminho (og:image)
            confere(pagina, html.unescape(url))
    for d in json.load(open(os.path.join(SAIDA, 'busca.json'), encoding='utf8')):
        confere('/busca/', d['u']); confere('/busca/', d['i'])
    for linha in open(os.path.join(SAIDA, '_redirects'), encoding='utf8'):
        partes = linha.split()
        if len(partes) >= 2: confere('/_redirects', partes[1])
    return quebrados

def escrever(rel, conteudo):
    destino = os.path.join(SAIDA, rel.strip('/'), 'index.html') if not rel.endswith(('.xml', '.txt', '.json', '.html')) and '_redirects' not in rel else os.path.join(SAIDA, rel.strip('/'))
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    open(destino, 'w', encoding='utf8').write(conteudo)

def main():
    if os.environ.get('SIMULAR_DATA'): print('SIMULAÇÃO: gerando o site como se fosse', agora().isoformat(), '(não publique esta saída)')
    posts = carregar()  # antes de copiar: gera as capas das dicas em static/
    if os.path.exists(SAIDA): shutil.rmtree(SAIDA)
    shutil.copytree(os.path.join(AQUI, 'static'), SAIDA)
    videos = carregar_videos()
    TOTAL_POSTS[0] = len(posts)
    escrever('/', home(posts))
    if ATLAS:
        from pathlib import Path
        biblioteca.assets(Path(SAIDA) / 'detonados')
        smw = next((p['slug'] for p in posts if p.get('guia') == 'super-mario-world.html'), None)
        escrever('/detonados/', biblioteca.central(SITE, {post['slug'] for post in posts}, smw=smw))
    for c in CATEGORIAS: escrever(f'/categoria/{c}/', pagina_categoria(c, posts))
    montar_series(posts)
    for p in posts: escrever(f'/post/{p["slug"]}/', pagina_post(p, posts))
    escrever('/franquias/', pagina_franquias())
    for s, (f, l) in SERIES_ATIVAS.items(): escrever(f'/franquia/{s}/', pagina_franquia(f, l))
    escrever('/aleatorio/', pagina_aleatorio(posts))
    escrever('/revista/', pagina_revista())
    escrever('/links/', pagina_links(posts))
    ids = {v['id'] for v in videos}
    videos += [{'id': p['youtube'], 'titulo': p['titulo'], 'data': p['data'][:10]} for p in posts if p.get('youtube') and p['youtube'] not in ids]
    escrever('/videos/', pagina_videos(sorted(videos, key=lambda v: v['data'], reverse=True)))
    escrever('/consoles/', pagina_consoles(posts))
    for n, l in consoles(posts).items(): escrever(f'/console/{slugify(n)}/', pagina_console(n, l))
    escrever('/busca/', pagina_busca()); escrever('busca.json', indice_busca(posts))
    escrever('404.html', pagina_404(posts))
    for cam, htm in paginas_institucionais(): escrever(cam, htm)
    escrever('/calendario-gamer/', pagina_calendario(posts))
    escrever('/melhores/', pagina_ranking(posts))
    escrever('/quiz/', pagina_quiz())
    escrever('rss.xml', rss(posts)); escrever('sitemap.xml', sitemap(posts))
    escrever('robots.txt', f'User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n')
    # endereços antigos do Wix -> novos (Cloudflare Pages / Netlify)
    red = ['/blog / 301', '/blog-feed.xml /rss.xml 301']
    for p in posts:
        if p.get('origem'):
            antigo = p['origem'].replace(SITE, '').replace('https://www.oultimocheckpoint.com.br', '')
            red.append(f'{antigo} /post/{p["slug"]}/ 301')
    red += ['/wallpapers / 301', '/wallpapers/* / 301']  # página de wallpapers removida em 25/12/2026
    # links curtos /r/<nome> (QR codes da revista Checkpoint e telas dos Shorts): trocar o destino aqui sem reimprimir
    curtos = os.path.join(AQUI, 'conteudo', 'links-curtos.json')
    if os.path.exists(curtos):
        for nome, destino in json.load(open(curtos, encoding='utf8')).items():
            m = re.match(r'/post/([^/?#]+)/', destino)
            if m and m.group(1) not in {p['slug'] for p in posts}: continue  # post ainda não publicado: o atalho nasce junto com ele
            red += [f'/r/{nome} {destino} 302', f'/r/{nome}/ {destino} 302']
    if ADSENSE: escrever('ads.txt', f'google.com, {ADSENSE.replace("ca-", "")}, DIRECT, f08c47fec0942fa0' + chr(10))
    escrever('_redirects', '\n'.join(red) + '\n')
    para_webp()
    print(len(posts), 'posts gerados em', SAIDA)
    quebrados = checar_links()
    if quebrados:
        print(f'\nERRO: {len(quebrados)} link(s)/imagem(ns) interno(s) quebrado(s) — o site não será publicado:')
        for destino, paginas in sorted(quebrados.items()):
            print(f'  {destino}  (em {len(paginas)} página(s): {", ".join(sorted(paginas)[:5])}{" ..." if len(paginas) > 5 else ""})')
        raise SystemExit(1)
    print('links e imagens internos ok')

if __name__ == '__main__':
    main()
