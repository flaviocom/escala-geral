# Relatório bruto do Gemini Deep Research — campeões de software de escalas (01/01/2027)

> Insumo bruto, **não auditado linha a linha**. A auditoria e a síntese estão em
> [`PESQUISA_2027-01-01-campeoes-de-escalas.md`](PESQUISA_2027-01-01-campeoes-de-escalas.md).
> Origem: Gemini (Deep Research, modo Neon), conversa https://gemini.google.com/app/01c61f285eb4c183,
> extraído em 01/01/2027 às 20:50 (SP). Texto preservado como veio (português de Portugal).

> Rotacionado por assunto em 01/01/2027 (regra de tamanho dos documentos; nada foi excluído): parte 1 [`PESQUISA_2027-01-01-campeoes-de-escalas-bruto.md`](PESQUISA_2027-01-01-campeoes-de-escalas-bruto.md) · parte 2, matriz e algoritmos [`PESQUISA_2027-01-01-campeoes-de-escalas-bruto-matriz.md`](PESQUISA_2027-01-01-campeoes-de-escalas-bruto-matriz.md) · parte 3, fontes [`PESQUISA_2027-01-01-campeoes-de-escalas-bruto-fontes.md`](PESQUISA_2027-01-01-campeoes-de-escalas-bruto-fontes.md).

Benchmark Independente de Software de Gestão de Escalas (Global e Brasil, Final de 2026)

No final de 2026, o mercado global e brasileiro de software de gestão de escalas (shift scheduling / rostering) apresenta uma lacuna estrutural que favorece diretamente um motor de escalas leve e genérico para pequenas organizações — como portarias de condomínios, equipas de voluntários de igrejas, plantões clínicos e pequeno retalho. Os líderes globais de gestão de força de trabalho (Workforce Management — WFM) concentram-se na otimização de custos salariais, na previsão de procura via POS e na conformidade laboral, mas restringem a geração automática de escalas aos planos superiores, faturam por utilizador autenticado (o que penaliza ligações públicas só de leitura) e combatem ativamente o WhatsApp em favor de chats proprietários
. No Brasil, os sistemas de ponto eletrónico homologados pela Portaria 671 (REP-P) dominam as jornadas 12x36, 6x1 e 5x2, mas operam maioritariamente sobre escalas cíclicas fixas ou manuais, restringindo o WhatsApp ao registo de ponto em vez da entrega e confirmação de turnos
.   

Este benchmark independente avalia mais de 30 soluções — 10 líderes globais, 10 plataformas de nicho (igrejas, plantão médico e segurança privada) e o ecossistema brasileiro de ponto eletrónico, gestão eclesiástica e plantões médicos — com base em páginas oficiais de produto, preçários e centros de ajuda disponíveis no quarto trimestre de 2026. Os preços e especificações não publicados diretamente pelos fornecedores (ou obtidos apenas em diretórios e auditorias de terceiros de 2026) surgem assinalados com [?]; sempre que uma capacidade não consta na documentação pública analisada, indica-se não encontrado.

Nenhuma das soluções PME analisadas (globais ou brasileiras) documenta simultaneamente as cinco capacidades diferenciadoras relevantes para pequenas operações: métricas de equidade visíveis ao administrador antes da publicação, balanço anual acumulado com rotação de dias da semana, explicação legível de cada atribuição, lembretes e confirmações nativos no WhatsApp e ligação pública só de leitura sem início de sessão. A equidade plurimensal permanece confinada a plataformas hospitalares empresariais sob orçamento (como o QGenda, estimado pela analista SelectHub a partir de US$ 500–1.000/mês [?], e o Lightning Bolt)
, enquanto o uso nativo de WhatsApp para escalas aparece apenas em aplicações verticais ou emergentes (como o LouveApp no Brasil
 ou o Shiftbrook no Reino Unido, segundo a sua própria página comercial
).   

A comparação padronizada para 20 pessoas evidencia duas distorções económicas centrais no final de 2026. Primeiro, nos campeões globais, o preço de entrada raramente desbloqueia a geração automática de escalas: no Connecteam, a auto-escala só surge no plano Expert (US$ 99/mês em faturação anual, mais do triplo do Basic)
; no Sling, exige o plano Business (US$ 4/utilizador/mês [?])
; no Homebase, o assistente de IA exige o plano Plus (US$ 56–70/local/mês)
; no Planday, exige o plano Pro (US$ 6,99/utilizador mais taxa base de US$ 30/mês)
; e no Deputy exige o plano Core (US$ 6,50/utilizador/mês)
. O When I Work constitui a principal exceção ao incluir Auto Scheduling logo na entrada a US$ 2,50/utilizador/mês
. Segundo, os modelos por faixas rígidas e blocos de licenças criam custos marginais abruptos: no Brasil, uma auditoria de outubro de 2026 regista que o Pega Plantão passa de R$ 499/mês até 50 profissionais para R$ 799/mês no 51.º profissional [?]
, enquanto um levantamento da PontoBarato de dezembro de 2026 mostra o Genyo a saltar de R$ 169 para R$ 289 no 26.º colaborador
, ao passo que When I Work e Planday faturam em blocos de 5 ou 10 lugares
.   

