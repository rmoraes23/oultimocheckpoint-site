"""Gera o site estatico de O Ultimo Checkpoint em ./publico
Conteudo:
  conteudo/posts/*.json   posts (importados do Wix ou novos)
  ../posts/dica-*.txt     posts de Dicas (TITULO:/TEXTO:)
  ../wallpapers/*.jpg     galeria de wallpapers
Uso: python gerar.py"""
import json, os, re, glob, shutil, html, unicodedata
from datetime import date
from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__))
BLOG = os.path.dirname(AQUI)
SAIDA = os.path.join(AQUI, 'publico')
SHORTS = os.path.join(BLOG, '..', 'shorts-gameplay', 'saida')
SITE = 'https://www.oultimocheckpoint.com.br'
YOUTUBE = 'https://www.youtube.com/@o_ultimocheckpoint'

CATEGORIAS = {
    'review': ('Review', 'Análises de clássicos com ficha técnica, história e nota.'),
    'dicas': ('Dicas', 'Segredos, códigos e truques dos jogos que marcaram época.'),
    'cartucho-esquecido': ('Cartucho Esquecido', 'Jogos que ficaram fora do radar e merecem ser lembrados.'),
    'historias': ('Histórias', 'A história por trás dos games e das empresas.'),
    'listas': ('Listas', 'Seleções de jogos para cada momento: curtos, esquecidos, para jogar a dois.'),
}
MENU = [('Início', '/'), ('Review', '/categoria/review/'), ('Dicas', '/categoria/dicas/'),
        ('Cartucho Esquecido', '/categoria/cartucho-esquecido/'), ('Histórias', '/categoria/historias/'),
        ('Listas', '/categoria/listas/'), ('Wallpapers', '/wallpapers/')]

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
                corpo.append('<p>' + '<br>'.join(esc(l) for l in linhas) + '</p>')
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
                      'categoria': 'dicas', 'capa': capa, 'resumo': partes[0].strip()[:200],
                      'html': '\n'.join(corpo)})
    return posts

# ---------- posts em Markdown (conteudo/posts/*.md) ----------
def _inline(t):
    t = esc(t)
    t = re.sub(r'!\[([^\]]*)\]\(([^)\s]+)\)', r'<img src="\2" alt="\1" loading="lazy">', t)
    t = re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', r'<a href="\2" target="_blank" rel="noopener">\1</a>', t)
    t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
    t = re.sub(r'(?<![\w*])\*(?!\s)(.+?)\*(?!\w)', r'<em>\1</em>', t)
    return t

def markdown(md):
    out, par, lista = [], [], None
    def fecha():
        nonlocal lista
        if par: out.append('<p>' + '<br>'.join(_inline(l) for l in par) + '</p>'); par.clear()
        if lista: out.append(f'</{lista}>'); lista = None
    for linha in md.splitlines():
        s = linha.strip()
        if not s: fecha(); continue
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
        if lista: out.append(f'</{lista}>'); lista = None
        par.append(s)
    fecha()
    return '\n'.join(out)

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

def carregar_md():
    posts = []
    for f in glob.glob(os.path.join(AQUI, 'conteudo', 'posts', '*.md')):
        meta, corpo = _frontmatter(open(f, encoding='utf8').read())
        titulo = meta.get('title') or os.path.basename(f)[:-3]
        tags = meta.get('tags', [])
        if isinstance(tags, str): tags = [tags]
        capa = meta.get('coverImage', '')
        htm = markdown(corpo)
        texto = [re.sub('<[^>]+>', '', x) for x in re.findall(r'<p>(.*?)</p>', htm)]
        posts.append({'titulo': titulo, 'slug': os.path.basename(f)[:-3], 'data': meta.get('date', date.today().isoformat()),
                      'categoria': meta.get('category') or categoria_por_tags(tags), 'capa': capa,
                      'resumo': (meta.get('description') or next((x for x in texto if len(x) > 60), ''))[:220],
                      'console': meta.get('console', ''), 'youtube': meta.get('youtube', ''), 'origem': meta.get('origem', ''), 'nota': meta.get('rating', ''), 'ano': meta.get('year', ''), 'dev': meta.get('developer', ''), 'genero': meta.get('genre', ''), 'html': htm})
    return posts

