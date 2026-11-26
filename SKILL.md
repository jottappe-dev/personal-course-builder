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

Transforme qualquer tema escolhido pelo usuário em uma plataforma de estudos completa, limpa, personalizada e pronta para uso local (`index.html` + `course-data.js` + `server.py` + vídeos em MP4 ou indexados + PDFs públicos + laboratórios práticos).

---

## Princípios Obrigatórios

1. **Entrevista Primeiro, Construção Depois:** Nunca adivinhe preferências de ritmo, idioma, sistema de travas, formato de mídia ou qualidade dos vídeos. Conduza o mapeamento usando `ask_question` antes de montar o curso.
2. **Zero Alucinação de Mídia:** Nunca invente IDs de vídeos do YouTube nem URLs de PDFs. Todo vídeo deve ser validado via `oembed` e todo PDF deve ter cabeçalho `%PDF-` verificado pelo script [`fetch_course_media.py`](./scripts/fetch_course_media.py).
3. **Apenas Conteúdo Público e Autorizado:** Para PDFs, normas e manuais, utilize exclusivamente fontes públicas, governamentais, acadêmicas abertas, órgãos normativos com acesso livre (ex.: DNIT, Planalto, OWASP, NIST, RFCs, documentações oficiais gratuitas) ou materiais sob licença aberta. Nunca baixe ou indexe material pirateado.
4. **Entrega "Zero Atrito":** Use sempre o template fixo em [`assets/template/`](./assets/template/index.html) via [`build_course.py`](./scripts/build_course.py). Todo comando de laboratório deve aparecer completo com caminho absoluto para o aluno apenas copiar e colar no terminal, e o progresso (incluindo o segundo exato do vídeo) é salvo automaticamente em `progresso.json`.

---

## Fluxo de Execução em 5 Fases

### Fase 1: Mapeamento Completo do Aluno (Entrevista Guiada)
Leia [`references/interview-map.md`](./references/interview-map.md) e aplique as perguntas usando `ask_question`.
- **Regra de ouro:** Sempre ofereça opções objetivas com `(Recommended)` na primeira opção.
- Colete obrigatoriamente:
  1. Tema exato, pasta de destino, objetivo final e nível atual do aluno.
  2. Idiomas aceitos (ex.: PT-BR predominante, 100% PT-BR, bilíngue, inglês direto).
  3. Estilo de aprendizado e necessidade de PDFs/normas públicas.
  4. Sistema de progressão e tipo de atividade prática / laboratório.
  5. Disponibilidade semanal (para dimensionar aulas e cronograma).
  6. **Armazenamento dos vídeos:** perguntar explicitamente se deseja **baixar os vídeos localmente** ou **apenas indexar do YouTube** na plataforma.
  7. **Qualidade dos vídeos (sempre que escolher baixar localmente):** perguntar a qualidade desejada entre `720p` (mínimo obrigatório), `1080p` ou `best` (1440p/4K), informando a estimativa de espaço em disco.

**Critério de conclusão:** Todas as decisões do mapa respondidas pelo usuário.

---

### Fase 2: Arquitetura Curricular & Dimensionamento
Com base nas respostas da Fase 1, feche a ementa antes de baixar mídia:
1. **Distribuição por Disponibilidade:**
   - `30 min/dia`: módulos curtos, vídeos de 10–15 min, 1 atividade rápida por aula.
   - `1h/dia`: estrutura padrão 15/40/5 (15 min vídeo/teoria + 40 min prática + 5 min notas), vídeos de 15–30 min.
   - `2h+/dia` ou `Fins de semana`: blocos aprofundados, projetos completos e leituras normativas extensas.
2. **Sequência Pedagógica:** Do alicerce fundamental até aplicação real e tópicos avançados.

**Critério de conclusão:** Lista fechada de módulos, aulas, provas, desafios práticos e PDFs necessários.

---

