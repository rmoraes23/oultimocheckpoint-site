"""Gera o painel HTML local de acompanhamento de postagens do blog.
Uso: python ferramentas/gerar_painel_postagens.py
Saída: acompanhamento_postagens.html (abra direto no navegador)
"""
import html
import json
import re
from collections import Counter
from datetime import date, datetime
from pathlib import Path

SITE_DIR = Path(__file__).resolve().parent.parent
POSTS_DIR = SITE_DIR / "conteudo" / "posts"
SAIDA_HTML = SITE_DIR / "acompanhamento_postagens.html"

CONSOLE_ALIAS = {
    "snes": "Super Nintendo",
    "super nes": "Super Nintendo",
    "super nintendo (snes)": "Super Nintendo",
    "nes": "NES",
    "nintendo (nes)": "NES",
    "nintendinho": "NES",
    "genesis": "Mega Drive",
    "mega drive (genesis)": "Mega Drive",
    "n64": "Nintendo 64",
    "ps1": "PlayStation",
    "playstation (ps1)": "PlayStation",
}

DIAS_SEMANA = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"]


def normalizar_console(c: str) -> str:
    c = (c or "Outro").strip()
    return CONSOLE_ALIAS.get(c.lower(), c)


def parse_frontmatter(txt: str) -> dict:
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n", txt, re.S)
    if not m:
        return {}
    meta = {}
    for line in m.group(1).splitlines():
        if ":" not in line:
            continue
        k, v = line.split(":", 1)
        meta[k.strip()] = v.strip().strip("\"'")
    return meta


def main():
    hoje = date.today().isoformat()
    posts = []
    for p in sorted(POSTS_DIR.glob("*.md")):
        meta = parse_frontmatter(p.read_text("utf-8", "ignore"))
        data_iso = (meta.get("date") or hoje)[:10]
        try:
            dt = datetime.strptime(data_iso, "%Y-%m-%d").date()
            dia_sem = DIAS_SEMANA[dt.weekday()]
            data_br = dt.strftime("%d/%m/%Y")
        except ValueError:
            dia_sem = "-"
            data_br = data_iso

        capa = meta.get("coverImage", "")
        if capa.startswith("/"):
            capa_rel = "static" + capa
        else:
            capa_rel = capa

        console = normalizar_console(meta.get("console", "Outro"))
        status = "agendado" if data_iso > hoje else "publicado"
        posts.append(
            {
                "slug": p.stem,
                "arquivo": p.name,
                "title": meta.get("title", p.stem),
                "date": data_iso,
                "date_br": data_br,
                "weekday": dia_sem,
                "console": console,
                "year": meta.get("year", "-"),
                "rating": meta.get("rating", "-"),
                "cover": capa_rel,
                "status": status,
            }
        )

    posts.sort(key=lambda x: (x["date"], x["title"]), reverse=True)
    consoles_count = Counter(x["console"] for x in posts)
    agendados = [x for x in posts if x["status"] == "agendado"]
    publicados = [x for x in posts if x["status"] == "publicado"]
    ultima_data = max((x["date_br"] for x in posts), default="-")

    dados_json = json.dumps(posts, ensure_ascii=False)
    consoles_json = json.dumps(consoles_count.most_common(), ensure_ascii=False)

    html_doc = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Acompanhamento de Postagens — O Último Checkpoint</title>
