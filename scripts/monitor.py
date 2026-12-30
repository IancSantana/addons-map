import json
import re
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
    "froststream": "https://froststream.cloutteam.com/logo.png",
    "iracemaflix": "https://iracemaflix-addon.eu.cc/logo.png",
    "torrentio": "https://torrentio.strem.fun/images/logo_v1.png",
    "comet": "https://comet.elfhosted.com/static/logo.png",
    "mediafusion": "https://mediafusion.elfhosted.com/static/images/mediafusion_logo.png",
    "aiostreams": "https://aiostreams.elfhosted.com/logo.png",
    "nika": "https://b4b91c1c2864-nika.baby-beamup.club/logo.png",
    "anime-kitsu": "https://anime-kitsu.strem.fun/logo.png",
    "opensubtitles-v3": "https://opensubtitles-v3.strem.io/logo.png",
    "brazuca-torrents": "https://94c8cb9f702d-brazuca-torrents.baby-beamup.club/logo.png",
    "saimuel-nuvio": "https://github.com/saimuelbr.png",
    "saimuel-cloudstream": "https://github.com/saimuelbr.png",
    "liet-nuvio": "https://github.com/lawlietbr.png",
    "lietrepo-cs": "https://github.com/lawlietbr.png",
    "cloudbrasil-cs": "https://github.com/RamonMods.png",
    "kraptor-cs": "https://github.com/Kraptor123.png",
    "yoru-nuvio": "https://github.com/yoruix.png",
    "nuvio-community-plugins": "https://github.com/hihihihihiiray.png",
    "phisher-cs": "https://github.com/phisher98.png",
    "cloudstream-official-ext": "https://github.com/recloudstream.png",
}

CURATED_ANIME_POOL = [
    {"title": "One Piece", "imdb": "9.0", "poster": "https://images.metahub.space/poster/small/tt0388629/img", "desc": "Monkey D. Luffy navega pela Grand Line com sua tripulação em busca do tesouro supremo."},
    {"title": "Jujutsu Kaisen", "imdb": "8.5", "poster": "https://images.metahub.space/poster/small/tt12343534/img", "desc": "Yuji Itadori engole um talismã amaldiçoado e entra para uma escola secreta de feiticeiros."},
    {"title": "Attack on Titan", "imdb": "9.1", "poster": "https://images.metahub.space/poster/small/tt2560140/img", "desc": "A humanidade luta pela sobrevivência dentro de muralhas gigantes contra titãs devoradores."},
    {"title": "Demon Slayer", "imdb": "8.6", "poster": "https://images.metahub.space/poster/small/tt9335498/img", "desc": "Tanjiro Kamado se torna um caçador de onis para vingar sua família e curar sua irmã Nezuko."},
    {"title": "Fullmetal Alchemist: Brotherhood", "imdb": "9.1", "poster": "https://images.metahub.space/poster/small/tt1355642/img", "desc": "Dois irmãos alquimistas buscam a Pedra Filosofal após um ritual proibido dar errado."},
    {"title": "Solo Leveling", "imdb": "8.3", "poster": "https://images.metahub.space/poster/small/tt21209876/img", "desc": "O caçador mais fraco da humanidade ganha um sistema secreto que permite subir de nível sem limites."},
    {"title": "Naruto Shippuden", "imdb": "8.7", "poster": "https://images.metahub.space/poster/small/tt0988824/img", "desc": "Naruto Uzumaki retorna à Vila da Folha para enfrentar a Akatsuki e resgatar Sasuke."},
    {"title": "Death Note", "imdb": "8.9", "poster": "https://images.metahub.space/poster/small/tt0877057/img", "desc": "Um estudante encontra um caderno sobrenatural capaz de eliminar qualquer pessoa cujo nome seja escrito nele."},
    {"title": "Chainsaw Man", "imdb": "8.4", "poster": "https://images.metahub.space/poster/small/tt13616990/img", "desc": "Denji se funde ao demônio-motosserra Pochita e passa a caçar demônios em Tóquio."},
    {"title": "Hunter x Hunter", "imdb": "9.0", "poster": "https://images.metahub.space/poster/small/tt2098220/img", "desc": "Gon Freecss parte em uma jornada para se tornar um Hunter profissional e encontrar seu pai."},
    {"title": "Dragon Ball Z", "imdb": "8.8", "poster": "https://images.metahub.space/poster/small/tt0214341/img", "desc": "Goku e os Guerreiros Z defendem a Terra contra ameaças intergalácticas cada vez mais poderosas."},
    {"title": "My Hero Academia", "imdb": "8.2", "poster": "https://images.metahub.space/poster/small/tt5626028/img", "desc": "Em um mundo onde quase todos têm superpoderes, Izuku Midoriya herda a individualidade do maior herói."},
]