1. Líderes Globais de Gestão de Escalas

Os dez campeões globais servem sobretudo restauração, retalho, hotelaria e operações horárias na América do Norte, Reino Unido, Europa e Austrália. O seu desenho dá prioridade a integrações de POS, controlo de horas extraordinárias e exportação para folha salarial, mantendo a comunicação encerrada em aplicações proprietárias que exigem conta individual.

When I Work

URL oficial: https://wheniwork.com/pricing
 (Ajuda: https://help.wheniwork.com/articles/schedule-views-for-employees-iphone-ipad/
 e https://help.wheniwork.com/articles/frequently-asked-account-billing-questions/
). Preço e plano gratuito: O plano Single location or schedule custa US$ 2,50/utilizador/mês e o Multiple locations or schedules custa US$ 5,00/utilizador/mês, ambos incluindo controlo de ponto com GPS/foto e mensagens internas
. A faturação ocorre em blocos de 5 ou 10 lugares (por exemplo, 23 utilizadores pagam 25 lugares) e qualquer conta com início de sessão conta para a fatura
. Não existe plano gratuito; oferece teste gratuito de 14 dias sem cartão
. Auto-escala e equidade: O Auto Scheduling vem incluído logo no plano base de US$ 2,50, gerando escalas num clique com base em disponibilidade, cargos, certificações, conflitos, limites máximos de horas, períodos mínimos de descanso (prevenção de clopening) e previsões laborais
. Quanto a equidade/balanço anual, não encontrado como métrica nativa — o blogue oficial limita-se a sugerir rotação manual de pedidos de folga para evitar favoritismo
. Fluxo, canais e partilha: Suporta disponibilidade, pedidos de ausência, modelos de turnos (shift templates), trocas entre colegas e OpenShifts (o blogue oficial afirma que 61% dos turnos abertos são cobertos em 24 horas)
. Os lembretes operam via WorkChat e aplicação móvel, concebidos explicitamente para evitar partilha de números de telemóvel
; SMS, email e WhatsApp nativos não encontrado. Ligação pública só de leitura: não encontrado, exigindo início de sessão (e licença paga) para consultar a escala
.   

Deputy

URL oficial: https://www.deputy.com/pricing
 (Ajuda: https://help.deputy.com/hc/en-au/articles/4688892429839-Using-Auto-scheduling
, https://help.deputy.com/hc/en-au/articles/4688731978639-Creating-shifts-on-your-schedule
 e https://help.deputy.com/hc/en-au/articles/12997442395151-Messaging-FAQs
). Preço e plano gratuito: Os planos oficiais listam Lite a US$ 5,00/utilizador/mês, Core a US$ 6,50/utilizador/mês, Pro a US$ 9,00/utilizador/mês (incluindo Messaging+ e Analytics+) e Enterprise sob consulta (>250 colaboradores), com 10% de poupança na faturação anual
. O diretório TrustRadius regista valores mensais de US$ 5,50 / US$ 7,25 / US$ 10,00 [?]
 e um comparativo da concorrente Connecteam cita um mínimo mensal de US$ 30 [?]
. Os módulos adicionais incluem HR (US$ 2/u), Messaging+ (US$ 1,95/u), Analytics+ (US$ 1,50/u) e Payroll EUA (US$ 8/u mais US$ 49 base), havendo condições especiais para instituições de caridade
. Sem plano gratuito; teste gratuito de 30 dias
. Auto-escala e equidade: Disponível nos planos Core e Pro
, opera em três modos oficiais: horários regulares acordados, receitas avançadas e um fluxo em três etapas baseado em procura (demand signals via POS/CSV, modelação laboral com Auto-build de turnos vazios em intervalos de 15, 30 ou 60 minutos e Auto-fill)
. O motor ordena candidatos por colaboradores «preferenciais» na área e cinco fatores oficiais (fadiga, formação, disponibilidade/ausências, permissão no local e conflitos de turno)
. A equidade restringe-se a alertas de fadiga, horas extraordinárias e regras Fair Workweek
; balanço anual de turnos não encontrado. Fluxo, canais e partilha: Integra disponibilidade, férias (Leave Management+ no Pro ou add-on HR), Shift Swap, Open/Offer Shifts com histórico auditável e modelos reutilizáveis (Save/Load Template), embora a ajuda oficial alerte que a cópia de turnos não está disponível na vista mensal
. As notificações usam a aplicação e o chat proprietário, posicionado explicitamente contra o WhatsApp («Why should I use Messaging instead of WhatsApp?»)
; WhatsApp nativo, SMS/email e ligação pública só de leitura não encontrado (todos os utilizadores com conta são faturados)
.   

