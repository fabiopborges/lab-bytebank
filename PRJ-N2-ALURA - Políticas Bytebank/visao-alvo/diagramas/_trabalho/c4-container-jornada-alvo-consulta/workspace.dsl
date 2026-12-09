workspace "Políticas Bytebank - alvo documental — Container — jornada alvo-consulta" "visão filtrada — jornada: alvo-consulta" {

    !identifiers hierarchical

    model {
        a_solicitante = person "Pessoa que pergunta" "Pergunta, pede e consulta a situação"
        x_llm = softwareSystem "API Gemini" "Modelo gemini-3.5-flash-lite, só dados fictícios" "Existente"
        x_identidade = softwareSystem "Provedor de identidade corporativo" "Autentica via OIDC; produto não escolhido" "Existente"

        sis = softwareSystem "Políticas Bytebank - alvo documental" "Arquitetura-alvo, não comprovada por código" {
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
            }
            alvo_borda = container "T2 API Gateway / Load Balancer" "TLS, validação de token, limite de requisições" "Gateway e balanceador gerenciados" "Novo"
            alvo_snapshot_db = container "T14 Snapshots e histórico" "Coleção e credencial por serviço dono" "MongoDB gerenciado · banco de documentos" "Novo,Armazenamento"
        }

        # Relações: uma seta = uma relação unidirecional. Descrição e tecnologia vêm do spec.
        a_solicitante -> sis.alvo_frontend "Envia pergunta ou pedido" "HTTPS"
        sis.alvo_frontend -> x_identidade "Autentica a pessoa" "OIDC"
        sis.alvo_frontend -> sis.alvo_borda "Encaminha mensagem e token" "HTTPS"
        sis.alvo_borda -> x_identidade "Valida o token" "OIDC"
        sis.alvo_borda -> sis.alvo_bfa "Roteia ao BFA" "HTTPS"
        sis.alvo_bfa -> x_llm "Classifica intenção e ação sensível" "HTTPS"
        sis.alvo_bfa -> sis.alvo_snapshot_db "Grava snapshots do atendimento" "MongoDB"
        sis.alvo_bfa -> sis.alvo_catalogo "Lê Agent Cards" "leitura"
        sis.alvo_bfa -> sis.alvo_agente_conta "Delega tarefa com identidade delegada" "A2A (SSE)"
        sis.alvo_agente_conta -> sis.alvo_consulta "Consulta políticas com o perfil" "API HTTP"
        sis.alvo_consulta -> sis.alvo_indice "Busca trechos filtrados por perfil" "síncrono"
        sis.alvo_consulta -> x_llm "Re-ranqueia e gera com trechos permitidos" "HTTPS"
    }

    views {
        container sis "container-alvo-consulta" {
            title "Container diagram for Políticas Bytebank - alvo documental (jornada alvo-consulta)"
            description "visão filtrada — jornada: alvo-consulta. Tracejado = assíncrono."
            include *
            include a_solicitante
            autolayout tb 130 100
        }

        dynamic sis "dynamic-alvo-consulta" {
            title "Dynamic diagram for Políticas Bytebank - alvo documental (jornada alvo-consulta)"
            description "Ordem das interações, numeradas. Tracejado = assíncrono."
            a_solicitante -> sis.alvo_frontend "Envia pergunta ou pedido"
            sis.alvo_frontend -> x_identidade "Autentica a pessoa"
            sis.alvo_frontend -> sis.alvo_borda "Encaminha mensagem e token"
            sis.alvo_borda -> x_identidade "Valida o token"
            sis.alvo_borda -> sis.alvo_bfa "Roteia ao BFA"
            sis.alvo_bfa -> x_llm "Classifica intenção e ação sensível"
            sis.alvo_bfa -> sis.alvo_snapshot_db "Grava snapshots do atendimento"
            sis.alvo_bfa -> sis.alvo_catalogo "Lê Agent Cards"
            sis.alvo_bfa -> sis.alvo_agente_conta "Delega tarefa com identidade delegada"
            sis.alvo_agente_conta -> sis.alvo_consulta "Consulta políticas com o perfil"
            sis.alvo_consulta -> sis.alvo_indice "Busca trechos filtrados por perfil"
            sis.alvo_consulta -> x_llm "Re-ranqueia e gera com trechos permitidos"
            autolayout tb 140 110
        }

        container sis "container-h-alvo-consulta" {
            title "Container diagram for Políticas Bytebank - alvo documental (jornada alvo-consulta)"
            description "visão filtrada — jornada: alvo-consulta. Tracejado = assíncrono."
            include *
            include a_solicitante
            autolayout lr 120 110
        }

        dynamic sis "dynamic-h-alvo-consulta" {
            title "Dynamic diagram for Políticas Bytebank - alvo documental (jornada alvo-consulta)"
            description "Ordem das interações, numeradas. Tracejado = assíncrono."
            a_solicitante -> sis.alvo_frontend "Envia pergunta ou pedido"
            sis.alvo_frontend -> x_identidade "Autentica a pessoa"
            sis.alvo_frontend -> sis.alvo_borda "Encaminha mensagem e token"
            sis.alvo_borda -> x_identidade "Valida o token"
            sis.alvo_borda -> sis.alvo_bfa "Roteia ao BFA"
            sis.alvo_bfa -> x_llm "Classifica intenção e ação sensível"
            sis.alvo_bfa -> sis.alvo_snapshot_db "Grava snapshots do atendimento"
            sis.alvo_bfa -> sis.alvo_catalogo "Lê Agent Cards"
            sis.alvo_bfa -> sis.alvo_agente_conta "Delega tarefa com identidade delegada"
            sis.alvo_agente_conta -> sis.alvo_consulta "Consulta políticas com o perfil"
            sis.alvo_consulta -> sis.alvo_indice "Busca trechos filtrados por perfil"
            sis.alvo_consulta -> x_llm "Re-ranqueia e gera com trechos permitidos"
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
