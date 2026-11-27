(function () {
  var J = QUIZ, N = [7, 11, 17, 26, 40], R = 10;
  var cv = document.querySelector(".qz-tela"), cx = cv.getContext("2d");
  var op = document.querySelector(".qz-opcoes"), info = document.querySelector(".qz-info");
  var bn = document.querySelector(".qz-nitido"), bp = document.querySelector(".qz-prox"), fim = document.querySelector(".qz-fim");
  var fila, r, pts, nv, img, ok, res = [];

  function emb(a) { a = a.slice(); for (var i = a.length - 1; i > 0; i--) { var k = Math.floor(Math.random() * (i + 1)), t = a[i]; a[i] = a[k]; a[k] = t; } return a; }

  function des() {
    cx.imageSmoothingEnabled = false;
    if (ok) { cx.drawImage(img, 0, 0, 640, 480); return; }
    var b = N[nv], h = Math.max(1, Math.round(b * 3 / 4)), t = document.createElement("canvas");
    t.width = b; t.height = h;
    var tc = t.getContext("2d"); tc.imageSmoothingEnabled = true; tc.drawImage(img, 0, 0, b, h);
    cx.drawImage(t, 0, 0, 640, 480);
  }

  function placar() {
    document.querySelector(".qz-rod").textContent = "RODADA " + (r + 1) + "/" + R;
    document.querySelector(".qz-pts").textContent = pts + " PONTOS";
  }

  function rodada() {
    var j = fila[r]; ok = false; nv = 0; info.textContent = ""; bp.hidden = true; bn.hidden = false; placar();
    var outros = emb(J.filter(function (x) { return x !== j; }));
    var mesmo = outros.filter(function (x) { return x.console == j.console; }).slice(0, 2);
    var alt = mesmo.concat(outros.filter(function (x) { return mesmo.indexOf(x) < 0; })).slice(0, 3);
    op.innerHTML = "";
    emb(alt.concat([j])).forEach(function (x) {
      var b = document.createElement("button"); b.className = "qz-op"; b.textContent = x.nome;
      b.onclick = function () { esc(b, x === j); }; op.appendChild(b);
    });
    img = new Image(); img.onload = des; img.src = j.img;
  }

  function sobe() { if (nv < N.length - 1) { nv++; des(); } else { fimRod(false); } }
  function esc(b, c) { if (ok) return; if (c) { b.classList.add("certo"); fimRod(true); } else { b.classList.add("errado"); b.disabled = true; sobe(); } }

  function fimRod(c) {
    var j = fila[r], g = c ? 5 - nv : 0; ok = true; pts += g;
    res.push(c ? ["🟩", "🟨", "🟨", "🟧", "🟥"][nv] : "⬛"); des(); placar();
    op.querySelectorAll(".qz-op").forEach(function (b) { b.disabled = true; if (b.textContent == j.nome) b.classList.add("certo"); });
    info.innerHTML = (c ? "<b>Acertou! +" + g + "</b> " : "<b>Era esse:</b> ") + j.nome + " <small>(" + j.console + ")</small>";
    bn.hidden = true; bp.hidden = false; bp.textContent = r == R - 1 ? "VER RESULTADO ▶" : "PRÓXIMO ▶";
  }

  bn.onclick = sobe;
  bp.onclick = function () { r++; if (r < R) rodada(); else final(); };

  function final() {
    cv.hidden = true; op.innerHTML = ""; info.textContent = ""; bp.hidden = true; bn.hidden = true; fim.hidden = false;
    var t = pts >= 40 ? "Mestre dos cartuchos!" : pts >= 25 ? "Jogador de locadora!" : pts >= 12 ? "Precisa assoprar mais fitas." : "Hora de rever os clássicos!";
    fim.querySelector("h2").textContent = pts + " de 50 pontos";
    fim.querySelector("p").textContent = t + " " + res.join("");
  }

  document.querySelector(".qz-share").onclick = function () {
    var s = "Fiz " + pts + "/50 no quiz Adivinhe o jogo pelo pixel do O Último Checkpoint " + res.join("") + " https://oultimocheckpoint.com.br/quiz/";
    if (navigator.share) navigator.share({ text: s }); else { navigator.clipboard.writeText(s); this.textContent = "COPIADO!"; }
  };

  function novo() { fila = emb(J).slice(0, R); r = 0; pts = 0; res = []; fim.hidden = true; cv.hidden = false; rodada(); }
  document.querySelector(".qz-denovo").onclick = novo;
  novo();
})();
