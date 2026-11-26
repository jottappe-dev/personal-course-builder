# Arquitetura Padrão da Plataforma de Estudos

Todo curso pessoal gerado por esta skill deve seguir uma estrutura previsível, limpa e 100% funcional localmente, adaptando identidade visual, terminologia e laboratórios ao domínio escolhido pelo aluno.

---

## 1. Estrutura de Diretórios na Pasta do Curso

```text
<pasta_do_curso>/
├── index.html                  # SPA completa e autossuficiente (HTML5 + Tailwind + JS)
├── server.py                   # Servidor HTTP local (evita Erro 153 do YouTube e serve PDFs/vídeos)
├── iniciar_plataforma.bat      # Launcher 1-clique para Windows (abre navegador + menu de labs)
├── README.md                   # Mapa do curso, cronograma semanal e instruções
├── videos/                     # Vídeos baixados em MP4 (m1_l1.mp4, m1_l2.mp4...) [se modo local]
├── docs_normas/                # PDFs públicos baixados (normas, manuais, guias) [se ativado]
└── labs/                       # Atividades práticas, datasets, scripts ou simuladores do tema
```

---

## 2. Componentes Obrigatórios do `index.html`

### A. Cabeçalho e Estado do Aluno
- **Identidade do Tema:** Nome do curso e subtítulo alinhados à área (ex.: *Engenharia Civil DNIT*, *OffSec Academy*, *Fluência em Inglês*, *Direito Constitucional*, *Finanças Quantitativas*).
- **Barra de XP & Patentes (Condicional):** Exibida quando o usuário escolher modo com progressão ou gamificação; ocultada ou simplificada para barra de porcentagem `% concluída` no modo minimalista.
- **Botões Globais:**
  - **Cronograma:** Modal ou painel mostrando a distribuição das aulas de acordo com a disponibilidade semanal escolhida pelo usuário.
  - **Biblioteca de Normas / PDFs:** Acesso rápido à pasta `docs_normas/` (se ativada).
  - **Sandbox / Bloco de Notas:** Terminal simulado, editor de notas ou área de rascunho prática contextualizada ao assunto.
  - **Backup (JSON):** Exportar e importar progresso (`localStorage`) + botão de reset com confirmação.

### B. Navegação Lateral de Módulos
- Lista ordenada de módulos.
- **Lógica de Desbloqueio Dinâmica:**
  - Se `progressionMode === 'locked_hybrid'`: próximo módulo só abre após aprovação na prova (`>= cutoff%`) **e/ou** conclusão do desafio prático.
  - Se `progressionMode === 'locked_quiz'`: próximo módulo abre após aprovação na prova.
  - Se `progressionMode === 'free_gamified'` ou `'checklist'`: todos os módulos iniciam desbloqueados.

### C. Player Híbrido Sem Falhas
- **Player Primário Local (`<video controls>`):** Carrega `videos/m{mod}_l{lesson}.mp4` quando baixado localmente. Inclui botões rápidos de velocidade (`1x`, `1.25x`, `1.5x`, `2x`). Funciona tanto em `file://` quanto em `http://localhost:8000`.
- **Fallback YouTube Embed (`<iframe>`):** Inclui `referrerpolicy="strict-origin-when-cross-origin"` e parâmetro `&origin=...` quando servido via HTTP, além de botão externo direto *"Abrir no YouTube"*.
- **Alternador Inteligente:** Se o vídeo local não existir no modo streaming, ativa o YouTube Embed automaticamente sem erro quebrado na tela.

### D. Painel Lateral da Aula (Sem Enrolação)
1. **Resumo Técnico Objetivo:** 3 a 5 bullet points diretos com o núcleo da aula.
2. **Cheat Sheet / Pontos-Chave:** Comandos, fórmulas, artigos de lei, vocabulário ou passos copiáveis com 1 clique.
3. **Leitura Complementar (Normas/PDFs do Módulo):** Links diretos para os PDFs daquele módulo em `docs_normas/` (abrindo em nova aba ou modal leitor `<embed>` / `<iframe>`).

### E. Motor de Avaliação & Prática (Adaptado ao Perfil)
- **Prova do Módulo:** Questões de múltipla escolha bem elaboradas com nota de corte configurável (padrão 80%) e explicação detalhada exibida após o envio (mostrando *por que* cada opção está certa ou errada).
- **Desafio Prático:**
  - Para áreas tech/segurança/programação: submissão de `FLAG{...}` ou saída calculada do script/lab.
  - Para áreas não-tech (ex.: engenharia, direito, idiomas, finanças): resolução de estudo de caso numérico, cálculo normativo, tradução ou resposta-chave validada automaticamente (case-insensitive / normalizada).

---

## 3. Adaptação Estética por Domínio

Escolha uma paleta coerente no Tailwind config do `index.html`:
- **Tecnologia / Hacking / IA:** `Terminal Pro` (`#030712` fundo, acentos `#06b6d4` ciano e `#10b981` verde).
- **Engenharia / Arquitetura / Exatas:** `Blueprint Técnico` (`#0b1320` azul-marinho profundo, acentos `#38bdf8` azul técnico e `#f59e0b` âmbar).
- **Direito / Negócios / Idiomas / Humanas:** `Acadêmico Clean Dark/Slate` (`#0f172a` ardósia, acentos `#818cf8` índigo e `#fbbf24` dourado).
- **Design / Criatividade / Música:** `Studio Criativo` (`#09090b` grafite, acentos `#ec4899` magenta e `#a855f7` roxo).

---

## 4. Servidor Local (`server.py`) & Launcher (`iniciar_plataforma.bat`)

Sempre crie `server.py` na raiz do curso com:
- `Referrer-Policy: strict-origin-when-cross-origin`
- `Access-Control-Allow-Origin: *`
- Fallback de porta (`8000` até `8009`) caso a porta `8000` esteja ocupada por outro curso!
- Abertura automática do navegador (`webbrowser.open(url)`).

E no `iniciar_plataforma.bat`, use `chcp 65001 > nul`, suba `python server.py` e ofereça no menu opções para iniciar os laboratórios ou abrir a pasta `docs_normas/`.
