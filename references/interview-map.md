# Mapa Completo de Entrevista Diagnóstica (Onboarding do Curso)

Conduza estas perguntas usando `ask_question` antes de planejar ou construir o curso.
Agrupe no máximo 2 a 4 perguntas relacionadas por chamada de `ask_question` para manter a experiência fluida (ou faça 1 por vez se o usuário preferir estilo `/grill-me`).
**Importante:** Toda pergunta deve oferecer opções objetivas claras, colocando `(Recommended)` na primeira opção.

---

## Bloco A: O Assunto, Objetivo e Ponto de Partida

### 1. Tema e Pasta de Destino (se não informados no prompt inicial)
- Se o usuário ainda não especificou o assunto exato ou a pasta onde deseja salvar o curso, pergunte diretamente em texto ou ofereça subdiretório padrão em `C:\Users\<usuario>\Desktop\<tema_curso>`.

### 2. Nível de Conhecimento Atual no Tema
- **Pergunta:** Qual é o seu nível atual de conhecimento neste assunto?
- **Opções:**
  - `(Recommended) Iniciante com noções soltas: já vi algumas coisas aleatórias, mas preciso organizar a base do jeito certo`
  - `Zero absoluto: nunca estudei este assunto e preciso começar pelos conceitos fundamentais`
  - `Intermediário: já pratico o básico, mas tenho lacunas técnicas e quero estruturar para nível profissional`
  - `Avançado: domino a base e quero um curso focado apenas em especialização e tópicos de ponta`

### 3. Objetivo Principal com o Curso
- **Pergunta:** Qual é o seu objetivo principal ao concluir este curso?
- **Opções:**
  - `(Recommended) Atuação profissional / Mercado de trabalho: quero dominar a prática que as empresas exigem e montar portfólio`
  - `Aplicação em projeto próprio: preciso resolver um problema ou construir algo específico rapidamente`
  - `Prova, concurso ou certificação oficial: foco rigoroso em edital, normas e questões avaliativas`
  - `Curiosidade e cultura geral técnica: quero entender como funciona sem pressão de carreira`

---

## Bloco B: Idiomas e Formatos de Conteúdo

### 4. Idioma das Aulas e Materiais
- **Pergunta:** Qual a sua preferência de idioma para os vídeos, textos e documentos do curso?
- **Opções:**
  - `(Recommended) Predominantemente Português (PT-BR) com curadoria internacional pontual: prioriza aulas em português e usa referências globais apenas onde forem insubstituíveis`
  - `100% em Português (PT-BR): todos os vídeos e materiais estritamente em português`
  - `Bilíngue (Português + Inglês): busca o melhor conteúdo disponível nos dois idiomas sem restrição`
  - `100% em Inglês (ou outro idioma alvo): ideal para imersão ou acesso direto às fontes primárias internacionais`

### 5. Como Você Aprende Melhor (Estilo Didático)
- **Pergunta:** Qual formato de estudo funciona melhor para a sua rotina e concentração?
- **Opções:**
  - `(Recommended) Prático Mão na Massa (Vídeos diretos + Resumos + Atividades): aulas curtas sem enrolação seguidas de exercícios práticos imediatos`
  - `Teórico-Normativo Profundo (Leitura + PDFs + Análise): foco em documentação oficial, normas técnicas e resumos estruturados, com vídeos apenas como apoio`
  - `Equilibrado (50% Vídeo + 50% Leitura/Exercícios): combina explicação visual, material escrito de consulta e testes`
  - `Fast-Track (Ultra-resumido): vídeos curtos, cheat sheets objetivos e testes rápidos para revisão acelerada`

### 6. PDFs, Normas Técnicas e Documentação Pública
- **Pergunta:** Deseja incluir uma biblioteca local de PDFs com normas, manuais ou documentos públicos oficiais relacionados ao tema?
- **Opções:**
  - `(Recommended) Sim — buscar, validar e baixar PDFs públicos oficiais na pasta do curso (ex.: normas técnicas abertas, manuais governamentais, guias OWASP/NIST, leis ou documentações gratuitas)`
  - `Sim — apenas indexar os links oficiais na plataforma sem baixar os arquivos para o disco`
  - `Não precisa — focar apenas nos vídeos, resumos da plataforma e atividades práticas`

