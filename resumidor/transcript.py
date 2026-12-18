from youtube_transcript_api import (
    CouldNotRetrieveTranscript,
    NoTranscriptFound,
    RequestBlocked,
    TranscriptsDisabled,
    VideoUnavailable,
    YouTubeTranscriptApi,
)

LANGUAGES = ["pt", "pt-BR", "en"]


class TranscriptError(Exception):
    """Erro com mensagem pronta para mostrar ao usuário."""


def fetch_transcript(video_id: str, api=None) -> str:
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

    text = " ".join(s.text.strip() for s in snippets if s.text.strip())
    if not text:
        raise TranscriptError("A transcrição veio vazia.")
    return text
