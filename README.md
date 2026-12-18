# YouResume

Resumidor de vídeos do YouTube e de textos, em tópicos, direto no terminal. Você passa a URL de um vídeo (ou cola um texto, ou indica um arquivo) e recebe um resumo em português feito pelo Gemini.

> **Uso pessoal e educacional.** O projeto usa a biblioteca `youtube-transcript-api`, que acessa uma parte **não documentada** do YouTube. Ela pode quebrar a qualquer momento, e não verifiquei os Termos de Serviço do YouTube. Não use para coleta em massa.

## Exemplo

```text
> python -m resumidor "https://youtu.be/dQw4w9WgXcQ"
Aviso: o texto será enviado ao Gemini (plano gratuito), e o Google pode usar o conteúdo para melhorar seus produtos. Não envie dados pessoais.
- Ambos já conhecem o amor e suas regras.
- O narrador pensa em um relacionamento sério que ela não terá com nenhum outro cara.
- Ele quer contar como está se sentindo e fazê-la entender isso.
...
```

Saída real (trecho). A 1ª execução levou 13 s; a 2ª, 0,7 s, porque o resultado vem do cache.

Com `--modo capitulos` (discurso do Steve Jobs em Stanford, ~15 min):

```text
> python -m resumidor "https://youtu.be/UF8uR6Z6KLc" --modo capitulos
[00:07] Introdução e discurso de formatura → https://youtu.be/UF8uR6Z6KLc?t=7
[00:41] Primeira história: ligar os pontos → https://youtu.be/UF8uR6Z6KLc?t=41
[02:19] A decisão de largar a faculdade → https://youtu.be/UF8uR6Z6KLc?t=139
...
[13:53] Permaneça faminto, permaneça tolo → https://youtu.be/UF8uR6Z6KLc?t=833
[14:57] Encerramento → https://youtu.be/UF8uR6Z6KLc?t=897
```

## O que faz

- Recebe uma **URL do YouTube**, um **texto colado** (`--texto`) ou um **arquivo** (`--arquivo`).
- Extrai o ID do vídeo e busca a legenda em `pt`, `pt-BR` ou `en`.
- Resume com o Gemini em 4 formatos, escolhidos com `--modo`: `topicos` (padrão), `flashcards` (perguntas e respostas), `plano` (plano de estudo com perguntas de autoavaliação) ou `capitulos` (lista de capítulos com links clicáveis `youtu.be/ID?t=...`, só para URL do YouTube).
- **Textos longos:** divide em partes, resume cada uma em tópicos e depois resume os resumos (map-reduce). Para `flashcards` e `plano`, o `--modo` vale só para a etapa final (podendo ter menos detalhe em vídeos longos); para `capitulos`, todas as fases preservam os marcadores de tempo.
- **Cache em arquivos JSON** (`.cache/`): não repete chamadas à rede nem ao Gemini.
- Mensagens de erro claras para legendas desativadas, vídeo sem legenda, IP bloqueado, vídeo indisponível, limite do plano gratuito (429) e modelo sobrecarregado (503).

## Tecnologias

Python 3.11+ · [youtube-transcript-api](https://pypi.org/project/youtube-transcript-api/) · [google-genai](https://pypi.org/project/google-genai/) (Gemini) · [Typer](https://typer.tiangolo.com/) · python-dotenv · pytest

## Como rodar

Precisa de Python 3.11 ou mais novo e de uma chave gratuita do [Google AI Studio](https://aistudio.google.com/). Comandos para o PowerShell:

```powershell
git clone https://github.com/HMZ019/YouResume.git
cd YouResume
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

Copy-Item .env.example .env
notepad .env   # preencha GEMINI_API_KEY e GEMINI_MODEL
```

`GEMINI_MODEL` é o nome de um modelo disponível na sua conta (confira no AI Studio, porque a lista muda). **Nunca suba o `.env`**: ele já está no `.gitignore`.

Usando:

```powershell
python -m resumidor "https://youtu.be/ID_DO_VIDEO"
python -m resumidor --texto "Cole aqui o texto"
python -m resumidor --arquivo meu_texto.txt
python -m resumidor "https://youtu.be/ID_DO_VIDEO" --modo flashcards
python -m resumidor "https://youtu.be/ID_DO_VIDEO" --modo plano
python -m resumidor "https://youtu.be/ID_DO_VIDEO" --modo capitulos
python -m resumidor --help
```

Testes (não usam internet nem gastam sua cota):

```powershell
python -m pytest -q
```

## Como está organizado

| Arquivo | O que faz |
|---|---|
| `resumidor/video_id.py` | extrai o ID de URLs do YouTube e rejeita URLs de outros sites |
| `resumidor/transcript.py` | busca a legenda e traduz os erros da biblioteca em mensagens claras |
| `resumidor/cache.py` | cache em arquivo JSON, com chave validada |
| `resumidor/summarize.py` | chamada ao Gemini, com nova tentativa nos erros 429 e 503 |
| `resumidor/tempos.py` | converte marcadores de tempo em links clicáveis e valida tempos inventados |
| `resumidor/mapreduce.py` | divide textos longos e resume em duas fases |
| `resumidor/cli.py` | a linha de comando (Typer) que liga tudo |

## Limitações

- **Só roda local.** O YouTube costuma bloquear IPs de nuvem (AWS, GCP, Azure) e, às vezes, VPNs. Não hospede em plano gratuito de nuvem.
- **Depende de uma parte não documentada do YouTube.** Pode quebrar sem aviso.
- **Só funciona com vídeos que têm legenda.** Sem legenda, o caminho seria transcrever o áudio (ideia para depois, não feita). A alternativa que funciona hoje é colar a transcrição com `--texto`.
- **Legendas automáticas vêm sem pontuação**, o que pode piorar o resumo.
- **Plano gratuito do Gemini:** o Google pode usar o conteúdo enviado para melhorar seus produtos. Não envie dados pessoais, código privado nem segredos. Há limites de uso (erro 429), e o modelo pode ficar sobrecarregado (erro 503): nos meus testes, uma chamada chegou a levar de 50 a 98 s.
- **O cache não expira.** Para refazer um resumo, apague o arquivo em `.cache/`.
- **Limite de entrada:** textos acima de 300.000 caracteres são recusados, para não gastar a cota.
- **Testado só com Python 3.14** e no Windows. Não testei o map-reduce com um texto realmente grande no Gemini (os testes dele usam um resumidor falso).

## O que aprendi

- **Escrever o teste antes** ajudou a pensar nos casos de erro (URL falsa, chave de cache perigosa, resposta vazia) antes de escrever o código.
- **Simular a rede e a API** nos testes deixa tudo rápido e sem gastar cota. Mas só a chamada real mostrou problemas que a simulação não mostra.
- **Erro de servidor existe:** o Gemini respondeu 503 (sobrecarga) e isso quebrou o map-reduce. Medi o tempo e a mensagem do erro antes de corrigir, e então passei a repetir a chamada também no 503.
- **Tudo que vem de fora precisa de validação:** a URL digitada, o nome do arquivo de cache e o texto que vai para o modelo. O prompt manda ignorar instruções que apareçam dentro do texto resumido.
- **Segredos ficam fora do código:** a chave só existe no `.env`, que o Git ignora.
