from resumidor.summarize import summarize

MAX_CHARS = 30_000  # ~8 mil tokens por parte; ajuste se bater no limite do plano gratuito


def split_text(text: str, max_chars: int) -> list[str]:
    """Divide em partes de até max_chars, cortando entre palavras (legenda automática não tem pontuação)."""
    partes, atual = [], ""
    for palavra in text.split():
        while len(palavra) > max_chars:  # palavra gigante: corte seco
            if atual:
                partes.append(atual)
                atual = ""
            partes.append(palavra[:max_chars])
            palavra = palavra[max_chars:]
        if atual and len(atual) + 1 + len(palavra) > max_chars:
            partes.append(atual)
            atual = ""
        atual = f"{atual} {palavra}" if atual else palavra
    if atual:
        partes.append(atual)
    return partes


def summarize_long(text: str, summarize_fn=summarize, max_chars: int = MAX_CHARS, final_fn=None) -> str:
    """Map-reduce: resume cada parte (map) e depois resume os resumos juntos (reduce).

    final_fn (padrão: summarize_fn) faz só a última chamada, a que gera o texto entregue.
    """
    final_fn = final_fn or summarize_fn
    if len(text) <= max_chars:
        return final_fn(text)
    combinado = "\n\n".join(summarize_fn(parte) for parte in split_text(text, max_chars))
    if len(combinado) >= len(text):  # resumo não encurtou: evita laço infinito
        return final_fn(combinado)
    return summarize_long(combinado, summarize_fn, max_chars, final_fn)
