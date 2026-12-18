# YouResume

Resumidor de vídeos do YouTube e textos direto no terminal (CLI). Você passa uma URL do YouTube, um texto colado ou um arquivo `.txt` e recebe o resultado em português gerado pelo Gemini — em **tópicos**, **flashcards**, **plano de estudo** ou **capítulos com links clicáveis**.

> **Uso pessoal e educacional.** Este projeto usa a biblioteca `youtube-transcript-api`, que acessa uma parte **não documentada** do YouTube e pode quebrar a qualquer momento. Não verifiquei os Termos de Serviço do YouTube. Não use para coleta em massa.

## Exemplo de saída

Exemplo real com o discurso do Steve Jobs em Stanford (~15 min) usando `--modo capitulos`:

```text
> python -m resumidor "https://youtu.be/UF8uR6Z6KLc" --modo capitulos
Aviso: o texto será enviado ao Gemini (plano gratuito), e o Google pode usar o conteúdo para melhorar seus produtos. Não envie dados pessoais.
[00:07] Introdução e discurso de formatura → https://youtu.be/UF8uR6Z6KLc?t=7
[00:41] Primeira história: ligar os pontos → https://youtu.be/UF8uR6Z6KLc?t=41
[02:19] A decisão de largar a faculdade → https://youtu.be/UF8uR6Z6KLc?t=139
[03:21] Aulas de caligrafia e o Macintosh → https://youtu.be/UF8uR6Z6KLc?t=201
[05:28] Segunda história: amor e perda → https://youtu.be/UF8uR6Z6KLc?t=328
[05:59] A demissão da Apple → https://youtu.be/UF8uR6Z6KLc?t=359
[07:03] Recomeço com NeXT, Pixar e retorno à Apple → https://youtu.be/UF8uR6Z6KLc?t=423
[08:38] Terceira história: a morte → https://youtu.be/UF8uR6Z6KLc?t=518
[13:53] Permaneça faminto, permaneça tolo → https://youtu.be/UF8uR6Z6KLc?t=833
[14:57] Encerramento → https://youtu.be/UF8uR6Z6KLc?t=897
```

Na 1ª execução levou **18,5 s**; na 2ª, **0,7 s** (vindo do cache, sem chamar o Gemini novamente). No Windows Terminal, basta segurar `Ctrl` e clicar em qualquer link para abrir o vídeo naquele segundo.

## Funcionalidades

- **3 formas de entrada:** URL do YouTube, texto colado (`--texto`) ou arquivo UTF-8 (`--arquivo`).
- **Busca de legendas:** extrai o ID do vídeo, rejeita URLs de outros domínios e busca legendas em `pt`, `pt-BR` ou `en`.
- **4 modos de saída (`--modo`):**
  - `topicos` *(padrão)*: resumo em tópicos curtos na ordem do conteúdo.
  - `flashcards`: 5 a 15 perguntas e respostas (`P:` / `R:`) para revisão.
  - `plano`: plano de estudo em etapas numeradas + 3 perguntas de autoavaliação.
  - `capitulos` *(somente URL)*: capítulos com links clicáveis `youtu.be/ID?t=SEGUNDOS`. Cada tempo gerado pelo modelo é validado contra os marcadores reais da transcrição; se o modelo inventar um tempo, o capítulo sai sem link e com aviso.
- **Textos longos (map-reduce):** divide entradas grandes em partes de até 30.000 caracteres, resume cada parte e depois junta os resumos. Em `flashcards` e `plano`, o modo é aplicado na fase final; em `capitulos`, todas as fases preservam os marcadores de tempo.
- **Cache local em JSON (`.cache/`):** guarda transcrições (com chave separada para transcrição com tempo) e resumos (chave baseada no modelo, modo, vídeo e texto) para economizar tempo e cota.
- **Tratamento de erros claro:** mensagens amigáveis sem traceback para legendas desativadas, vídeo sem legenda, IP bloqueado, vídeo indisponível, limite da API (429) e sobrecarga do servidor (503, com retry automático).

## Tecnologias

