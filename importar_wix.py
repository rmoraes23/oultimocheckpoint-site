"""Importa os posts do blog Wix (oultimocheckpoint.com.br) para conteudo/posts/*.json.
Le o RSS, baixa cada post, limpa o HTML do corpo e baixa capa e imagens."""
import json, re, os, sys, hashlib, urllib.request, xml.etree.ElementTree as ET
from html.parser import HTMLParser
from email.utils import parsedate_to_datetime

AQUI = os.path.dirname(os.path.abspath(__file__))
POSTS = os.path.join(AQUI, 'conteudo', 'posts')
IMGS = os.path.join(AQUI, 'static', 'img', 'posts')
FEED = 'https://www.oultimocheckpoint.com.br/blog-feed.xml'
UA = {'User-Agent': 'Mozilla/5.0'}

def baixar(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()

def salvar_img(url, nome_base):
    url = re.sub(r'/v1/.*$', '', url)  # original sem redimensionar
    ext = os.path.splitext(url.split('~')[0])[1] or '.jpg'
    nome = f"{nome_base}-{hashlib.md5(url.encode()).hexdigest()[:6]}{ext}"
    destino = os.path.join(IMGS, nome)
    if not os.path.exists(destino):
        open(destino, 'wb').write(baixar(url))
    return '/img/posts/' + nome

PERMITIDAS = {'h2', 'h3', 'h4', 'p', 'ul', 'ol', 'li', 'strong', 'em', 'b', 'i', 'a', 'blockquote', 'br'}

class Limpa(HTMLParser):
    def __init__(self, slug):
        super().__init__(convert_charrefs=True)
        self.out, self.slug, self.n = [], slug, 0
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'img':
            src = a.get('src') or ''
            if 'wixstatic.com/media' in src:
                self.n += 1
                local = salvar_img(src, f"{self.slug}-{self.n}")
                self.out.append(f'<img src="{local}" alt="{a.get("alt", "")}" loading="lazy">')
        elif tag in PERMITIDAS:
            if tag == 'a' and a.get('href'):
                self.out.append(f'<a href="{a["href"]}" target="_blank" rel="noopener">')
            else:
                self.out.append(f'<{tag}>')
    def handle_endtag(self, tag):
        if tag in PERMITIDAS and tag != 'br':
            self.out.append(f'</{tag}>')
    def handle_data(self, d):
        self.out.append(d.replace('&', '&amp;').replace('<', '&lt;'))

def corpo(html, slug):
    i = html.find('data-hook="rcv-block-first"')
    j = html.find('data-hook="rcv-block-last"')
    if i < 0 or j < 0:
        return ''
    trecho = html[html.find('>', i) + 1:j]
    # imagens do Wix vêm em <wow-image> com <img src> dentro; HTMLParser pega
    p = Limpa(slug); p.feed(trecho)
    s = ''.join(p.out)
    s = re.sub(r'<(\w+)>\s*</\1>', '', s)  # remove tags vazias
    s = re.sub(r'<(\w+)>\s*</\1>', '', s)
    return s

def categoria(titulo):
    t = titulo.lower()
    if 'análise' in t or 'nota' in t:
        return 'review'
    if 'cartucho esquecido' in t:
        return 'cartucho-esquecido'
    return 'historias'

def main():
    os.makedirs(POSTS, exist_ok=True); os.makedirs(IMGS, exist_ok=True)
    raiz = ET.fromstring(baixar(FEED))
    for it in raiz.iter('item'):
        titulo = it.findtext('title').strip()
        link = it.findtext('link')
        import unicodedata
        bruto = unicodedata.normalize('NFKD', urllib.parse.unquote(link.rsplit('/', 1)[1]).lower())
        slug = re.sub(r'[^a-z0-9]+', '-', bruto.encode('ascii', 'ignore').decode()).strip('-')[:70].strip('-')
        data = parsedate_to_datetime(it.findtext('pubDate')).date().isoformat()
        enc = it.find('enclosure')
        capa = salvar_img(enc.get('url'), slug + '-capa') if enc is not None else ''
        html = baixar(link).decode('utf8')
        c = corpo(html, slug)
        resumo = re.sub(r'\s+', ' ', it.findtext('description') or '').strip()[:220]
        json.dump({'titulo': titulo, 'slug': slug, 'data': data, 'categoria': categoria(titulo),
                   'capa': capa, 'resumo': resumo, 'html': c, 'origem': link},
                  open(os.path.join(POSTS, slug + '.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
        print('ok', slug, len(c))

if __name__ == '__main__':
    import urllib.parse
    main()
