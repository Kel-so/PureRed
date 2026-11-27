# PureRed — portfólio de Kelson Budin

Portfólio de **editor de vídeo**. O site existe para uma coisa: quem chega por um cold email assiste ao trabalho em 30 segundos e marca uma call.

- Uma página, EN por padrão, PT com `?lang=pt` (ou automático para navegador em português).
- Design editorial/brutalista: tinta preta sobre branco, com o reflexo iridescente de fundo de CD.
- Todo vídeo roda em loop mudo quando entra na tela (inclusive no celular) e abre com som no player.
- Um CTA: **Book a call** (Cal.com/Calendly quando configurado, senão e-mail pré-preenchido). WhatsApp só aparece na versão PT.

## Estrutura

```
site/                  ← tudo que é publicado (Vercel via vercel.json, ou Cloudflare Pages)
  index.html
  assets/site.css, site.js
  data/site.json       contato, link de agendamento, clientes, depoimentos, pacotes
  data/work.json       seções e vídeos
  media/               placeholders temporários (saem daqui quando o B2 estiver no ar)
  _headers, _redirects
scripts/
  encode.sh            vídeo final → full.mp4 + full-sd.mp4 + loop.mp4 + poster.jpg (com hash no nome)
  encode-image.py      arte / foto → thumb.jpg (800px) + image.jpg (2048px), perfil de cor mantido
  upload.sh            envia para o Backblaze B2
  b2-setup.sh          cria bucket e chave de upload (uma vez)
  cloudflare-setup.sh  DNS + regras de rewrite/cache/headers para media.seudominio.com (uma vez)
  set-media-host.sh    aponta o site para o B2
  bust-cache.sh        carimba a versão do CSS/JS no index.html (rodar após mexer em site/assets)
docs/
  SHOTLIST.md          quais vídeos mandar: quantos de cada, formato, duração, o que mostrar
  HOSTING.md           passo a passo: site na Vercel/Pages, vídeos no B2 + Cloudflare
vercel.json            publica site/ na Vercel + redirects dos links antigos
```

## Editar o conteúdo

**Vídeos** — `site/data/work.json`. Cada item:

```json
{
  "id": "podcast-ep42-clip3",
  "section": "clips",                    // clips | before-after | longform | brand | rhythm
  "title": { "en": "…", "pt": "…" },
  "client": "The X Podcast",
  "year": 2026,
  "format": "9:16",                      // 9:16 | 16:9 | 1:1
  "duration": "0:48",
  "role": { "en": "Cut, captions, sound", "pt": "Corte, legenda, som" },
  "metrics": [{ "value": "120K", "label": { "en": "views", "pt": "views" } }],
  "media": { "loop": "work/…/loop.x.mp4", "poster": "work/…/poster.x.jpg", "full": "work/…/full.x.mp4" },
  "youtube": "https://youtu.be/…"        // usado no player se não houver "full"; senão vira link "vídeo completo"
}
```

- A ordem no arquivo é a ordem no site. Seção sem item não aparece.
- Variantes opcionais em `media`, todas escolhidas pelo `site.js` conforme o tamanho real na tela e a conexão:
  - `fullSd`: o mesmo vídeo em 720p (~3 Mbps). O player usa no celular e em conexão lenta, e troca pra ele sozinho se o 1080p travar.
  - `loopHd` / `posterHd`: loop maior (720p na abertura, 1080p no case em destaque). Só entra onde o loop de 960px ficaria esticado.
- Item de `before-after` leva também `"before": { "loop", "poster", "full" }` (o bruto).
- **Design** (página própria, `/design` = `site/design.html`; na home, item "Design" no menu e botão "Design & fotografia ↗" junto dos filtros): `python3 scripts/encode-image.py arte.jpg art-nome`, depois `python3 scripts/b2_upload.py media-out` e cole o trecho impresso em `items` com a `section` da categoria (hoje `posters`). O item leva `media.thumb` + `media.image` em vez de loop e vídeo; abre inteiro no player e nunca é cortado pelo mosaico. Para uma categoria nova (thumbnails, identidade visual…), crie em `sections` com `"group": "design"`: ela entra na seção Design, e os filtros aparecem lá sozinhos quando houver mais de uma.
- A abertura (`wall`: área + `id` + rótulo) e o case em destaque (`featured`) só apontam para `id`s de `items`, então todo vídeo que aparece lá em cima também está no mosaico.

**Contato, pacotes, depoimentos** — `site/data/site.json`. `booking`, `price`, `clients` e `testimonials` vazios simplesmente não aparecem.

Não há mais painel admin: o conteúdo é esse JSON, versionado no git.

## Rodar localmente

```bash
python3 -m http.server 8000 --directory site
```

## O que mudou em relação ao site anterior

**Reaproveitado:** os 3 cortes de podcast (com views), Skoria, Drift, Futsal, LDJR e Valorant — como placeholders até chegarem os vídeos da [coletânea](docs/SHOTLIST.md); o processo em 4 etapas; resposta em 24h; bilinguismo; fuso UTC−3 (agora no topo, como "±1h do horário comercial da costa leste").

**Removido:** admin público (e a senha que estava neste README), tabela de preços por vídeo em BRL/USD, quiz de orçamento, páginas de nicho, banners/fotografia, motion de sites, Same Day Edit como destaque, listas de ferramentas/especialidades, WhatsApp como canal principal na versão EN.