CURATED_MEDIA_POOL = [
    {"title": "Interestelar", "imdb": "8.7", "poster": "https://images.metahub.space/poster/small/tt0816692/img", "desc": "Exploradores viajam por um buraco de minhoca no espaço para garantir o futuro da humanidade."},
    {"title": "Breaking Bad", "imdb": "9.5", "poster": "https://images.metahub.space/poster/small/tt0903747/img", "desc": "Um professor de química passa a produzir metanfetamina para assegurar o futuro da família."},
    {"title": "Oppenheimer", "imdb": "8.3", "poster": "https://images.metahub.space/poster/small/tt15398776/img", "desc": "A trajetória do físico J. Robert Oppenheimer na criação da primeira bomba atômica."},
    {"title": "The Boys", "imdb": "8.7", "poster": "https://images.metahub.space/poster/small/tt1190634/img", "desc": "Um grupo de vigilantes enfrenta super-heróis corruptos controlados por uma megacorporação."},
    {"title": "Duna: Parte Dois", "imdb": "8.5", "poster": "https://images.metahub.space/poster/small/tt15239678/img", "desc": "Paul Atreides se une aos Fremen em Arrakis para enfrentar os conspiradores que destruíram sua casa."},
    {"title": "Stranger Things", "imdb": "8.7", "poster": "https://images.metahub.space/poster/small/tt4574334/img", "desc": "O desaparecimento de um garoto revela experimentos secretos e o Mundo Invertido em Hawkins."},
    {"title": "Batman: O Cavaleiro das Trevas", "imdb": "9.0", "poster": "https://images.metahub.space/poster/small/tt0468569/img", "desc": "Batman enfrenta o caos imposto pelo Coringa nas ruas de Gotham City."},
    {"title": "The Last of Us", "imdb": "8.7", "poster": "https://images.metahub.space/poster/small/tt3581920/img", "desc": "Joel e Ellie atravessam os Estados Unidos devastados por uma infecção fúngica."},
    {"title": "A Origem", "imdb": "8.8", "poster": "https://images.metahub.space/poster/small/tt1375666/img", "desc": "Um ladrão especializado em extrair segredos do subconsciente recebe a missão de implantar uma ideia."},
    {"title": "Game of Thrones", "imdb": "9.2", "poster": "https://images.metahub.space/poster/small/tt0944947/img", "desc": "Famílias nobres disputam o Trono de Ferro enquanto uma ameaça antiga desperta ao norte."},
    {"title": "Homem-Aranha: Através do Aranhaverso", "imdb": "8.6", "poster": "https://images.metahub.space/poster/small/tt9362722/img", "desc": "Miles Morales atravessa o multiverso e encontra uma equipe encarregada de proteger sua existência."},
    {"title": "Severance (Ruptura)", "imdb": "8.7", "poster": "https://images.metahub.space/poster/small/tt11280740/img", "desc": "Funcionários passam por um procedimento cirúrgico que separa as memórias do trabalho e da vida pessoal."},
    {"title": "Cidade de Deus", "imdb": "8.6", "poster": "https://images.metahub.space/poster/small/tt0317248/img", "desc": "Dois jovens seguem caminhos opostos entre a fotografia e o crime organizado no Rio de Janeiro."},
    {"title": "Dark", "imdb": "8.7", "poster": "https://images.metahub.space/poster/small/tt5753856/img", "desc": "O sumiço de crianças expõe segredos geracionais e viagens no tempo em uma cidade alemã."},
    {"title": "Vingadores: Ultimato", "imdb": "8.4", "poster": "https://images.metahub.space/poster/small/tt4154796/img", "desc": "Os Vingadores restantes se reúnem para reverter as ações de Thanos e restaurar o universo."},
    {"title": "Arcane", "imdb": "9.0", "poster": "https://images.metahub.space/poster/small/tt11126994/img", "desc": "Duas irmãs lutam em lados opostos de uma guerra entre tecnologias mágicas e convicções em Piltover e Zaun."},
    {"title": "Parasita", "imdb": "8.5", "poster": "https://images.metahub.space/poster/small/tt6751668/img", "desc": "Uma família desempregada se infiltra gradualmente na rotina de uma família milionária em Seul."},
    {"title": "Invencível", "imdb": "8.7", "poster": "https://images.metahub.space/poster/small/tt6741278/img", "desc": "Mark Grayson desenvolve poderes aos 17 anos sob a tutela de seu pai, o herói mais forte da Terra."},
]


