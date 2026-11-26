# Personal Course Builder

> Uma skill para agentes de IA que transforma **qualquer assunto** em uma plataforma de estudos pessoal, completa e **100% local** (HTML + servidor leve + vídeos em MP4 + PDFs públicos + laboratórios).

Você diz o que quer aprender. A skill entrevista você, desenha a grade curricular, busca vídeos e documentos reais, baixa tudo para o seu disco e gera uma plataforma pronta para abrir com um clique, com progressão, provas, desafios práticos e cronograma pessoal.

---

## Sumário

- [O que ela faz](#o-que-ela-faz)
- [Por que ela existe](#por-que-ela-existe)
- [Como funciona (5 fases)](#como-funciona-5-fases)
- [Estrutura do repositório](#estrutura-do-repositório)
- [O que a skill entrega](#o-que-a-skill-entrega)
- [Script de mídia (`fetch_course_media.py`)](#script-de-mídia-fetch_course_mediapy)
- [Instalação](#instalação)
- [Como usar](#como-usar)
- [Modos de progressão](#modos-de-progressão)
- [Identidade visual por área](#identidade-visual-por-área)
- [Princípios e limites](#princípios-e-limites)
- [Roadmap](#roadmap)
- [Origem do projeto](#origem-do-projeto)

---

## O que ela faz

- **Entrevista guiada** (10 perguntas com opções prontas) para mapear tema, nível, objetivo, idioma, estilo de aprendizado, disponibilidade e preferências visuais.
- **Desenho curricular** calibrado para o tempo disponível, de 30 minutos por dia a trilhas intensivas.
- **Curadoria real de vídeos** do YouTube, validados antes de entrarem no curso.
- **Biblioteca de PDFs públicos** (normas, manuais, guias, leis), validados e baixados localmente.
- **Plataforma web em um único `index.html`** com player, resumos, cheat sheets, provas, desafios, notas, cronograma e backup do progresso.
- **Laboratórios práticos** locais quando o tema pede (scripts, simuladores, planilhas, datasets).

Funciona para tecnologia, engenharia, direito, finanças, idiomas, saúde, música e qualquer outra área.

## Por que ela existe

A skill nasceu de problemas reais enfrentados ao construir uma plataforma de estudos de Segurança Ofensiva. Cada recurso abaixo resolve um deles:

| Problema | Causa | Solução incorporada |
| :--- | :--- | :--- |
| Vídeos que dão 404 | A IA inventa IDs de vídeo do YouTube | Todo vídeo passa por busca real e validação via endpoint `oembed` |
| **Erro 153** do player do YouTube | Em `file://` o navegador não envia `Referer` e manda `Origin: null` | Vídeos baixados em `.mp4` para o player nativo `<video>`, mais um `server.py` com `Referrer-Policy` adequada |
| HTTP 403 no `yt-dlp` | Versões antigas ou cliente padrão bloqueado | `yt-dlp` atualizado e `player_client=android,web` |
| "PDFs" que são páginas de erro | URLs públicas que redirecionam ou retornam HTML | Conferência da assinatura `%PDF-` antes de salvar |

## Como funciona (5 fases)

```mermaid
flowchart LR
    A["1. Entrevista"] --> B["2. Currículo"]
    B --> C["3. Curadoria de mídia"]
    C --> D["4. Plataforma HTML + Labs"]
    D --> E["5. Verificação"]
```

1. **Entrevista.** Mapeia o aluno com perguntas objetivas, sem adivinhar preferências.
2. **Arquitetura curricular.** Define módulos, aulas, provas, desafios e a lista de normas necessárias. A duração das aulas segue o tempo disponível:
   - `30 min/dia`: vídeos de 10 a 15 min e uma atividade rápida por aula.
   - `1 h/dia`: método **15/40/5** (15 min de teoria, 40 min de prática, 5 min de notas).
   - `2 h+/dia` ou fins de semana: blocos aprofundados, projetos completos e leituras extensas.
3. **Curadoria e download.** Busca e valida vídeos, baixa os MP4 e os PDFs públicos, e descarta tudo que não passar na validação.
4. **Construção.** Gera `index.html`, `server.py`, `iniciar_plataforma.bat`, `labs/` e `README.md` do curso.
5. **Verificação.** Confere a sintaxe dos scripts, os tamanhos dos arquivos e se todos os caminhos citados no HTML existem no disco.

## Estrutura do repositório

```text
personal-course-builder/
├── SKILL.md                          # Instruções principais da skill (fluxo em 5 fases)
├── README.md                         # Este arquivo
├── .gitignore
├── references/
│   ├── interview-map.md              # Questionário diagnóstico (10 perguntas) e tabela de adaptação
│   └── platform-architecture.md      # Blueprint da plataforma gerada
└── scripts/
    └── fetch_course_media.py         # CLI: buscar/validar vídeos, baixar vídeos e PDFs
```

## O que a skill entrega

Cada curso gerado segue esta estrutura:

```text
<pasta_do_curso>/
├── index.html                  # SPA autossuficiente (HTML5 + Tailwind + JS + localStorage)
├── server.py                   # Servidor HTTP local (porta 8000 com fallback até 8009)
├── iniciar_plataforma.bat      # Launcher de 1 clique para Windows
├── README.md                   # Mapa do curso, cronograma semanal e instruções
├── videos/                     # MP4 baixados (m1_l1.mp4, m1_l2.mp4, ...)
├── docs_normas/                # PDFs públicos validados
└── labs/                       # Atividades práticas do tema
```

### O que há dentro da plataforma (`index.html`)

- **Cabeçalho e estado do aluno:** nome do curso, XP e patentes (ou só a porcentagem de conclusão) e backup/restauração do progresso em JSON.
- **Navegação lateral** de módulos, com desbloqueio conforme o modo de progressão.
- **Player híbrido:** `<video>` HTML5 nativo com velocidade 1x, 1.25x, 1.5x e 2x. Se o vídeo local não existir, ele troca sozinho para o embed do YouTube, que também tem o botão "Abrir no YouTube".
- **Painel da aula:** resumo técnico objetivo, cheat sheet copiável e leitura complementar com os PDFs do módulo.
- **Provas e desafios:** múltipla escolha com nota de corte configurável (padrão 80%) e explicação de cada alternativa. O desafio prático muda com a área:
  - tecnologia: submissão de `FLAG{...}` ou saída de um script;
  - engenharia, direito, idiomas e finanças: estudo de caso numérico, cálculo normativo, tradução ou resposta-chave.
- **Cronograma pessoal**, calculado pela disponibilidade informada.
- **Biblioteca de normas e PDFs** e **bloco de notas / sandbox** do tema.

## Script de mídia (`fetch_course_media.py`)

Ferramenta de linha de comando em Python, **sem dependências além da biblioteca padrão**. O `yt-dlp` é instalado via `pip` quando preciso. O `download-yt` também precisa do `ffmpeg` no `PATH` para juntar áudio e vídeo.

```bash
# 1. Buscar vídeos reais e validados
python scripts/fetch_course_media.py search-yt --query "introdução a drenagem rodoviária" --max 6

# 2. Baixar vídeos de um manifesto (MP4 até 720p)
python scripts/fetch_course_media.py download-yt --manifest videos_manifest.json --out-dir meu_curso/videos

# 3. Baixar e validar PDFs públicos
python scripts/fetch_course_media.py download-pdfs --manifest pdfs_manifest.json --out-dir meu_curso/docs_normas
```

Formato dos manifestos:

```jsonc
// videos_manifest.json
[
  { "key": "m1_l1", "id": "ID_DO_VIDEO_VALIDADO", "title": "Título opcional" }
]

// pdfs_manifest.json
[
  { "filename": "norma_exemplo.pdf", "url": "https://fonte-oficial.gov.br/arquivo.pdf" }
]
```

| Subcomando | Função | Garantia |
| :--- | :--- | :--- |
| `search-yt` | Busca no YouTube e valida cada resultado via `oembed` | Nenhum ID inventado |
| `download-yt` | Baixa MP4 (≤ 720p) com `yt-dlp` e `ffmpeg`, pulando arquivos já existentes | Arquivo com mais de 512 KB, senão marcado como incompleto |
| `download-pdfs` | Baixa PDFs públicos | Só salva se os primeiros bytes forem `%PDF-` |

## Instalação

Copie esta pasta para o diretório de skills do seu agente. Para o Antigravity, no Windows:

```powershell
Copy-Item -Recurse . "$env:USERPROFILE\.gemini\config\skills\personal-course-builder"
```

Requisitos para o fluxo completo: Python 3.9 ou superior, `ffmpeg` no `PATH` e acesso à internet na fase de curadoria.

## Como usar

Em uma conversa com o agente, peça algo como:

> *"Monte um curso pessoal de Engenharia Rodoviária com normas públicas do DNIT."*
>
> *"Quero uma plataforma de estudos de inglês para entrevistas de emprego, 30 minutos por dia."*

O agente conduz a entrevista e entrega a pasta do curso pronta. Para estudar, rode o `iniciar_plataforma.bat` (ou `python server.py`) e abra o endereço mostrado no terminal, normalmente `http://localhost:8000`.

## Modos de progressão

| Modo | Comportamento |
| :--- | :--- |
| `locked_hybrid` | Próximo módulo só abre após nota mínima na prova **e/ou** conclusão do desafio prático, com XP e patentes |
| `locked_quiz` | Próximo módulo abre após aprovação na prova |
| `free_gamified` | Tudo aberto, com XP, provas opcionais e badges |
| `checklist` | Lista de aulas com marcação de concluído e anotações |

## Identidade visual por área

| Área | Tema | Cores principais |
| :--- | :--- | :--- |
| Tecnologia, hacking, IA | Terminal Pro | `#030712`, ciano `#06b6d4`, verde `#10b981` |
| Engenharia, arquitetura, exatas | Blueprint Técnico | `#0b1320`, azul `#38bdf8`, âmbar `#f59e0b` |
| Direito, negócios, idiomas, humanas | Acadêmico Clean Dark/Slate | `#0f172a`, índigo `#818cf8`, dourado `#fbbf24` |
| Design, criatividade, música | Studio Criativo | `#09090b`, magenta `#ec4899`, roxo `#a855f7` |

## Princípios e limites

1. **Entrevista primeiro, construção depois.** Nada de adivinhar ritmo, idioma ou formato.
2. **Zero alucinação de mídia.** Vídeo só entra se passar no `oembed`, e PDF só se tiver a assinatura `%PDF-`.
3. **Apenas conteúdo público e autorizado.** Fontes governamentais, acadêmicas abertas, órgãos normativos de acesso livre, documentação oficial gratuita ou material com licença aberta. **Nunca** material pirateado.
4. **Entrega sem atrito.** O aluno não deve precisar configurar nada manualmente.

> [!NOTE]
> O download de vídeos do YouTube é para **uso pessoal e offline**. Respeite os termos de uso do YouTube e os direitos autorais dos criadores. Não redistribua os vídeos baixados.

## Roadmap

- [ ] Template base parametrizável (`index.html`, `server.py`, `iniciar_plataforma.bat`) em `resources/`.
- [ ] Flashcards com repetição espaçada (estilo Anki) para idiomas, direito e certificações.
- [ ] Leitor de PDF integrado, para ler normas ao lado do resumo da aula.
- [ ] Script de instalação e atualização da skill, ou empacotamento como plugin.
- [ ] Teste de ponta a ponta com um curso fora de TI (por exemplo, Engenharia Rodoviária com normas do DNIT).

## Origem do projeto

A skill foi extraída da plataforma de estudos de Segurança Ofensiva construída em `off_sec`, onde os problemas de mídia e de uso local descritos acima foram encontrados e resolvidos.