HORA_PUBLICACAO = 12  # posts com data futura só aparecem a partir do meio-dia (Brasília) do dia marcado

def ja_publicado(p):
    from datetime import datetime, timezone, timedelta
    try:
        quando = datetime.fromisoformat(p['data'][:10]).replace(hour=HORA_PUBLICACAO, tzinfo=timezone(timedelta(hours=-3)))
    except ValueError:
        return True
    return datetime.now(timezone.utc) >= quando

def carregar():
    posts = [json.load(open(f, encoding='utf8')) for f in glob.glob(os.path.join(AQUI, 'conteudo', 'posts', '*.json'))]
    posts = [p for p in posts if not p['slug'].startswith('bem-vindo')]
    posts += carregar_dicas() + carregar_md()
    agendados = sorted((p['data'], p['titulo']) for p in posts if not ja_publicado(p))
    for d, t in agendados: print('agendado', d, t)
    posts = [p for p in posts if ja_publicado(p)]
    for p in posts:
        p['resumo'] = re.sub(r'[*️]+', '', p.get('resumo', '')).strip()
        if 'Ficha T' in p['resumo']:  # resumo do Wix começa pela ficha técnica: usa o 1º parágrafo do texto
            pars = [re.sub('<[^>]+>', '', x).strip() for x in re.findall(r'<p>(.*?)</p>', p['html'])]
            pars = [x for x in pars if len(x) > 80]
            if pars: p['resumo'] = pars[0][:220]
        p['min'] = leitura(p['html'])
    posts.sort(key=lambda p: (p['data'], -p.get('ordem', 0)), reverse=True)
    return posts

# ---------- layout ----------
CSS = open(os.path.join(AQUI, 'estilo.css'), encoding='utf8').read()

def pagina(titulo, corpo, desc='', ativo='/', og_img='/img/quarto.jpg', caminho='/'):
    menu = ''.join(f'<a href="{u}"{" class=on" if u == ativo else ""}>{n}</a>' for n, u in MENU)
    titulo_full = f'{titulo} | O Último Checkpoint' if titulo else 'O Último Checkpoint — jogos retrô, reviews e dicas'
    desc = desc or 'Reviews, dicas, histórias e curiosidades de jogos clássicos do SNES, Mega Drive, NES e muito mais.'
    return f'''<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(titulo_full)}</title><meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{SITE}{caminho}">
<meta property="og:title" content="{esc(titulo_full)}"><meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{SITE}{og_img}"><meta property="og:type" content="website">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Anton&family=Press+Start+2P&family=Inter:wght@400;600;700&display=swap" rel="stylesheet">
<link rel="alternate" type="application/rss+xml" title="O Último Checkpoint" href="/rss.xml">
<!-- gerado em {date.today().isoformat()} --><link rel="icon" href="/img/favicon.png"><style>{CSS}</style></head><body>
<header><div class="wrap top"><a class="logo" href="/">O ULTIMO <span>CHECKPOINT</span></a>
<div class="acoes"><a class="btn cheio" href="{YOUTUBE}" target="_blank" rel="noopener">INSCREVA-SE ▶</a></div></div>
<div class="wrap"><nav>{menu}</nav></div></header>
<main class="wrap">{corpo}</main>
<footer><div class="wrap rod"><div><div class="logo">O ULTIMO <span>CHECKPOINT</span></div>
<p>Salve o seu jogo e até a próxima viagem no tempo.</p></div>
<div class="links"><a href="{YOUTUBE}" target="_blank" rel="noopener">YouTube</a><a href="/rss.xml">RSS</a><a href="/wallpapers/">Wallpapers</a></div>
<p class="legal">Todos os jogos e marcas citados pertencem aos seus respectivos donos. © {date.today().year} O Último Checkpoint.</p></div></footer>
</body></html>'''

def selo(p):
    return f'<span class="nota">NOTA {esc(p["nota"])}</span>' if p.get('nota') else ''

def ficha_curta(p):
    partes = [x for x in (p.get('console'), p.get('ano'), p.get('dev'), p.get('genero')) if x and x != 'Vários']
    nota = f' <span class="nota inline">NOTA {esc(p["nota"])}</span>' if p.get('nota') else ''
    return (' · ' + ' · '.join(esc(x) for x in partes) if partes else '') + nota