<style>
  :root {{
    --bg: #0b0e17;
    --card: #141927;
    --border: #26304a;
    --text: #eef2ff;
    --muted: #94a3b8;
    --accent: #facc15;
    --cyan: #22d3ee;
    --green: #22c55e;
    --purple: #a855f7;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; font-family: 'Segoe UI', system-ui, sans-serif;
    background: radial-gradient(circle at top, #171e35 0%, var(--bg) 60%);
    color: var(--text); padding: 24px;
  }}
  .wrap {{ max-width: 1200px; margin: 0 auto; }}
  header {{
    display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center;
    gap: 16px; margin-bottom: 24px; border-bottom: 1px solid var(--border); padding-bottom: 16px;
  }}
  h1 {{ margin: 0; font-size: 1.65rem; color: var(--accent); }}
  .sub {{ color: var(--muted); font-size: 0.92rem; margin-top: 4px; }}
  .kpis {{
    display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
    gap: 14px; margin-bottom: 22px;
  }}
  .kpi {{
    background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 14px 16px;
  }}
  .kpi .num {{ font-size: 1.7rem; font-weight: 700; color: var(--cyan); }}
  .kpi .lbl {{ font-size: 0.82rem; color: var(--muted); margin-top: 2px; }}
  .panel {{
    background: var(--card); border: 1px solid var(--border); border-radius: 12px;
    padding: 16px; margin-bottom: 20px;
  }}
  .controls {{
    display: flex; flex-wrap: wrap; gap: 10px; align-items: center; margin-bottom: 14px;
  }}
  input[type=text] {{
    flex: 1; min-width: 220px; padding: 10px 12px; border-radius: 8px;
    border: 1px solid var(--border); background: #0d121f; color: var(--text); font-size: 0.95rem;
  }}
  .btn {{
    padding: 8px 13px; border-radius: 8px; border: 1px solid var(--border);
    background: #0d121f; color: var(--text); cursor: pointer; font-size: 0.85rem;
  }}
  .btn.active {{ background: var(--cyan); color: #081018; border-color: var(--cyan); font-weight: 700; }}
  .chips {{ display: flex; flex-wrap: wrap; gap: 8px; }}
  .chip {{
    padding: 6px 11px; border-radius: 999px; font-size: 0.82rem; cursor: pointer;
    background: #0d121f; border: 1px solid var(--border); color: var(--text);
  }}
  .chip.active {{ background: var(--accent); color: #111; border-color: var(--accent); font-weight: 700; }}
  table {{ width: 100%; border-collapse: collapse; }}
  th, td {{ text-align: left; padding: 11px 10px; border-bottom: 1px solid var(--border); vertical-align: middle; }}
  th {{ color: var(--muted); font-size: 0.8rem; text-transform: uppercase; letter-spacing: .04em; }}
  tr:hover {{ background: rgba(34, 211, 238, 0.05); }}
  .thumb {{ width: 54px; height: 54px; object-fit: cover; border-radius: 6px; border: 1px solid var(--border); background: #0b0e17; }}
  .badge {{
    display: inline-block; padding: 3px 9px; border-radius: 999px; font-size: 0.76rem; font-weight: 700;
  }}
  .st-agendado {{ background: rgba(168, 85, 247, 0.2); color: #d8b4fe; border: 1px solid #7e22ce; }}
  .st-publicado {{ background: rgba(34, 197, 94, 0.18); color: #86efac; border: 1px solid #15803d; }}
  .console-tag {{
    display: inline-block; padding: 3px 9px; border-radius: 6px; font-size: 0.78rem;
    background: #1e293b; color: var(--cyan); border: 1px solid #334155;
  }}
  .post-title {{ font-weight: 600; line-height: 1.35; }}
  .slug {{ font-size: 0.76rem; color: var(--muted); margin-top: 2px; }}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div>
      <h1>🕹️ Acompanhamento de Postagens — O Último Checkpoint</h1>
      <div class="sub">Blog na Cloudflare (oultimocheckpoint.com.br) • Atualizado em {datetime.now().strftime("%d/%m/%Y %H:%M")}</div>
    </div>
    <div class="sub">Total coberto até: <strong style="color:var(--accent)">{ultima_data}</strong></div>
  </header>

  <section class="kpis">
    <div class="kpi"><div class="num">{len(posts)}</div><div class="lbl">Total de Posts</div></div>
    <div class="kpi"><div class="num" style="color:var(--purple)">{len(agendados)}</div><div class="lbl">Agendados (Futuros)</div></div>
    <div class="kpi"><div class="num" style="color:var(--green)">{len(publicados)}</div><div class="lbl">Já Publicados</div></div>
    <div class="kpi"><div class="num" style="color:var(--accent)">{len(consoles_count)}</div><div class="lbl">Consoles / Categorias</div></div>
  </section>

  <section class="panel">
    <div class="controls">
      <input id="busca" type="text" placeholder="Buscar por jogo, título ou console...">
      <button class="btn active" data-st="todos">Todos</button>
      <button class="btn" data-st="agendado">Agendados</button>
      <button class="btn" data-st="publicado">Publicados</button>
    </div>
    <div class="chips" id="chips"></div>
  </section>

  <section class="panel" style="overflow-x:auto">
    <table>
      <thead>
        <tr>
          <th>Capa</th>
          <th>Data</th>
          <th>Status</th>
          <th>Console</th>
          <th>Título / Arquivo</th>
          <th>Nota</th>
        </tr>
      </thead>
      <tbody id="tbody"></tbody>
    </table>
  </section>
</div>

<script>
const POSTS = {dados_json};
const CONSOLES = {consoles_json};
let filtroStatus = 'todos';
let filtroConsole = 'todos';
let termo = '';

const chipsEl = document.getElementById('chips');
function renderChips() {{
  let html = `<span class="chip ${{filtroConsole==='todos'?'active':''}}" data-c="todos">Todos (${{POSTS.length}})</span>`;
  for (const [c, qtd] of CONSOLES) {{
    html += `<span class="chip ${{filtroConsole===c?'active':''}}" data-c="${{c}}">${{c}} (${{qtd}})</span>`;
  }}
  chipsEl.innerHTML = html;
  chipsEl.querySelectorAll('.chip').forEach(el => el.onclick = () => {{
    filtroConsole = el.dataset.c;
    renderChips();
    renderTabela();
  }});
}}

function renderTabela() {{
  const tb = document.getElementById('tbody');
  const q = termo.toLowerCase();
  const list = POSTS.filter(p => {{
    if (filtroStatus !== 'todos' && p.status !== filtroStatus) return false;
    if (filtroConsole !== 'todos' && p.console !== filtroConsole) return false;
    if (q && !(p.title.toLowerCase().includes(q) || p.console.toLowerCase().includes(q) || p.slug.toLowerCase().includes(q))) return false;
    return true;
  }});
  tb.innerHTML = list.map(p => `
    <tr>
      <td><img class="thumb" src="${{p.cover}}" alt="" onerror="this.style.visibility='hidden'"></td>
      <td><strong>${{p.date_br}}</strong><div class="slug">${{p.weekday}}</div></td>
      <td><span class="badge st-${{p.status}}">${{p.status === 'agendado' ? 'AGENDADO' : 'NO AR'}}</span></td>
      <td><span class="console-tag">${{p.console}}</span></td>
      <td><div class="post-title">${{p.title}}</div><div class="slug">${{p.arquivo}}</div></td>
      <td>${{p.rating}}</td>
    </tr>
  `).join('');
}}

document.getElementById('busca').addEventListener('input', e => {{
  termo = e.target.value;
  renderTabela();
}});
document.querySelectorAll('.btn[data-st]').forEach(btn => btn.onclick = () => {{
  document.querySelectorAll('.btn[data-st]').forEach(b => b.classList.remove('active'));
  btn.classList.add('active');
  filtroStatus = btn.dataset.st;
  renderTabela();
}});

renderChips();
renderTabela();
</script>
</body>
</html>
"""
    SAIDA_HTML.write_text(html_doc, encoding="utf-8")
    print(f"Painel gerado com sucesso: {SAIDA_HTML} ({len(posts)} posts, {len(agendados)} agendados)")


if __name__ == "__main__":
    main()
