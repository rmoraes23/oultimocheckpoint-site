"""Monta o e-mail "Checkpoint da semana" com os posts publicados nos últimos 7 dias.

Uso (na pasta do site):
    python ferramentas/newsletter_semana.py                 # semana que termina hoje
    python ferramentas/newsletter_semana.py --ate 2026-12-20  # semana que termina nessa data
    python ferramentas/newsletter_semana.py --dias 14         # janela maior
    python ferramentas/newsletter_semana.py --brevo           # também cria a campanha como RASCUNHO no Brevo

Saída em newsletter/ (fora do git): checkpoint-da-semana-AAAA-MM-DD.html (para colar no editor
de e-mail, em "Código HTML") e .txt (versão texto). Só entram posts já no ar: rascunhos com data
2099-12-31 e posts agendados para depois do fim da semana ficam de fora.

--brevo usa variáveis de ambiente (nunca coloque a chave no repositório):
    BREVO_API_KEY       chave de API (Brevo > SMTP e API > Chaves de API)
    BREVO_LISTA_ID      número da lista dos assinantes
    BREVO_REMETENTE     e-mail remetente já verificado no Brevo
A campanha é só criada como rascunho; você revisa e envia (ou agenda) pelo painel do Brevo.
"""
import argparse, contextlib, html, io, json, os, sys, urllib.request
from datetime import date, timedelta

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, RAIZ)


def posts_da_semana(ate, dias, simular):
    if simular: os.environ['SIMULAR_DATA'] = ate.isoformat()  # o que estava no ar até o fim desse dia
    import gerar
    with contextlib.redirect_stdout(io.StringIO()):  # o gerador lista agendados/expandidas; aqui não interessa
        posts = gerar.carregar()
    inicio = ate - timedelta(days=dias - 1)
    sel = [p for p in posts if not p['data'].startswith('2099') and inicio.isoformat() <= p['data'][:10] <= ate.isoformat()]
    return gerar, sel, inicio


def url_img(site, capa):
    if not capa: return site + '/img/quarto.jpg'
    return capa if capa.startswith('http') else site + capa


def montar_html(gerar, posts, inicio, ate):
    e = lambda s: html.escape(s or '', quote=True)
    site = gerar.SITE
    periodo = f'{inicio.strftime("%d/%m")} a {ate.strftime("%d/%m/%Y")}'
    blocos = []
    for p in posts:
        url = f'{site}/post/{p["slug"]}/?utm_source=newsletter&utm_medium=email&utm_campaign=checkpoint-da-semana'
        nome_cat = gerar.CATEGORIAS.get(p['categoria'], ('',))[0]
        extra = ' · '.join(x for x in (nome_cat, (p.get('console') if p.get('console') != 'Vários' else ''), (f'Nota {p["nota"]}' if p.get('nota') else '')) if x)
        blocos.append(f'''<tr><td style="padding:0 0 28px">
<a href="{e(url)}"><img src="{e(url_img(site, p.get("capa")))}" alt="" width="560" style="display:block;width:100%;max-width:560px;height:auto;border-radius:8px;border:0"></a>
<p style="margin:12px 0 4px;font:600 12px Arial,sans-serif;color:#b8860b;text-transform:uppercase;letter-spacing:.5px">{e(extra)}</p>
<h2 style="margin:0 0 6px;font:700 22px Arial,sans-serif;line-height:1.25"><a href="{e(url)}" style="color:#16141a;text-decoration:none">{e(p["titulo"])}</a></h2>
<p style="margin:0 0 10px;font:15px/1.5 Arial,sans-serif;color:#444">{e(p.get("resumo"))}</p>
<a href="{e(url)}" style="font:700 14px Arial,sans-serif;color:#b8860b">Ler no blog →</a>
</td></tr>''')
    return f'''<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Checkpoint da semana</title></head>
<body style="margin:0;padding:0;background:#f2f0ec">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#f2f0ec"><tr><td align="center" style="padding:24px 12px">
<table role="presentation" width="600" cellpadding="0" cellspacing="0" style="max-width:600px;width:100%;background:#ffffff;border-radius:12px">
<tr><td style="background:#16141a;padding:22px 20px;border-radius:12px 12px 0 0;text-align:center">
<img src="{site}/img/selo.png" alt="" width="56" height="56" style="display:inline-block;border:0">
<h1 style="margin:8px 0 2px;font:700 26px Arial,sans-serif;color:#f2a93b;letter-spacing:1px">CHECKPOINT DA SEMANA</h1>
<p style="margin:0;font:14px Arial,sans-serif;color:#cfcad6">O Último Checkpoint · {periodo}</p></td></tr>
<tr><td style="padding:24px 20px 4px"><p style="margin:0 0 22px;font:16px/1.5 Arial,sans-serif;color:#333">Salve! Estas foram as novidades do blog nesta semana:</p>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0">{"".join(blocos)}</table></td></tr>
<tr><td style="padding:0 20px 24px;text-align:center">
<a href="{gerar.YOUTUBE}" style="display:inline-block;background:#f2a93b;color:#16141a;font:700 14px Arial,sans-serif;padding:12px 20px;border-radius:6px;text-decoration:none">VÍDEO NOVO TODA SEMANA NO YOUTUBE</a></td></tr>
<tr><td style="background:#16141a;padding:16px 20px;border-radius:0 0 12px 12px;text-align:center;font:12px/1.6 Arial,sans-serif;color:#9a94a5">
Você recebe este e-mail porque se inscreveu em <a href="{site}" style="color:#f2a93b">oultimocheckpoint.com.br</a>.<br>
<a href="{{{{ unsubscribe }}}}" style="color:#9a94a5">Cancelar inscrição</a></td></tr>
</table></td></tr></table></body></html>'''