def card(p, vertical=False):
    nome = CATEGORIAS[p['categoria']][0]
    return f'''<a class="card" href="/post/{p["slug"]}/"><div class="img"><img src="{p["capa"] or "/img/quarto.jpg"}" alt="" loading="lazy"></div>
<div class="txt"><span class="tag">{nome.upper()}</span><h3>{esc(p["titulo"])}</h3><small>{data_br(p["data"])} · {p["min"]} min de leitura</small></div>{selo(p)}</a>'''

def ticker(posts):
    itens = ' ★ '.join(esc(p['titulo'].upper()) for p in posts[:6])
    return f'<div class="ticker"><div>★ {itens} ★ {itens} ★</div></div>'

def secao(titulo, posts, link=None):
    if not posts: return ''
    mais = f'<a class="mais" href="{link}">VER TUDO ▶</a>' if link else ''
    return f'<section class="sec"><div class="cab"><h2>{titulo}</h2>{mais}</div><div class="grade">{"".join(card(p) for p in posts)}</div></section>'

def bloco_youtube():
    return f'''<section class="sec yt"><div><span class="tag">YOUTUBE</span><h2>Assista no <em>canal</em></h2>
<p>Vídeos novos toda semana sobre jogos clássicos, curiosidades e histórias dos games.</p>
<a class="btn cheio ler" href="{YOUTUBE}" target="_blank" rel="noopener">INSCREVA-SE ▶</a></div>
<img src="/img/quarto.jpg" alt="O quarto retrô do canal O Último Checkpoint" loading="lazy"></section>'''

def home(posts):
    # destaque: matéria mais recente que não é dica; ao lado, uma de cada tipo
    d = next(p for p in posts if p['categoria'] != 'dicas')
    lado = [p for p in posts if p is not d and p['categoria'] != 'dicas'][:2] + [p for p in posts if p['categoria'] == 'dicas'][:1]
    hero = f'''<section class="hero"><a class="principal" href="/post/{d["slug"]}/"><img src="{d["capa"]}" alt="">
<div class="sobre"><span class="tag">{CATEGORIAS[d["categoria"]][0].upper()}</span><h1>{esc(d["titulo"])}</h1>
<p>{esc(d["resumo"][:160])}</p></div></a><div class="lateral">{"".join(f'<a class="mini" href="/post/{p["slug"]}/"><img src="{p["capa"]}" alt="" loading="lazy"><div><span class="tag">{CATEGORIAS[p["categoria"]][0].upper()}</span><h3>{esc(p["titulo"])}</h3></div></a>' for p in lado)}</div></section>'''
    por = lambda c, n=4: [p for p in posts if p['categoria'] == c][:n]
    corpo = ticker(posts) + hero + secao('ÚLTIMAS MATÉRIAS', [p for p in posts if p is not d and p not in lado and p['categoria'] != 'dicas'][:4]) + secao('REVIEW', por('review'), '/categoria/review/') \
        + secao('DICAS', por('dicas'), '/categoria/dicas/') + secao('CARTUCHO ESQUECIDO', por('cartucho-esquecido'), '/categoria/cartucho-esquecido/') \
        + bloco_wallpapers_home() + bloco_youtube()
    return pagina('', corpo)

def bloco_wallpapers_home():
    return '''<section class="sec wpp"><div><span class="tag">GRÁTIS</span><h2>Wallpapers <em>retrô</em></h2>
<p>Leve o quarto do canal para a tela do seu PC ou celular.</p><a class="btn cheio ler" href="/wallpapers/">BAIXAR ▶</a></div>
<img src="/wallpapers/quarto-retro-celular-1080x1920.jpg" alt="" loading="lazy"></section>'''

def pagina_categoria(cat, posts):
    nome, desc = CATEGORIAS[cat]
    lista = [p for p in posts if p['categoria'] == cat]
    grade = ''.join(card(p) for p in lista) or '<p class="vazio">Em breve novos posts por aqui.</p>'
    corpo = f'<section class="sec"><div class="topo-cat"><span class="tag">CATEGORIA</span><h1>{nome}</h1><p>{desc}</p></div><div class="grade">{grade}</div></section>'
    return pagina(nome, corpo, desc, f'/categoria/{cat}/', caminho=f'/categoria/{cat}/')