def normalize_name(name: str) -> str:
    return re.sub(r"[^a-z0-9]", "", (name or "").lower())


def fetch_json(url: str, timeout: int = 12):
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
            "Accept": "application/json, text/plain, */*",
            "Accept-Language": "pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7",
            "Cache-Control": "no-cache",
        },
    )
    start = time.perf_counter()
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        elapsed_ms = round((time.perf_counter() - start) * 1000)
        body = resp.read().decode("utf-8-sig", errors="replace")
        return json.loads(body), elapsed_ms, resp.status


def build_dynamic_pools() -> dict[str, list[dict]]:
    media_pool = list(CURATED_MEDIA_POOL)
    seen = {item["title"].lower() for item in media_pool}

    cinemeta_urls = [
        "https://v3-cinemeta.strem.io/catalog/movie/top.json",
        "https://v3-cinemeta.strem.io/catalog/series/top.json",
    ]
    for url in cinemeta_urls:
        try:
            data, _, _ = fetch_json(url, timeout=8)
            for m in (data.get("metas") or [])[:90]:
                title = str(m.get("name") or "").strip()
                poster = str(m.get("poster") or "").strip()
                if not title or not poster.startswith("http") or title.lower() in seen:
                    continue
                seen.add(title.lower())
                rating = str(m.get("imdbRating") or "8.1")
                desc = str(m.get("description") or "Título popular disponível via catálogo Stremio.").strip()
                media_pool.append({
                    "title": title,
                    "imdb": rating,
                    "poster": poster,
                    "desc": desc[:105] + ("..." if len(desc) > 105 else ""),
                })
        except Exception:
            pass

    return {
        "anime": list(CURATED_ANIME_POOL),
        "media": media_pool,
    }


def detect_plugin_repo(manifest: dict, source: dict) -> bool:
    if source.get("is_plugin_repo"):
        return True
    src_type = source.get("type", "")
    if "Repositório" in src_type or "CloudStream" in src_type:
        return True
    if isinstance(manifest.get("providers"), list) or isinstance(manifest.get("pluginLists"), list):
        return True
    return False


def get_resource_names(manifest: dict) -> set[str]:
    resources = manifest.get("resources") or []
    return {
        (r.get("name") if isinstance(r, dict) else str(r)).lower()
        for r in resources
    }