Homebase

URL oficial: https://www.joinhomebase.com/pricing
 e https://www.joinhomebase.com/employee-scheduling/auto-scheduling
. Preço e plano gratuito: Adota cobrança por local/mês com colaboradores ilimitados nos planos pagos. O plano Basic é gratuito (US$ 0/mês) para 1 local e até 10 colaboradores
. Os planos pagos listam Essentials a US$ 30/local/mês mensal (US$ 24 anual segundo PricingSaaS e ERP Research [?]
), Plus a US$ 70/local/mês mensal (US$ 56 anual [?]
; em campanha de 6 meses grátis com Payroll no final de 2026
) e All-in-One a US$ 120/local/mês mensal (US$ 96 anual [?]
). O Payroll EUA é um extra a US$ 49/mês base + US$ 6/colaborador pago (com promoção de US$ 29 base para ≤5 pessoas)
, acrescido de extras opcionais como Tip Manager (US$ 25/local) e Task Manager (US$ 13/local)
. Oferece teste de 14 dias do All-in-One
. Auto-escala e equidade: O AI-powered Scheduling Assistant integra o plano Plus e superiores, construindo escalas com base em disponibilidade e custos laborais
 (um blogue da concorrente When I Work menciona auto-escala básica já no Basic [?]
). Equidade ou balanço anual não encontrado. Fluxo, canais e partilha: Inclui disponibilidade (Essentials+), controlos de PTO/folgas (Plus+), trocas de turnos e edição pós-publicação sem recomeçar
; detalhes oficiais de modelos recorrentes visuais não encontrado [?]. Envia escalas por SMS (texto), email e aplicação móvel, registando quando cada pessoa visualizou a escala
. WhatsApp nativo e ligação pública só de leitura não encontrado (oferece apenas API só de leitura para integrações no plano All-in-One
).   

Sling (by Toast)

URL oficial: https://getsling.com/blog/work-schedule-app/
, https://api.getsling.com/
 e https://support.getsling.com/en/articles/3453474-employee-mobile-app-guide
. Preço e plano gratuito: A página oficial de preçário não consta nos documentos recolhidos; comparativos de concorrentes (Connecteam e When I Work, final de 2026 [?]) indicam um plano gratuito até 30 utilizadores (escalas, modelos e mensagens básicas), Premium a US$ 1,70/utilizador/mês anual ou US$ 2,00 mensal, Business a US$ 4,00/utilizador/mês mensal e teste gratuito de 15 dias
. Auto-escala e equidade: A API oficial documenta o endpoint POST /calendar/copyandassign (Auto-assign unassigned shifts)
 e o «Sling AI» para sugestões, alertas de conflito/sobreposição e orçamento salarial
, sendo a auto-atribuição atribuída ao plano Business segundo a comparação da When I Work [?]
. Na equidade, oferece alertas configuráveis contra clopening nos planos pagos
; balanço anual não encontrado. Fluxo, canais e partilha: Disponibilidade, folgas (PTO completo no Business [?]), cópia de escalas/modelos desde o plano gratuito e trocas de turnos a partir do Premium [?]
. Notificações via aplicação móvel e mensagens internas
; SMS, email, WhatsApp nativo e ligação pública só de leitura não encontrado [?].   

7shifts

URL oficial: https://www.7shifts.com/restaurant-employee-scheduling-software/
, https://www.7shifts.com/compare/7shifts-vs-wheniwork/
 e changelog de planos https://developers.7shifts.com/changelog/changes-to-7shifts-pricing-plans
. Preço e plano gratuito: Com preçário atualizado em julho de 2025
, o plano Comp é gratuito para 1 local e até 15 colaboradores
. Segundo o rastreador PricingSaaS, SoftwareAdvice e a Connecteam [?], os planos pagos são cobrados por local/mês a partir de US$ 39,99/local/mês (anual), com teste gratuito de 14 dias
. Auto-escala e equidade: Especializado em restauração, usa previsão de vendas e mão de obra por IA ligada ao POS (no plano Pro [?]) e alertas de legislação laboral
; equidade ou balanço anual não encontrado. Fluxo, canais e partilha: Confirma trocas de turnos na página oficial
; disponibilidade e modelos recorrentes sem detalhe oficial recolhido [?]. A documentação técnica (llms.txt) posiciona a comunicação interna explicitamente para «reduzir o caos de SMS/WhatsApp»
, pelo que não oferece WhatsApp nativo; ligação pública só de leitura não encontrado.   

Connecteam

URL oficial: https://connecteam.com/online-employee-scheduling-apps/
, https://connecteam.com/employee-scheduling-app/auto-scheduling/
 e https://connecteam.com/connecteam-vs-timely/
