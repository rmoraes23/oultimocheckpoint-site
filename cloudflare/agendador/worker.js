// Agendador do blog: todo dia às 12h05 de Brasília (15h05 UTC) chama o Deploy Hook
// da Cloudflare Pages. O build novo passa a mostrar os posts cuja data chegou
// e os vídeos novos do canal. Não cria commits no repositório.
//
// O endereço do Deploy Hook fica no segredo DEPLOY_HOOK_URL do Worker (nunca no código).

async function disparar(env) {
  const r = await fetch(env.DEPLOY_HOOK_URL, { method: 'POST' });
  const texto = await r.text();
  if (!r.ok) throw new Error(`Deploy Hook respondeu ${r.status}: ${texto}`);
  return texto;
}

export default {
  async scheduled(evento, env, ctx) {
    ctx.waitUntil(disparar(env));
  },
};
