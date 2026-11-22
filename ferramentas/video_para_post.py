"""Esteira vídeo → post: transforma vídeos longos do canal em posts do blog.

Uso:
  python ferramentas/video_para_post.py                 # procura vídeos longos novos no feed sem post e cria os posts
  python ferramentas/video_para_post.py VIDEO_ID        # um vídeo específico
  python ferramentas/video_para_post.py VIDEO_ID --texto roteiro.md   # usa o roteiro em vez de transcrever
  opções: --data AAAA-MM-DD (padrão: hoje) --categoria historias --console "Vários" --publicar (git push)

O que faz, por vídeo:
  1. yt-dlp lê título, descrição, capítulos, tags e thumb (sem baixar o vídeo).
  2. Texto: o roteiro (--texto) ou a narração transcrita com o Whisper large-v3 local (de graça).
  3. Cada capítulo do vídeo vira um subtítulo (##) do post; o texto é dividido em parágrafos.
  4. Thumb vira a capa (static/images/<slug>.jpg); o vídeo fica embutido no topo (campo youtube).
  5. Grava conteudo/posts/<slug>.md. Com --publicar, faz commit e push (o site publica na data do post).
Custo zero: nada de API paga.
"""
import argparse, io, json, os, re, subprocess, sys, tempfile, urllib.request
from datetime import date

SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, SITE)
from gerar import slugify, carregar_videos  # noqa: E402

POSTS = os.path.join(SITE, 'conteudo', 'posts')
IMGS = os.path.join(SITE, 'static', 'images')
WHISPER = r'D:\AutoVideoStudio\ferramentas\edicao\whisper_melhor.py'
MIN_SEG = 240  # abaixo disso é Short/curto: não vira post


def info(vid):
    r = subprocess.run(['yt-dlp', '-J', '--skip-download', '--no-warnings', f'https://www.youtube.com/watch?v={vid}'],
                       capture_output=True, text=True, encoding='utf8')
    return json.loads(r.stdout)


def ids_com_post():
    ids = set()
    for f in os.listdir(POSTS):
        if f.endswith('.md'):
            m = re.search(r'^youtube:\s*"?([\w-]{11})', open(os.path.join(POSTS, f), encoding='utf8').read(), re.M)
            if m: ids.add(m.group(1))
    return ids


def transcrever(vid, pasta):
    """Baixa só o áudio e transcreve com o Whisper; devolve [(ini, fim, palavra)]."""
    audio = os.path.join(pasta, f'{vid}.m4a')
    subprocess.run(['yt-dlp', '-q', '--no-warnings', '-f', 'bestaudio[ext=m4a]/bestaudio', '-x', '--audio-format', 'm4a',
                    '-o', audio, f'https://www.youtube.com/watch?v={vid}'], check=True)
    subprocess.run([sys.executable, WHISPER, audio], check=True, stdout=subprocess.DEVNULL)
    return json.load(open(os.path.join(pasta, f'palavras-{vid}-large.json'), encoding='utf8'))


FALA_DE_VIDEO = re.compile(r'link|se inscrev|inscreva|sininho|deixa (o|seu) like|comenta(rio)? a[íi]|nos coment[áa]rios|'
                           r'aqui na tela|neste v[íi]deo|nesse v[íi]deo|no canal|num short|até o pr[óo]ximo', re.I)


def limpar(texto):
    t = re.sub(r'\s+', ' ', texto).strip()
    t = re.sub(r'(\w) -(\w)', r'\1-\2', t)            # "F -Zero" → "F-Zero"
    t = re.sub(r'\b(\w+(?: \w+)?)\. ou \1\.', r'\1.', t)  # "Super FX. ou Super FX." → "Super FX."
    t = re.sub(r'\.\s+([a-zà-ú])', lambda m: '. ' + m.group(1).upper(), t)
    return t


def paragrafos(texto, frases_por=3):
    frases = re.split(r'(?<=[.!?…])\s+', limpar(texto))
    frases = [f for f in frases if not FALA_DE_VIDEO.search(f)]  # chamadas de vídeo não fazem sentido no texto
    out, atual = [], []
    for f in frases:
        if not f: continue
        atual.append(f)
        if len(atual) >= frases_por and len(' '.join(atual)) > 220:
            out.append(' '.join(atual)); atual = []
    if atual: out.append(' '.join(atual))
    return out


