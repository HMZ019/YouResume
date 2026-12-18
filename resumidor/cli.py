import hashlib
import os
from enum import Enum
from pathlib import Path
from typing import Annotated

import typer

from resumidor.cache import CACHE_DIR, cached
from resumidor.mapreduce import summarize_long
from resumidor.summarize import INSTRUCOES, SummaryError, summarize
from resumidor.tempos import adicionar_links_capitulos
from resumidor.transcript import TranscriptError, fetch_transcript
from resumidor.video_id import extract_video_id

MAX_CHARS_ENTRADA = 300_000  # trava de custo: ~10 partes no map-reduce

AVISO = (
    "Aviso: o texto será enviado ao Gemini (plano gratuito), e o Google pode usar o conteúdo "
    "para melhorar seus produtos. Não envie dados pessoais."
)

app = typer.Typer(add_completion=False)


def _erro(msg: str):
    typer.secho(msg, fg=typer.colors.RED, err=True)
    raise typer.Exit(code=1)


Modo = Enum("Modo", {m: m for m in INSTRUCOES}, type=str)  # topicos, flashcards, plano, capitulos


def _resumir(texto: str, modo: str, video_id: str | None = None) -> str:
    typer.secho(AVISO, fg=typer.colors.YELLOW, err=True)
    if modo == "capitulos":
        fn = lambda t: summarize(t, modo="capitulos")
        bruto = summarize_long(texto, summarize_fn=fn, final_fn=fn)
        return adicionar_links_capitulos(bruto, texto, video_id)
    return summarize_long(texto, final_fn=lambda t: summarize(t, modo=modo))


@app.command()
def resumir(
    entrada: Annotated[str | None, typer.Argument(help="URL de um vídeo do YouTube.")] = None,
    texto: Annotated[str | None, typer.Option(help="Texto colado para resumir.")] = None,
    arquivo: Annotated[Path | None, typer.Option(help="Arquivo .txt (UTF-8) para resumir.")] = None,
    modo: Annotated[Modo, typer.Option(help="Formato da saída.")] = Modo.topicos,
):
    """Resume um vídeo do YouTube, um texto ou um arquivo em tópicos."""
    if sum(x is not None for x in (entrada, texto, arquivo)) != 1:
        _erro("Informe exatamente uma entrada: uma URL, --texto ou --arquivo.")
    if modo == Modo.capitulos and entrada is None:
        _erro("O modo 'capitulos' só funciona com uma URL do YouTube.")
    video_id: str | None = None
    try:
        if entrada is not None:
            video_id = extract_video_id(entrada)
            if modo == Modo.capitulos:
                texto = cached(f"{video_id}_tempo", lambda: fetch_transcript(video_id, com_tempo=True), CACHE_DIR)
            else:
                texto = cached(video_id, lambda: fetch_transcript(video_id), CACHE_DIR)
        elif arquivo is not None:
            try:
                texto = arquivo.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError) as e:
                raise ValueError(f"Não consegui ler o arquivo ({type(e).__name__}).") from None
        if len(texto) > MAX_CHARS_ENTRADA:
            raise ValueError(f"Texto muito longo ({len(texto)} caracteres; o máximo é {MAX_CHARS_ENTRADA}).")
        # a chave inclui modelo, modo e video_id: trocar qualquer um gera um resultado novo
        chave = hashlib.sha256(
            f"{os.getenv('GEMINI_MODEL', '')}\n{modo.value}\n{video_id or ''}\n{texto}".encode()
        ).hexdigest()
        resumo = cached(chave, lambda: _resumir(texto, modo.value, video_id), CACHE_DIR)
    except (ValueError, TranscriptError, SummaryError) as e:
        _erro(str(e))
    typer.echo(resumo)
