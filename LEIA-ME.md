# O Último Checkpoint — site

## Links automáticos entre jogos e matérias

Cada geração refaz os links nas páginas novas e antigas a partir dos posts já liberados pela agenda. A navegação destaca o mesmo jogo e a série, agrupa o restante por console e preserva os links editoriais. Links literais escritos no texto não são agendados por esse mecanismo. Para um destino futuro, deixe o gerador cuidar da ligação.

- Use `category: "review"` para análises e `category: "historias"` para histórias. Títulos como “Ilha Azul (SNES)” e “Ilha Azul: a história completa” apontam para o mesmo jogo.
- Para um detonado, use um arquivo `detonado-*.md` em `conteudo/posts/`, a tag Detonado ou `category: "detonado"`. O texto em Markdown já funciona por conta própria.
- Se houver uma versão interativa, coloque o HTML completo em `conteudo/dicas/`. O gerador procura o nome do post com extensão HTML, depois o nome sem o prefixo `detonado-`, depois o nome normalizado do jogo. Para indicar outro arquivo, use `guia: "mapa-ilha.html"`. O HTML recebe os links perto do rodapé. Mantenha `<!-- META -->` no cabeçalho para os metadados do site.
- Em títulos livres, variantes de nome ou jogos homônimos, identifique o jogo no cabeçalho. Use o mesmo valor nas matérias relacionadas e inclua a versão quando for preciso distingui-la. Para séries novas com nomes diferentes, indique a franquia. Exemplo de campos opcionais para um post de título livre

```yaml
jogo: "Ilha Azul"
franquia: "Ilhas"
```

Os dados de identificação também passam para a versão expandida. Uma expansão pode substituir esses campos. Para verificar a estreia, o reagendamento e a retirada de um guia em arquivos temporários, execute `python -m unittest test_acervo`.

## Publicação

Gerador estático do blog oultimocheckpoint.com.br.

- Posts novos: `conteudo/posts/<slug>.md` com cabeçalho `title`, `date`, `console`, `coverImage`, `tags`.
- Rascunhos: `conteudo/rascunhos/` fica fora do build (roteiros e outro material interno). Para publicar um deles, mova o `.md` para `conteudo/posts/`.
- Capas: `static/images/` (use `coverImage: "/images/arquivo.jpg"`).
- Dicas: `conteudo/dicas/dica-N-*.txt`.
- Gerar localmente: `python gerar.py` (saída em `publico/`).
- Publicar: `git add . && git commit -m "Publicado: Jogo" && git push` — a Cloudflare Pages roda `python gerar.py` e publica `publico/`.
- Posts agendados (data futura) aparecem às 12h de Brasília do dia marcado: o Worker `cloudflare/agendador` chama o Deploy Hook da Cloudflare Pages todo dia às 12h05 (configuração em `cloudflare/agendador/LEIA-ME.md`).

## Troca agendada das análises expandidas (AdSense)

A versão expandida de uma análise substitui a curta numa data marcada, com o mesmo slug, então a URL não muda.

1. Salve a versão expandida em `conteudo/expandidas/<slug>.md`, com o mesmo nome do arquivo curto em `conteudo/posts/<slug>.md`. Se a curta for `.json` (posts importados do Wix), a expandida também é: `conteudo/expandidas/<slug>.json`, e só `html` e `resumo` são usados.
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

## Onde jogar, séries, comentários, jogo aleatório e filtro
- **Nome do console:** o site usa só "Super Nintendo" nos rótulos (título, tags, ficha, páginas). Pode escrever `console: "SNES"` ou a tag "SNES" que o build troca sozinho; "SNES" no texto corrido continua como está.
- **Onde jogar hoje:** `conteudo/onde-jogar.json`, uma entrada por slug. `"chave": true` mostra o botão de afiliado da Instant Gaming. Sem entrada, a caixa não aparece. Os catálogos mudam: revise de tempos em tempos.
- **Séries:** `conteudo/franquias.json`. A página `/franquia/<slug>/` só aparece com 2 ou mais matérias no ar, em ordem do campo `year`. Índice em `/franquias/` (link "Séries" no rodapé) e selo "SÉRIE ..." no topo do post.
- **Comentários (Giscus):** desligados até preencher `repo_id` e `categoria_id` em `conteudo/comentarios.json` (passo a passo no próprio arquivo). Ligados, a política de privacidade cita o Giscus sozinha.
- **Jogo aleatório:** `/aleatorio/` sorteia uma review ou Cartucho Esquecido (dado 🎲 no topo do site).
- **Filtro:** as páginas Review e Cartucho Esquecido têm filtro por console, nota mínima e ordem; o filtro fica no endereço (ex.: `/categoria/review/?console=Super%20Nintendo&nota=9`).
