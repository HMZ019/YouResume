from resumidor.mapreduce import split_text, summarize_long

TEXTO = " ".join(f"palavra{i}" for i in range(200))  # ~1700 caracteres


def test_partes_cabem_no_limite_e_nao_perdem_palavras():
    partes = split_text(TEXTO, 100)
    assert len(partes) > 1
    assert all(0 < len(p) <= 100 for p in partes)
    assert " ".join(partes).split() == TEXTO.split()


def test_palavra_maior_que_o_limite_e_cortada():
    partes = split_text("a" * 250, 100)
    assert partes == ["a" * 100, "a" * 100, "a" * 50]


def test_texto_vazio_nao_tem_partes():
    assert split_text("   ", 100) == []


def test_texto_curto_e_resumido_em_uma_chamada():
    chamadas = []
    resultado = summarize_long("curto", lambda t: chamadas.append(t) or "resumo", max_chars=100)
    assert resultado == "resumo"
    assert chamadas == ["curto"]


def test_texto_longo_resume_cada_parte_e_depois_junta():
    chamadas = []

    def fake(texto):
        chamadas.append(texto)
        return f"R{len(chamadas)}"

    partes = split_text(TEXTO, 500)
    assert summarize_long(TEXTO, fake, max_chars=500) == f"R{len(partes) + 1}"
    assert chamadas[: len(partes)] == partes
    assert chamadas[-1] == "\n\n".join(f"R{i}" for i in range(1, len(partes) + 1))


def test_resumos_ainda_longos_sao_resumidos_em_mais_um_nivel():
    chamadas = []

    def fake(texto):
        chamadas.append(texto)
        return texto[:60]  # resumo menor que a entrada, mas ainda grande no total

    summarize_long(TEXTO, fake, max_chars=100)
    assert all(len(c) <= 100 for c in chamadas)


def test_termina_mesmo_se_o_resumo_nao_encurtar():
    chamadas = []
    resultado = summarize_long(TEXTO, lambda t: chamadas.append(t) or t, max_chars=100)
    assert resultado
    assert len(chamadas) < 100  # sem laço infinito