. Preço e plano gratuito: Fatura por hub (Operations Hub) com preço fixo para os primeiros 30 utilizadores. O Small Business Plan é gratuito para sempre até 10 utilizadores com acesso completo
. Os planos pagos (anual / mensal segundo páginas oficiais e auditoria de dezembro de 2026) são Basic a US$ 29/mês anual (US$ 35 mensal) + US$ 0,80 por utilizador extra acima de 30; Advanced a US$ 49/mês anual (US$ 59 mensal) + US$ 2,50/extra; e Expert a US$ 99/mês anual (US$ 119 mensal) + US$ 4,20/extra, com teste gratuito de 14 dias
. Auto-escala e equidade: O preenchimento automático num clique por IA (considerando disponibilidade, competências e conflitos) exige o plano Operations Expert+
. A página comercial destaca «equilíbrio por IA» e a capacidade de «distribuir uniformemente turnos impopulares pela equipa»
, mas não encontrado qualquer painel público de métricas de equidade ou balanço anual. Fluxo, canais e partilha: Disponibilidade, gestão de ausências, trocas e turnos abertos (com ou sem aprovação)
, sendo os turnos recorrentes e modelos reservados ao plano Advanced+
. Lembretes via notificações push e Employee Chat proprietário
; SMS, email, WhatsApp nativo e ligação pública só de leitura não encontrado.   

TCP Humanity (Humanity Schedule)

URL oficial: https://www.humanity.com (referido em SaaSworthy
; página de preços oficial não recolhida diretamente). Preço e plano gratuito: Diretórios e análises de agosto–dezembro de 2026 (Connecteam, SaaSworthy, TechImply, Capterra [?]) reportam Essentials a US$ 2,75/utilizador/mês (anual, até 250 colaboradores), Professional a US$ 3,75/utilizador/mês (anual) e Enterprise sob consulta
. Não tem plano gratuito
; as fontes divergem quanto ao teste gratuito (14 a 30 dias segundo Connecteam/Capterra vs. ausente segundo G2 [?])
. Auto-escala e equidade: No plano Professional, oferece auto-fill num clique e previsão de procura por IA considerando competências, disponibilidade, pausas legais e conformidade com leis norte-americanas de agendamento preditivo [?]
; balanço anual de equidade não encontrado. Fluxo, canais e partilha: Autoatendimento de disponibilidade, férias, trocas com aprovação, modelos predefinidos e cópia de escalas
. Envia notificações por SMS, email e aplicação móvel
; WhatsApp nativo e ligação pública só de leitura não encontrado (avaliadores na Capterra em 2026 relatam inclusive fricção frequente com logins e palavras-passe
).   

Shiftboard (ScheduleFlex / SchedulePro — UKG)

URL oficial: https://scheduleproweb.com/
. Preço e plano gratuito: Adquirido pela UKG em 2025, opera com preçário empresarial sob orçamento e sem plano gratuito (diretórios legados do ScheduleFlex exibiam US$ 3–6/utilizador/mês [?])
. Funcionalidades: Motor de escalas baseado em regras orientado a grandes operações industriais e de turnos contínuos
; documentação pública sobre equidade, disponibilidade, trocas, modelos, lembretes, WhatsApp e ligação pública não encontrado
.   

Planday

URL oficial: https://www.planday.com/pricing
, https://www.planday.com/
 e https://www.planday.com/how-it-works/reporting/staff-costs
. Preço e plano gratuito: Sem plano gratuito; teste gratuito de 30 dias sem cartão
. Na página oficial do Reino Unido
 lista Starter a £2,99/utilizador/mês (mínimo 5 utilizadores), Plus a £3,99/utilizador/mês + £30/mês de taxa fixa (mínimo 10) e Pro a £5,99/utilizador/mês + £50/mês (mínimo 10); na página oficial dos EUA
 lista Starter a US$ 2,99, Plus a US$ 4,49 e Pro a US$ 6,99/utilizador/mês + US$ 30/mês (mínimo 10), enquanto diretórios europeus indicam €2,49 / €4,49 / €6,49 [?]
. Uma análise concorrente de dezembro de 2026 (Shiftbrook) refere que os termos britânicos faturam licenças em blocos de 5 utilizadores [?]
. Como novidade de 2026, todos os planos incluem acesso ao Planday via Claude e ChatGPT
. Auto-escala e equidade: O Auto Schedule e o Intelligent Shift Assignment (que classifica os melhores substitutos) estão restritos ao plano Pro
. Promove «previsibilidade, estrutura e equidade» através de regras de tempo de trabalho e alertas de horas extraordinárias
; balanço anual de equidade não encontrado. Fluxo, canais e partilha: Disponibilidade visível na escala, ausências/TOIL (Plus+), trocas e passagem de turno (swap and handover), modelos e gerador de rotas recorrentes
. O hub de comunicação interna posiciona-se contra o WhatsApp («Messages scattered across Whatsapp, emails and print outs?»)
 e o WhatsApp nativo não consta na página oficial de preços (confirmado em dezembro de 2026)
