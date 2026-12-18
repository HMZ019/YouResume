# Projeto 4: resumidor de textos e vídeos do YouTube

## Objetivo

Um resumidor de textos e vídeos do YouTube para o meu GitHub e o LinkedIn.

## Sobre mim

Humberto, 18 anos, de Manaus, Técnico em Mecatrônica, iniciante buscando atuar como programador.

## Ambiente

- Windows 11; comandos para eu rodar em PowerShell.
- Responda em português do Brasil.
- Pergunte antes de fazer commit, push ou deploy, apagar dados ou publicar algo.
- Confira a documentação atual das bibliotecas antes de usar a API.

## Stack e escopo

Stack: Python 3.11+, youtube-transcript-api (uso atual: YouTubeTranscriptApi().fetch(video_id), com o ID e não a URL), google-genai (Gemini), python-dotenv; interface em CLI com Typer ou Streamlit. O nome do modelo fica em GEMINI_MODEL no .env.

## Funcionalidades

- Receber uma URL do YouTube ou um texto colado
- Extrair o ID, buscar a transcrição com languages=['pt','pt-BR','en'] e resumir em tópicos
- Cache em arquivo ou SQLite para não repetir chamadas
- Para transcrições longas, resumir em partes e depois juntar (map-reduce)

## Regras

- Tratar TranscriptsDisabled, NoTranscriptFound e IpBlocked com mensagens claras
- Rodar local: IPs de nuvem costumam ser bloqueados pelo YouTube
- No README, avisar que é uso pessoal e educacional e que a biblioteca usa uma parte não documentada do YouTube, podendo quebrar
- Não enviar dados pessoais ao free tier do Gemini

## Como trabalhar

1. Primeiro, me mostre o plano em etapas pequenas e espere minha aprovação.
2. Depois, faça uma etapa por vez e me diga como testar.
3. Ao fim de cada etapa, sugira uma mensagem de commit.
4. Chaves e tokens só em .env (com .env.example e .gitignore criados antes do primeiro commit). Nunca suba segredos.
5. Ao final, gere um README.md com descrição, print, tecnologias, como rodar, limitações e o que aprendi.

Sou iniciante: explique cada passo em poucas linhas. Gaste poucos tokens: não releia arquivos sem necessidade e não explique o que eu não pedir.

## Skills

Antes de agir, carregue a skill que se aplica à etapa:

- `brainstorming`: antes de planejar ou criar qualquer funcionalidade.
- `ponytail`: ao escrever código: a menor solução que resolve por inteiro.
- `systematic-debugging`: diante de erro ou comportamento estranho, antes de corrigir.
- `verification-before-completion`: antes de dizer que está pronto: rodar e mostrar o resultado.
- `code-review-and-quality`: antes de cada commit.
- `test-driven-development`: extração do ID, cache e erros de transcrição.
- `security-and-hardening`: chave da API e URL digitada pelo usuário.

## Notas da pesquisa (16/12/2026)

Limites, preços e versões mudam. "Não verificado" é estimativa: teste antes de tratar como fato.

**Linguagem:** Python.

