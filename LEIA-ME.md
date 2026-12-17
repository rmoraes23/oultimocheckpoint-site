# O Último Checkpoint — site

Gerador estático do blog oultimocheckpoint.com.br.

- Posts novos: `conteudo/posts/<slug>.md` com cabeçalho `title`, `date`, `console`, `coverImage`, `tags`.
- Capas: `static/images/` (use `coverImage: "/images/arquivo.jpg"`).
- Dicas: `conteudo/dicas/dica-N-*.txt`. Wallpapers: `wallpapers/`.
- Gerar localmente: `python gerar.py` (saída em `publico/`).
- Publicar: `git add . && git commit -m "Publicado: Jogo" && git push` — a Cloudflare Pages roda `python gerar.py` e publica `publico/`.
- Posts agendados (data futura) aparecem às 12h de Brasília do dia marcado: o Worker `cloudflare/agendador` chama o Deploy Hook da Cloudflare Pages todo dia às 12h05 (configuração em `cloudflare/agendador/LEIA-ME.md`).

## Troca agendada das análises expandidas (AdSense)

A versão expandida de uma análise substitui a curta numa data marcada, com o mesmo slug, então a URL não muda.

1. Salve a versão expandida em `conteudo/expandidas/<slug>.md`, com o mesmo nome do arquivo curto em `conteudo/posts/<slug>.md`.
2. Marque a data em `conteudo/expandidas/agenda.json`:
   ```json
   { "castlevania-nes": "2026-12-20" }
   ```
   Chaves que começam com `_` são comentários.
3. Antes do meio-dia (Brasília) da data, o site mostra a versão curta. A partir das 12h, o build diário (o mesmo dos posts agendados) passa a usar a expandida.

Detalhes:
- A data de publicação (`date`) do post continua sendo a da versão curta, mesmo que a expandida traga outra. Assim o post não muda de lugar na lista nem some por ter data futura.
- O `python gerar.py` lista cada troca (`expandida no ar` / `expandida agendada`) e avisa quando algo não bate: agenda citando arquivo que não existe, expandida sem a curta de mesmo nome, data inválida (fica a curta) ou expandida fora da agenda (fica fora do ar).
- Para conferir como o site fica numa data: `SIMULAR_DATA=2026-12-20 python gerar.py` (no Windows/PowerShell: `$env:SIMULAR_DATA="2026-12-20"; python gerar.py`, e depois `Remove-Item Env:SIMULAR_DATA`). Aceita também `2026-12-20T11:59`. Isso muda quais posts e expandidas aparecem; use só para olhar o `publico/` localmente.

## Newsletter "Checkpoint da semana"

Formulário de inscrição no rodapé, na lateral da home e no fim dos posts, mais um e-mail semanal montado a partir dos posts publicados.

1. **Ligar o formulário:** cole em `conteudo/newsletter.json`, no campo `acao`, o endereço do formulário do serviço de e-mail (no Brevo: Contatos > Formulários > crie o formulário > Compartilhar > Código HTML, e copie o `action="https://...sibforms.com/serve/..."`). Enquanto `acao` estiver vazio, o formulário não aparece no site. `campo_email` e `campos_ocultos` já vêm prontos para o Brevo; para outro serviço, troque pelo nome do campo de e-mail dele.
2. **Montar o e-mail da semana:** `python ferramentas/newsletter_semana.py` gera `newsletter/checkpoint-da-semana-AAAA-MM-DD.html` (e `.txt`) com os posts dos últimos 7 dias. Só entram posts já no ar: rascunhos com data `2099-12-31` e agendados ficam de fora. Opções: `--ate 2026-12-20` (semana que termina nesse dia) e `--dias 14`. A pasta `newsletter/` fica fora do git.
3. **Enviar:** cole o HTML numa campanha nova do Brevo (editor "Código HTML") ou use `--brevo` para o script já criar a campanha como rascunho. O `--brevo` lê `BREVO_API_KEY`, `BREVO_LISTA_ID` e `BREVO_REMETENTE` das variáveis de ambiente. **Nunca coloque a chave de API em arquivo do repositório.** O rascunho não é enviado sozinho: revise e envie (ou agende) pelo painel.

O feed `/rss.xml` também serve para ferramentas de "RSS para e-mail", se um dia o plano do serviço tiver isso.
