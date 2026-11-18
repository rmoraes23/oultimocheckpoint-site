"""Ponte entre o acervo raspado (OneDrive) e o site.

  python ferramentas/acervo.py listar "Super Nintendo (SNES)"   -> jogos com imagens e ainda não postados
  python ferramentas/acervo.py ver "Super Nintendo (SNES)" "F-Zero"  -> mostra a ficha e o texto-fonte (inglês)
  python ferramentas/acervo.py imagens "Super Nintendo (SNES)" "F-Zero" f-zero  -> copia e comprime as imagens
                                                                               para static/images/posts/<slug>-*.jpg

O texto-fonte serve só de pesquisa de fatos: o review é escrito do zero, em português.
Marca a pasta do jogo como " - postado" com: python ferramentas/acervo.py marcar "<console>" "<jogo>"
"""
import os, sys, re
from PIL import Image

ACERVO = os.path.expanduser(r'~/OneDrive/Projetos Python/BAIXATUDO_v3.0_LINKS/BLOG_ULTIMO_CHECKPOINT/workspace/acervo_consoles')
SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DESTINO = os.path.join(SITE, 'static', 'images', 'posts')
TIPOS = ['boxart', 'box_3d', 'cartucho', 'titulo_screen', 'gameplay_01', 'gameplay_02', 'logo_wheel']

def pasta(console, jogo):
    return os.path.join(ACERVO, console, jogo)

def ficha(console, jogo):
    txt = open(os.path.join(pasta(console, jogo), 'info_jogo.txt'), encoding='utf8').read()
    campo = lambda r: (re.search(r, txt) or [None, ''])[1].strip()
    return {'titulo': campo(r'TÍTULO:\s*(.+)'), 'ano': campo(r'ANO:\s*(.+)'), 'dev': campo(r'DESENVOLVEDORA:\s*(.+)'),
            'nota_vgc': campo(r'NOTA VGC:\s*(.+)'), 'fontes': campo(r'FONTES MESCLADAS:\s*(.+)'), 'texto': txt}

def listar(console):
    for j in sorted(os.listdir(os.path.join(ACERVO, console))):
        if 'postado' in j.lower(): continue
        arqs = os.listdir(pasta(console, j))
        tem = [t for t in ('boxart', 'cartucho', 'titulo_screen', 'gameplay') if any(a.startswith(t) for a in arqs)]
        if len(tem) == 4 and 'info_jogo.txt' in arqs:
            f = ficha(console, j)
            print(f"{j} | {f['ano']} | {f['dev']} | VGC {f['nota_vgc']} | {len(f['texto'])} chars")

def imagens(console, jogo, slug, largura=1100):
    os.makedirs(DESTINO, exist_ok=True)
    feitas = []
    for a in sorted(os.listdir(pasta(console, jogo))):
        base, ext = os.path.splitext(a)
        if ext.lower() not in ('.jpg', '.png', '.gif') or not any(base.startswith(t) for t in TIPOS): continue
        im = Image.open(os.path.join(pasta(console, jogo), a))
        transparente = im.mode in ('RGBA', 'LA', 'P') and base in ('cartucho', 'box_3d', 'logo_wheel')
        if im.width > largura: im = im.resize((largura, round(im.height * largura / im.width)), Image.LANCZOS)
        nome = f'{slug}-{base.replace("_", "-")}' + ('.png' if transparente else '.jpg')
        if transparente:
            im.convert('RGBA').save(os.path.join(DESTINO, nome), optimize=True)
        else:
            if im.width < 600:  # telas de jogo pequenas (256x224): amplia sem borrar
                f = max(2, 600 // im.width); im = im.convert('RGB').resize((im.width * f, im.height * f), Image.NEAREST)
            im.convert('RGB').save(os.path.join(DESTINO, nome), quality=86)
        feitas.append('/images/posts/' + nome)
    print('\n'.join(feitas))

def marcar(console, jogo):
    os.rename(pasta(console, jogo), pasta(console, jogo) + ' - postado')

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    cmd, *a = sys.argv[1:]
    if cmd == 'listar': listar(*a)
    elif cmd == 'ver':
        f = ficha(*a); print(f['texto'])
        print('\nARQUIVOS:', os.listdir(pasta(*a)))
    elif cmd == 'imagens': imagens(*a)
    elif cmd == 'marcar': marcar(*a)
