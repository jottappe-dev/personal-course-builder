---
name: personal-course-builder
description: >-
  Arquiteto de Cursos Pessoais e Plataformas de Estudo Offline/Web em HTML.
  Use sempre que o usuário pedir para montar um curso pessoal, criar uma
  plataforma de estudos completa para qualquer assunto (tecnologia, engenharia,
  direito, finanças, idiomas, saúde, música, etc.), ou solicitar um roteiro
  estruturado com mapeamento de perfil, vídeos do YouTube, PDFs de normas
  públicas, sistema de progressão, provas e atividades práticas.
---

# Personal Course Builder — Arquiteto de Cursos Pessoais

Transforme qualquer tema escolhido pelo usuário em uma plataforma de estudos completa, personalizada, interativa e pronta para uso local (`index.html` + servidor HTTP + vídeos baixados em MP4 + PDFs de normas públicas + laboratórios/atividades).

---

## Princípios Obrigatórios

1. **Entrevista Primeiro, Construção Depois:** Nunca adivinhe preferências de ritmo, idioma, estilo de ensino, sistema de travas ou formato de mídia. Conduza o mapeamento usando `ask_question` com opções claras antes de gerar o curso.
2. **Zero Alucinação de Mídia:** Nunca invente IDs de vídeos do YouTube nem URLs de PDFs. Todo vídeo deve ser validado via `oembed` e todo PDF deve ter cabeçalho `%PDF-` verificado pelo script auxiliar [`fetch_course_media.py`](./scripts/fetch_course_media.py).
3. **Apenas Conteúdo Público e Autorizado:** Para PDFs, normas e manuais, utilize exclusivamente fontes públicas, governamentais, acadêmicas abertas, órgãos normativos com acesso livre (ex.: DNIT, Planalto, OWASP, NIST, RFCs, documentações oficiais gratuitas) ou materiais sob licença aberta. Nunca baixe ou indexe material pirateado.
4. **Entrega "Zero Atrito":** O usuário não deve precisar configurar nada manualmente. Entregue a plataforma HTML, o launcher, os vídeos baixados (quando solicitado), os PDFs validados e as atividades práticas prontos na pasta escolhida.

---

## Fluxo de Execução em 5 Fases

### Fase 1: Mapeamento Completo do Aluno (Entrevista Guiada)
Leia [`references/interview-map.md`](./references/interview-map.md) e aplique as perguntas de mapeamento usando a ferramenta `ask_question`.
- **Regra de ouro:** Sempre ofereça opções objetivas com `(Recommended)` na opção mais equilibrada (a UI já inclui "Other" automaticamente para respostas livres).
- Colete obrigatoriamente:
  1. Tema exato, objetivo final e nível atual do aluno.
  2. Idiomas aceitos (ex.: 100% PT-BR, PT-BR + internacional legendado, inglês direto).
  3. Estilo de aprendizado e formato (vídeo + prática, leitura de normas/PDFs, misto).
  4. Necessidade de PDFs/normas técnicas públicas e download local.
  5. Sistema de progressão e provas (híbrido com corte + desafio, apenas provas, gamificado sem bloqueio, ou checklist livre).
  6. Disponibilidade diária/semanal (para dimensionar duração das aulas e cronograma).
  7. Modo dos vídeos (download local `.mp4` offline sem Erro 153 vs YouTube embed via `server.py`) e pasta de destino.

**Critério de conclusão:** Todas as decisões do mapa respondidas ou confirmadas pelo usuário.

---

### Fase 2: Arquitetura Curricular & Dimensionamento
Com base nas respostas da Fase 1, desenhe a ementa antes de baixar arquivos:
1. **Distribuição por Disponibilidade:**
   - `30 min/dia`: módulos curtos, vídeos de 10–15 min, 1 atividade rápida por aula.
   - `1h/dia`: estrutura padrão 15/40/5 (15 min vídeo/teoria + 40 min prática + 5 min notas), vídeos de 15–30 min.
   - `2h+/dia` ou `Fins de semana`: blocos aprofundados, projetos completos e leituras normativas extensas.
