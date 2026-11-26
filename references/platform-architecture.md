# Arquitetura Padrão da Plataforma de Estudos

A plataforma é montada a partir do template fixo em `assets/template/` e montada pelo script `scripts/build_course.py`, que combina os arquivos do template com o `course-data.js` gerado a partir das respostas do aluno.

---

## 1. Estrutura de Diretórios na Pasta do Curso

```text
<pasta_do_curso>/
├── index.html                  # SPA limpa e offline (CSS próprio + JS + SVG inline)
├── course-data.js              # Dados completos do curso (window.COURSE = {...})
├── server.py                   # Servidor HTTP local (porta 8000-8019, Range 206, API de progresso)
├── iniciar_plataforma.bat      # Launcher 1-clique para Windows
├── progresso.json              # Criado automaticamente ao estudar (estado + segundo do vídeo)
├── README.md                   # Mapa do curso, cronograma semanal e instruções
├── videos/                     # Vídeos MP4 (m1_l1.mp4, ...) [se videoMode === "local"]
├── docs_normas/                # PDFs públicos validados [se ativado]
└── labs/                       # Atividades práticas, datasets, scripts do tema [se ativado]
```

---

## 2. Princípios Visuais e de UX (`assets/template/index.html`)

1. **Sala de Aula Clara (padrão) + Modo Escuro discreto:**
   - Canvas claro limpo (`#ffffff` / `#f6f7f9`) com foco no vídeo em 16:9 e lista lateral de módulos à direita.
   - Botão discreto de alternância claro/escuro no canto superior direito (`localStorage` `pcb:theme`).
   - **Sem dependências externas:** zero Tailwind CDN, zero Google Fonts obrigatórias — abre exatamente igual com ou sem internet.
   - **Zero AI Slop:** zero emojis na interface, zero chips falsos de telemetria (`Online`, `XP`, `Patentes` decorativos) e zero botão de "Backup".
2. **Cor de destaque por área (`accent`):**
   - `tech` / `ia` / `seguranca` / `programacao`: `#2563eb` (Azul)
   - `engenharia` / `arquitetura` / `exatas`: `#0f766e` (Verde-petróleo)
   - `direito` / `humanas`: `#881337` (Vinho)
   - `financas` / `negocios`: `#b45309` (Âmbar)
   - `idiomas`: `#4f46e5` (Índigo)
   - `saude` / `biologicas`: `#047857` (Esmeralda)
   - `design` / `musica` / `arte`: `#be185d` (Magenta)

---

## 3. Salvamento Automático e Retomada Exata

- **Dupla persistência sem botão de Backup:**
  - `server.py` expõe `GET /api/progress` e `POST /api/progress`, gravando atomicamente em `progresso.json` na pasta do curso (assim o progresso sobrevive à troca de porta, de navegador ou limpeza de cache).
  - `localStorage` (`pcb:<course.id>`) atua como espelho automático (e fallback quando aberto em `file://`).
  - O cabeçalho exibe apenas um indicador discreto `Salvo`. A opção de recomeçar do zero fica no rodapé do modal de Cronograma.
- **Retomada do vídeo:**
  - Grava `S.pos[lesson.key] = { t, d }` a cada 1 segundo durante a reprodução, ao pausar e no `pagehide`/`visibilitychange` (com `keepalive: true`).
  - `server.py` implementa HTTP `206 Partial Content` (`Accept-Ranges: bytes`) para que `<video>` local faça seek imediato para o segundo salvo ao reabrir a página.
  - Ao abrir, a plataforma carrega direto a última aula acessada (`S.last`), posiciona o vídeo no segundo salvo e exibe um aviso discreto com o botão *"Começar do início"*.
  - Aos 92% de duração, marca a aula como concluída automaticamente.

---

## 4. Comandos de Laboratório Prontos para Colar

- Em cada módulo com laboratório em script local (`lab.script`, ex.: `"labs/lab01_ml_do_zero.py"`):
  - `build_course.py` grava `courseRoot` e `pythonCmd` em `course-data.js`, e `server.py` também fornece os valores atualizados em `GET /api/info`.
  - A aba **Laboratório** monta automaticamente o comando completo entre aspas:
    `python "C:\caminho\completo\do\curso\labs\lab01_ml_do_zero.py"`
  - O aluno pode colar esse comando em qualquer terminal (PowerShell, CMD ou Terminal do Windows), em qualquer diretório.
- **Regra para os scripts gerados em `labs/`:** todo script que lê arquivos auxiliares (como `.txt`, `.csv`, `.json`) **deve** resolver caminhos usando `os.path.dirname(os.path.abspath(__file__))`, nunca caminhos relativos ao diretório atual.
- **Validação flexível de resposta (`lab.answerType`):**
  - `"flag"`: comparação exata (ex.: `FLAG{...}`).
  - `"text"`: comparação normalizada sem acentos, maiúsculas ou espaços extras (`lab.answers`).
  - `"number"`: comparação numérica com tolerância configurável (`lab.tolerance`).

---

## 5. Schema do Arquivo `course.json` (Entrada do `build_course.py`)

```jsonc
{
  "id": "slug-unico-do-curso",
  "title": "Nome do Curso",
  "subtitle": "Descrição curta do objetivo do curso",
  "domain": "tech | engenharia | direito | financas | idiomas | saude | design",
  "videoMode": "local | youtube",
  "progression": {
    "mode": "locked_hybrid | locked_quiz | free | checklist",
    "cutoff": 80
  },
  "schedule": {
    "label": "1 hora por dia · Método 15/40/5",
    "lessonsPerSession": 1,
    "sessionsPerWeek": 5
  },
  "extras": [
    {
      "button": "Rótulo do botão no topo (opcional)",
      "title": "Título do modal",
      "description": "Subtítulo opcional",
      "icon": "milestone | book | calendar",
      "items": [
        { "label": "Marco ou tópico", "text": "Explicação curta" }
      ]
    }
  ],
  "modules": [
    {
      "id": 1,
      "title": "Título do Módulo",
      "subtitle": "Subtítulo curto",
      "pdfs": [
        { "file": "norma.pdf", "title": "Título legível", "source": "Órgão / Fonte oficial" }
      ],
      "links": [
        { "title": "Documentação oficial", "url": "https://...", "source": "Domínio" }
      ],
      "lab": {
        "title": "Título da atividade prática",
        "description": "O que o aluno vai fazer",
        "steps": ["Passo 1", "Passo 2"],
        "script": "labs/lab01_exemplo.py",
        "answerType": "flag | text | number",
        "answerLabel": "Rótulo do campo de resposta",
        "placeholder": "Exemplo esperado",
        "answers": ["FLAG{EXEMPLO}"],
        "tolerance": 0.05
      },
      "lessons": [
        {
          "key": "m1_l1",
          "title": "Título da aula",
          "author": "Canal / Autor",
          "duration": "12:30",
          "ytId": "ID_VALIDADO_11_CHARS",
          "description": "Contextualização opcional",
          "summary": ["Ponto direto 1", "Ponto direto 2"],
          "cheatSheet": "Resumo copiável em bloco monoespaçado",
          "pdfs": [],
          "links": []
        }
      ],
      "quiz": [
        {
          "q": "Enunciado da questão?",
          "options": ["Opção A", "Opção B", "Opção C", "Opção D"],
          "correct": 1,
          "explanation": "Por que esta é a resposta correta."
        }
      ]
    }
  ]
}
```