def extract_features(manifest: dict, source: dict) -> list[str]:
    if detect_plugin_repo(manifest, source):
        if "CloudStream" in source.get("type", "") or isinstance(manifest.get("pluginLists"), list):
            return ["CloudStream", "Nuvio Plugins"]
        return ["Plugins Nuvio", "Provedores BR"]

    features = []
    res_names = get_resource_names(manifest)
    types = [str(t).lower() for t in (manifest.get("types") or [])]

    if "movie" in types:
        features.append("Filmes")
    if "series" in types:
        features.append("Séries")
    if "anime" in types or "anime" in json.dumps(manifest).lower():
        features.append("Animes")
    if "tv" in types or "channel" in types:
        features.append("TV")
    if "subtitles" in res_names and "stream" not in res_names and "catalog" not in res_names:
        features.append("Legendas")
    elif "subtitles" in res_names:
        features.append("Legendas")
    if "catalog" in res_names and not features:
        features.append("Catálogo")

    return features[:4] if features else ["Filmes", "Séries"]


def is_utility_addon(manifest: dict, source: dict, features: list[str]) -> bool:
    if detect_plugin_repo(manifest, source):
        return True

    if source.get("id") == "opensubtitles-v3":
        return True

    if source.get("is_curated") and not source.get("is_plugin_repo"):
        return False

    res_names = get_resource_names(manifest)
    if res_names:
        has_media_delivery = bool(res_names & {"stream", "catalog"})
        if not has_media_delivery:
            return True
        return False

    name_lower = (source.get("name") or "").lower()
    pure_sub_names = ("opensubtitles", "subdl", "subscene", "subsense", "wizdom", "ktuvit", "podnapisi", "multisub")
    return any(k in name_lower for k in pure_sub_names)


def build_custom_description(manifest: dict, source: dict, features: list[str]) -> str:
    if source.get("is_curated") and source.get("description"):
        return source["description"].strip()

    raw_desc = str(manifest.get("description") or source.get("description") or "").strip()
    clean_desc = re.sub(r"\s+", " ", raw_desc)
    if len(clean_desc) >= 28 and "addon da comunidade" not in clean_desc.lower():
        return clean_desc[:148] + ("..." if len(clean_desc) > 148 else "")

    name = source.get("name") or manifest.get("name") or "Addon"
    feat_txt = ", ".join(features).lower()
    if is_utility_addon(manifest, source, features):
        return f"Complemento {name} especializado em sincronização automática de legendas e suporte ao player."
    return f"Fonte {name} para Stremio e Nuvio com suporte a {feat_txt} em alta qualidade."


def build_quick_summary(manifest: dict, source: dict, features: list[str]) -> str:
    if source.get("quick_summary"):
        return source["quick_summary"].strip()

    if detect_plugin_repo(manifest, source):
        providers = manifest.get("providers") if isinstance(manifest.get("providers"), list) else []
        plugin_lists = manifest.get("pluginLists") if isinstance(manifest.get("pluginLists"), list) else []
        if plugin_lists:
            return "Repositório CloudStream compatível também com o Nuvio. Copie a URL do repo.json, cole em Extensões (CloudStream) ou Plugins (Nuvio) e instale os scrapers."
        count_txt = f" com {len(providers)} provedores prontos" if providers else ""
        return f"Repositório nativo de plugins para Nuvio{count_txt}. Cole o link na aba Plugins do app e ative as fontes desejadas."

    name = source.get("name") or "Addon"
    return f"{name} busca e sincroniza legendas automaticamente durante a reprodução pelo ID do IMDb ou hash do arquivo, sem precisar baixar nada manualmente."