2. **Sequência Pedagógica:** Do alicerce fundamental (Fase 0/Módulo 1) até aplicação real e tópicos avançados de mercado.

**Critério de conclusão:** Lista fechada de módulos, aulas, quizzes, desafios práticos e lista de normas/PDFs necessários.

---

### Fase 3: Curadoria Real e Download de Vídeos & PDFs Públicos
1. **Descoberta e Validação de Vídeos:**
   - Execute `python "<skill_dir>/scripts/fetch_course_media.py" search-yt --query "<termos>"` para encontrar vídeos reais, atualizados e diretos ao ponto no idioma escolhido.
   - Se o usuário escolheu **vídeos baixados localmente** (recomendado para evitar Erro 153 e funcionar offline), monte um arquivo `videos_manifest.json` temporário e execute:
     `python "<skill_dir>/scripts/fetch_course_media.py" download-yt --manifest videos_manifest.json --out-dir "<destino>/videos"`
2. **Descoberta e Download de PDFs / Normas Públicas:**
   - Se o usuário solicitou normas, manuais ou PDFs, pesquise URLs públicas oficiais com `search_web`.
   - Baixe e valide com:
     `python "<skill_dir>/scripts/fetch_course_media.py" download-pdfs --manifest pdfs_manifest.json --out-dir "<destino>/docs_normas"`
   - Descarte qualquer URL que não retorne um PDF válido (`%PDF-`) e busque uma fonte pública alternativa.
3. Remova arquivos temporários de manifesto após concluir os downloads.

**Critério de conclusão:** 100% dos vídeos validados (e baixados com tamanho íntegro se modo local) e 100% dos PDFs validados.

---

### Fase 4: Construção da Plataforma HTML & Laboratórios
Leia [`references/platform-architecture.md`](./references/platform-architecture.md) e construa na pasta de destino:
1. **`index.html`**: SPA autossuficiente (HTML5 + Tailwind CSS + JS + `localStorage` + Backup/Restore JSON) adaptada às escolhas do usuário:
   - Tema visual escolhido (Terminal Dark, Acadêmico Clean, Engenharia/Blueprint, etc.).
   - Player duplo: `<video controls>` HTML5 nativo (com controle de velocidade `1x/1.25x/1.5x/2x`) apontando para `videos/mX_lY.mp4` + botão alternador para YouTube Embed / link externo.
   - Aba/Seção **Normas & PDFs** (quando ativada) permitindo abrir o PDF localmente no navegador ou baixar.
   - **Resumo Sem Enrolação** + **Cheat Sheet / Pontos-Chave** copiáveis em cada aula.
   - **Sistema de Progressão, Provas e Desafios** configurado exatamente conforme a escolha do aluno (com travas de módulo ou modo livre).
   - **Cronograma Pessoal** calculado automaticamente para a disponibilidade informada.
2. **`server.py`**: Servidor HTTP local (porta `8000` com fallback automático e header `Referrer-Policy: strict-origin-when-cross-origin`).
3. **`iniciar_plataforma.bat`** (Windows): Launcher de 1 clique que sobe `server.py`, abre o navegador e oferece menu para atividades/labs locais.
4. **`labs/`** (quando o tema e o usuário pedirem prática local): Scripts, simuladores, planilhas, datasets ou exercícios práticos reais.
5. **`README.md`**: Guia rápido com a estrutura, o cronograma e instruções de uso.

**Critério de conclusão:** Todos os arquivos gerados na pasta de destino sem placeholders ou links quebrados.

---

### Fase 5: Verificação Final
Execute uma checagem única no terminal antes de responder ao usuário:
- Verifique sintaxe de todos os scripts Python (`python -m py_compile ...`).
- Liste os arquivos criados em `videos/` e `docs_normas/` confirmando tamanhos reais > 0.
- Confirme que todos os caminhos referenciados no `index.html` (`videos/mX_lY.mp4`, `docs_normas/...`) correspondem exatamente aos arquivos no disco.
- Apresente ao usuário links clicáveis (`file:///...`), o resumo da grade criada e o comando/ação imediata para começar a estudar.