### Fase 3: Curadoria Real e Download de Vídeos & PDFs Públicos
1. **Descoberta e Validação de Vídeos:**
   - Execute:
     `python "<skill_dir>/scripts/fetch_course_media.py" search-yt --query "<termos>"`
   - Se o usuário escolheu **baixar os vídeos localmente**, gere um `videos_manifest.json` temporário e execute com a qualidade escolhida (`720p`, `1080p` ou `best`, nunca abaixo de `720p`):
     `python "<skill_dir>/scripts/fetch_course_media.py" download-yt --manifest videos_manifest.json --out-dir "<destino>/videos" --quality <720p|1080p|best>`
   - Se o usuário escolheu **apenas indexar**, pule o `download-yt` e defina `"videoMode": "youtube"` no `course.json`.
2. **Descoberta e Download de PDFs / Normas Públicas:**
   - Pesquise URLs públicas oficiais com `search_web`.
   - Baixe e valide com:
     `python "<skill_dir>/scripts/fetch_course_media.py" download-pdfs --manifest pdfs_manifest.json --out-dir "<destino>/docs_normas"`
   - Descarte qualquer URL que não retorne `%PDF-` válido e busque alternativa oficial.
3. Remova os arquivos temporários de manifesto após concluir os downloads.

**Critério de conclusão:** 100% dos vídeos validados (e baixados em >=720p quando local, reportando eventuais avisos do script caso o vídeo original não ofereça 720p+) e 100% dos PDFs validados.

---

### Fase 4: Geração dos Labs e Montagem da Plataforma via Template
Leia [`references/platform-architecture.md`](./references/platform-architecture.md) e siga exatamente estes passos:
1. **Crie `labs/` (quando aplicável):**
   - Escreva os scripts, datasets ou exercícios práticos dentro de `<destino>/labs/`.
   - **Obrigatório:** qualquer script que leia arquivos locais deve resolver o caminho usando `os.path.dirname(os.path.abspath(__file__))` para funcionar quando colado em qualquer diretório de terminal.
   - No `course.json`, informe `"script": "labs/nome_do_script.py"` (o template exibe automaticamente `python "<caminho_absoluto>\labs\nome_do_script.py"`).
2. **Gere o arquivo temporário `course.json`** seguindo o schema de [`references/platform-architecture.md`](./references/platform-architecture.md) (incluindo `domain`, `videoMode`, `progression`, `schedule`, `modules`, `lessons`, `lab`, `quiz`, `pdfs`, `extras`).
3. **Monte a plataforma com [`build_course.py`](./scripts/build_course.py):**
   `python "<skill_dir>/scripts/build_course.py" --data course.json --out-dir "<destino>"`
   - Isso copia `index.html`, `server.py` e `iniciar_plataforma.bat` de `assets/template/`, gera `course-data.js` com `courseRoot` e `pythonCmd`, e valida todos os arquivos, vídeos, PDFs e scripts de lab.
   - Remova o `course.json` temporário após a montagem (ou mantenha apenas os arquivos finais do curso).
4. **Gere `<destino>/README.md`** com o mapa dos módulos, cronograma e instruções rápidas (`iniciar_plataforma.bat` ou `python server.py`).

**Critério de conclusão:** `build_course.py` retorna `"ok": true` com zero `issues`.

---

### Fase 5: Verificação Final
Antes de responder ao usuário:
1. Confirme a saída `"ok": true` do `build_course.py` e teste ao menos um script de `labs/` usando o comando absoluto exato a partir de outro diretório (ex.: `$env:USERPROFILE`).
2. Se algum vídeo local ficou abaixo de 720p (aviso do `fetch_course_media.py`), informe explicitamente ao usuário ou substitua por vídeo 720p+.
3. Apresente ao usuário links clicáveis (`file:///...`), o resumo da grade criada e diga para abrir [`iniciar_plataforma.bat`](file:///<destino>/iniciar_plataforma.bat).