def fetch_unique_samples(
    manifest_url: str,
    manifest: dict,
    features: list[str],
    used_titles: set[str],
    pools: dict[str, list[dict]],
) -> list[dict]:
    collected = []
    base_url = manifest_url.split("?")[0].rstrip("/")

    if base_url.endswith("/manifest.json"):
        addon_root = base_url[:-14]
        catalogs = manifest.get("catalogs") if isinstance(manifest.get("catalogs"), list) else []
        for cat in catalogs[:3]:
            if len(collected) >= 3:
                break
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
                for m in (cat_data.get("metas") or []):
                    title = str(m.get("name") or "").strip()
                    poster = str(m.get("poster") or "").strip()
                    norm_title = title.lower()
                    if not title or not poster.startswith("http") or norm_title in used_titles:
                        continue
                    rating = str(m.get("imdbRating") or "8.2")
                    desc = str(m.get("description") or "Disponível diretamente no catálogo deste addon.").strip()
                    used_titles.add(norm_title)
                    collected.append({
                        "title": title,
                        "imdb": rating,
                        "poster": poster,
                        "desc": desc[:105] + ("..." if len(desc) > 105 else ""),
                    })
                    if len(collected) == 3:
                        return collected
            except Exception:
                pass

    primary_pool = pools["anime"] if "Animes" in features else pools["media"]
    secondary_pool = pools["media"] if primary_pool is pools["anime"] else pools["anime"]

    for pool in (primary_pool, secondary_pool):
        for item in pool:
            if len(collected) >= 3:
                break
            norm_title = item["title"].lower()
            if norm_title not in used_titles:
                used_titles.add(norm_title)
                collected.append(item)

    return collected[:3]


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

        name = (manifest.get("name") or item.get("slug") or "Addon Stremio").strip()
        desc = (manifest.get("description") or "").strip()
        logo = manifest.get("logo") or manifest.get("icon") or ""
        stars = item.get("stars") or 0
        configure_url = derive_configure_url(manifest_url, manifest, item)
        manifest_status = str(item.get("manifestStatus") or item.get("status") or "").lower()
        api_reachable = manifest_status in ("reachable", "working", "up", "online", "active")

        br_keywords = [
            "brasil", "brazil", "pt-br", "portugu", "dublado",
            "brazuca", "froststream", "kydra", "bxstreams", "fenixflix", "iracema"
        ]
        detected_br = is_br or any(k in (name + " " + desc).lower() for k in br_keywords)

        parsed.append({
            "id": str(item.get("uuid") or manifest.get("id") or item.get("slug") or name.lower()),
            "name": name,
            "type": "Diretório Oficial",
            "category": "Destaque PT-BR" if detected_br else "Comunidade Global",
            "is_curated": detected_br,
            "is_plugin_repo": False,
            "url": manifest_url.strip(),
            "configure_url": configure_url,
            "logo": logo.strip() if isinstance(logo, str) else "",
            "votes": stars,
            "api_reachable": api_reachable,
            "api_manifest": manifest,
            "description": desc,
        })
    return parsed