; SMS/email e ligação pública só de leitura não encontrado
.   

Rotaready (Rotaready Evo, The Access Group)

URL oficial: https://rotaready.com/blog/how-to-select-the-right-rota-software
 (integrado na Hospitality People Suite do The Access Group
). Preço e plano gratuito: Sob consulta via demonstração comercial, sem preço público nem plano gratuito
. Funcionalidades: Segundo o diretório SoftwareSuggest e a apresentação oficial da Access Hospitality, oferece escalas automatizadas, previsão de procura, otimização salarial, gestão de ausências, trocas de turnos e aplicação iOS/Android para hotelaria, lazer e retalho
. Detalhes públicos sobre algoritmo de auto-escala, equidade anual, modelos recorrentes, lembretes SMS/WhatsApp e ligação pública não encontrado [?] (o blogue menciona o WhatsApp apenas como método manual legado)
.   

2. Soluções de Nicho (Igrejas, Plantão Médico e Segurança)

Os softwares verticais revelam escolhas arquiteturais opostas às do mercado generalista: as plataformas médicas cobram valores empresariais para entregar equidade plurimensal; as plataformas eclesiásticas otimizam o recrutamento voluntário e pedidos de substituto; e as de segurança integram escalas diretamente com rondas GPS e faturação contratual.

Igrejas e Voluntários
Planning Center Services

URL oficial: https://www.planningcenter.com/services
 e ajuda de preços https://help.planningcenter.com/en/136790-planning-center-pricing.html
. Preço e plano gratuito: O preço do módulo Services depende do número de membros de equipa (voluntários e líderes) e do espaço de ficheiros, com teste de 30 dias e sem taxa de adesão
. Segundo a G2 (2026 [?]), os escalões são Grátis (US$ 0) até 5 membros (100 MB), US$ 15/mês (20), US$ 32 (50), US$ 69 (150), US$ 115 (400), US$ 179 (1.000) e US$ 239 (ilimitado)
. Embora o módulo People seja gratuito, utilizadores em fóruns técnicos alertam que acumular vários módulos (Calendar, Check-ins, Groups, Registrations) eleva a fatura de igrejas médias/grandes para US$ 400–1.400+/mês
. Funcionalidades: Confirma escalonamento de voluntários, equipas e cultos ilimitados, subscrição de calendário e app móvel Church Center gratuita
; detalhes oficiais sobre auto-escala, equidade anual, trocas, SMS/WhatsApp e ligação pública sem login não encontrado [?].   

Ministry Scheduler Pro (MSP, Rotunda Software)

URL oficial: https://ministryschedulerpro.com/pricing
. Preço e plano gratuito: Sem plano gratuito, mas oferece teste gratuito e garantia incondicional de reembolso durante 6 meses (contrato inicial semestral com renovação anual)
. A Online Edition custa US$ 50/mês (taxa fixa até 100 voluntários) e a Plus Edition custa US$ 65/mês até 100 voluntários (acrescenta acesso de líderes, quiosque de check-in, agendamento de grupos e campos personalizados), sendo o SMS opcional faturado à parte a US$ 0,02 por mensagem
. Funcionalidades: Destaca-se pela auto-atribuição de voluntários entre vários ministérios respeitando disponibilidades, preferências e conflitos para produzir «escalas justas e sem conflitos» (descrição em G2/Capterra
), embora a fórmula de equidade anual não encontrado. Inclui Sub requests (pedidos de substituto), vagas abertas, modelos personalizáveis e lembretes automáticos por email, app/web e SMS pago
; WhatsApp nativo e ligação pública sem login não encontrado.   

Breeze ChMS (unificado no Tithely 3.0 / Tithely Church Management)

URL oficial: https://www.breezechms.com/pricing
, https://get.tithe.ly/pricing
 e FAQ Tithely 3.0 https://help.elvanto.com/hc/en-us/articles/34325582430743-Tithely-3-0-FAQ
. Preço e plano gratuito: Sem plano ChMS gratuito (apenas Tithely Giving custa US$ 0/mês + taxas de transação), com teste de 30 dias
. O Church Management (Breeze) custa US$ 72/mês em taxa fixa (contactos e administradores ilimitados), o extra Worship Tools custa +US$ 29/mês e o pacote All Access custa US$ 119/mês
. Funcionalidades: Inclui escalonamento básico de voluntários
, email ilimitado e SMS (250 grátis/mês no plano Breeze, depois US$ 10 por 500)
. Auto-escala, equidade, trocas avançadas, modelos recorrentes, WhatsApp nativo e ligação pública não encontrado (avaliadores na SoftwareAdvice apontam limitações funcionais face ao Planning Center
).   

Elvanto (grupo Tithely)