---

## Bloco C: Progressão, Avaliações e Laboratórios

### 7. Sistema de Progressão e Provas
- **Pergunta:** Como deve funcionar a progressão entre os módulos e o sistema de provas?
- **Opções:**
  - `(Recommended) Híbrido com Trava (Provas + Desafios Práticos): cada módulo exige nota mínima (ex.: 80%) na prova e/ou conclusão do desafio prático para desbloquear o próximo nível, com XP e patentes`
  - `Apenas Provas Teóricas com Trava: exige aprovação em questionários de múltipla escolha para avançar`
  - `Gamificado Livre (Sem Travas): todos os módulos ficam abertos desde o início, mas há XP, provas opcionais e badges para acompanhar sua evolução`
  - `Minimalista (Sem Provas): apenas lista de aulas com marcação de concluído (checklist) e anotações`

### 8. Laboratório e Atividades Práticas
- **Pergunta:** Que tipo de atividade prática você quer integrada à pasta do curso?
- **Opções:**
  - `(Recommended) Laboratório Local Completo: scripts, simuladores, casos práticos ou exercícios interativos criados dentro da pasta para praticar no computador`
  - `Exercícios e Estudos de Caso na própria tela HTML: desafios conceituais, simulador guiado e cenários resolvidos no navegador sem rodar scripts externos`
  - `Roteiros para Plataformas Externas: guias passo a passo indicando ferramentas ou sites gratuitos externos para praticar`

---

## Bloco D: Tempo, Infraestrutura de Vídeos e Visual

### 9. Disponibilidade de Tempo para Distribuição das Aulas
- **Pergunta:** Quanto tempo você consegue dedicar aos estudos por semana? (Isso define o tamanho dos módulos, duração dos vídeos e seu cronograma automático)
- **Opções:**
  - `(Recommended) 1 hora por dia (~7h/semana): ideal para blocos no método 15/40/5 (teoria curta + prática + notas)`
  - `30 minutos por dia (~3,5h/semana): micro-aulas objetivas de 10 a 15 minutos e exercícios rápidos`
  - `2 horas ou mais por dia (14h+/semana): trilha intensiva com múltiplos laboratórios e leituras aprofundadas`
  - `Apenas fins de semana (4h–6h concentradas): módulos densos pensados para sessões longas de imersão`

### 10. Disponibilização dos Vídeos e Identidade Visual
- **Pergunta:** Como prefere armazenar os vídeos e qual estética visual combina mais com o tema do seu curso?
- **Opções:**
  - `(Recommended) Baixar todos os vídeos localmente em MP4 (Offline, zero Erro 153) + Visual adaptado ao tema (Dark Pro / Acadêmico)`
  - `Apenas indexar vídeos do YouTube via servidor HTTP local (server.py), economizando espaço em disco`
  - `Baixar localmente em MP4 + Visual Clean Claro/Escuro minimalista (estilo Notion/Acadêmico)`
  - `Apenas links externos indexados para abrir direto no YouTube`

---

## Tabela de Adaptação Curricular Automática

Use as respostas acima para calibrar os parâmetros do curso gerado:

| Parâmetro | Se Iniciante / 30m-1h dia | Se Intermediário-Avançado / 2h+ dia |
| :--- | :--- | :--- |
| **Quantidade de Módulos** | 5 a 7 módulos progressivos | 6 a 10 módulos especializados |
| **Aulas por Módulo** | 2 a 3 aulas focadas (10–25 min) | 3 a 5 aulas aprofundadas |
| **Proporção Teoria/Prática** | 30% vídeo/resumo, 70% prática guiada | 20% referência/norma, 80% projeto/lab |
| **Corte de Prova (se ativo)** | 70%–80% com feedback explicativo detalhado | 80%–90% com cenários complexos |
