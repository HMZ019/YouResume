import json
import re
from pathlib import Path

CACHE_DIR = Path(".cache")
_KEY = re.compile(r"[A-Za-z0-9_-]{1,64}")


def cached(key: str, produce, cache_dir: Path = CACHE_DIR) -> str:
    """Devolve o texto guardado em cache_dir/<key>.json ou chama produce() e guarda."""
    if not _KEY.fullmatch(key):  # a chave vira nome de arquivo: bloqueia ../ e afins
        raise ValueError("Chave de cache inválida.")
    path = Path(cache_dir) / f"{key}.json"
    try:
        return json.loads(path.read_text(encoding="utf-8"))["text"]
    except (OSError, ValueError, KeyError, TypeError):  # sem arquivo ou corrompido: refaz
        pass
    text = produce()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"text": text}, ensure_ascii=False), encoding="utf-8")
    return text