URL oficial: https://www.elvanto.com/pricing/
. Preço e plano gratuito: Cobra por adultos ativos mais US$ 149 de taxa de instalação, sem plano gratuito: até 50 adultos a US$ 19/mês (US$ 15,20/mês anual com 20% de desconto); até 100 a US$ 39/mês (US$ 31,20 anual); e ilimitado a US$ 78/mês (US$ 62,40 anual)
. Inclui todos os módulos de escalas de voluntários e cultos sem extras, com tradução portuguesa listada como «em desenvolvimento»
. Funcionalidades: Auto-escala, equidade, trocas, lembretes SMS/WhatsApp e ligação pública não encontrado na documentação pública recolhida [?].   

Rotaville

URL oficial: não encontrado diretamente (dados via diretório GetApp [?]
). Preço e plano gratuito: A partir de £23,00/mês, com teste gratuito; plano gratuito não encontrado
. Funcionalidades: Interface web em calendário tradicional e exportação/impressão em PDF
; auto-escala, equidade, disponibilidade, trocas, modelos, canais de lembrete e ligação pública não encontrado [?].   

Plantão Médico (Medical On-Call)
QGenda (Advanced Scheduling for Providers)

URL oficial: https://www.qgenda.com/physician-scheduling-software/
 e https://www.qgenda.com/private-practices/
. Preço e plano gratuito: Sob orçamento, sem plano gratuito nem teste gratuito
. A SelectHub estima o início entre US$ 500 e US$ 1.000/mês [?]
, enquanto avaliações na G2 reportam um tempo médio de implementação de 4 meses [?]
. Auto-escala e equidade: Referência de mercado na automação baseada em regras, constrói escalas com 6 meses a 1 ano de antecedência em segundos integrando credenciais, FTE, férias, rotações e preferências
. Promove explicitamente equidade e distribuição equilibrada para reduzir burnout, acompanhada de relatórios de sub e sobreutilização de médicos
. Fluxo, canais e partilha: Suporta pedidos de férias/no-call, trocas móveis, modelos de padrões de trabalho, notificações por app/email e integração com comunicação clínica (TigerConnect)
; WhatsApp e ligação pública sem login não encontrado (operação regulada por HIPAA
).   

Amion (AMiON)

URL oficial: https://www.amion.com/order
 e licenciamento clássico https://www.whoison.net/Order.shtml
 / https://www.whoison.net/Download.shtml
. Preço e plano gratuito: Sem plano gratuito, com teste gratuito para alguns meses ou um ano académico
. A licença anual clássica custa US$ 399–449/ano por departamento/escala
; o portal atual segmenta-se em Pro (clínicas/departamentos) e Enterprise (hospitais) sob orçamento
. Funcionalidades: Construtor automatizado de escalas de plantão, consultas e rotações médicas
. A consultora independente KLAS destaca o Amion pelo seu visualizador web simples como fonte única de verdade para consultar quem está de plantão
, embora não esteja confirmado se dispensa código de acesso [?]. Detalhes oficiais de equidade anual, trocas, SMS e WhatsApp não encontrado [?].   

Lightning Bolt (by PerfectServe)

URL oficial: https://www.perfectserve.com/ (o domínio anterior lightning-bolt.com migrou para o portal da PerfectServe)
. Preço e plano gratuito: Sob orçamento empresarial, sem plano gratuito
. Auto-escala e equidade: O seu motor de otimização baseado em IA e regras — anunciado pela PerfectServe como #1 no ranking KLAS de 2026
 e já destacado no relatório KLAS 2021 pela transparência e satisfação médica
 — especializa-se em padrões multi-especialidade complexos, equilibrando a carga de plantões e tipos de turnos ao longo do tempo segundo preferências
. Fluxo, canais e partilha: Suporta pedidos de folga, trocas na aplicação e comunicação clínica em tempo real ligada à escala (texto seguro, voz, vídeo, escalonamento automático e agente de voz IA Sloane na PerfectServe)
; WhatsApp e ligação pública sem login não encontrado.   

Segurança e Vigilância
TrackTik (by Trackforce)

URL oficial: https://www.trackforce.com/
 e https://www.trackforce.com/products/
 (distinto do domínio trackforce.io, que corresponde a software de monitorização de computadores
). Preço e plano gratuito: Sob orçamento com contrato anual mínimo, sem plano gratuito nem teste público
. Estimativas de terceiros (Actum Track e SoftwareFinder [?]) apontam intervalos amplos de US$ 4–8/vigilante/mês ou US$ 75–250/posto/mês, acrescidos de US$ 2.500–15.000 de implementação
. Funcionalidades: Escalas baseadas em regras com auto-fill, alertas de validade de licenças e módulo Margin Insight para travar horas extraordinárias não faturáveis, integrados com rondas GPS/NFC, folha e faturação
. Inclui ausências, trocas de turnos e portal autenticado para clientes
; equidade anual, WhatsApp nativo e ligação pública sem login não encontrado.   

