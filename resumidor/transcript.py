from youtube_transcript_api import (
    CouldNotRetrieveTranscript,
    NoTranscriptFound,
    RequestBlocked,
    TranscriptsDisabled,
    VideoUnavailable,
    YouTubeTranscriptApi,
)

LANGUAGES = ["pt", "pt-BR", "en"]
INTERVALO_MARCADOR_S = 30


class TranscriptError(Exception):
    """Erro com mensagem pronta para mostrar ao usuário."""


def _formatar_tempo(segundos: float) -> str:
    total = max(0, int(segundos))
    horas, resto = divmod(total, 3600)
    minutos, segs = divmod(resto, 60)
    if horas:
        return f"[{horas}:{minutos:02d}:{segs:02d}]"
    return f"[{minutos:02d}:{segs:02d}]"


def _juntar_com_tempo(snippets) -> str:
    partes: list[str] = []
    ultimo_marcador: float | None = None
    for s in snippets:
        trecho = s.text.strip()
        if not trecho:
            continue
        if ultimo_marcador is None or s.start - ultimo_marcador >= INTERVALO_MARCADOR_S:
            partes.append(_formatar_tempo(s.start))
            ultimo_marcador = s.start
        partes.append(trecho)
    return " ".join(partes)


def fetch_transcript(video_id: str, api=None, *, com_tempo: bool = False) -> str:
    api = api or YouTubeTranscriptApi()
    try:
        snippets = api.fetch(video_id, languages=LANGUAGES)
    except TranscriptsDisabled:
        raise TranscriptError("Este vídeo tem legendas desativadas. Cole a transcrição como texto.")
    except NoTranscriptFound:
        raise TranscriptError(f"Não há legenda nos idiomas {', '.join(LANGUAGES)}. Cole a transcrição como texto.")
    except RequestBlocked:  # inclui IpBlocked
        raise TranscriptError("O YouTube bloqueou este IP (comum em nuvem ou VPN). Rode no seu PC, sem VPN, ou cole o texto.")
    except VideoUnavailable:
        raise TranscriptError("Vídeo indisponível (privado, removido ou ID errado).")
    except CouldNotRetrieveTranscript as e:
        raise TranscriptError(f"Não consegui obter a transcrição ({type(e).__name__}).")

    if com_tempo:
        text = _juntar_com_tempo(snippets)
    else:
        text = " ".join(s.text.strip() for s in snippets if s.text.strip())
    if not text:
        raise TranscriptError("A transcrição veio vazia.")
    return text
