import re

_MARCADOR_RE = re.compile(r"\[(\d{1,2}:\d{2}(?::\d{2})?)\]")
_LINHA_CAPITULO_RE = re.compile(r"^\s*(?:[-*]\s*)?\[(\d{1,2}:\d{2}(?::\d{2})?)\]\s*(.+)$")


def marcador_para_segundos(marcador: str) -> int:
    partes = [int(p) for p in marcador.split(":")]
    if len(partes) == 3:
        horas, minutos, segundos = partes
        return horas * 3600 + minutos * 60 + segundos
    minutos, segundos = partes
    return minutos * 60 + segundos


def extrair_marcadores(transcricao: str) -> set[str]:
    return set(_MARCADOR_RE.findall(transcricao))


def adicionar_links_capitulos(texto_capitulos: str, transcricao: str, video_id: str) -> str:
    validos = extrair_marcadores(transcricao)
    linhas_saida: list[str] = []
    for linha in texto_capitulos.splitlines():
        match = _LINHA_CAPITULO_RE.match(linha)
        if not match:
            linhas_saida.append(linha)
            continue
        marcador, titulo = match.group(1), match.group(2).strip()
        if marcador in validos:
            segundos = marcador_para_segundos(marcador)
            linhas_saida.append(f"[{marcador}] {titulo} → https://youtu.be/{video_id}?t={segundos}")
        else:
            linhas_saida.append(f"[{marcador}] {titulo} (aviso: tempo não encontrado na transcrição)")
    return "\n".join(linhas_saida)
