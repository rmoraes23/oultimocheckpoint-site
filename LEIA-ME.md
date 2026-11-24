# O Último Checkpoint — site

Gerador estático do blog oultimocheckpoint.com.br.

- Posts novos: `conteudo/posts/<slug>.md` com cabeçalho `title`, `date`, `console`, `coverImage`, `tags`.
- Capas: `static/images/` (use `coverImage: "/images/arquivo.jpg"`).
- Dicas: `conteudo/dicas/dica-N-*.txt`. Wallpapers: `wallpapers/`.
- Gerar localmente: `python gerar.py` (saída em `publico/`).
- Publicar: `git add . && git commit -m "Publicado: Jogo" && git push` — a Cloudflare Pages roda `python gerar.py` e publica `publico/`.
- Posts agendados (data futura) aparecem às 12h de Brasília do dia marcado: o Worker `cloudflare/agendador` chama o Deploy Hook da Cloudflare Pages todo dia às 12h05 (configuração em `cloudflare/agendador/LEIA-ME.md`).