Celayix

URL oficial: não encontrado diretamente (auditoria de dezembro de 2026 e diretórios [?]
). Preço e plano gratuito: Sem plano gratuito, com teste gratuito listado em diretórios
. A Capterra/GetApp exibem US$ 8/utilizador/mês [?]
, enquanto uma auditoria direta ao site da marca (Codeatic, dezembro de 2026) registou US$ 400–800/mês até 100 colaboradores com mínimo de 25 pessoas e contrato anual [?]
. Funcionalidades: Escalas por regras, Shift Rescue (busca automática de substitutos para lacunas), Overtime Guardian (controlo de horas extraordinárias) e consulta via assistente de IA
; equidade anual, WhatsApp nativo e ligação pública não encontrado [?].   

3. Ecossistema Brasileiro (Final de 2026)

O mercado brasileiro fragmenta-se em três categorias com escassa interseção: sistemas de ponto eletrónico REP-P (Portaria 671/2021) focados em CLT e adicional noturno — cuja mediana publicada para 20 colaboradores num levantamento de 22 sistemas pela PontoBarato em dezembro de 2026 é de R$ 119,62/mês (intervalo R$ 39,99 a R$ 279,23)
 —, sistemas e aplicações para igrejas e plataformas de plantão médico.   

Ponto Eletrónico e Escalas CLT

Sólides / Tangerino (Sólides Ponto): URL oficial https://solides.com.br/controle-de-ponto-digital/
, https://solides.com.br/planos-e-precos-completos/
 e https://solides.com.br/blog/solides-controle-de-ponto/
. O Tangerino opera sob a marca Sólides Ponto desde 2022
. O blogue oficial indica planos a partir de R$ 99,90/mês até 10 colaboradores
, enquanto auditorias de concorrentes (Benway e OtimizaPro, 2026 [?]) reportam um plano gratuito limitado até 10 pessoas (sem filiais nem exportação para folha), valores pagos «a partir de R$ 99,90 ou R$ 149,90/mês», Ponto Completo sob consulta, fidelização de 12 meses com multa de 20% e reconhecimento facial cobrado à parte
. Suporta nativamente 12x36, 6x1, 5x2 e turnos noturnos (com ferramenta de migração 6x1 para 5x2)
 e inclui registo de ponto por WhatsApp
; auto-geração algorítmica de escalas e lembretes de escala no WhatsApp não encontrado.   

Pontomais (da VR): URL oficial não encontrado diretamente (auditorias de 2026 à página de contratação online da VR [?]
). Sem plano gratuito; para até 10 utilizadores (mensal; 20% de desconto no anual), oferece Essencial a R$ 59,90/mês, Gerencial a R$ 109,00/mês (R$ 329 para 50; R$ 519 para 100), Profissional a R$ 134,00/mês e Corporativo a R$ 147,00/mês (R$ 519 para 50; R$ 899 para 100), com proposta comercial acima de 100 colaboradores
. A gestão de escalas (12x36 e turnos) e o ponto por WhatsApp estão restritos ao plano topo Corporativo
; auto-geração algorítmica e lembretes de escala via WhatsApp não encontrado.   

Nexti: URL oficial https://nexti.com/blog/jornadas-escalas-e-ponto/como-funciona-a-escala-12x36/
. Orientado a operações terceirizadas e equipas distribuídas, tem preço sob consulta (não encontrado). Promove gestão automatizada de escalas complexas com suporte nativo a 12x36, 6x1 e 5x2, incluindo intervalo intrajornada e cálculo da hora noturna reduzida (52m30s entre 22h e 05h)
. Integração com WhatsApp e detalhes de algoritmo de equidade não encontrado.   

Secullum (Ponto Secullum 4 / Ponto Web): URL oficial https://www.secullum.com.br/pt/perguntas-frequentes/735
 e https://www.secullum.com.br/pt/perguntas-frequentes/955
. Não publica preços (venda via revendedores/consultoria)
. Não possui auto-geração algorítmica: trabalha com horários semanais e Escalas Cíclicas determinísticas ancoradas numa Data Base e em ciclos fixos de dias, suportando 12x36, 12x48 e plantões de 24h (bem como escalas semanais/cíclicas para 5x2 e 6x1), mas exigindo configuração manual de «Fechamento» (0 vs. 12) para turnos que atravessam a meia-noite
. Integração com WhatsApp não encontrado.   

Ahgora: URL oficial não encontrado diretamente (auditorias brasileiras de 2026
). Fornecedor consolidado de ponto REP-P que não publica preços (venda consultiva) e cobra taxa de implantação adicional segundo a análise da OtimizaPro [?]
. Auto-geração, WhatsApp e detalhes públicos de 12x36/6x1/5x2 não encontrado [?].   

