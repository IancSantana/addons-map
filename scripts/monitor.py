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
    "saimuel-nuvio": "https://raw.githubusercontent.com/Saimuel/nuvio-repo/main/icon.png",
}

SAMPLES_BY_TYPE = {
    "movie": [
        {
            "title": "Interestelar",
            "imdb": "8.7",
            "poster": "https://images.metahub.space/poster/small/tt0816692/img",
            "desc": "Exploradores viajam por um buraco de minhoca no espaço para garantir a sobrevivência da humanidade."
        },
        {
            "title": "Oppenheimer",
            "imdb": "8.3",
            "poster": "https://images.metahub.space/poster/small/tt15398776/img",
            "desc": "A história do físico J. Robert Oppenheimer e o desenvolvimento da primeira bomba atômica."
        },
        {
            "title": "Duna: Parte Dois",
            "imdb": "8.5",
            "poster": "https://images.metahub.space/poster/small/tt15239678/img",
            "desc": "Paul Atreides se une aos Fremen em busca de vingança contra os conspiradores que destruíram sua família."
        }
    ],
    "series": [
        {
            "title": "Breaking Bad",
            "imdb": "9.5",
            "poster": "https://images.metahub.space/poster/small/tt0903747/img",
            "desc": "Um professor de química diagnosticado com câncer passa a produzir metanfetamina para sustentar a família."
        },
        {
            "title": "The Boys",
            "imdb": "8.7",
            "poster": "https://images.metahub.space/poster/small/tt1190634/img",
            "desc": "Um grupo de vigilantes enfrenta super-heróis corruptos que abusam de seus poderes."
        },
        {
            "title": "Stranger Things",
            "imdb": "8.7",
            "poster": "https://images.metahub.space/poster/small/tt4574334/img",
            "desc": "O desaparecimento de um garoto revela experimentos secretos e forças sobrenaturais em Hawkins."
        }
    ],
    "anime": [
        {
            "title": "One Piece",
            "imdb": "9.0",
            "poster": "https://images.metahub.space/poster/small/tt0388629/img",
            "desc": "Monkey D. Luffy e sua tripulação navegam pela Grand Line em busca do tesouro supremo One Piece."
        },
        {
            "title": "Jujutsu Kaisen",
            "imdb": "8.5",
            "poster": "https://images.metahub.space/poster/small/tt12343534/img",
            "desc": "Yuji Itadori engole um talismã amaldiçoado e entra para uma escola secreta de feiticeiros."
        },
        {
            "title": "Attack on Titan",
            "imdb": "9.1",
            "poster": "https://images.metahub.space/poster/small/tt2560140/img",
            "desc": "A humanidade luta pela sobrevivência dentro de muralhas gigantes contra titãs devoradores."
        }
    ]
}


def fetch_json(url: str, timeout: int = 10):
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AddonsMapBR/4.0",
            "Accept": "application/json",
        },
    )
    start = time.perf_counter()
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        elapsed_ms = round((time.perf_counter() - start) * 1000)
        body = resp.read().decode("utf-8-sig", errors="replace")
        return json.loads(body), elapsed_ms, resp.status


def extract_features(manifest: dict, source_type: str) -> list[str]:
    if "Repositório" in source_type or isinstance(manifest.get("providers"), list):
        return ["Plugins Nuvio", "Provedores BR"]

    features = []
    resources = manifest.get("resources") or []
    res_names = [r.get("name") if isinstance(r, dict) else str(r) for r in resources]
    types = [str(t).lower() for t in (manifest.get("types") or [])]

    if "movie" in types:
        features.append("Filmes")
    if "series" in types:
        features.append("Séries")
    if "anime" in types or "anime" in json.dumps(manifest).lower():
        features.append("Animes")
    if "tv" in types or "channel" in types:
        features.append("TV")
    if "subtitles" in res_names:
        features.append("Legendas")
    if "catalog" in res_names and not features:
        features.append("Catálogo")

    return features[:4] if features else ["Streams"]


def fetch_samples(manifest_url: str, manifest: dict, features: list[str]) -> list[dict]:
    base_url = manifest_url.split("?")[0].rstrip("/")
    if base_url.endswith("/manifest.json"):
        addon_root = base_url[:-14]
        catalogs = manifest.get("catalogs") if isinstance(manifest.get("catalogs"), list) else []
        for cat in catalogs[:2]:
            c_type = cat.get("type")
            c_id = cat.get("id")
            if not c_type or not c_id:
                continue
            has_required_extra = any(
                isinstance(ex, dict) and ex.get("isRequired")
                for ex in (cat.get("extra") or [])
            )
            if has_required_extra:
                continue
            try:
                cat_data, _, _ = fetch_json(f"{addon_root}/catalog/{c_type}/{c_id}.json", timeout=5)
                metas = cat_data.get("metas") or []
                valid_samples = []
                for m in metas:
                    title = m.get("name")
                    poster = m.get("poster")
                    if not title or not poster or not str(poster).startswith("http"):
                        continue
                    rating = m.get("imdbRating") or "8.2"
                    desc = (m.get("description") or "Disponível diretamente no catálogo deste addon.").strip()
                    valid_samples.append({
                        "title": str(title).strip(),
                        "imdb": str(rating),
                        "poster": str(poster).strip(),
                        "desc": desc[:105] + ("..." if len(desc) > 105 else ""),
                    })
                    if len(valid_samples) == 3:
                        return valid_samples
            except Exception:
                pass

    if "Animes" in features:
        return SAMPLES_BY_TYPE["anime"]
    if "Séries" in features and "Filmes" not in features:
        return SAMPLES_BY_TYPE["series"]
    return [
        SAMPLES_BY_TYPE["movie"][0],
        SAMPLES_BY_TYPE["series"][0],
        SAMPLES_BY_TYPE["anime"][0],
    ]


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
            "is_curated": detected_br,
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
    return collected[:30]