def video_ou_capa(p):
    if p.get('youtube'):
        return (f'<div class="video"><iframe src="https://www.youtube-nocookie.com/embed/{p["youtube"]}" title="{esc(p["titulo"])}" '
                'allow="accelerometer; encrypted-media; gyroscope; picture-in-picture" allowfullscreen loading="lazy"></iframe></div>')
    return f'<img class="capa" src="{p["capa"] or "/img/quarto.jpg"}" alt="">'

def pagina_post(p, posts):
    rel = [x for x in posts if x['categoria'] == p['categoria'] and x is not p][:3]
    nome = CATEGORIAS[p['categoria']][0]
    corpo = f'''<article class="post"><a class="tag" href="/categoria/{p["categoria"]}/">{nome.upper()}</a>
<h1>{esc(p["titulo"])}</h1><div class="meta">{data_br(p["data"])} · {p["min"]} min de leitura{ficha_curta(p)}</div>
{video_ou_capa(p)}
<div class="conteudo">{p["html"]}</div>
<div class="cta"><p>Gostou? Tem vídeo novo toda semana no canal.</p><a class="btn cheio" href="{YOUTUBE}" target="_blank" rel="noopener">INSCREVA-SE NO YOUTUBE ▶</a></div>
</article>{secao("LEIA TAMBÉM", rel)}'''
    return pagina(p['titulo'], corpo, p['resumo'][:155], f'/categoria/{p["categoria"]}/', p['capa'] or '/img/quarto.jpg', f'/post/{p["slug"]}/')

def pagina_wallpapers():
    itens = []
    for f in sorted(glob.glob(os.path.join(AQUI, 'wallpapers', '*.jpg'))):
        n = os.path.basename(f); w, h = Image.open(f).size
        tipo = 'CELULAR' if h > w else 'PC'
        itens.append(f'<div class="wp {"v" if h > w else "h"}"><img src="/wallpapers/{n}" alt="" loading="lazy"><div><span class="tag">{tipo} · {w}×{h}</span><a class="btn cheio" href="/wallpapers/{n}" download>BAIXAR</a></div></div>')
    corpo = f'<section class="sec"><div class="topo-cat"><span class="tag">GRÁTIS</span><h1>Wallpapers</h1><p>Artes do canal para usar no PC e no celular. Uso pessoal liberado.</p></div><div class="galeria">{"".join(itens)}</div></section>'
    return pagina('Wallpapers', corpo, 'Wallpapers retrô grátis do canal O Último Checkpoint para PC e celular.', '/wallpapers/', caminho='/wallpapers/')

REDES = [
    ('▶', 'YouTube', 'Vídeos e documentários retrô', YOUTUBE),
    ('♪', 'TikTok', 'Cortes e curiosidades', 'https://www.tiktok.com/@oultimocheckpoint_'),
    ('◎', 'Instagram', 'Reels e carrosséis', 'https://www.instagram.com/oultimocheckpoint_/'),
    ('f', 'Facebook', 'Página do canal', 'https://www.facebook.com/profile.php?id=61596147265465'),
]

