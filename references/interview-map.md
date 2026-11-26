# Mapa Completo de Entrevista Diagnóstica (Onboarding do Curso)

Conduza estas perguntas usando `ask_question` antes de planejar ou construir o curso.
Agrupe no máximo 2 a 4 perguntas relacionadas por chamada de `ask_question` para manter a experiência fluida (ou faça 1 por vez se o usuário preferir estilo `/grill-me`).
**Importante:** Toda pergunta deve oferecer opções objetivas claras, colocando `(Recommended)` na primeira opção.

---

## Bloco A: O Assunto, Objetivo e Ponto de Partida

### 1. Tema e Pasta de Destino (se não informados no prompt inicial)
- Se o usuário ainda não especificou o assunto exato ou a pasta onde deseja salvar o curso, pergunte diretamente em texto ou ofereça subdiretório padrão em `C:\Users\<usuario>\Desktop\Projetos\<tema_curso>`.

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
  - `(Recommended) Híbrido com Trava (Provas + Desafios Práticos): cada módulo exige nota mínima (ex.: 80%) na prova e conclusão do desafio prático para liberar o próximo módulo`
  - `Apenas Provas Teóricas com Trava: exige aprovação em questionários de múltipla escolha para avançar`
  - `Livre: todos os módulos ficam abertos desde o início, mas há provas e laboratórios opcionais para praticar`
  - `Minimalista (Sem Provas): apenas lista de aulas com marcação de concluído e anotações`

*Nota:* Em todos os modos, o progresso (ponto exato onde parou no vídeo, aulas concluídas, notas, desafios e anotações) é salvo automaticamente na própria pasta do curso (`progresso.json`), com cópia de segurança no navegador.

### 8. Laboratório e Atividades Práticas
- **Pergunta:** Que tipo de atividade prática você quer integrada à pasta do curso?
- **Opções:**
  - `(Recommended) Laboratório Local Completo: scripts, simuladores, casos práticos ou exercícios interativos criados dentro da pasta, com comando completo pronto para colar no terminal`
  - `Exercícios e Estudos de Caso na própria tela HTML: desafios conceituais, cálculos ou estudos de caso validados diretamente na aba Laboratório`
  - `Roteiros para Plataformas Externas: guias passo a passo indicando ferramentas ou sites gratuitos externos para praticar`

---

## Bloco D: Tempo e Infraestrutura dos Vídeos

### 9. Disponibilidade de Tempo para Distribuição das Aulas
- **Pergunta:** Quanto tempo você consegue dedicar aos estudos por semana? (Isso define o tamanho dos módulos, duração dos vídeos e o cronograma automático)
- **Opções:**
  - `(Recommended) 1 hora por dia (~7h/semana): ideal para blocos no método 15/40/5 (teoria curta + prática + notas)`
  - `30 minutos por dia (~3,5h/semana): micro-aulas objetivas de 10 a 15 minutos e exercícios rápidos`
  - `2 horas ou mais por dia (14h+/semana): trilha intensiva com múltiplos laboratórios e leituras aprofundadas`
  - `Apenas fins de semana (4h–6h concentradas): módulos densos pensados para sessões longas de imersão`

### 10. Armazenamento dos Vídeos (Baixar vs Indexar)
- **Pergunta:** Você quer baixar os vídeos das aulas para assistir offline na pasta do curso, ou prefere apenas indexar os vídeos do YouTube na plataforma?
- **Opções:**
  - `(Recommended) Baixar os vídeos localmente em MP4 (funciona 100% offline e abre instantaneamente do ponto onde parou)`
  - `Apenas indexar os vídeos do YouTube na plataforma (economiza espaço em disco, exige internet para assistir e abrir via iniciar_plataforma.bat)`

### 11. Qualidade Mínima dos Vídeos (Perguntar SEMPRE que a resposta da pergunta 10 for baixar localmente)
- **Regra obrigatória:** Nunca baixe vídeos sem perguntar a qualidade ao usuário. O piso mínimo da skill é **720p** (se um vídeo no YouTube não tiver a qualidade escolhida, o script tenta a melhor acima de 720p e avisa no relatório caso nem 720p exista).
- **Pergunta:** Em qual qualidade você quer baixar os vídeos? (Mínimo garantido de 720p)
- **Opções:**
  - `(Recommended) 720p HD — qualidade mínima padrão, boa nitidez de texto/código (~150 a 300 MB por hora de vídeo)`
  - `1080p Full HD — máxima nitidez para telas pequenas, IDEs e planilhas (~350 a 700 MB por hora de vídeo)`
  - `Melhor disponível (1440p / 4K) — fidelidade máxima quando o vídeo suportar (~800 MB a 2+ GB por hora de vídeo)`

---

## Tabela de Adaptação Curricular Automática

Use as respostas acima para calibrar os parâmetros do curso gerado:

| Parâmetro | Se Iniciante / 30m-1h dia | Se Intermediário-Avançado / 2h+ dia |
| :--- | :--- | :--- |
| **Quantidade de Módulos** | 5 a 7 módulos progressivos | 6 a 10 módulos especializados |
| **Aulas por Módulo** | 2 a 3 aulas focadas (10–25 min) | 3 a 5 aulas aprofundadas |
| **Proporção Teoria/Prática** | 30% vídeo/resumo, 70% prática guiada | 20% referência/norma, 80% projeto/lab |
| **Corte de Prova (se ativo)** | 70%–80% com feedback explicativo detalhado | 80%–90% com cenários complexos |
