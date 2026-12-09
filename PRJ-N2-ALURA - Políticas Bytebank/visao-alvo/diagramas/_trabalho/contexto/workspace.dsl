workspace "Políticas Bytebank - alvo documental — Container — geral" "união de todas as jornadas" {

    !identifiers hierarchical

    model {
        a_solicitante = person "Pessoa que pergunta" "Pergunta, pede e consulta a situação"
        a_aprovador = person "Aprovador(a) de crédito/antifraude" "Decide pedidos sensíveis"
        a_autora = person "Pessoa especialista em IA" "Executa ingestão e avaliação"
        x_llm = softwareSystem "API Gemini" "Modelo gemini-3.5-flash-lite, só dados fictícios" "Existente"
        x_identidade = softwareSystem "Provedor de identidade corporativo" "Autentica via OIDC; produto não escolhido" "Existente"
        x_core_bancario = softwareSystem "Core bancário" "Simulado, fora do escopo" "Existente"

        sis = softwareSystem "Políticas Bytebank - alvo documental" "Arquitetura-alvo, não comprovada por código" "Novo"

        # Relações do System Context: sem tecnologia nem protocolo (c4model.com/diagrams/system-context).
        a_autora -> sis "2 interações" ""
        sis -> x_llm "3 interações" ""
        a_solicitante -> sis "Envia pergunta ou pedido" ""
        sis -> x_identidade "2 interações" ""
        a_aprovador -> sis "Aprova ou recusa a solicitação" "" "Assíncrono"
        sis -> x_core_bancario "Executa a operação simulada" ""
    }

    views {
        systemContext sis "contexto-geral" {
            title "System Context diagram for Políticas Bytebank - alvo documental"
            description "união de todas as jornadas. Tracejado = assíncrono."
            include *
            include a_solicitante
            include a_aprovador
            include a_autora
            include x_llm
            include x_identidade
            include x_core_bancario
            autolayout tb 130 100
        }

        systemContext sis "contexto-h-geral" {
            title "System Context diagram for Políticas Bytebank - alvo documental"
            description "união de todas as jornadas. Tracejado = assíncrono."
            include *
            include a_solicitante
            include a_aprovador
            include a_autora
            include x_llm
            include x_identidade
            include x_core_bancario
            autolayout lr 120 110
        }

        # Cores = status. Tema escuro repete os estilos de elemento.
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
                    routing Orthogonal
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
                    routing Orthogonal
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
