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


def check_source(source: dict) -> dict:
    url = source["url"]
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) RadarBR/1.0",
            "Accept": "application/json",
        },
    )
    start = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            elapsed_ms = round((time.perf_counter() - start) * 1000)
            body = resp.read().decode("utf-8", errors="replace")
            data = json.loads(body)

            is_valid = isinstance(data, dict) and ("id" in data or "providers" in data or "name" in data)
            if not is_valid:
                return {
                    **source,
                    "status": "degraded",
                    "status_label": "JSON Inválido",
                    "latency_ms": elapsed_ms,
                    "http_code": resp.status,
                    "version": "-",
                }

            status = "online" if elapsed_ms < 2500 else "slow"
            label = "Online" if status == "online" else "Lento"
            return {
                **source,
                "status": status,
                "status_label": label,
                "latency_ms": elapsed_ms,
                "http_code": resp.status,
                "version": str(data.get("version", "1.0.0")),
            }
    except urllib.error.HTTPError as exc:
        elapsed_ms = round((time.perf_counter() - start) * 1000)
        return {
            **source,
            "status": "offline",
            "status_label": f"HTTP {exc.code}",
            "latency_ms": elapsed_ms,
            "http_code": exc.code,
            "version": "-",
        }
    except Exception:
        elapsed_ms = round((time.perf_counter() - start) * 1000)
        return {
            **source,
            "status": "offline",
            "status_label": "Offline",
            "latency_ms": elapsed_ms,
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
        "# Addons Map BR — Status de Addons & Repositórios (Nuvio / Stremio)",
        "",
        "Monitoramento automatizado a cada 6 horas via GitHub Actions.",
        "",
        f"**Última verificação:** `{updated_at}`",
        "",
        "| Fonte | Tipo | Categoria | Status | Latência | Versão |",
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
    sources = json.loads(SOURCES_FILE.read_text(encoding="utf-8"))
    results = [check_source(src) for src in sources]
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