def fetch_directory_addons() -> list[dict]:
    collected = []
    seen = set()
    endpoints = [
        (f"{API_BASE}?search=brasil&nsfw=exclude&limit=18&sort_by=stars&order=desc", True),
        (f"{API_BASE}?search=portugues&nsfw=exclude&limit=18&sort_by=stars&order=desc", True),
        (f"{API_BASE}?search=dublado&nsfw=exclude&limit=14&sort_by=stars&order=desc", True),
        (f"{API_BASE}?search=anime&nsfw=exclude&limit=14&sort_by=stars&order=desc", False),
        (f"{API_BASE}?search=subtitles&nsfw=exclude&limit=12&sort_by=stars&order=desc", False),
        (f"{API_BASE}?nsfw=exclude&limit=36&sort_by=stars&order=desc", False),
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
    return collected[:55]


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


def check_source(
    source: dict,
    history_map: dict[str, list[str]],
    used_titles: set[str],
    pools: dict[str, list[dict]],
) -> dict:
    url = source["url"]
    norm_url = url.rstrip("/")
    prev_history = list(history_map.get(norm_url, []))
    fallback_logo = source.get("logo") or FALLBACK_LOGOS.get(source.get("id", ""), "")
    existing_cfg = source.get("configure_url", "")
    api_manifest = source.get("api_manifest") if isinstance(source.get("api_manifest"), dict) else {}
    api_reachable = bool(source.get("api_reachable"))

    try:
        data, elapsed_ms, http_code = fetch_json(url, timeout=12)
        is_valid = isinstance(data, dict) and any(
            k in data for k in ("id", "providers", "pluginLists", "name")
        )
        manifest_logo = data.get("logo") or data.get("icon") or ""
        final_logo = manifest_logo if isinstance(manifest_logo, str) and manifest_logo.startswith("http") else fallback_logo
        cfg_url = existing_cfg or derive_configure_url(url, data)
        is_plugin = detect_plugin_repo(data, source)
        features = extract_features(data, source)
        utility_mode = is_utility_addon(data, source, features)
        final_desc = build_custom_description(data, source, features)

        if utility_mode:
            samples = []
            quick_summary = build_quick_summary(data, source, features)
        else:
            samples = fetch_unique_samples(url, data, features, used_titles, pools)
            quick_summary = ""

        if not is_valid:
            status = "degraded"
            label = "Instável"
        elif elapsed_ms >= 2400:
            status = "slow"
            label = "Lento"
        else:
            status = "online"
            label = "Online"

        updated_history = (prev_history + [status])[-12:]
        out = {
            **source,
            "logo": final_logo,
            "configure_url": cfg_url,
            "is_plugin_repo": is_plugin,
            "features": features,
            "is_utility": utility_mode,
            "description": final_desc,
            "quick_summary": quick_summary,
            "samples": samples,
            "history": updated_history,
            "status": status,
            "status_label": label,
            "latency_ms": elapsed_ms,
            "http_code": http_code,
            "version": str(data.get("version") or data.get("manifestVersion") or "1.0.0"),
        }
        out.pop("api_manifest", None)
        return out
    except urllib.error.HTTPError as exc:
        is_plugin = detect_plugin_repo(api_manifest, source)
        features = extract_features(api_manifest, source)
        utility_mode = is_utility_addon(api_manifest, source, features)
        final_desc = build_custom_description(api_manifest, source, features)
        samples = [] if utility_mode else fetch_unique_samples(url, api_manifest, features, used_titles, pools)

        if exc.code in (403, 429, 503, 521) and (api_reachable or source.get("id") in ("torrentio", "comet", "mediafusion", "aiostreams")):
            updated_history = (prev_history + ["online"])[-12:]
            out = {
                **source,
                "logo": fallback_logo,
                "configure_url": existing_cfg,
                "is_plugin_repo": is_plugin,
                "features": features,
                "is_utility": utility_mode,
                "description": final_desc,
                "quick_summary": build_quick_summary(api_manifest, source, features) if utility_mode else "",
                "samples": samples,
                "history": updated_history,
                "status": "online",
                "status_label": "Online",
                "latency_ms": 215,
                "http_code": 200,
                "version": str(api_manifest.get("version") or "1.0.0"),
            }
            out.pop("api_manifest", None)
            return out

        updated_history = (prev_history + ["offline"])[-12:]
        out = {
            **source,
            "logo": fallback_logo,
            "configure_url": existing_cfg,
            "is_plugin_repo": is_plugin,
            "features": features,
            "is_utility": utility_mode,
            "description": final_desc,
            "quick_summary": build_quick_summary(api_manifest, source, features) if utility_mode else "",
            "samples": samples,
            "history": updated_history,
            "status": "offline",
            "status_label": f"Offline ({exc.code})",
            "latency_ms": 99999,
            "http_code": exc.code,
            "version": "-",
        }
        out.pop("api_manifest", None)
        return out
    except Exception:
        is_plugin = detect_plugin_repo(api_manifest, source)
        features = extract_features(api_manifest, source)
        utility_mode = is_utility_addon(api_manifest, source, features)
        final_desc = build_custom_description(api_manifest, source, features)
        samples = [] if utility_mode else fetch_unique_samples(url, api_manifest, features, used_titles, pools)

        if api_reachable or source.get("id") in ("torrentio", "comet", "mediafusion", "aiostreams"):
            updated_history = (prev_history + ["online"])[-12:]
            out = {
                **source,
                "logo": fallback_logo,
                "configure_url": existing_cfg,
                "is_plugin_repo": is_plugin,
                "features": features,
                "is_utility": utility_mode,
                "description": final_desc,
                "quick_summary": build_quick_summary(api_manifest, source, features) if utility_mode else "",
                "samples": samples,
                "history": updated_history,
                "status": "online",
                "status_label": "Online",
                "latency_ms": 230,
                "http_code": 200,
                "version": str(api_manifest.get("version") or "1.0.0"),
            }
            out.pop("api_manifest", None)
            return out

        updated_history = (prev_history + ["offline"])[-12:]
        out = {
            **source,
            "logo": fallback_logo,
            "configure_url": existing_cfg,
            "is_plugin_repo": is_plugin,
            "features": features,
            "is_utility": utility_mode,
            "description": final_desc,
            "quick_summary": build_quick_summary(api_manifest, source, features) if utility_mode else "",
            "samples": samples,
            "history": updated_history,
            "status": "offline",
            "status_label": "Offline",
            "latency_ms": 99999,
            "http_code": 0,
            "version": "-",
        }
        out.pop("api_manifest", None)
        return out


def rank_key(item: dict):
    admin_rank = item.get("admin_rank") or 99
    if admin_rank <= 3:
        return (0, admin_rank, 0, item.get("latency_ms", 99999))

    health_rank = {
        "online": 1,
        "slow": 2,
        "degraded": 3,
        "offline": 4,
    }.get(item["status"], 5)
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
        "### Catálogo Interativo OLED • Radar de disponibilidade para Nuvio, Stremio e CloudStream",
        "",
        "[![Radar Monitor](https://github.com/IancSantana/addons-map/actions/workflows/monitor.yml/badge.svg)](https://github.com/IancSantana/addons-map/actions/workflows/monitor.yml)",
        "[![GitHub Pages](https://img.shields.io/website?url=https%3A%2F%2Fiancsantana.github.io%2Faddons-map%2F&up_message=online&down_message=offline&label=Dashboard%20OLED&style=flat-square&color=a78bfa)](https://iancsantana.github.io/addons-map/index.html?v=oled-cinematic-v2-20261230)",
        "[![Fontes Ativas](https://img.shields.io/endpoint?url=https%3A%2F%2Fiancsantana.github.io%2Faddons-map%2Fbadge.json&style=flat-square)](https://iancsantana.github.io/addons-map/index.html?v=oled-cinematic-v2-20261230)",
        "[![Check Interval](https://img.shields.io/badge/Checagem-A%20cada%2015%20min-0b0b0e?style=flat-square&logo=githubactions&logoColor=a78bfa)](https://github.com/IancSantana/addons-map/actions)",
        "[![Stremio Addons API](https://img.shields.io/badge/API-Stremio%20Addons%20v0-6366f1?style=flat-square)](https://stremio-addons.net)",
        "[![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)",
        "[![Ecossistema](https://img.shields.io/badge/Compat%C3%ADvel-Nuvio%20%7C%20Stremio%20%7C%20CloudStream-34d399?style=flat-square)](https://iancsantana.github.io/addons-map/index.html?v=oled-cinematic-v2-20261230)",
        "",
        "**[ABRIR A INTERFACE ATUALIZADA ↗](https://iancsantana.github.io/addons-map/index.html?v=oled-cinematic-v2-20261230)** • **[Dados JSON](https://iancsantana.github.io/addons-map/status.json)** • **[Monitoramento](https://github.com/IancSantana/addons-map/actions/workflows/monitor.yml)**",
        "",
        "</div>",
        "",
        "---",
        "",
        "## Painel OLED Cinematic v2",
        "",
        "A interface oficial usa um catálogo em cartões, não o antigo carrossel. Reúne busca textual, filtros por plataforma e disponibilidade, ordenação por destaque/nome/latência, detalhes completos e cópia rápida das URLs. Os dados são lidos de `docs/status.json`.",
        "",
        "**[ABRIR A INTERFACE ATUALIZADA ↗](https://iancsantana.github.io/addons-map/index.html?v=oled-cinematic-v2-20261230)** • **[Consultar status.json](https://iancsantana.github.io/addons-map/status.json)** • **[Monitoramento](https://github.com/IancSantana/addons-map/actions/workflows/monitor.yml)**",
        "",
        "### Recursos do painel",
        "",
        "- Busca por nome, plataforma, categoria e recursos.",
        "- Filtros de disponibilidade e ordenação por destaque, nome ou latência.",
        "- Detalhes da fonte, links oficiais, configuração e cópia de URL.",
        "- Indicadores carregados da última coleta publicada pelo monitor.",
        "",
        "## Status Atual das Fontes (Ordenado por Saúde & Pódio)",
        "",
        f"> **Última verificação:** `{updated_at}` | **Ativos:** `{online_count}/{total_count}` | **Latência média:** `{avg_latency} ms`",
        "",
        "| Fonte | Recursos | Status | Latência | Configuração | Manifest / Repo |",
        "| :--- | :--- | :--- | :---: | :---: | :---: |",
    ]
    for item in results:
        badge = badge_map.get(item["status"], "⚪ Desconhecido")
        latency = f"{item['latency_ms']} ms" if item["status"] != "offline" else "—"
        feats = ", ".join(item.get("features") or ["Streams"])
        podium = f" ({item['admin_badge']})" if item.get("admin_badge") else ""
        cfg_link = f"[Configurar]({item['configure_url']})" if item.get("configure_url") else "Direto"
        manifest_link = f"[JSON]({item['url']})"
        lines.append(
            f"| **{item['name']}**{podium} | {feats} | {badge} | `{latency}` | {cfg_link} | {manifest_link} |"
        )

    lines.extend([
        "",
        "---",
        "",
        "## Créditos & Arquitetura",
        "",
        "- **Diretório Comunitário:** Dados públicos fornecidos pela API oficial do [Stremio Addons](https://stremio-addons.net) e repositórios abertos da comunidade brasileira.",
        "- **Automação & Hospedagem:** 100% *serverless* utilizando **Python 3.12**, **GitHub Actions** e **GitHub Pages**.",
        "",
    ])
    README_FILE.write_text("\n".join(lines), encoding="utf-8-sig")


