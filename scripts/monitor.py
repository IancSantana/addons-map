import json
import time
import urllib.request
import urllib.error
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES_FILE = ROOT / "data" / "sources.json"
STATUS_FILE = ROOT / "docs" / "status.json"
BADGE_FILE = ROOT / "docs" / "badge.json"
README_FILE = ROOT / "README.md"

BRT = timezone(timedelta(hours=-3))
API_BASE = "https://stremio-addons.net/api/v0/addons"

FALLBACK_LOGOS = {
    "fenixflix": "https://fenixflix.fenixhub.online/logo.png",
    "iracemaflix": "https://iracemaflix-addon.eu.cc/logo.png",
    "nika": "https://b4b91c1c2864-nika.baby-beamup.club/logo.png",
    "liet-nuvio": "https://raw.githubusercontent.com/lawlietbr/liet-nuvio/main/icon.png",
}


def fetch_json(url: str, timeout: int = 12):
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AddonsMapBR/3.1",
            "Accept": "application/json",
        },
    )
    start = time.perf_counter()
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        elapsed_ms = round((time.perf_counter() - start) * 1000)
        body = resp.read().decode("utf-8-sig", errors="replace")
        return json.loads(body), elapsed_ms, resp.status


def derive_configure_url(manifest_url: str, manifest: dict, api_item: dict | None = None) -> str:
    if api_item and isinstance(api_item.get("configureUrl"), str) and api_item["configureUrl"].startswith("http"):
        return api_item["configureUrl"].strip()

    hints = manifest.get("behaviorHints") if isinstance(manifest.get("behaviorHints"), dict) else {}
    is_configurable = bool(hints.get("configurable"))
    clean_url = manifest_url.split("?")[0].rstrip("/")

    if is_configurable and clean_url.endswith("/manifest.json"):
        return clean_url[:-14] + "/configure"
    return ""


def parse_api_items(raw_items: list, is_br: bool = False) -> list[dict]:
    parsed = []
    for item in raw_items:
        if item.get("nsfw") is True:
            continue
        manifest = item.get("manifest") if isinstance(item.get("manifest"), dict) else {}
        manifest_url = item.get("manifestUrl") or ""
        if not manifest_url or not manifest_url.startswith("http"):
            continue

        name = manifest.get("name") or item.get("slug") or "Addon Stremio"
        desc = manifest.get("description") or "Addon da comunidade Stremio & Nuvio."
        logo = manifest.get("logo") or manifest.get("icon") or ""
        stars = item.get("stars") or 0
        configure_url = derive_configure_url(manifest_url, manifest, item)

        br_keywords = [
            "brasil", "brazil", "pt-br", "portugu", "dublado",
            "brazuca", "froststream", "kydra", "bxstreams", "legendas"
        ]
        detected_br = is_br or any(k in (name + " " + desc).lower() for k in br_keywords)

        parsed.append({
            "id": str(item.get("uuid") or manifest.get("id") or item.get("slug") or name.lower()),
            "name": name.strip(),
            "type": "Diretório Oficial",
            "category": "Destaque PT-BR" if detected_br else "Comunidade Global",
            "url": manifest_url.strip(),
            "configure_url": configure_url,
            "logo": logo.strip() if isinstance(logo, str) else "",
            "votes": stars,
            "description": desc.strip()[:145] + ("..." if len(desc.strip()) > 145 else ""),
        })
    return parsed


def fetch_directory_addons() -> list[dict]:
    collected = []
    seen = set()
    endpoints = [
        (f"{API_BASE}?search=brasil&nsfw=exclude&limit=12&sort_by=stars&order=desc", True),
        (f"{API_BASE}?search=portugues&nsfw=exclude&limit=12&sort_by=stars&order=desc", True),
        (f"{API_BASE}?search=dublado&nsfw=exclude&limit=10&sort_by=stars&order=desc", True),
        (f"{API_BASE}?nsfw=exclude&limit=24&sort_by=stars&order=desc", False),
    ]
    for endpoint, is_br in endpoints:
        try:
            payload, _, _ = fetch_json(endpoint, timeout=15)
            rows = payload.get("addons") or payload.get("data") or []
            for entry in parse_api_items(rows, is_br=is_br):
                norm = entry["url"].rstrip("/")
                if norm not in seen:
                    seen.add(norm)
                    collected.append(entry)
        except Exception as err:
            print(f"[Aviso API] Falha em {endpoint}: {err}")
    return collected[:32]


