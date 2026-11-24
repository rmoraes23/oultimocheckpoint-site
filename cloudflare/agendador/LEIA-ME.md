# Agendador (Cloudflare Worker)

Dispara um build da Cloudflare Pages todo dia às 12h05 de Brasília, para que os posts agendados apareçam na hora. Substitui o GitHub Actions `publicar.yml`, que atrasava de 6 a 9 horas e enchia o histórico de commits vazios.

## Configuração (uma vez, no painel da Cloudflare)

1. **Deploy Hook**: Workers & Pages → projeto do site → Settings → Builds → Deploy hooks → Add deploy hook. Nome `agendador`, branch `main`. Copie a URL gerada (ela é secreta: não coloque no repositório).
2. **Worker**: Workers & Pages → Create → Worker → nome `oultimocheckpoint-agendador` → Deploy. Depois clique em "Edit code", cole o conteúdo de `worker.js` e clique em Deploy.
3. **Segredo**: no Worker → Settings → Variables and Secrets → Add → tipo *Secret*, nome `DEPLOY_HOOK_URL`, valor = URL do passo 1.
4. **Cron**: no Worker → Settings → Trigger Events → Add → Cron Triggers → `5 15 * * *` (o horário é em UTC; 15h05 UTC = 12h05 de Brasília).

Pelo terminal, o equivalente é rodar nesta pasta `npx wrangler deploy` e `npx wrangler secret put DEPLOY_HOOK_URL`.

## Conferir

No dia seguinte, em Workers & Pages → projeto do site → Deployments, deve aparecer um build por volta de 12h05 com origem "Deploy hook". Os logs do disparo ficam no Worker → Logs.
