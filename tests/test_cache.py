import pytest

from resumidor.cache import cached


class Contador:
    def __init__(self, texto="olá"):
        self.texto, self.chamadas = texto, 0

    def __call__(self):
        self.chamadas += 1
        return self.texto


def test_segunda_chamada_usa_o_cache(tmp_path):
    produtor = Contador("transcrição com acento ç")
    assert cached("abc123", produtor, tmp_path) == "transcrição com acento ç"
    assert cached("abc123", produtor, tmp_path) == "transcrição com acento ç"
    assert produtor.chamadas == 1


def test_chaves_diferentes_nao_se_misturam(tmp_path):
    assert cached("a", Contador("um"), tmp_path) == "um"
    assert cached("b", Contador("dois"), tmp_path) == "dois"


def test_cria_a_pasta_se_nao_existir(tmp_path):
    pasta = tmp_path / "novo" / ".cache"
    cached("abc", Contador(), pasta)
    assert (pasta / "abc.json").exists()


def test_erro_do_produtor_nao_e_guardado(tmp_path):
    def falha():
        raise RuntimeError("rede caiu")

    with pytest.raises(RuntimeError):
        cached("abc", falha, tmp_path)
    assert list(tmp_path.iterdir()) == []


def test_arquivo_corrompido_e_refeito(tmp_path):
    (tmp_path / "abc.json").write_text("{quebrado", encoding="utf-8")
    produtor = Contador("novo")
    assert cached("abc", produtor, tmp_path) == "novo"
    assert produtor.chamadas == 1


@pytest.mark.parametrize("chave", ["", "../fora", "a/b", "a\\b", "a.b", "x" * 65])
def test_rejeita_chave_perigosa(tmp_path, chave):
    with pytest.raises(ValueError):
        cached(chave, Contador(), tmp_path)