def check_source(source: dict) -> dict:
    url = source["url"]
    fallback_logo = source.get("logo") or FALLBACK_LOGOS.get(source.get("id", ""), "")
    existing_cfg = source.get("configure_url", "")
    try:
        data, elapsed_ms, http_code = fetch_json(url, timeout=10)
        is_valid = isinstance(data, dict) and ("id" in data or "providers" in data or "name" in data)
        manifest_logo = data.get("logo") or data.get("icon") or ""
        final_logo = manifest_logo if isinstance(manifest_logo, str) and manifest_logo.startswith("http") else fallback_logo
        cfg_url = existing_cfg or derive_configure_url(url, data)

        if not is_valid:
            return {
                **source,
                "logo": final_logo,
                "configure_url": cfg_url,
                "status": "degraded",
                "status_label": "JSON Inválido",
                "latency_ms": elapsed_ms,
                "http_code": http_code,
                "version": "-",
            }

        status = "online" if elapsed_ms < 2500 else "slow"
        label = "Online" if status == "online" else "Lento"
        return {
            **source,
            "logo": final_logo,
            "configure_url": cfg_url,
            "status": status,
            "status_label": label,
            "latency_ms": elapsed_ms,
            "http_code": http_code,
            "version": str(data.get("version", "1.0.0")),
        }
    except urllib.error.HTTPError as exc:
        return {
            **source,
            "logo": fallback_logo,
            "configure_url": existing_cfg,
            "status": "offline",
            "status_label": f"HTTP {exc.code}",
            "latency_ms": 0,
            "http_code": exc.code,
            "version": "-",
        }
    except Exception:
        return {
            **source,
            "logo": fallback_logo,
            "configure_url": existing_cfg,
            "status": "offline",
            "status_label": "Offline",
            "latency_ms": 0,
            "http_code": 0,
            "version": "-",
        }


