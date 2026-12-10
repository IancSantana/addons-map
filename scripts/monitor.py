import json
import time
import urllib.request
import urllib.error
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES_FILE = ROOT / "data" / "sources.json"
STATUS_FILE = ROOT / "docs" / "status.json"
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
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AddonsMapBR/3.0",
            "Accept": "application/json",
        },
    )
    start = time.perf_counter()
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        elapsed_ms = round((time.perf_counter() - start) * 1000)
        body = resp.read().decode("utf-8", errors="replace")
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


def update_readme(results: list[dict], updated_at: str) -> None:
    badge_map = {
        "online": "🟢 Online",
        "slow": "🟡 Lento",
        "degraded": "🟠 Instável",
        "offline": "🔴 Offline",
    }
    lines = [
        "# Addons Map BR — Radar, Catálogo & Guia (Nuvio / Stremio)",
        "",
        "Monitoramento automatizado a cada 6 horas via GitHub Actions integrado à API oficial do [Stremio Addons](https://stremio-addons.net).",
        "",
        f"**Última verificação:** `{updated_at}`",
        "",
        "| Fonte | Origem | Categoria | Status | Latência | Configurável |",
        "| :--- | :--- | :--- | :--- | :---: | :---: |",
    ]
    for item in results:
        badge = badge_map.get(item["status"], "⚪ Desconhecido")
        latency = f"{item['latency_ms']} ms" if item["status"] != "offline" else "—"
        cfg = "Sim" if item.get("configure_url") else "Direto"
        lines.append(
            f"| **{item['name']}** | {item['type']} | {item['category']} | {badge} | `{latency}` | {cfg} |"
        )
    lines.append("")
    README_FILE.write_text("\n".join(lines), encoding="utf-8")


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

    payload = {
        "updated_at": now_str,
        "summary": {
            "total": len(results),
            "online": sum(1 for r in results if r["status"] in ("online", "slow")),
            "offline": sum(1 for r in results if r["status"] == "offline"),
        },
        "sources": results,
    }
    STATUS_FILE.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    update_readme(results, now_str)


if __name__ == "__main__":
    main()
