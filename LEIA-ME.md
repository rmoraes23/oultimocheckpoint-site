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

## Cartucho de Ouro (página fixa)

A página `/cartucho-de-ouro/` (link no menu) é montada a partir de `conteudo/cartucho-de-ouro.json`.

- Anunciar um vencedor: copie o nome do jogo exatamente como está em `jogo` para o campo `vencedor` da categoria. Se o nome não bater, o `python gerar.py` avisa.
- Com todos os vencedores preenchidos, troque `status` para `encerrada` e, se quiser, ponha o link do vídeo em `video`.
- Nova edição: copie o bloco da edição anterior para o topo de `edicoes` e troque ano, chamada e indicados.
- Selo/troféu do topo: campo `selo` (hoje a arte de 2026; troque quando o troféu com o avatar chibi existir).