def update_readme(results: list[dict], updated_at: str, online_count: int, total_count: int, avg_latency: int) -> None:
    badge_map = {
        "online": "🟢 Online",
        "slow": "🟡 Lento",
        "degraded": "🟠 Instável",
        "offline": "🔴 Offline",
    }
    lines = [
        "<div align=\"center\">",
        "",
        "# Addons Map BR",
        "### Radar em Tempo Real, Catálogo Brasileiro & Guia de Instalação para Nuvio e Stremio",
        "",
        "[![Radar Monitor](https://github.com/IancSantana/addons-map/actions/workflows/monitor.yml/badge.svg)](https://github.com/IancSantana/addons-map/actions/workflows/monitor.yml)",
        "[![GitHub Pages](https://img.shields.io/website?url=https%3A%2F%2Fiancsantana.github.io%2Faddons-map%2F&up_message=online&down_message=offline&label=Dashboard%20OLED&style=flat-square&color=a78bfa)](https://iancsantana.github.io/addons-map/)",
        "[![Fontes Ativas](https://img.shields.io/endpoint?url=https%3A%2F%2Fiancsantana.github.io%2Faddons-map%2Fbadge.json&style=flat-square)](https://iancsantana.github.io/addons-map/)",
        "[![Check Interval](https://img.shields.io/badge/Checagem-A%20cada%2015%20min-0b0b0e?style=flat-square&logo=githubactions&logoColor=a78bfa)](https://github.com/IancSantana/addons-map/actions)",
        "[![Stremio Addons API](https://img.shields.io/badge/API-Stremio%20Addons%20v0-6366f1?style=flat-square)](https://stremio-addons.net)",
        "[![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)",
        "[![Ecossistema](https://img.shields.io/badge/Compat%C3%ADvel-Nuvio%20%7C%20Stremio-34d399?style=flat-square)](https://iancsantana.github.io/addons-map/)",
        "",
        "**[Acessar o Painel Interativo (Carrossel OLED)](https://iancsantana.github.io/addons-map/)** • **[Guia para Iniciantes](https://iancsantana.github.io/addons-map/#tutorial)** • **[Sugerir Fonte](https://github.com/IancSantana/addons-map/issues)**",
        "",
        "</div>",
        "",
        "---",
        "",
        "## Sobre o Projeto",
        "",
        "O **Addons Map BR** é um diretório automatizado e monitor de disponibilidade projetado para a comunidade brasileira de **Nuvio** e **Stremio**. Ele verifica continuamente a saúde, a latência e a validade de `manifest.json` das principais fontes brasileiras e dos addons mais bem avaliados da comunidade global.",
        "",
        "### Principais Recursos",
        "",
        "- **Monitoramento Contínuo (15 min):** Verificação automática de disponibilidade HTTP, tempo de resposta (ms) e integridade do manifesto via GitHub Actions.",
        "- **Integração Oficial com Stremio Addons API:** Sincronização automática de metadados, estrelas, ícones oficiais e filtros dedicados para conteúdos em **Português (PT-BR)**.",
        "- **Atalho Direto de Configuração (`/configure`):** Detecção automática de addons personalizáveis, levando o usuário direto para a tela de ajuste de idioma, qualidade ou Debrid antes da instalação.",
        "- **Instalação com 1 Clique & Guia Visual:** Suporte ao protocolo `stremio://`, cópia rápida de manifesto e tutorial passo a passo integrado na interface.",
        "",
        "---",
        "",
        "## Status Atual das Fontes",
        "",
        f"> **Última verificação:** `{updated_at}` | **Ativos:** `{online_count}/{total_count}` | **Latência média:** `{avg_latency} ms`",
        "",
        "| Fonte | Origem | Categoria | Status | Latência | Configuração | Manifest |",
        "| :--- | :--- | :--- | :--- | :---: | :---: | :---: |",
    ]
    for item in results:
        badge = badge_map.get(item["status"], "⚪ Desconhecido")
        latency = f"{item['latency_ms']} ms" if item["status"] != "offline" else "—"
        cfg_link = f"[Configurar]({item['configure_url']})" if item.get("configure_url") else "Direto"
        manifest_link = f"[JSON]({item['url']})"
        lines.append(
            f"| **{item['name']}** | {item['type']} | {item['category']} | {badge} | `{latency}` | {cfg_link} | {manifest_link} |"
        )

    lines.extend([
        "",
        "---",
        "",
        "## Como Contribuir com Novas Fontes",
        "",
        "1. Faça um **Fork** deste repositório.",
        "2. Adicione o novo addon ou repositório no arquivo [`data/sources.json`](data/sources.json) seguindo o padrão abaixo:",
        "",
        "```json",
        "{",
        "  \"id\": \"nome-do-addon\",",
        "  \"name\": \"Nome do Addon\",",
        "  \"type\": \"Addon Stremio\",",
        "  \"category\": \"Destaque PT-BR\",",
        "  \"url\": \"[https://exemplo.com/manifest.json](https://exemplo.com/manifest.json)\",",
        "  \"description\": \"Breve descrição da fonte em português.\"",
        "}",
        "```",
        "",
        "3. Abra um **Pull Request** — assim que aprovado, o monitor passará a rastrear e exibir a fonte automaticamente no painel.",
        "",
        "---",
        "",
        "## Créditos & Arquitetura",
        "",
        "- **Diretório Comunitário:** Dados e metadados públicos fornecidos pela API oficial do [Stremio Addons](https://stremio-addons.net).",
        "- **Automação & Hospedagem:** 100% *serverless* utilizando **Python 3.12**, **GitHub Actions** e **GitHub Pages**.",
        "",
    ])
    README_FILE.write_text("\n".join(lines), encoding="utf-8-sig")


def main() -> None:
    curated_sources = json.loads(SOURCES_FILE.read_text(encoding="utf-8-sig"))
    directory_sources = fetch_directory_addons()
    print(f"Importados {len(directory_sources)} addons da API stremio-addons.net")

    seen_urls = {s["url"].rstrip("/") for s in curated_sources}
    merged = list(curated_sources)
    for ext in directory_sources:
        if ext["url"].rstrip("/") not in seen_urls:
            seen_urls.add(ext["url"].rstrip("/"))
            merged.append(ext)

    results = [check_source(src) for src in merged]
    now_str = datetime.now(BRT).strftime("%d/%m/%Y às %H:%M (BRT)")

    online_items = [r for r in results if r["status"] in ("online", "slow")]
    online_count = len(online_items)
    total_count = len(results)
    avg_latency = round(sum(r["latency_ms"] for r in online_items) / online_count) if online_count else 0

    payload = {
        "updated_at": now_str,
        "summary": {
            "total": total_count,
            "online": online_count,
            "offline": total_count - online_count,
            "avg_latency_ms": avg_latency,
        },
        "sources": results,
    }
    STATUS_FILE.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8-sig")

    badge_payload = {
        "schemaVersion": 1,
        "label": "Fontes Online",
        "message": f"{online_count}/{total_count} ({avg_latency} ms)",
        "color": "34d399" if online_count > 0 else "f87171",
    }
    BADGE_FILE.write_text(json.dumps(badge_payload, indent=2, ensure_ascii=False), encoding="utf-8-sig")

    update_readme(results, now_str, online_count, total_count, avg_latency)


if __name__ == "__main__":
    main()