**Stack:** `youtube-transcript-api` 1.2.6 (03/12/2026, [PyPI](https://pypi.org/project/youtube-transcript-api/)), `google-genai`, `python-dotenv`, CLI ou Streamlit.

**LLM/API:** Gemini (contexto longo permite uma chamada só); Groq só com map-reduce, porque 8K tokens por minuto é menos que muitas transcrições; Ollama como alternativa offline.

**Requisitos:** laptop, chave do AI Studio; plano B sem legenda é transcrever o áudio com Whisper (`faster-whisper` local ou Groq Whisper, 7,2K segundos de áudio/dia; `faster-whisper` **não verificado**).

**Custo:** R$ 0.

**Dificuldade:** fácil a média.

**Escopo de 1 dia:** recebe URL ou texto, extrai a transcrição, resume em tópicos, com cache em arquivo ou SQLite.

**Armadilhas:** o uso atual é `YouTubeTranscriptApi().fetch(video_id)` com o ID, não a URL; a biblioteca usa uma parte não documentada do YouTube, pode quebrar a qualquer momento e o YouTube bloqueia a maioria dos IPs de AWS, GCP e Azure, então não hospede em nuvem grátis ([README](https://github.com/jdepoix/youtube-transcript-api)). A API oficial `captions.download` exige permissão de edição do vídeo e OAuth, logo não serve para vídeos de terceiros ([documentação](https://developers.google.com/youtube/v3/docs/captions/download)). Trate `TranscriptsDisabled`, `NoTranscriptFound` e `IpBlocked`, use `languages=['pt','pt-BR','en']` e lembre que legendas automáticas vêm sem pontuação. **Termos de serviço do YouTube: não verificados**; deixe no README que é uso pessoal/educacional e não faça scraping em massa. Alternativa limpa: o usuário cola a transcrição.

**Segurança:** chave em `.env`; não envie dados pessoais ao free tier (ver seção transversal).

## LLM, limites e chaves

**Qual LLM usar.** Para os projetos que precisam de LLM (1, 4, 8, 12, 13), o padrão é Gemini no free tier, porque tem contexto longo, embeddings gratuitos e SDK atual. A tabela de preços lista como gratuitos o 3.1 Flash-Lite, o 3 Flash Preview, o 2.5 Pro, o 2.5 Flash, o 2.5 Flash-Lite e o Gemma 4; o 3.1 Pro Preview não tem free tier, e os modelos 2.0 Flash e 2.0 Flash-Lite foram desligados em 01/06/2026 ([Gemini pricing](https://ai.google.dev/gemini-api/docs/pricing)). Há conflito de nomes entre fontes (a página oficial cita "Gemini 3.5 Flash", um blog cita "3.8 Flash"): confirme a lista no AI Studio no dia. Os limites valem por projeto, não por chave, então criar várias chaves não ajuda; o RPD zera à meia-noite do Pacífico ([rate limits](https://ai.google.dev/gemini-api/docs/rate-limits.md.txt)). O segundo plano é o Groq (10 RPM, 100 RPD, 8K TPM, 200K TPD em gpt-oss-120b/20b e qwen/qwen3.8-27b), útil para respostas curtas e rápidas, mas não para transcrições longas ([Groq](https://console.groq.com/docs/rate-limits)). O terceiro é o Ollama local: qwen3:4b (2,5 GB), qwen3:8b (5,2 GB), gemma3:4b (3,4 GB), e para português o artigo da PromptQuorum cita também llama3.1:8b e o Maritaca S5 Nano (~4B, 2,8 GB), embora o próprio site avise que não fez benchmark em português ([PromptQuorum](https://www.promptquorum.com/local-llms/best-local-llms-portuguese-language-2026)); em CPU é lento. Anthropic e OpenAI não foram pesquisados: trate como pagos e opcionais. Para economizar tokens: top-k pequeno, chunks curtos, limite de caracteres no prompt, cache de respostas, histórico curto e `max_tokens` baixo.

**Checklist de segurança para chaves.** Crie `.gitignore` com `.env`, `.venv`, `__pycache__`, `*.db` e `secrets.toml` antes do primeiro commit; publique um `.env.example` sem valores; carregue com `python-dotenv` (ou `pydantic-settings`); nunca ponha chave em JavaScript do navegador nem em logs; ative o secret scanning do GitHub e, opcionalmente, `gitleaks` ou `pre-commit` (não verificados); se uma chave vazar, **revogue e gere outra** (apagar o arquivo não basta, o histórico do Git guarda o segredo); trate 429 com espera e retry exponencial; guarde o nome do modelo em `GEMINI_MODEL`. No free tier do Gemini o conteúdo pode ser usado para melhorar produtos do Google ([Gemini pricing](https://ai.google.dev/gemini-api/docs/pricing)): não envie dados pessoais, código privado ou segredos. Para token do Telegram, chave do Supabase e `service_role`, valem as regras de cada projeto acima.

## Ideias para depois do básico

1. Resumo com marcações de tempo clicáveis (capítulos).
2. Chat com o vídeo: perguntas sobre a transcrição, reaproveitando a lógica do projeto 1.
3. Vários modos de saída: tópicos, flashcards ou plano de estudo.
4. Resumo de uma playlist inteira, com comparativo entre os vídeos.
5. Alternativa sem legenda: transcrever o áudio com Whisper local.
