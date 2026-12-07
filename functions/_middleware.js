// Redireciona o domínio sem www para o www (o endereço canônico do site).
// O _redirects do Pages só casa por caminho, não por host — por isso o
// redirect do apex vive aqui, como Pages Function, e não no _redirects.
export async function onRequest(context) {
  const url = new URL(context.request.url);
  if (url.hostname === 'oultimocheckpoint.com.br') {
    url.hostname = 'www.oultimocheckpoint.com.br';
    url.protocol = 'https:';
    return Response.redirect(url.toString(), 301);
  }
  return context.next();
}