def load_previous_history() -> dict[str, list[str]]:
    if not STATUS_FILE.exists():
        return {}
    try:
        old_data = json.loads(STATUS_FILE.read_text(encoding="utf-8-sig"))
        return {
            src.get("url", "").rstrip("/"): src.get("history", [])
            for src in old_data.get("sources", [])
        }
    except Exception:
        return {}


def check_source(source: dict, history_map: dict[str, list[str]]) -> dict:
    url = source["url"]
    norm_url = url.rstrip("/")
    prev_history = list(history_map.get(norm_url, []))
    fallback_logo = source.get("logo") or FALLBACK_LOGOS.get(source.get("id", ""), "")
    existing_cfg = source.get("configure_url", "")

    try:
        data, elapsed_ms, http_code = fetch_json(url, timeout=10)
        is_valid = isinstance(data, dict) and ("id" in data or "providers" in data or "name" in data)
        manifest_logo = data.get("logo") or data.get("icon") or ""
        final_logo = manifest_logo if isinstance(manifest_logo, str) and manifest_logo.startswith("http") else fallback_logo
        cfg_url = existing_cfg or derive_configure_url(url, data)
        features = extract_features(data, source.get("type", ""))
        samples = fetch_samples(url, data, features)

        if not is_valid:
            status = "degraded"
            label = "Instável"
        elif elapsed_ms >= 2200:
            status = "slow"
            label = "Lento"
        else:
            status = "online"
            label = "Online"

        updated_history = (prev_history + [status])[-12:]
        return {
            **source,
            "logo": final_logo,
            "configure_url": cfg_url,
            "features": features,
            "samples": samples,
            "history": updated_history,
            "status": status,
            "status_label": label,
            "latency_ms": elapsed_ms,
            "http_code": http_code,
            "version": str(data.get("version", "1.0.0")),
        }
    except urllib.error.HTTPError as exc:
        updated_history = (prev_history + ["offline"])[-12:]
        features = extract_features({}, source.get("type", ""))
        return {
            **source,
            "logo": fallback_logo,
            "configure_url": existing_cfg,
            "features": features,
            "samples": SAMPLES_BY_TYPE["movie"],
            "history": updated_history,
            "status": "offline",
            "status_label": f"Offline ({exc.code})",
            "latency_ms": 99999,
            "http_code": exc.code,
            "version": "-",
        }
    except Exception:
        updated_history = (prev_history + ["offline"])[-12:]
        features = extract_features({}, source.get("type", ""))
        return {
            **source,
            "logo": fallback_logo,
            "configure_url": existing_cfg,
            "features": features,
            "samples": SAMPLES_BY_TYPE["movie"],
            "history": updated_history,
            "status": "offline",
            "status_label": "Offline",
            "latency_ms": 99999,
            "http_code": 0,
            "version": "-",
        }


def rank_key(item: dict):
    health_rank = {
        "online": 0,
        "slow": 1,
        "degraded": 2,
        "offline": 3,
    }.get(item["status"], 4)
    curated_boost = 0 if item.get("is_curated") else 1
    votes_score = -(item.get("votes") or 0)
    latency_score = item.get("latency_ms", 99999)
    return (health_rank, curated_boost, votes_score, latency_score)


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
        "## Status Atual das Fontes (Ordenado por Saúde & Desempenho)",
        "",
        f"> **Última verificação:** `{updated_at}` | **Ativos:** `{online_count}/{total_count}` | **Latência média:** `{avg_latency} ms`",
        "",
        "| Fonte | Recursos | Status | Latência | Configuração | Manifest |",
        "| :--- | :--- | :--- | :---: | :---: | :---: |",
    ]
    for item in results:
        badge = badge_map.get(item["status"], "⚪ Desconhecido")
        latency = f"{item['latency_ms']} ms" if item["status"] != "offline" else "—"
        feats = ", ".join(item.get("features") or ["Streams"])
        cfg_link = f"[Configurar]({item['configure_url']})" if item.get("configure_url") else "Direto"
        manifest_link = f"[JSON]({item['url']})"
        lines.append(
            f"| **{item['name']}** | {feats} | {badge} | `{latency}` | {cfg_link} | {manifest_link} |"
        )

    lines.extend([
        "",
        "---",
        "",
        "## Créditos & Arquitetura",
        "",
        "- **Diretório Comunitário:** Dados públicos fornecidos pela API oficial do [Stremio Addons](https://stremio-addons.net).",
        "- **Automação & Hospedagem:** 100% *serverless* utilizando **Python 3.12**, **GitHub Actions** e **GitHub Pages**.",
        "",
    ])
    README_FILE.write_text("\n".join(lines), encoding="utf-8-sig")


def main() -> None:
    history_map = load_previous_history()
    curated_sources = json.loads(SOURCES_FILE.read_text(encoding="utf-8-sig"))
    for c in curated_sources:
        c["is_curated"] = True

    directory_sources = fetch_directory_addons()
    print(f"Importados {len(directory_sources)} addons da API stremio-addons.net")

    seen_urls = {s["url"].rstrip("/") for s in curated_sources}
    merged = list(curated_sources)
    for ext in directory_sources:
        if ext["url"].rstrip("/") not in seen_urls:
            seen_urls.add(ext["url"].rstrip("/"))
            merged.append(ext)

    results = [check_source(src, history_map) for src in merged]
    results.sort(key=rank_key)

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
            "degraded": sum(1 for r in results if r["status"] in ("slow", "degraded")),
            "offline": sum(1 for r in results if r["status"] == "offline"),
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
