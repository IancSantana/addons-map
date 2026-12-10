<div align="center">

# Addons Map BR
### Radar em Tempo Real, Catálogo Brasileiro & Guia de Instalação para Nuvio e Stremio

[![Radar Monitor](https://github.com/IancSantana/addons-map/actions/workflows/monitor.yml/badge.svg)](https://github.com/IancSantana/addons-map/actions/workflows/monitor.yml)
[![GitHub Pages](https://img.shields.io/website?url=https%3A%2F%2Fiancsantana.github.io%2Faddons-map%2F&up_message=online&down_message=offline&label=Dashboard%20OLED&style=flat-square&color=a78bfa)](https://iancsantana.github.io/addons-map/)
[![Fontes Ativas](https://img.shields.io/endpoint?url=https%3A%2F%2Fiancsantana.github.io%2Faddons-map%2Fbadge.json&style=flat-square)](https://iancsantana.github.io/addons-map/)
[![Check Interval](https://img.shields.io/badge/Checagem-A%20cada%2015%20min-0b0b0e?style=flat-square&logo=githubactions&logoColor=a78bfa)](https://github.com/IancSantana/addons-map/actions)
[![Stremio Addons API](https://img.shields.io/badge/API-Stremio%20Addons%20v0-6366f1?style=flat-square)](https://stremio-addons.net)
[![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Ecossistema](https://img.shields.io/badge/Compat%C3%ADvel-Nuvio%20%7C%20Stremio-34d399?style=flat-square)](https://iancsantana.github.io/addons-map/)

**[Acessar o Painel Interativo (Carrossel OLED)](https://iancsantana.github.io/addons-map/)** • **[Guia para Iniciantes](https://iancsantana.github.io/addons-map/#tutorial)** • **[Sugerir Fonte](https://github.com/IancSantana/addons-map/issues)**

</div>

---

## Sobre o Projeto

O **Addons Map BR** é um diretório automatizado e monitor de disponibilidade projetado para a comunidade brasileira de **Nuvio** e **Stremio**. Ele verifica continuamente a saúde, a latência e a validade de `manifest.json` das principais fontes brasileiras e dos addons mais bem avaliados da comunidade global.

### Principais Recursos

- **Monitoramento Contínuo (15 min):** Verificação automática de disponibilidade HTTP, tempo de resposta (ms) e integridade do manifesto via GitHub Actions.
- **Integração Oficial com Stremio Addons API:** Sincronização automática de metadados, estrelas, ícones oficiais e filtros dedicados para conteúdos em **Português (PT-BR)**.
- **Atalho Direto de Configuração (`/configure`):** Detecção automática de addons personalizáveis, levando o usuário direto para a tela de ajuste de idioma, qualidade ou Debrid antes da instalação.
- **Instalação com 1 Clique & Guia Visual:** Suporte ao protocolo `stremio://`, cópia rápida de manifesto e tutorial passo a passo integrado na interface.

---

## Status Atual das Fontes

> **Última verificação:** `10/12/2026 às 01:29 (BRT)` | **Ativos:** `33/34` | **Latência média:** `388 ms`

| Fonte | Origem | Categoria | Status | Latência | Configuração | Manifest |
| :--- | :--- | :--- | :--- | :---: | :---: | :---: |
| **FenixFlix** | Addon Stremio | Filmes & Séries | 🟢 Online | `180 ms` | [Configurar](https://fenixflix.fenixhub.online/configure) | [JSON](https://fenixflix.fenixhub.online/manifest.json) |
| **Iracemaflix** | Addon Stremio | Filmes & Séries | 🟢 Online | `296 ms` | Direto | [JSON](https://iracemaflix-addon.eu.cc/manifest.json) |
| **Nika** | Addon Stremio | Animes & Séries | 🟢 Online | `208 ms` | [Configurar](https://b4b91c1c2864-nika.baby-beamup.club/configure) | [JSON](https://b4b91c1c2864-nika.baby-beamup.club/manifest.json) |
| **Liet Nuvio** | Repositório Nuvio | Plugins BR | 🟢 Online | `80 ms` | Direto | [JSON](https://raw.githubusercontent.com/lawlietbr/liet-nuvio/refs/heads/main/manifest.json) |
| **BeTor v3 Oficial** | Diretório Oficial | Destaque PT-BR | 🟢 Online | `420 ms` | Direto | [JSON](https://stremio-betor.onrender.com/manifest.json) |
| **Sessão Fechada** | Diretório Oficial | Destaque PT-BR | 🟢 Online | `598 ms` | Direto | [JSON](https://sessaofechada.duckdns.org/vitrine/manifest.json) |
| **LegendasBR (PT-BR & Multi-Fonte)** | Diretório Oficial | Destaque PT-BR | 🟢 Online | `236 ms` | Direto | [JSON](https://legendasbr.site/stremio/manifest.json) |
| **ZinTV BR** | Diretório Oficial | Destaque PT-BR | 🟢 Online | `762 ms` | Direto | [JSON](https://streambr.onrender.com/manifest.json) |
| **One Pace PT-BR Subs** | Diretório Oficial | Destaque PT-BR | 🟢 Online | `208 ms` | Direto | [JSON](https://3715ec511f6d-onepace-ptbr-addon.baby-beamup.club/manifest.json) |
| **Rede Canais TV** | Diretório Oficial | Destaque PT-BR | 🟢 Online | `405 ms` | Direto | [JSON](https://redecanaistv-addon-stremio.onrender.com/manifest.json) |
| **Estações de rádios - Brasil** | Diretório Oficial | Destaque PT-BR | 🟢 Online | `364 ms` | [Configurar](https://radiobr-nuvio.onrender.com/configure) | [JSON](https://radiobr-nuvio.onrender.com/manifest.json) |
| **Kick Live** | Diretório Oficial | Destaque PT-BR | 🟢 Online | `80 ms` | Direto | [JSON](https://marcosl84.github.io/stremio-kick-addon/manifest.json) |
| **CineTorrent** | Diretório Oficial | Destaque PT-BR | 🟢 Online | `213 ms` | Direto | [JSON](https://150203dd784e-cinetorrent-addon.baby-beamup.club/manifest.json) |
| **TV Portuguesa** | Diretório Oficial | Destaque PT-BR | 🟢 Online | `439 ms` | [Configurar](https://tvs-de-portugal.fly.dev/portuguesa/configure) | [JSON](https://tvs-de-portugal.fly.dev/portuguesa/manifest.json) |
| **Brazuca Torrents** | Diretório Oficial | Destaque PT-BR | 🟢 Online | `193 ms` | [Configurar](https://94c8cb9f702d-brazuca-torrents.baby-beamup.club/configure) | [JSON](https://94c8cb9f702d-brazuca-torrents.baby-beamup.club/manifest.json) |
| **Mico-Leão Dublado 🇧🇷** | Diretório Oficial | Destaque PT-BR | 🟢 Online | `220 ms` | Direto | [JSON](https://27a5b2bfe3c0-stremio-brazilian-addon.baby-beamup.club/manifest.json) |
| **PleiadesStream** | Diretório Oficial | Destaque PT-BR | 🟢 Online | `190 ms` | [Configurar](https://pleiadesstream.duckdns.org/addon/pleiades/configure) | [JSON](https://pleiadesstream.duckdns.org/addon/pleiades/manifest.json) |
| **AnimesFHD** | Diretório Oficial | Destaque PT-BR | 🟢 Online | `210 ms` | Direto | [JSON](https://animesfhd.net/stremio/manifest.json) |
| **FastCine** | Diretório Oficial | Destaque PT-BR | 🟢 Online | `218 ms` | [Configurar](https://addon.fastcine.cc/c/nbbh4zq3/configure) | [JSON](https://addon.fastcine.cc/c/nbbh4zq3/manifest.json) |
| **King Cine** | Diretório Oficial | Destaque PT-BR | 🟢 Online | `206 ms` | Direto | [JSON](https://cf2d369ae40b-ivadz-piloto.baby-beamup.club/manifest.json) |
| **VipTorrent** | Diretório Oficial | Destaque PT-BR | 🟢 Online | `1141 ms` | [Configurar](https://viptorrent.nadan.cloud/configure) | [JSON](https://viptorrent.nadan.cloud/manifest.json) |
| **Torrentio** | Diretório Oficial | Comunidade Global | 🔴 Offline | `—` | [Configurar](https://torrentio.strem.fun/configure) | [JSON](https://torrentio.strem.fun/manifest.json) |
| **Comet | ElfHosted** | Diretório Oficial | Comunidade Global | 🟢 Online | `396 ms` | [Configurar](https://comet.elfhosted.com/configure) | [JSON](https://comet.elfhosted.com/manifest.json) |
| **Streaming Catalogs** | Diretório Oficial | Comunidade Global | 🟢 Online | `215 ms` | [Configurar](https://7a82163c306e-stremio-netflix-catalog-addon.baby-beamup.club/configure) | [JSON](https://7a82163c306e-stremio-netflix-catalog-addon.baby-beamup.club/manifest.json) |
| **MediaFusion | ElfHosted** | Diretório Oficial | Comunidade Global | 🟢 Online | `1172 ms` | [Configurar](https://mediafusion.elfhosted.com/configure) | [JSON](https://mediafusion.elfhosted.com/manifest.json) |
| **LAT-ADD** | Diretório Oficial | Comunidade Global | 🟢 Online | `889 ms` | [Configurar](https://lat-add.lzid.me/configure) | [JSON](https://lat-add.lzid.me/manifest.json) |
| **AIOStreams | ElfHosted** | Diretório Oficial | Comunidade Global | 🟢 Online | `925 ms` | [Configurar](https://aiostreams.elfhosted.com/stremio/configure) | [JSON](https://aiostreams.elfhosted.com/stremio/manifest.json) |
| **FrostStream** | Diretório Oficial | Destaque PT-BR | 🟢 Online | `421 ms` | Direto | [JSON](https://froststream.cc/manifest.json) |
| **NoTorrent** | Diretório Oficial | Comunidade Global | 🟢 Online | `218 ms` | Direto | [JSON](https://addon.notorrent2.workers.dev/manifest.json) |
| **The Movie Database Addon** | Diretório Oficial | Comunidade Global | 🟢 Online | `230 ms` | [Configurar](https://94c8cb9f702d-tmdb-addon.baby-beamup.club/configure) | [JSON](https://94c8cb9f702d-tmdb-addon.baby-beamup.club/manifest.json) |
| **TOP Streaming** | Diretório Oficial | Comunidade Global | 🟢 Online | `635 ms` | [Configurar](https://top-streaming.stream/configure) | [JSON](https://top-streaming.stream/manifest.json) |
| **opensubtitles PRO** | Diretório Oficial | Comunidade Global | 🟢 Online | `211 ms` | [Configurar](https://opensubtitlesv3-pro.dexter21767.com/configure) | [JSON](https://opensubtitlesv3-pro.dexter21767.com/manifest.json) |
| **stremio-addons.net** | Diretório Oficial | Comunidade Global | 🟢 Online | `244 ms` | Direto | [JSON](https://stremio-addons.net/api/manifest.json) |
| **TorrentsDB** | Diretório Oficial | Comunidade Global | 🟢 Online | `374 ms` | [Configurar](https://torrentsdb.com/configure) | [JSON](https://torrentsdb.com/manifest.json) |

---

## Como Contribuir com Novas Fontes

1. Faça um **Fork** deste repositório.
2. Adicione o novo addon ou repositório no arquivo [`data/sources.json`](data/sources.json) seguindo o padrão abaixo:

```json
{
  "id": "nome-do-addon",
  "name": "Nome do Addon",
  "type": "Addon Stremio",
  "category": "Destaque PT-BR",
  "url": "[https://exemplo.com/manifest.json](https://exemplo.com/manifest.json)",
  "description": "Breve descrição da fonte em português."
}
```

3. Abra um **Pull Request** — assim que aprovado, o monitor passará a rastrear e exibir a fonte automaticamente no painel.

---

## Créditos & Arquitetura

- **Diretório Comunitário:** Dados e metadados públicos fornecidos pela API oficial do [Stremio Addons](https://stremio-addons.net).
- **Automação & Hospedagem:** 100% *serverless* utilizando **Python 3.12**, **GitHub Actions** e **GitHub Pages**.
