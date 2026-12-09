workspace "Políticas Bytebank - alvo documental — Container — geral" "união de todas as jornadas" {

    !identifiers hierarchical

    model {

        sis = softwareSystem "Políticas Bytebank - alvo documental" "Arquitetura-alvo, não comprovada por código" {
            group "BC2 Consulta Fundamentada" {
                alvo_consulta = container "T9 Consulta fundamentada" "Único acesso ao índice; filtro, re-ranking, geração" "Contêiner" "Novo"
                alvo_indice = container "T11 ChromaDB (modo servidor)" "Índice de políticas" "ChromaDB · índice de busca" "Novo,Armazenamento"
            }
            group "BC3 Triagem e Roteamento" {
                alvo_bfa = container "T3 BFA com supervisor" "Mascara, classifica, delega, sintetiza, guarda a situação" "Contêiner" "Novo"
            }
            group "BC4 Atendimento Especializado" {
                alvo_agente_conta = container "T5 Agente conta corrente" "Serviço isolado" "Contêiner" "Novo"
                alvo_agente_cartao = container "T6 Agente cartão" "Serviço isolado" "Contêiner" "Novo"
                alvo_agente_suporte = container "T7 Agente suporte" "Serviço isolado" "Contêiner" "Novo"
            }
            group "BC5 Decisão Humana" {
                alvo_decisao = container "T12 Decisão humana" "Solicitação, decisão, consumo, auditoria e tela do aprovador" "Contêiner" "Novo"
                alvo_decisao_db = container "T13 Base de solicitações" "Trilha de solicitações e decisões" "MongoDB gerenciado · banco de documentos" "Novo,Armazenamento"
            }
            alvo_snapshot_db = container "T14 Snapshots e histórico" "Coleção e credencial por serviço dono" "MongoDB gerenciado · banco de documentos" "Novo,Armazenamento"
        }

        # Relações: uma seta = uma relação unidirecional. Descrição e tecnologia vêm do spec.
        sis.alvo_consulta -> sis.alvo_indice "Gera vetores e substitui o índice" "síncrono"
        sis.alvo_consulta -> sis.alvo_indice "Busca trechos filtrados por perfil" "síncrono"
        sis.alvo_agente_cartao -> sis.alvo_snapshot_db "Salva snapshot antes da ação sensível" "MongoDB"
        sis.alvo_decisao -> sis.alvo_decisao_db "Grava solicitação e decisão" "MongoDB"
        sis.alvo_agente_cartao -> sis.alvo_snapshot_db "Lê snapshot para retomar" "MongoDB"
        sis.alvo_bfa -> sis.alvo_snapshot_db "Grava o resultado da tarefa" "MongoDB"
        sis.alvo_bfa -> sis.alvo_snapshot_db "Lê a situação" "MongoDB"
        sis.alvo_agente_suporte -> sis.alvo_snapshot_db "Salva snapshot antes da ação sensível" "MongoDB"
        sis.alvo_agente_suporte -> sis.alvo_snapshot_db "Lê snapshot para retomar" "MongoDB"
        sis.alvo_agente_conta -> sis.alvo_snapshot_db "Grava snapshots e situação" "MongoDB"
    }

    views {
        container sis "fluxo-dados-geral" {
            title "Container diagram (fluxo de dados) for Políticas Bytebank - alvo documental"
            description "Só armazenamentos, filas e tópicos, e quem os acessa. Tracejado = assíncrono."
            include *
            autolayout tb 130 100
        }

        container sis "fluxo-dados-h-geral" {
            title "Container diagram (fluxo de dados) for Políticas Bytebank - alvo documental"
            description "Só armazenamentos, filas e tópicos, e quem os acessa. Tracejado = assíncrono."
            include *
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