- **Python 3.11+**
- **[youtube-transcript-api](https://pypi.org/project/youtube-transcript-api/)** — extração de legendas do YouTube
- **[google-genai](https://pypi.org/project/google-genai/)** — SDK oficial da API do Gemini
- **[Typer](https://typer.tiangolo.com/)** — interface de linha de comando (CLI)
- **python-dotenv** — leitura de variáveis de ambiente via `.env`
- **pytest** — suíte com 98 testes automatizados (sem rede e sem gastar cota)

## Como rodar (PowerShell)

Você precisa de **Python 3.11+** e de uma chave gratuita do [Google AI Studio](https://aistudio.google.com/).

```powershell
git clone https://github.com/HMZ019/YouResume.git
cd YouResume
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

Copy-Item .env.example .env
notepad .env   # preencha GEMINI_API_KEY e GEMINI_MODEL
```

`GEMINI_MODEL` é o nome de um modelo gratuito disponível na sua conta do AI Studio. **Nunca suba o arquivo `.env`**: ele já está protegido no `.gitignore`.

### Exemplos de uso

```powershell
# Resumo em tópicos (padrão)
python -m resumidor "https://youtu.be/UF8uR6Z6KLc"

# Capítulos com links clicáveis
python -m resumidor "https://youtu.be/UF8uR6Z6KLc" --modo capitulos

# Flashcards ou plano de estudo
python -m resumidor "https://youtu.be/UF8uR6Z6KLc" --modo flashcards
python -m resumidor "https://youtu.be/UF8uR6Z6KLc" --modo plano

# Texto colado ou arquivo .txt
python -m resumidor --texto "Cole aqui o texto que deseja resumir"
python -m resumidor --arquivo meu_texto.txt

# Ajuda completa
python -m resumidor --help
```

### Rodar os testes

```powershell
python -m pytest -q
```

## Estrutura do projeto

| Arquivo | Responsabilidade |
|---|---|
| `resumidor/video_id.py` | extrai o ID de URLs do YouTube e rejeita outros domínios |
| `resumidor/transcript.py` | busca legendas (com ou sem marcadores de tempo) e trata erros |
| `resumidor/cache.py` | cache local em JSON com validação de chave |
| `resumidor/summarize.py` | integração com o Gemini, prompts dos 4 modos e retry em 429/503 |
| `resumidor/tempos.py` | converte marcadores `[mm:ss]` em links clicáveis e valida tempos |
| `resumidor/mapreduce.py` | divide textos longos e resume em fases (map-reduce) |
| `resumidor/cli.py` | interface CLI com Typer que conecta todos os módulos |

## Limitações

- **Uso apenas local:** o YouTube bloqueia a maioria dos IPs de provedores em nuvem (AWS, GCP, Azure) e algumas VPNs.
- **Dependência não oficial:** a `youtube-transcript-api` usa uma interface não documentada do YouTube e pode parar de funcionar sem aviso.
- **Exige legenda no vídeo:** vídeos sem legenda não são transcritos automaticamente (alternativa atual: colar o texto com `--texto`).
- **Legendas automáticas sem pontuação:** podem reduzir a precisão do resumo.
- **Plano gratuito do Gemini:** o Google pode usar o conteúdo enviado para melhorar seus produtos — não envie dados pessoais, código privado ou segredos. Picos de demanda (503) e limites de taxa (429) podem deixar a resposta lenta.
- **Cache sem expiração automática:** para regerar um resultado, apague os arquivos em `.cache/`.
- **Trava de tamanho:** entradas acima de 300.000 caracteres são recusadas para proteger a cota gratuita.
- **Ambiente testado:** validado no Windows 11 com Python 3.14; o map-reduce foi validado com testes automatizados (sem chamada real em vídeo de várias horas).

## O que aprendi

- **Desenvolvimento guiado por testes (TDD):** escrever os testes antes do código ajudou a prever casos de erro (URL inválida, chave de cache perigosa, tempo inventado pelo modelo) antes da implementação.
- **Mocks vs. chamadas reais:** simular rede e API deixou os 98 testes rápidos (< 1 s) e gratuitos, mas só o teste real revelou erros 503 de sobrecarga do Gemini — o que levou a adicionar retry com espera progressiva.
- **Não confiar cegamente na saída de LLMs:** no modo `capitulos`, em vez de aceitar qualquer timestamp devolvido pelo modelo, o código confere cada marcador contra a transcrição real antes de gerar o link.
- **Segurança básica em projetos com API:** validação de entrada, chaves exclusivamente em `.env` fora do Git, proteção contra instruções maliciosas dentro do texto resumido e aviso claro sobre privacidade no free tier.
- **Evolução incremental:** manter cada módulo com uma responsabilidade pequena permitiu adicionar novos modos e capítulos clicáveis sem reescrever o projeto inteiro.