def secoes(palavras, capitulos, duracao):
    """palavras: [(ini, fim, p)] com tempo; ou lista de str (roteiro) dividida pela proporção do tempo."""
    caps = capitulos or [{'start_time': 0, 'title': ''}]
    if palavras and isinstance(palavras[0], str):  # roteiro sem tempo: distribui proporcionalmente
        n = len(palavras)
        palavras = [(i / n * duracao, 0, w) for i, w in enumerate(palavras)]
    out = []
    for i, c in enumerate(caps):
        fim = caps[i + 1]['start_time'] if i + 1 < len(caps) else 1e9
        txt = ' '.join(p for t, _, p in palavras if c['start_time'] <= t < fim)
        # fecha a seção no fim de frase: o resto até o ponto final fica no capítulo anterior
        if out and not re.search(r'[.!?…]\s*$', out[-1][1]):
            m = re.match(r'(.*?[.!?…])\s+(.*)', txt, re.S)
            if m: out[-1] = (out[-1][0], out[-1][1] + ' ' + m.group(1)); txt = m.group(2)
        out.append((c['title'], txt))
    return out


def ler_roteiro(caminho):
    t = open(caminho, encoding='utf8').read()
    t = re.sub(r'^---.*?---', '', t, flags=re.S)
    t = re.sub(r'^\s*(#.*|\[.*?\]|\(.*?\)|>.*)$', '', t, flags=re.M)  # tira títulos, marcações [CENA] e notas
    return t.replace('*', '').split()


def capa(vid, slug, url):
    from PIL import Image
    for u in (f'https://i.ytimg.com/vi/{vid}/maxresdefault.jpg', url):
        try:
            im = Image.open(io.BytesIO(urllib.request.urlopen(u, timeout=20).read())).convert('RGB')
            im.thumbnail((1280, 720)); im.save(os.path.join(IMGS, f'{slug}.jpg'), quality=85)
            return f'/images/{slug}.jpg'
        except Exception:
            continue
    return ''


def criar_post(vid, a):
    d = info(vid)
    if d.get('duration', 0) < MIN_SEG:
        print(f'{vid}: vídeo curto ({d.get("duration")}s), pulando'); return None
    titulo = d['title']
    slug = slugify(re.sub(r'[()|]', ' ', titulo))[:70].strip('-')
    desc_video = d.get('description', '')
    resumo = desc_video.split('\n\n')[0].strip().replace('\n', ' ')
    resumo = (resumo[:157] + '…') if len(resumo) > 160 else resumo
    with tempfile.TemporaryDirectory() as tmp:
        palavras = ler_roteiro(a.texto) if a.texto else transcrever(vid, tmp)
    corpo = []
    for i, (cap, txt) in enumerate(secoes(palavras, d.get('chapters'), d['duration'])):
        if cap and i > 0: corpo.append('## ' + re.sub(r'^(\d+)\s+', r'\1. ', cap))
        corpo += paragrafos(txt)
    tags = [t.title() for t in (d.get('tags') or [])[:5] if len(t) < 25] or ['Vídeo']
    if 'Vídeo' not in tags: tags.append('Vídeo')
    fm = {'title': titulo, 'date': a.data, 'console': a.console, 'coverImage': capa(vid, slug, d.get('thumbnail', '')),
          'tags': tags, 'category': a.categoria, 'description': resumo, 'youtube': vid}
    linhas = ['---'] + [f'{k}: {json.dumps(v, ensure_ascii=False)}' for k, v in fm.items()] + ['---', '']
    fim = ['', '---', '',
           f'*Este texto é a versão escrita do vídeo [{titulo}](https://www.youtube.com/watch?v={vid}). '
           'Se curtiu, se inscreva no canal **O Último Checkpoint** e me conta nos comentários o que achou.*']
    caminho = os.path.join(POSTS, f'{slug}.md')
    open(caminho, 'w', encoding='utf8').write('\n'.join(linhas) + '\n\n'.join(corpo) + '\n' + '\n'.join(fim) + '\n')
    print('post criado:', caminho)
    return caminho


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('video', nargs='?')
    ap.add_argument('--texto')
    ap.add_argument('--data', default=date.today().isoformat())
    ap.add_argument('--categoria', default='historias')
    ap.add_argument('--console', default='Vários')
    ap.add_argument('--publicar', action='store_true')
    a = ap.parse_args()
    if a.video:
        alvos = [a.video]
    else:
        feitos = ids_com_post()
        alvos = [v['id'] for v in carregar_videos() if v['id'] not in feitos]
        print(f'{len(alvos)} vídeo(s) longo(s) sem post:', alvos)
    criados = [c for c in (criar_post(v, a) for v in alvos) if c]
    if a.publicar and criados:
        subprocess.run(['git', '-C', SITE, 'add', 'conteudo/posts', 'static/images'], check=True)
        subprocess.run(['git', '-C', SITE, 'commit', '-qm', 'Post a partir de vídeo: ' + ', '.join(os.path.basename(c) for c in criados)], check=True)
        subprocess.run(['git', '-C', SITE, 'pull', '--rebase', '-q'], check=True)
        subprocess.run(['git', '-C', SITE, 'push', '-q'], check=True)
        print('publicado (entra no ar na data do post).')


if __name__ == '__main__':
    main()
