# Personal Course Builder

> Uma skill para agentes de IA que transforma **qualquer assunto** em uma plataforma de estudos pessoal, limpa e **100% local** (HTML + servidor leve + vídeos em MP4 ou indexados + PDFs públicos + laboratórios práticos).

Você diz o que quer aprender. A skill entrevista você, desenha a grade curricular, busca vídeos e documentos reais, baixa tudo na qualidade escolhida e monta uma plataforma pronta para abrir com um clique — salvando automaticamente o progresso e o ponto exato onde você parou em cada vídeo.

---

## Como funciona na prática

| Tela principal da aula (tema claro padrão) | Modo escuro discreto |
| :---: | :---: |
| ![Tela principal da aula no tema claro](docs/images/aula-clara.png) | ![Tela principal da aula no modo escuro](docs/images/modo-escuro.png) |

| Laboratório com comando absoluto pronto para colar | Prova do módulo com correção explicada |
| :---: | :---: |
| ![Aba Laboratório com comando completo](docs/images/laboratorio.png) | ![Aba Prova do módulo](docs/images/prova.png) |

---

## Sumário

- [O que ela faz](#o-que-ela-faz)
- [Por que ela existe](#por-que-ela-existe)
- [Como funciona (5 fases)](#como-funciona-5-fases)
- [Estrutura do repositório](#estrutura-do-repositório)
- [O que a skill entrega](#o-que-a-skill-entrega)
- [Scripts da skill](#scripts-da-skill)
- [Instalação](#instalação)
- [Como usar](#como-usar)
- [Modos de progressão e cores por área](#modos-de-progressão-e-cores-por-área)
- [Princípios e limites](#princípios-e-limites)

---

## O que ela faz

- **Entrevista guiada** (11 perguntas objetivas) para mapear tema, nível, objetivo, idioma, estilo de aprendizado, disponibilidade, download vs. indexação dos vídeos e qualidade mínima (a partir de 720p).
- **Desenho curricular** calibrado para o tempo disponível, de 30 minutos por dia a trilhas intensivas.
- **Curadoria real e atualizada de vídeos:** busca no YouTube via `oembed` exibindo data de publicação, duração e visualizações, com filtro por idade máxima (`--max-age-years` / `--this-year`) para evitar conteúdo defasado.
- **Biblioteca de PDFs públicos vigentes:** busca normas, manuais e guias na edição mais recente da fonte oficial, valida pela assinatura `%PDF-`, registra `pdf_year` e `last_modified` e permite leitura dentro da própria plataforma.
- **Interface limpa de sala de aula**, 100% offline (sem CDN externo), clara por padrão com alternância discreta para modo escuro e cor de destaque por área.
- **Salvamento automático em disco (`progresso.json`)** — lembra a última aula aberta, o segundo exato do vídeo, notas de provas, laboratórios e anotações sem precisar de botão de backup.
- **Laboratórios práticos** locais com comando absoluto pronto para copiar e colar em qualquer terminal.

Funciona para tecnologia, engenharia, direito, finanças, idiomas, saúde, música e qualquer outra área.

## Por que ela existe

A skill nasceu de problemas reais enfrentados ao construir plataformas de estudo locais:

| Problema | Causa | Solução incorporada |
| :--- | :--- | :--- |
| Vídeos que dão 404 | A IA inventa IDs de vídeo do YouTube | Todo vídeo passa por busca real e validação via endpoint `oembed` |
| **Erro 153** do player do YouTube | Em `file://` o navegador omite `Referer` e envia `Origin: null` | Opção de baixar em `.mp4` (mínimo 720p) para `<video>` nativo + `server.py` com `Referrer-Policy` adequada |
| Perder o ponto do vídeo ou progresso | `localStorage` muda quando a porta muda ou o navegador limpa cache | `server.py` com suporte a HTTP `206 Range` e gravação automática em `progresso.json` na pasta do curso |
| Comando do laboratório falhar ao colar | Caminhos relativos como `python labs/lab01.py` quebram fora da pasta raiz | `build_course.py` e `/api/info` montam o comando com caminho absoluto entre aspas |
| "PDFs" que são páginas de erro | URLs públicas que redirecionam ou retornam HTML | Conferência dos bytes iniciais `%PDF-` antes de salvar |

## Como funciona (5 fases)

```mermaid
flowchart LR
    A["1. Entrevista"] --> B["2. Currículo"]
    B --> C["3. Mídia e PDFs"]
    C --> D["4. Template + Labs"]
    D --> E["5. Verificação"]
```

1. **Entrevista.** Mapeia o aluno com perguntas objetivas — incluindo se prefere baixar os vídeos localmente ou apenas indexar, e em qual qualidade baixar (`720p`, `1080p` ou `best`, com piso mínimo de `720p`).
2. **Arquitetura curricular.** Define módulos, aulas, provas, desafios e PDFs. Ajusta o tamanho das aulas ao tempo livre (`30 min/dia`, `1 h/dia` no método **15/40/5**, ou `2 h+/dia`).
3. **Curadoria e download.** Busca e valida vídeos, baixa MP4 na qualidade escolhida (se modo local) e PDFs públicos válidos.
4. **Montagem via template.** Gera os scripts de `labs/` e um `course.json`, e roda `scripts/build_course.py` para gerar a plataforma pronta a partir de `assets/template/`.
5. **Verificação.** Valida sintaxe Python, presença dos vídeos/PDFs/labs e testa os comandos de laboratório fora da pasta raiz.

## Estrutura do repositório

```text
personal-course-builder/
├── SKILL.md                          # Instruções principais da skill (fluxo em 5 fases)
├── README.md                         # Este arquivo
├── LICENSE                           # GNU AGPL-3.0
├── .gitignore
├── assets/
│   └── template/
│       ├── index.html                # Interface limpa reutilizável (claro/escuro, offline)
│       ├── server.py                 # Servidor HTTP com Range 206 e API de progresso
│       └── iniciar_plataforma.bat    # Launcher de 1 clique para Windows
├── docs/
│   └── images/                       # Capturas reais da plataforma em funcionamento
├── references/
│   ├── interview-map.md              # Questionário diagnóstico (11 perguntas)
│   └── platform-architecture.md      # Arquitetura e schema do course.json
└── scripts/
    ├── fetch_course_media.py         # CLI: buscar/validar vídeos, baixar MP4 (>=720p) e PDFs
    └── build_course.py               # CLI: monta e valida a pasta final do curso
```

## O que a skill entrega

Cada curso gerado segue esta estrutura:

```text
<pasta_do_curso>/
├── index.html                  # SPA limpa e offline
├── course-data.js              # Ementa, resumos, provas, labs e caminhos do curso
├── server.py                   # Servidor HTTP local (porta 8000–8019) + progresso.json
├── iniciar_plataforma.bat      # Launcher de 1 clique para Windows
├── progresso.json              # Criado automaticamente conforme você estuda
├── README.md                   # Mapa do curso e instruções
├── videos/                     # MP4 baixados (se modo local)
├── docs_normas/                # PDFs públicos validados (se ativado)
└── labs/                       # Atividades práticas do tema (se ativado)
```

### Destaques da plataforma (`index.html`)

- **Retomada automática do vídeo:** ao voltar à plataforma, abre direto na última aula e no segundo exato onde você parou, com opção de reiniciar do começo.
- **Salvamento contínuo local:** salva automaticamente em `progresso.json` na pasta do curso (e espelha no `localStorage`). Se você copiar a pasta para outro PC, seu progresso vai junto.
- **Player híbrido:** usa `<video>` nativo para MP4 locais (com velocidades `1x` a `2x`) e alterna automaticamente para o embed do YouTube no modo indexado ou caso falte algum arquivo local.
- **Abas organizadas abaixo do vídeo:** *Visão geral* (resumo e pontos-chave copiáveis), *Materiais* (com leitor de PDF integrado no próprio navegador), *Laboratório*, *Prova* e *Anotações* salvas por aula.
- **Cronograma pessoal:** organiza as sessões por semana conforme sua disponibilidade e permite recomeçar do zero quando quiser.

## Scripts da skill

Ferramentas em Python sem dependências externas (o `yt-dlp` é instalado via `pip` quando necessário; o `download-yt` usa `ffmpeg`/`ffprobe` no `PATH`).

```bash
# 1. Buscar vídeos reais, recentes e validados via oEmbed
python scripts/fetch_course_media.py search-yt --query "introdução a drenagem rodoviária" --max-age-years 2 --max 6

# 2. Baixar vídeos (qualidade: 720p [padrão mínimo], 1080p ou best)
python scripts/fetch_course_media.py download-yt --manifest videos_manifest.json --out-dir meu_curso/videos --quality 1080p

# 3. Baixar e validar PDFs públicos
python scripts/fetch_course_media.py download-pdfs --manifest pdfs_manifest.json --out-dir meu_curso/docs_normas

# 4. Montar e validar a pasta do curso a partir de course.json
python scripts/build_course.py --data course.json --out-dir meu_curso
```

## Instalação

Copie os arquivos da skill para o diretório de skills do seu agente (no Windows / Antigravity):

```powershell
$dest = "$env:USERPROFILE\.gemini\config\skills\personal-course-builder"
New-Item -ItemType Directory -Force $dest | Out-Null
Copy-Item SKILL.md $dest -Force
Copy-Item -Recurse assets, references, scripts $dest -Force
```

Requisitos para o fluxo completo: Python 3.9+, `ffmpeg` (e `ffprobe`) no `PATH` e acesso à internet na etapa de curadoria.

## Como usar

Em uma conversa com o agente, peça o curso que você quer estudar:

> *"Monte um curso pessoal de Engenharia Rodoviária com normas públicas do DNIT."*
>
> *"Quero uma plataforma de estudos de inglês para entrevistas de emprego, 30 minutos por dia."*

O agente conduz a entrevista, baixa ou indexa os materiais escolhidos e entrega a pasta pronta. Para estudar, dê dois cliques em `iniciar_plataforma.bat` (ou rode `python server.py`).

## Modos de progressão e cores por área

| Modo | Comportamento |
| :--- | :--- |
| `locked_hybrid` | Próximo módulo abre após nota mínima na prova e conclusão do laboratório |
| `locked_quiz` | Próximo módulo abre após aprovação na prova |
| `free` | Todos os módulos abertos desde o início, com provas e labs opcionais |
| `checklist` | Aulas livres com marcação de concluído e anotações |

A cor de destaque se adapta automaticamente ao domínio do curso (`#2563eb` azul em tecnologia, `#0f766e` verde-petróleo em engenharia, `#881337` vinho em direito, `#b45309` âmbar em finanças, `#4f46e5` índigo em idiomas, `#047857` esmeralda em saúde e `#be185d` magenta em design/música).

## Princípios e limites

1. **Entrevista primeiro, construção depois.** Nada de adivinhar ritmo, idioma, qualidade ou formato de vídeo.
2. **Zero alucinação de mídia.** Vídeo só entra após passar no `oembed`, e PDF só se começar com `%PDF-`.
3. **Atualidade obrigatória.** Conteúdos são verificados na web no ano corrente; vídeos dinâmicos passam por filtro de idade e PDFs priorizam sempre a edição vigente na fonte oficial.
4. **Apenas conteúdo público e autorizado.** Fontes governamentais, acadêmicas abertas, órgãos normativos de acesso livre e documentação oficial gratuita. **Nunca** material pirateado.
5. **Entrega sem atrito.** Tudo pronto na pasta escolhida, com comandos copiáveis e salvamento local automático.

> [!NOTE]
> O download de vídeos do YouTube é destinado exclusivamente a **uso pessoal e offline**. Respeite os termos de uso do YouTube e os direitos autorais dos criadores. Não redistribua os vídeos baixados.
