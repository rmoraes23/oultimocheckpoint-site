"""Testes locais de publicação. Nenhum exemplo vai para a pasta do site."""
import contextlib
import io
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import gerar as g


class Acervo(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.raiz = Path(tmp.name)
        for pasta in ('posts', 'dicas', 'expandidas', 'rascunhos'):
            (self.raiz / 'conteudo' / pasta).mkdir(parents=True)
        for troca in (patch.object(g, 'AQUI', tmp.name),
                      patch.object(g, 'gerar_og', return_value='/img/quarto.jpg'),
                      patch.object(g, 'carregar_dicas', return_value=[]),
                      patch.dict(os.environ, {})):
            troca.start()
            self.addCleanup(troca.stop)
        self.post('ilha-azul-snes', 'Ilha Azul (SNES): um clássico')
        self.post('ilha-azul-a-historia-completa', 'A história de Ilha Azul', 'historias')
        self.post('detonado-ilha-azul', 'Detonado de Ilha Azul (SNES)', 'dicas',
                  '2031-04-07', 'publishHour: "15"')
        self.post('ilha-azul-2', 'Ilha Azul 2 (SNES)')
        self.post('outro-jogo', 'Outro Jogo (SNES)')

    def post(self, slug, titulo, categoria='review', data='2031-01-01', meta='', texto='Conteúdo'):
        arq = self.raiz / 'conteudo/posts' / (slug + '.md')
        arq.write_text(f'---\ntitle: "{titulo}"\ncategory: "{categoria}"\nconsole: "Super Nintendo"\n'
                       f'date: "{data}"\n{meta}\n---\n\n{texto}', encoding='utf8')

    def paginas(self, hora='2031-04-07T15:00'):
        os.environ['SIMULAR_DATA'] = hora
        with contextlib.redirect_stdout(io.StringIO()):
            posts = g.carregar()
        return {p['slug']: g.pagina_post(p, posts) for p in posts}

    def test_estreia_reagendamento_e_retirada(self):
        guia = 'detonado-ilha-azul'
        antes = self.paginas('2031-04-07T14:59')
        self.assertNotIn(guia, ''.join(antes.values()))
        for slug, pagina in self.paginas().items():
            for alvo in set(antes) | {guia}:
                if alvo != slug:
                    self.assertIn(alvo, g.destinos_texto(pagina))
        self.post(guia, 'Detonado de Ilha Azul', 'dicas', '2031-05-01')
        self.assertNotIn(guia, ''.join(self.paginas().values()))
        (self.raiz / 'conteudo/posts/detonado-ilha-azul.md').rename(self.raiz / 'conteudo/rascunhos/guia.md')
        self.assertNotIn(guia, ''.join(self.paginas('2032-01-01T12:00').values()))

    def test_html_automatico_sem_rodape(self):
        (self.raiz / 'conteudo/dicas/ilha-azul.html').write_text(
            '<html><!-- META --><body><h1>Mapa da ilha</h1></body></html>', encoding='utf8')
        paginas = self.paginas()
        guia = paginas['detonado-ilha-azul']
        self.assertIn('Mapa da ilha', guia)
        self.assertIn('Sobre este jogo', guia)
        self.assertIn('/post/ilha-azul-snes/', guia)
        self.assertLess(guia.index('acervo-jogos'), guia.index('</body>'))
        self.assertIn('Mais de Ilha Azul', paginas['ilha-azul-2'])

    def test_titulo_livre_link_manual_e_franquia(self):
        self.post('verao', 'A fita das férias', 'histórias', meta='jogo: "Ilha Azul"\nfranquia: "Ilhas"',
                  texto='[Análise](/post/ilha-azul-snes/#nota)')
        self.post('ilha-verde', 'Ilha Verde', meta='franquia: "Ilhas"')
        pagina = self.paginas()['verao']
        self.assertIn('Mais de Ilhas', pagina)
        self.assertIn('href="/post/ilha-azul-snes/#nota"', pagina)
        self.assertNotIn('href="/post/ilha-azul-snes/"', pagina)
        self.assertIn('detonado-ilha-azul', pagina.split('Sobre este jogo')[-1].split('</ul>')[0])

    def test_html_com_nome_proprio(self):
        self.post('roteiro', 'Roteiro de férias', 'dicas', meta='guia: "mapa.html"\njogo: "Ilha Azul"')
        (self.raiz / 'conteudo/dicas/mapa.html').write_text('<main>Rota especial</main>', encoding='utf8')
        self.assertIn('Rota especial', self.paginas()['roteiro'])


if __name__ == '__main__':
    unittest.main()