Oitchau: URL oficial https://www.oitchau.com.br/pricing/
 e https://www.oitchau.com.br/
. O plano Standard parte de R$ 68/mês até 15 colaboradores (10% de desconto anual)
; a auditoria da OtimizaPro regista R$ 220/mês para 50 pessoas e R$ 500/mês para 100 (com reconhecimento facial incluído), planos Professional/Enterprise sob consulta e plano gratuito apenas no produto de Timesheets até 5 utilizadores [?]
. Combina ponto REP-P e gestão de escalas
; auto-geração, WhatsApp e especificação explícita de 12x36/6x1/5x2 não encontrado [?].   

Como desafiante REP-P de nova geração, o PontoCorp (https://www.pontocorp.com/blog/pontocorp-vs-tangerino-solides
) publica preços transparentes sem taxa de adesão (R$ 49,90 até 5 pessoas; R$ 119,90 até 20; R$ 249,90 até 50; R$ 399,90 até 100) e anuncia suporte a 12x36, 6x1 e 5x2 com auto-distribuição e alerta de cobertura zero
.   

Gestão de Igrejas e Aplicações de Escalas Eclesiásticas

inChurch e Eklesia: O inChurch (https://inchurch.com.br/sistema-de-gestao-para-igreja/
) oferece uma plataforma ampla de membresia, células, finanças e app própria, mas não publica preços (venda consultiva)
; auto-geração de escalas e WhatsApp não encontrado. O Eklesia (comparativos Ponte e Religio, outubro de 2026 [?]
) anuncia «a partir de R$ 45/mês» ou «R$ 49,90/mês» sem tabela pública transparente, sendo apontado por avaliadores que várias páginas de produto não são atualizadas desde 2021–2022
; auto-geração e WhatsApp não encontrado (distinto do Eklesy, https://eklesy.com/precos, a R$ 49,90/mês Profissional e R$ 149,90/mês Empresarial
).   

LouveApp (Referência brasileira em escalas de voluntários): URL oficial https://louveapp.com/
. Disponibiliza plano gratuito vitalício com 10 vagas por ministério, incluindo geração automática, escalas recorrentes, arte pronta para Stories/grupos, Google Agenda e relatórios de «quem mais serve»
. Nos planos pagos (segundo auditoria da IDE Escalas em outubro de 2026 e preços da App Store
), comercializa pacotes de vagas extras desde R$ 14,99/mês (+10), R$ 24,99 (+20) e R$ 34,99 (+30) até R$ 549,99/mês (+1.000), com 10% de desconto anual. A auto-geração escolhe pessoas e repertório com «rodízio justo e respeito às indisponibilidades», enquanto a integração nativa com WhatsApp (exclusiva dos planos pagos) envia a escala diretamente ao WhatsApp do membro, permitindo confirmar presença e consultar participantes sem abrir a aplicação
.   

Outras aplicações brasileiras de escalas eclesiásticas: O IDE Escalas (https://ideescalas.com/alternativa-louveapp
) é gratuito até 10 voluntários e 2 ministérios e diferencia-se no pós-publicação com trocas na app, substituição automática nos planos pagos e bloqueio de conflito de horário (valores pagos não encontrados [?]). O Ponte (https://ponteparaigrejas.com.br/comparativo-sistemas-para-igreja/
) cobra taxa fixa de R$ 49,90/mês sem limite de membros para escalas de voluntários (plano Caminho), e o Louve+ (https://louvemais.com.br/
) foca-se na exportação de PDF para WhatsApp com acesso de 24h sem registo.   

Aplicações de Plantão Médico (Brasil)

Pega Plantão (B2B): URL oficial https://www.pegaplantao.com.br/
, FAQ https://www.pegaplantao.com.br/FAQ
 e gestão https://www.pegaplantao.com.br/gestao-de-escalas-plantoes
. É gratuito para os médicos registados pelas empresas clientes e oferece 30 dias de teste B2B
. Uma auditoria concorrente (admhospital.com.br, outubro de 2026 [?]) regista preços B2B de R$ 499/mês até 50 profissionais e R$ 799/mês até 100 (acima de 100 sob consulta)
. Suporta plantões de 12h/24h, trocas, anúncio de vagas, registo de presença e cálculo do valor bruto
; auto-geração e integração com WhatsApp não encontrado.   

PegoPlantão (B2C) e adm.hospital: O PegoPlantão (https://pegoplantao.com/agenda-plantao
) dirige-se ao médico individual (7 dias grátis; R$ 29,90/mês ou R$ 297/ano, ~R$ 24,75/mês) e introduz um «Agente de Plantão no WhatsApp» que lê grupos de plantões, verifica conflitos de horário e regista o turno na agenda pessoal
. Já o adm.hospital (https://admhospital.com.br/comparativo/
) é gratuito para médicos e sob orçamento para hospitais; auto-geração e WhatsApp não encontrado.   
