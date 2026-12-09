workspace "Políticas Bytebank - alvo documental — Container — geral" "união de todas as jornadas" {

    !identifiers hierarchical

    model {
        a_solicitante = person "Pessoa que pergunta" "Pergunta, pede e consulta a situação"
        a_aprovador = person "Aprovador(a) de crédito/antifraude" "Decide pedidos sensíveis"
        a_autora = person "Pessoa especialista em IA" "Executa ingestão e avaliação"
        x_llm = softwareSystem "API Gemini" "Modelo gemini-3.5-flash-lite, só dados fictícios" "Existente"
        x_identidade = softwareSystem "Provedor de identidade corporativo" "Autentica via OIDC; produto não escolhido" "Existente"
        x_core_bancario = softwareSystem "Core bancário" "Simulado, fora do escopo" "Existente"

        sis = softwareSystem "Políticas Bytebank - alvo documental" "Arquitetura-alvo, não comprovada por código" {
            group "BC1 Conhecimento de Políticas" {
                alvo_ingestao = container "T10 Ingestão em lote" "Carga, chunking, categoria" "Tarefa em lote" "Novo"
            }
            group "BC2 Consulta Fundamentada" {
                alvo_consulta = container "T9 Consulta fundamentada" "Único acesso ao índice; filtro, re-ranking, geração" "Contêiner" "Novo"
                alvo_indice = container "T11 ChromaDB (modo servidor)" "Índice de políticas" "ChromaDB · índice de busca" "Novo,Armazenamento"
            }
            group "BC3 Triagem e Roteamento" {
                alvo_frontend = container "T1 Front-end Gradio" "Atendimento e consulta de situação" "Gradio, contêiner" "Novo,App Web"
                alvo_bfa = container "T3 BFA com supervisor" "Mascara, classifica, delega, sintetiza, guarda a situação" "Contêiner" "Novo"
                alvo_catalogo = container "T4 Catálogo de Agent Cards" "Registro estático dos agentes" "Arquivo de configuração versionado" "Novo"
            }
            group "BC4 Atendimento Especializado" {
                alvo_agente_conta = container "T5 Agente conta corrente" "Serviço isolado" "Contêiner" "Novo"
                alvo_agente_cartao = container "T6 Agente cartão" "Serviço isolado" "Contêiner" "Novo"
                alvo_agente_suporte = container "T7 Agente suporte" "Serviço isolado" "Contêiner" "Novo"
                alvo_mcp = container "T8 Servidor MCP" "Ferramentas, recursos, prompts" "Contêiner" "Novo"
            }
            group "BC5 Decisão Humana" {
                alvo_decisao = container "T12 Decisão humana" "Solicitação, decisão, consumo, auditoria e tela do aprovador" "Contêiner" "Novo"
                alvo_decisao_db = container "T13 Base de solicitações" "Trilha de solicitações e decisões" "MongoDB gerenciado · banco de documentos" "Novo,Armazenamento"
            }
            group "BC6 Qualidade das Respostas" {
                alvo_avaliacao = container "T15 Avaliação offline" "Avalia consulta e supervisor" "Tarefa em lote" "Novo"
            }
            alvo_borda = container "T2 API Gateway / Load Balancer" "TLS, validação de token, limite de requisições" "Gateway e balanceador gerenciados" "Novo"
            alvo_snapshot_db = container "T14 Snapshots e histórico" "Coleção e credencial por serviço dono" "MongoDB gerenciado · banco de documentos" "Novo,Armazenamento"
        }

        # Relações: uma seta = uma relação unidirecional. Descrição e tecnologia vêm do spec.
        a_autora -> sis.alvo_ingestao "Executa a carga das políticas" "execução em lote"
        sis.alvo_ingestao -> sis.alvo_consulta "Envia lote de trechos e metadados" "API em lote"
        sis.alvo_consulta -> sis.alvo_indice "Gera vetores e substitui o índice" "síncrono"
        a_autora -> sis.alvo_avaliacao "Executa a avaliação" "execução em lote"
        sis.alvo_avaliacao -> sis.alvo_consulta "Testa recuperação e acesso por perfil" "API HTTP"
        sis.alvo_avaliacao -> sis.alvo_bfa "Executa gabarito, intenção e sensíveis" "API HTTP"
        sis.alvo_avaliacao -> x_llm "Pede julgamento das respostas" "HTTPS"
        a_solicitante -> sis.alvo_frontend "Envia pergunta ou pedido" "HTTPS"
        sis.alvo_frontend -> x_identidade "Autentica a pessoa" "OIDC"
        sis.alvo_frontend -> sis.alvo_borda "Encaminha mensagem e token" "HTTPS"
        sis.alvo_borda -> x_identidade "Valida o token" "OIDC"
        sis.alvo_borda -> sis.alvo_bfa "Roteia ao BFA" "HTTPS"
        sis.alvo_bfa -> x_llm "Classifica intenção e ação sensível" "HTTPS"
        sis.alvo_bfa -> sis.alvo_agente_cartao "Delega tarefa com identidade delegada" "A2A (SSE)"
        sis.alvo_agente_cartao -> sis.alvo_consulta "Consulta políticas com o perfil" "API HTTP"
        sis.alvo_consulta -> sis.alvo_indice "Busca trechos filtrados por perfil" "síncrono"
        sis.alvo_consulta -> x_llm "Re-ranqueia e gera, ou se abstém" "HTTPS"
        sis.alvo_agente_cartao -> sis.alvo_snapshot_db "Salva snapshot antes da ação sensível" "MongoDB"
        sis.alvo_agente_cartao -> sis.alvo_decisao "Registra a solicitação sensível" "API síncrona"
        sis.alvo_decisao -> sis.alvo_decisao_db "Grava solicitação e decisão" "MongoDB"
        a_aprovador -> sis.alvo_borda "Aprova ou recusa a solicitação" "HTTPS" "Assíncrono"
        sis.alvo_borda -> sis.alvo_decisao "Encaminha a decisão" "HTTPS"
        sis.alvo_decisao -> sis.alvo_agente_cartao "Avisa que há decisão" "callback HTTP" "Assíncrono"
        sis.alvo_agente_cartao -> sis.alvo_snapshot_db "Lê snapshot para retomar" "MongoDB"
        sis.alvo_agente_cartao -> sis.alvo_mcp "Chama solicitar_cartao com decisao_id" "MCP"
        sis.alvo_mcp -> sis.alvo_decisao "Confere e consome a decisão" "API síncrona"
        sis.alvo_mcp -> x_core_bancario "Executa a operação simulada" "simulado"
        sis.alvo_agente_cartao -> sis.alvo_bfa "Notifica resultado da tarefa longa" "A2A (webhook)" "Assíncrono"
        sis.alvo_bfa -> sis.alvo_snapshot_db "Grava o resultado da tarefa" "MongoDB"
        sis.alvo_bfa -> sis.alvo_snapshot_db "Lê a situação" "MongoDB"
        sis.alvo_bfa -> sis.alvo_catalogo "Lê Agent Cards" "leitura"
        sis.alvo_bfa -> sis.alvo_agente_conta "Delega tarefa com identidade delegada" "A2A (SSE)"
        sis.alvo_agente_conta -> sis.alvo_consulta "Consulta políticas com o perfil" "API HTTP"
        sis.alvo_bfa -> sis.alvo_agente_suporte "Delega tarefa com identidade delegada" "A2A (SSE)"
        sis.alvo_agente_suporte -> sis.alvo_consulta "Consulta políticas com o perfil" "API HTTP"
        sis.alvo_agente_suporte -> sis.alvo_snapshot_db "Salva snapshot antes da ação sensível" "MongoDB"
        sis.alvo_agente_suporte -> sis.alvo_decisao "Registra a solicitação sensível" "API síncrona"
        sis.alvo_decisao -> sis.alvo_agente_suporte "Avisa que há decisão" "callback HTTP" "Assíncrono"
        sis.alvo_agente_suporte -> sis.alvo_snapshot_db "Lê snapshot para retomar" "MongoDB"
        sis.alvo_agente_suporte -> sis.alvo_mcp "Chama registrar_contestacao com decisao_id" "MCP"
        sis.alvo_agente_suporte -> sis.alvo_bfa "Notifica resultado da tarefa longa" "A2A (webhook)" "Assíncrono"
        sis.alvo_agente_conta -> sis.alvo_mcp "Usa recursos, ferramentas e prompts" "MCP"
        sis.alvo_agente_conta -> sis.alvo_decisao "Cria solicitação e relê decisão" "API síncrona"
        sis.alvo_agente_conta -> sis.alvo_snapshot_db "Grava snapshots e situação" "MongoDB"
        sis.alvo_agente_conta -> sis.alvo_bfa "Notifica resultado da tarefa longa" "A2A (webhook)" "Assíncrono"
        sis.alvo_decisao -> sis.alvo_agente_conta "Avisa que há decisão" "callback HTTP" "Assíncrono"
    }

    views {
        container sis "container-geral" {
            title "Container diagram for Políticas Bytebank - alvo documental"
            description "união de todas as jornadas. Tracejado = assíncrono."
            include *
            include a_solicitante
            include a_aprovador
            include a_autora
            autolayout tb 130 100
        }

        container sis "container-h-geral" {
            title "Container diagram for Políticas Bytebank - alvo documental"
            description "união de todas as jornadas. Tracejado = assíncrono."
            include *
            include a_solicitante
            include a_aprovador
            include a_autora
            autolayout lr 120 110
        }

        # Cores = status do componente. Formas = tipo de elemento. Tema escuro repete os estilos de elemento.
        styles {
            light {
                element "Person" {
                    shape Person
                    background #08427b
                    color #ffffff
                }
                element "Software System" {
                    background #1168bd
                    color #ffffff
                }
                element "Container" {
                    background #1168bd
                    color #ffffff
                }
                element "Novo" {
                    background #1168bd
                    color #ffffff
                }
                element "Reuso" {
                    background #8ec2f2
                    color #0b1f33
                }
                element "Existente" {
                    background #a8a8a8
                    color #111111
                }
                element "Alterado" {
                    background #e76f51
                    color #111111
                }
                element "Api" {
                    shape Hexagon
                }
                element "App Web" {
                    shape WebBrowser
                }
                element "App Móvel" {
                    shape MobileDevicePortrait
                }
                element "Armazenamento" {
                    shape Cylinder
                }
                element "Mensageria" {
                    shape Pipe
                }
                element "Group" {
                    color #444444
                    stroke #888888
                    strokeWidth 2
                }
                relationship "Relationship" {
                    thickness 3
                    dashed false
                    color #444444
                    routing Curved
                    fontSize 22
                    width 420
                }
                relationship "Assíncrono" {
                    dashed true
                }
                relationship "Condicional" {
                    color #a35f00
                }
            }
            dark {
                element "Person" {
                    shape Person
                    background #08427b
                    color #ffffff
                }
                element "Software System" {
                    background #1168bd
                    color #ffffff
                }
                element "Container" {
                    background #1168bd
                    color #ffffff
                }
                element "Novo" {
                    background #1168bd
                    color #ffffff
                }
                element "Reuso" {
                    background #8ec2f2
                    color #0b1f33
                }
                element "Existente" {
                    background #a8a8a8
                    color #111111
                }
                element "Alterado" {
                    background #e76f51
                    color #111111
                }
                element "Api" {
                    shape Hexagon
                }
                element "App Web" {
                    shape WebBrowser
                }
                element "App Móvel" {
                    shape MobileDevicePortrait
                }
                element "Armazenamento" {
                    shape Cylinder
                }
                element "Mensageria" {
                    shape Pipe
                }
                element "Group" {
                    color #d0d7e2
                    stroke #8a94a6
                    strokeWidth 2
                }
                relationship "Relationship" {
                    thickness 3
                    dashed false
                    color #d0d7e2
                    routing Curved
                    fontSize 22
                    width 420
                }
                relationship "Assíncrono" {
                    dashed true
                }
                relationship "Condicional" {
                    color #f0a940
                }
            }
        }
    }
}
