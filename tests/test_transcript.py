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
        return [
            SimpleNamespace(start=item[0], text=item[1])
            if isinstance(item, tuple)
            else SimpleNamespace(text=item)
            for item in self.snippets
        ]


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


def test_padrao_nao_inclui_marcadores_de_tempo():
    api = FakeApi([(0.0, "olá"), (40.0, "mundo")])
    assert fetch_transcript(ID, api) == "olá mundo"


def test_com_tempo_insere_marcador_no_inicio_e_a_cada_30s():
    api = FakeApi([
        (0.0, "intro"),
        (12.5, "meio"),
        (30.0, "parte dois"),
        (45.0, "ainda dois"),
        (65.8, "parte tres"),
    ])
    assert fetch_transcript(ID, api, com_tempo=True) == (
        "[00:00] intro meio [00:30] parte dois ainda dois [01:05] parte tres"
    )


def test_com_tempo_formata_horas_acima_de_uma_hora():
    api = FakeApi([(0.0, "inicio"), (3665.0, "depois de uma hora")])
    assert fetch_transcript(ID, api, com_tempo=True) == (
        "[00:00] inicio [1:01:05] depois de uma hora"
    )


def test_com_tempo_ignora_trechos_vazios_ao_marcar():
    api = FakeApi([(0.0, "  "), (5.0, "fala real"), (31.0, ""), (36.0, "segunda fala")])
    assert fetch_transcript(ID, api, com_tempo=True) == (
        "[00:05] fala real [00:36] segunda fala"
    )


def test_com_tempo_transcricao_vazia_vira_erro():
    with pytest.raises(TranscriptError, match="vazia"):
        fetch_transcript(ID, FakeApi([(0.0, ""), (10.0, "  ")]), com_tempo=True)
