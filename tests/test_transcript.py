from types import SimpleNamespace

import pytest
from youtube_transcript_api import (
    IpBlocked,
    NoTranscriptFound,
    RequestBlocked,
    TranscriptsDisabled,
    VideoUnavailable,
)

from resumidor.transcript import LANGUAGES, TranscriptError, fetch_transcript

ID = "dQw4w9WgXcQ"


class FakeApi:
    """Imita YouTubeTranscriptApi().fetch sem acessar a rede."""

    def __init__(self, snippets=(), error=None):
        self.snippets, self.error, self.calls = snippets, error, []

    def fetch(self, video_id, languages):
        self.calls.append((video_id, languages))
        if self.error:
            raise self.error
        return [SimpleNamespace(text=t) for t in self.snippets]


def test_junta_os_trechos_em_um_texto_e_usa_id_e_idiomas():
    api = FakeApi(["olá", "mundo"])
    assert fetch_transcript(ID, api) == "olá mundo"
    assert api.calls == [(ID, ["pt", "pt-BR", "en"])]
    assert LANGUAGES == ["pt", "pt-BR", "en"]


@pytest.mark.parametrize(
    "erro, trecho",
    [
        (TranscriptsDisabled(ID), "desativad"),
        (NoTranscriptFound(ID, LANGUAGES, None), "pt, pt-BR, en"),
        (IpBlocked(ID), "bloque"),
        (RequestBlocked(ID), "bloque"),
        (VideoUnavailable(ID), "indispon"),
    ],
)
def test_erros_viram_mensagem_clara(erro, trecho):
    with pytest.raises(TranscriptError, match=trecho):
        fetch_transcript(ID, FakeApi(error=erro))


def test_transcricao_vazia_vira_erro():
    with pytest.raises(TranscriptError, match="vazia"):
        fetch_transcript(ID, FakeApi(["", "  "]))
