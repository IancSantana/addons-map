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
STREMIO_ADDONS_API = "https://stremio-addons.net/api/addons?page=1&sort=votes"

FALLBACK_LOGOS = {
    "fenixflix": "https://fenixflix.fenixhub.online/logo.png",
    "iracemaflix": "https://iracemaflix-addon.eu.cc/logo.png",
    "nika": "https://b4b91c1c2864-nika.baby-beamup.club/logo.png",
    "liet-nuvio": "https://raw.githubusercontent.com/lawlietbr/liet-nuvio/main/icon.png",
}


def fetch_json(url: str, timeout: int = 15):
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AddonsMapBR/2.0",
            "Accept": "application/json",
        },
    )
    start = time.perf_counter()
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        elapsed_ms = round((time.perf_counter() - start) * 1000)
        body = resp.read().decode("utf-8", errors="replace")
        return json.loads(body), elapsed_ms, resp.status


def fetch_directory_addons(limit: int = 12) -> list[dict]:
    try:
        payload, _, _ = fetch_json(STREMIO_ADDONS_API, timeout=15)
        raw_items = payload.get("addons") or payload.get("data") or (payload if isinstance(payload, list) else [])
        imported = []
        for item in raw_items:
            manifest = item.get("manifest") if isinstance(item.get("manifest"), dict) else {}
            manifest_url = item.get("manifestUrl") or item.get("transportUrl") or item.get("url") or ""
            if not manifest_url or not manifest_url.startswith("http"):
                continue

            name = item.get("name") or manifest.get("name") or "Addon Stremio"
            desc = item.get("description") or manifest.get("description") or "Addon da comunidade Stremio & Nuvio."
            logo = item.get("logo") or item.get("icon") or manifest.get("logo") or ""
            labels = item.get("labels") or []
            votes = item.get("votes") or item.get("score") or 0

            category = "Comunidade Global"
            if any(k in (name + " " + desc).lower() for k in ["brasil", "pt-br", "portugu", "dublado", "legendas", "opensubtitles"]):
                category = "Destaque PT-BR"

            imported.append({
                "id": str(item.get("id") or manifest.get("id") or name.lower().replace(" ", "-")),
                "name": name.strip(),
                "type": "Diretório Oficial",
                "category": category,
                "url": manifest_url.strip(),
                "logo": logo.strip() if isinstance(logo, str) else "",
                "votes": votes,
                "verified": "verified" in [str(l).lower() for l in labels],
                "description": desc.strip()[:140] + ("..." if len(desc.strip()) > 140 else ""),
            })
            if len(imported) >= limit:
                break
        return imported
    except Exception:
        return []


def check_source(source: dict) -> dict:
    url = source["url"]
    fallback_logo = source.get("logo") or FALLBACK_LOGOS.get(source.get("id", ""), "")
    try:
        data, elapsed_ms, http_code = fetch_json(url, timeout=15)
        is_valid = isinstance(data, dict) and ("id" in data or "providers" in data or "name" in data)
        manifest_logo = data.get("logo") or data.get("icon") or ""
        final_logo = manifest_logo if isinstance(manifest_logo, str) and manifest_logo.startswith("http") else fallback_logo

        if not is_valid:
            return {
                **source,
                "logo": final_logo,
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
        "# Addons Map BR — Radar & Diretório (Nuvio / Stremio)",
        "",
        "Monitoramento automatizado a cada 6 horas via GitHub Actions integrado à API do `stremio-addons.net`.",
        "",
        f"**Última verificação:** `{updated_at}`",
        "",
        "| Fonte | Origem | Categoria | Status | Latência | Versão |",
        "| :--- | :--- | :--- | :--- | :---: | :---: |",
    ]
    for item in results:
        badge = badge_map.get(item["status"], "⚪ Desconhecido")
        latency = f"{item['latency_ms']} ms" if item["status"] != "offline" else "—"
        lines.append(
            f"| **{item['name']}** | {item['type']} | {item['category']} | {badge} | `{latency}` | `{item['version']}` |"
        )
    lines.append("")
    README_FILE.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    curated_sources = json.loads(SOURCES_FILE.read_text(encoding="utf-8"))
    directory_sources = fetch_directory_addons(limit=10)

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