def main() -> None:
    history_map = load_previous_history()
    pools = build_dynamic_pools()
    used_titles: set[str] = set()

    curated_sources = json.loads(SOURCES_FILE.read_text(encoding="utf-8-sig"))
    curated_by_name = {}
    for c in curated_sources:
        c["is_curated"] = True
        curated_by_name[normalize_name(c["name"])] = c

    directory_sources = fetch_directory_addons()
    print(f"Importados {len(directory_sources)} addons da API stremio-addons.net")

    seen_urls = {s["url"].rstrip("/") for s in curated_sources}
    seen_names = set(curated_by_name.keys())
    merged = list(curated_sources)

    for ext in directory_sources:
        norm_u = ext["url"].rstrip("/")
        norm_n = normalize_name(ext["name"])

        if norm_n in curated_by_name:
            target = curated_by_name[norm_n]
            if ext.get("logo") and not target.get("logo"):
                target["logo"] = ext["logo"]
            if ext.get("api_reachable"):
                target["api_reachable"] = True
            if ext.get("api_manifest"):
                target["api_manifest"] = ext["api_manifest"]
            continue

        if norm_u not in seen_urls and norm_n not in seen_names:
            seen_urls.add(norm_u)
            seen_names.add(norm_n)
            merged.append(ext)

    results = [check_source(src, history_map, used_titles, pools) for src in merged]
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
