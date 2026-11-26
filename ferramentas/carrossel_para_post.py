"""Transforma um carrossel "história completa" (projects/<jogo>-historia) em post do blog (categoria Histórias).

Uso: python ferramentas/carrossel_para_post.py <pasta_do_projeto> <post.json>
post.json: {"slug", "titulo", "data" (AAAA-MM-DD), "console", "tags": [...], "descricao", "intro": [parágrafos],
            "extras": {"03": "frase extra depois do texto do slide 03"}, "curiosidades": [...], "fecho": "...",
            "review": "slug-da-analise" (opcional)}
Ilustrações: recorte 4:5 (pos45 do carrossel.json), 800x1000, JPEG, em static/images/historias/<slug>/NN.jpg.
Capa: ilustração 01 sem texto, recorte 4:5, em static/images/<slug>.jpg.
"""
import json
import re
import sys
from pathlib import Path

from PIL import Image

SITE = Path(__file__).resolve().parent.parent


def recorte45(arq, pos, destino):
    im = Image.open(arq).convert("RGB")
    w, h = im.size
    alvo = int(w * 5 / 4)
    topo = max(0, min(h - alvo, round((h - alvo) * pos / 100)))
    im.crop((0, topo, w, topo + alvo)).resize((800, 1000), Image.LANCZOS).save(destino, quality=82, optimize=True)


def negrito(t):
    return re.sub(r"\*([^*]+)\*", r"**\1**", t)


def main():
    proj, cfg = Path(sys.argv[1]), json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
    spec = json.loads((proj / "carrossel.json").read_text(encoding="utf-8"))
    slug = cfg["slug"]
    pasta_img = SITE / "static" / "images" / "historias" / slug
    pasta_img.mkdir(parents=True, exist_ok=True)
    capa = next(proj / "ilustracoes" / f"01{e}" for e in (".jpg", ".png", ".jpeg") if (proj / "ilustracoes" / f"01{e}").exists())
    recorte45(capa, spec["slides"][0].get("pos45", 55), SITE / "static" / "images" / f"{slug}.jpg")
    tags = ", ".join(f'"{t}"' for t in cfg["tags"])
    linhas = ["---", f'title: "{cfg["titulo"]}"', f'date: "{cfg["data"]}"', f'console: "{cfg["console"]}"',
              f'coverImage: "/images/{slug}.jpg"', f"tags: [{tags}]", 'category: "historias"',
              f'description: "{cfg["descricao"]}"', "---", ""]
    linhas += [p + "\n" for p in cfg["intro"]]
    for s in spec["slides"][1:]:
        sid = s["id"]
        ilust = next((proj / "ilustracoes" / f"{sid}{e}" for e in (".jpg", ".png", ".jpeg")
                      if (proj / "ilustracoes" / f"{sid}{e}").exists()), None)
        linhas.append(f"## {s['titulo']}\n")
        if ilust:
            recorte45(ilust, s.get("pos45", 55), pasta_img / f"{sid}.jpg")
            linhas.append(f"![{s['titulo']}](/images/historias/{slug}/{sid}.jpg)\n")
        texto = negrito(s["texto"]).replace(" Salve seu jogo.", "").replace("**Salve seu jogo.**", "").strip()
        extra = cfg.get("extras", {}).get(sid, "")
        linhas.append((texto + (" " + extra if extra else "")).strip() + "\n")
    if cfg.get("curiosidades"):
        linhas.append("## Curiosidades\n")
        linhas += [f"- {c}" for c in cfg["curiosidades"]] + [""]
    fecho = cfg.get("fecho", "")
    if cfg.get("review"):
        fecho += f" Quer saber se o jogo ainda vale a pena hoje? Leia a nossa [análise completa](/post/{cfg['review']}/)."
    linhas.append(fecho.strip() + "\n")
    linhas.append("*Ilustrações feitas para o carrossel do O Último Checkpoint. Siga [@oultimocheckpoint_](https://www.instagram.com/oultimocheckpoint_/) para mais histórias de games.* **Salve seu jogo.**\n")
    (SITE / "conteudo" / "posts" / f"{slug}.md").write_text("\n".join(linhas), encoding="utf-8")
    print("post:", slug, "| imagens:", len(list(pasta_img.glob("*.jpg"))))


if __name__ == "__main__":
    main()
