import re
from urllib.parse import parse_qs, urlparse

_ID = re.compile(r"[A-Za-z0-9_-]{11}")
_HOSTS = {"youtube.com", "www.youtube.com", "m.youtube.com", "music.youtube.com", "youtube-nocookie.com", "www.youtube-nocookie.com"}
_PATHS = ("shorts", "embed", "live")


def extract_video_id(url: str) -> str:
    """Devolve o ID de 11 caracteres de uma URL do YouTube ou levanta ValueError."""
    url = url.strip()
    if "://" not in url:
        url = "https://" + url
    parsed = urlparse(url)
    host = (parsed.hostname or "").lower()
    parts = [p for p in parsed.path.split("/") if p]

    candidate = None
    if parsed.scheme in ("http", "https"):
        if host == "youtu.be" and parts:
            candidate = parts[0]
        elif host in _HOSTS:
            if parts == ["watch"]:
                candidate = (parse_qs(parsed.query).get("v") or [None])[0]
            elif len(parts) == 2 and parts[0] in _PATHS:
                candidate = parts[1]

    if not candidate or not _ID.fullmatch(candidate):
        raise ValueError("Não encontrei um ID de vídeo do YouTube nessa URL.")
    return candidate
