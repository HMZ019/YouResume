import pytest
from typer.testing import CliRunner

from resumidor import cli
from resumidor.summarize import SummaryError
from resumidor.transcript import TranscriptError

ID = "dQw4w9WgXcQ"
URL = f"https://youtu.be/{ID}"
runner = CliRunner()


@pytest.fixture
def falsos(monkeypatch, tmp_path):
    """Troca rede e Gemini por versões falsas e o cache por uma pasta temporária."""
    chamadas = {"busca": [], "resumo": []}
    monkeypatch.setattr(cli, "CACHE_DIR", tmp_path)
    monkeypatch.setattr(cli, "fetch_transcript", lambda vid: chamadas["busca"].append(vid) or "transcrição do vídeo")
    monkeypatch.setattr(cli, "summarize_long", lambda t, final_fn=None: chamadas["resumo"].append(t) or "- resumo")
    return chamadas


def rodar(*args):
    return runner.invoke(cli.app, list(args))


def test_url_busca_a_transcricao_e_mostra_o_resumo(falsos):
    r = rodar(URL)
    assert r.exit_code == 0
    assert "- resumo" in r.output
    assert falsos["busca"] == [ID]
    assert falsos["resumo"] == ["transcrição do vídeo"]


def test_texto_colado_nao_busca_no_youtube(falsos):
    r = rodar("--texto", "meu texto")
    assert r.exit_code == 0 and "- resumo" in r.output
    assert falsos["busca"] == []
    assert falsos["resumo"] == ["meu texto"]


def test_arquivo_e_lido_em_utf8(falsos, tmp_path):
    arq = tmp_path / "entrada.txt"
    arq.write_text("conteúdo com acento", encoding="utf-8")
    r = rodar("--arquivo", str(arq))
    assert r.exit_code == 0
    assert falsos["resumo"] == ["conteúdo com acento"]


def test_avisa_que_o_texto_vai_para_o_gemini(falsos):
    r = rodar("--texto", "oi")
    assert "Gemini" in r.output and "dados pessoais" in r.output


def test_segunda_vez_usa_o_cache_e_nao_avisa_de_novo(falsos):
    primeira, segunda = rodar(URL), rodar(URL)
    assert segunda.exit_code == 0 and "- resumo" in segunda.output
    assert len(falsos["busca"]) == 1 and len(falsos["resumo"]) == 1
    assert "dados pessoais" in primeira.output and "dados pessoais" not in segunda.output


@pytest.mark.parametrize("args, esperado", [(["--texto", "oi"], "topicos"), (["--texto", "oi", "--modo", "flashcards"], "flashcards")])
def test_modo_chega_ate_o_resumidor(falsos, monkeypatch, args, esperado):
    modos = []
    monkeypatch.setattr(cli, "summarize", lambda t, modo: modos.append(modo) or "- ok")
    monkeypatch.setattr(cli, "summarize_long", lambda t, final_fn=None: final_fn(t))
    r = rodar(*args)
    assert r.exit_code == 0 and modos == [esperado]


def test_mesmo_texto_em_outro_modo_nao_reaproveita_o_cache(falsos):
    rodar("--texto", "oi")
    rodar("--texto", "oi", "--modo", "plano")
    assert len(falsos["resumo"]) == 2


def test_modo_desconhecido_e_recusado(falsos):
    r = rodar("--texto", "oi", "--modo", "xyz")
    assert r.exit_code != 0 and falsos["resumo"] == []


@pytest.mark.parametrize("args", [[], [URL, "--texto", "x"], ["--texto", "x", "--arquivo", "y.txt"]])
def test_exige_exatamente_uma_entrada(falsos, args):
    r = rodar(*args)
    assert r.exit_code == 1 and "exatamente uma" in r.output
    assert falsos["resumo"] == []


def test_url_invalida(falsos):
    r = rodar("https://evil.com/watch?v=" + ID)
    assert r.exit_code == 1 and "ID de vídeo" in r.output


def test_erro_de_transcricao_aparece_sem_traceback(falsos, monkeypatch):
    def falha(vid):
        raise TranscriptError("legendas desativadas")

    monkeypatch.setattr(cli, "fetch_transcript", falha)
    r = rodar(URL)
    assert r.exit_code == 1 and "legendas desativadas" in r.output and "Traceback" not in r.output


def test_erro_de_resumo_aparece_sem_traceback(falsos, monkeypatch):
    def falha(t, final_fn=None):
        raise SummaryError("modelo sobrecarregado")

    monkeypatch.setattr(cli, "summarize_long", falha)
    r = rodar("--texto", "oi")
    assert r.exit_code == 1 and "modelo sobrecarregado" in r.output and "Traceback" not in r.output


def test_arquivo_inexistente(falsos, tmp_path):
    r = rodar("--arquivo", str(tmp_path / "nao_existe.txt"))
    assert r.exit_code == 1 and "ler o arquivo" in r.output


def test_texto_grande_demais_e_recusado(falsos, monkeypatch):
    monkeypatch.setattr(cli, "MAX_CHARS_ENTRADA", 10)
    r = rodar("--texto", "x" * 11)
    assert r.exit_code == 1 and "muito longo" in r.output
    assert falsos["resumo"] == []
