from resumidor.tempos import adicionar_links_capitulos, marcador_para_segundos

ID = "dQw4w9WgXcQ"


def test_converte_mm_ss_e_h_mm_ss_para_segundos():
    assert marcador_para_segundos("00:00") == 0
    assert marcador_para_segundos("02:15") == 135
    assert marcador_para_segundos("1:01:05") == 3665


def test_adiciona_links_para_marcadores_validos():
    transcricao = "[00:00] olá [02:15] cache [1:01:05] fim"
    capitulos = (
        "[00:00] Introdução\n"
        "[02:15] Como funciona o cache\n"
        "[1:01:05] Encerramento"
    )
    resultado = adicionar_links_capitulos(capitulos, transcricao, ID)
    assert resultado == (
        f"[00:00] Introdução → https://youtu.be/{ID}?t=0\n"
        f"[02:15] Como funciona o cache → https://youtu.be/{ID}?t=135\n"
        f"[1:01:05] Encerramento → https://youtu.be/{ID}?t=3665"
    )


def test_marcador_inventado_fica_sem_link_e_com_aviso():
    transcricao = "[00:00] olá [00:30] fim"
    capitulos = (
        "[00:00] Introdução\n"
        "[05:00] Parte inventada"
    )
    resultado = adicionar_links_capitulos(capitulos, transcricao, ID)
    linhas = resultado.splitlines()
    assert linhas[0] == f"[00:00] Introdução → https://youtu.be/{ID}?t=0"
    assert "youtu.be" not in linhas[1]
    assert "[05:00] Parte inventada" in linhas[1]
    assert "aviso" in linhas[1].lower()


def test_aceita_traco_de_lista_e_preserva_linhas_sem_marcador():
    transcricao = "[00:00] olá [00:30] fim"
    capitulos = "Capítulos:\n- [00:00] Introdução\n\n* [00:30] Fim"
    resultado = adicionar_links_capitulos(capitulos, transcricao, ID)
    assert resultado == (
        "Capítulos:\n"
        f"[00:00] Introdução → https://youtu.be/{ID}?t=0\n"
        "\n"
        f"[00:30] Fim → https://youtu.be/{ID}?t=30"
    )