def montar_txt(gerar, posts, inicio, ate):
    linhas = [f'CHECKPOINT DA SEMANA — {inicio.strftime("%d/%m")} a {ate.strftime("%d/%m/%Y")}', '', 'Salve! Estas foram as novidades do blog nesta semana:', '']
    for p in posts:
        linhas += [p['titulo'], p.get('resumo', ''), f'{gerar.SITE}/post/{p["slug"]}/', '']
    linhas += [f'YouTube: {gerar.YOUTUBE}', 'Para cancelar a inscrição: {{ unsubscribe }}']
    return '\n'.join(linhas)


def criar_rascunho_brevo(assunto, htm, ate):
    chave, lista, remetente = (os.environ.get(k, '').strip() for k in ('BREVO_API_KEY', 'BREVO_LISTA_ID', 'BREVO_REMETENTE'))
    faltam = [k for k, v in (('BREVO_API_KEY', chave), ('BREVO_LISTA_ID', lista), ('BREVO_REMETENTE', remetente)) if not v]
    if faltam:
        raise SystemExit('Para --brevo, defina: ' + ', '.join(faltam))
    corpo = {'name': f'Checkpoint da semana {ate.isoformat()}', 'subject': assunto,
             'sender': {'name': 'O Último Checkpoint', 'email': remetente},
             'htmlContent': htm, 'recipients': {'listIds': [int(lista)]}}
    req = urllib.request.Request('https://api.brevo.com/v3/emailCampaigns', data=json.dumps(corpo).encode('utf8'), method='POST',
                                 headers={'api-key': chave, 'Content-Type': 'application/json', 'Accept': 'application/json'})
    with urllib.request.urlopen(req, timeout=30) as r:
        resp = json.load(r)
    print('rascunho criado no Brevo (campanha', resp.get('id'), ') — revise e envie pelo painel')


def main():
    ap = argparse.ArgumentParser(description='Monta o e-mail "Checkpoint da semana".')
    ap.add_argument('--ate', help='último dia da semana (AAAA-MM-DD). Padrão: hoje')
    ap.add_argument('--dias', type=int, default=7)
    ap.add_argument('--brevo', action='store_true', help='cria a campanha como rascunho no Brevo')
    a = ap.parse_args()
    ate = date.fromisoformat(a.ate) if a.ate else date.today()
    gerar, posts, inicio = posts_da_semana(ate, a.dias, bool(a.ate))
    if not posts:
        print(f'Nenhum post publicado entre {inicio} e {ate}. Nada a enviar.')
        return
    posts.sort(key=lambda p: p['data'])
    jogo = gerar.curto(posts[-1]['titulo']).split(':')[0]
    assunto = f'Checkpoint da semana: {jogo}' + (f' e mais {len(posts) - 1}' if len(posts) > 1 else '')
    htm, txt = montar_html(gerar, posts, inicio, ate), montar_txt(gerar, posts, inicio, ate)
    pasta = os.path.join(RAIZ, 'newsletter'); os.makedirs(pasta, exist_ok=True)
    base = os.path.join(pasta, f'checkpoint-da-semana-{ate.isoformat()}')
    open(base + '.html', 'w', encoding='utf8').write(htm)
    open(base + '.txt', 'w', encoding='utf8').write(txt)
    print('assunto:', assunto)
    for p in posts: print(' ', p['data'][:10], p['titulo'])
    print('salvo em', base + '.html', 'e .txt')
    if a.brevo: criar_rascunho_brevo(assunto, htm, ate)


if __name__ == '__main__':
    main()