def pagina_links(posts):
    ult = next((p for p in posts if p['categoria'] != 'dicas'), posts[0])
    botoes = ''.join(f'<a class="lk" href="{u}" target="_blank" rel="noopener"><span class="ic">{i}</span><span><b>{n}</b><small>{d}</small></span></a>' for i, n, d, u in REDES)
    botoes += f'<a class="lk destaque" href="/post/{ult["slug"]}/"><span class="ic">★</span><span><b>Novo no blog</b><small>{esc(ult["titulo"][:60])}</small></span></a>'
    botoes += '<a class="lk" href="/"><span class="ic">⌂</span><span><b>Blog do canal</b><small>Reviews, dicas e histórias</small></span></a>'
    botoes += '<a class="lk" href="/wallpapers/"><span class="ic">▣</span><span><b>Wallpapers grátis</b><small>Para PC e celular</small></span></a>'
    css = CSS + """
body.links{background:var(--bg) url(/img/quarto.jpg) center/cover fixed}
.lkwrap{max-width:460px;margin:0 auto;padding:44px 18px;min-height:100vh;background:rgba(14,13,18,.86)}
.lkwrap .logo{display:block;text-align:center;font-size:18px;line-height:1.6;margin:10px 0 6px}
.lkwrap p.sub{text-align:center;color:var(--sub);margin-bottom:26px}
.lk{display:flex;gap:14px;align-items:center;background:var(--card);border:2px solid #2b2733;border-radius:10px;padding:14px 16px;margin-bottom:12px;transition:.15s}
.lk:hover{border-color:var(--ambar);transform:translateY(-2px)}
.lk .ic{width:42px;height:42px;flex:none;border-radius:8px;background:var(--ambar);color:#111;display:grid;place-items:center;font-weight:700;font-size:18px}
.lk b{display:block;font-family:'Press Start 2P';font-size:10px;margin-bottom:6px}
.lk small{color:var(--sub);font-size:14px;font-family:Inter,sans-serif;line-height:1.35;display:block}
.lkwrap p.sub{font-family:Inter,sans-serif;font-size:14px}
.lk.destaque{border-color:var(--ciano)} .lk.destaque .ic{background:var(--ciano)}
.lkwrap footer{border:0;margin-top:24px;padding:0;text-align:center}
"""
    return f'''<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Links | O Último Checkpoint</title><meta name="description" content="Todos os links do O Último Checkpoint: YouTube, TikTok, Instagram, Facebook e blog.">
<meta property="og:title" content="O Último Checkpoint — links"><meta property="og:image" content="{SITE}/img/quarto.jpg">
<link href="https://fonts.googleapis.com/css2?family=Anton&family=Press+Start+2P&family=Inter:wght@400;600;700&display=swap" rel="stylesheet">
<link rel="icon" href="/img/favicon.png"><style>{css}</style></head><body class="links"><div class="lkwrap">
<a class="logo" href="/">O ULTIMO <span>CHECKPOINT</span></a><p class="sub">Jogos retrô, nostalgia e histórias dos games. Salve o seu jogo!</p>
{botoes}<footer>oultimocheckpoint.com.br</footer></div></body></html>'''

def rss(posts):
    itens = ''.join(f'<item><title>{esc(p["titulo"])}</title><link>{SITE}/post/{p["slug"]}/</link><guid>{SITE}/post/{p["slug"]}/</guid><pubDate>{p["data"]}</pubDate><description>{esc(p["resumo"])}</description></item>' for p in posts[:20])
    return f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>O Último Checkpoint</title><link>{SITE}</link><description>Jogos retrô, reviews e dicas</description>{itens}</channel></rss>'

def sitemap(posts):
    urls = ['/', '/wallpapers/'] + [f'/categoria/{c}/' for c in CATEGORIAS] + [f'/post/{p["slug"]}/' for p in posts]
    return '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>{SITE}{u}</loc></url>' for u in urls) + '</urlset>'

def escrever(rel, conteudo):
    destino = os.path.join(SAIDA, rel.strip('/'), 'index.html') if not rel.endswith(('.xml', '.txt')) and '_redirects' not in rel else os.path.join(SAIDA, rel.strip('/'))
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    open(destino, 'w', encoding='utf8').write(conteudo)

def main():
    posts = carregar()  # antes de copiar: gera as capas das dicas em static/
    if os.path.exists(SAIDA): shutil.rmtree(SAIDA)
    shutil.copytree(os.path.join(AQUI, 'static'), SAIDA)
    shutil.copytree(os.path.join(AQUI, 'wallpapers'), os.path.join(SAIDA, 'wallpapers'))
    escrever('/', home(posts))
    for c in CATEGORIAS: escrever(f'/categoria/{c}/', pagina_categoria(c, posts))
    for p in posts: escrever(f'/post/{p["slug"]}/', pagina_post(p, posts))
    escrever('/wallpapers/', pagina_wallpapers())
    escrever('/links/', pagina_links(posts))
    escrever('rss.xml', rss(posts)); escrever('sitemap.xml', sitemap(posts))
    escrever('robots.txt', f'User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n')
    # endereços antigos do Wix -> novos (Cloudflare Pages / Netlify)
    red = ['/blog / 301', '/blog-feed.xml /rss.xml 301']
    for p in posts:
        if p.get('origem'):
            antigo = p['origem'].replace(SITE, '').replace('https://www.oultimocheckpoint.com.br', '')
            red.append(f'{antigo} /post/{p["slug"]}/ 301')
    escrever('_redirects', '\n'.join(red) + '\n')
    print(len(posts), 'posts gerados em', SAIDA)

if __name__ == '__main__':
    main()
