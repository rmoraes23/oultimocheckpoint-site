// Redireciona o domínio sem www para o www (o endereço canônico do site).
// O _redirects do Pages só casa por caminho, não por host — por isso o
// redirect do apex vive aqui, como Pages Function, e não no _redirects.

// Posts tirados do ar. A Cloudflare pode servir a cópia antiga de uma página
// apagada por até 7 dias, então o 404 delas é respondido aqui.
const FORA_DO_AR = new Set([
  '/post/material-especial-roteiro-terranigma',
  '/post/material-especial-roteiro-documentario-ia-horizon',
]);

export async function onRequest(context) {
  const url = new URL(context.request.url);
  if (url.hostname === 'oultimocheckpoint.com.br') {
    url.hostname = 'www.oultimocheckpoint.com.br';
    url.protocol = 'https:';
    return Response.redirect(url.toString(), 301);
  }
  if (FORA_DO_AR.has(url.pathname.replace(/(\/index(\.html)?)?\/*$/, ''))) {
    const pagina = await context.env.ASSETS.fetch(new URL('/404', url));
    return new Response(pagina.body, {
      status: 404,
      headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-store' },
    });
  }
  return context.next();
}
