workspace "Políticas Bytebank - alvo documental — Container — jornada alvo-base-avaliacao" "visão filtrada — jornada: alvo-base-avaliacao" {

    !identifiers hierarchical

    model {
        a_autora = person "Pessoa especialista em IA" "Executa ingestão e avaliação"
        x_llm = softwareSystem "API Gemini" "Modelo gemini-3.5-flash-lite, só dados fictícios" "Existente"

        sis = softwareSystem "Políticas Bytebank - alvo documental" "Arquitetura-alvo, não comprovada por código" {
            group "BC1 Conhecimento de Políticas" {
                alvo_ingestao = container "T10 Ingestão em lote" "Carga, chunking, categoria" "Tarefa em lote" "Novo"
            }
            group "BC2 Consulta Fundamentada" {
                alvo_consulta = container "T9 Consulta fundamentada" "Único acesso ao índice; filtro, re-ranking, geração" "Contêiner" "Novo"
                alvo_indice = container "T11 ChromaDB (modo servidor)" "Índice de políticas" "ChromaDB · índice de busca" "Novo,Armazenamento"
            }
            group "BC3 Triagem e Roteamento" {
                alvo_bfa = container "T3 BFA com supervisor" "Mascara, classifica, delega, sintetiza, guarda a situação" "Contêiner" "Novo"
            }
            group "BC6 Qualidade das Respostas" {
                alvo_avaliacao = container "T15 Avaliação offline" "Avalia consulta e supervisor" "Tarefa em lote" "Novo"
            }
        }

        # Relações: uma seta = uma relação unidirecional. Descrição e tecnologia vêm do spec.
        a_autora -> sis.alvo_ingestao "Executa a carga das políticas" "execução em lote"
        sis.alvo_ingestao -> sis.alvo_consulta "Envia lote de trechos e metadados" "API em lote"
        sis.alvo_consulta -> sis.alvo_indice "Gera vetores e substitui o índice" "síncrono"
        a_autora -> sis.alvo_avaliacao "Executa a avaliação" "execução em lote"
        sis.alvo_avaliacao -> sis.alvo_consulta "Testa recuperação e acesso por perfil" "API HTTP"
        sis.alvo_avaliacao -> sis.alvo_bfa "Executa gabarito, intenção e sensíveis" "API HTTP"
        sis.alvo_avaliacao -> x_llm "Pede julgamento das respostas" "HTTPS"
    }

    views {
        container sis "container-alvo-base-avaliacao" {
            title "Container diagram for Políticas Bytebank - alvo documental (jornada alvo-base-avaliacao)"
            description "visão filtrada — jornada: alvo-base-avaliacao. Tracejado = assíncrono."
            include *
            include a_autora
            autolayout tb 130 100
        }

        dynamic sis "dynamic-alvo-base-avaliacao" {
            title "Dynamic diagram for Políticas Bytebank - alvo documental (jornada alvo-base-avaliacao)"
            description "Ordem das interações, numeradas. Tracejado = assíncrono."
            a_autora -> sis.alvo_ingestao "Executa a carga das políticas"
            sis.alvo_ingestao -> sis.alvo_consulta "Envia lote de trechos e metadados"
            sis.alvo_consulta -> sis.alvo_indice "Gera vetores e substitui o índice"
            a_autora -> sis.alvo_avaliacao "Executa a avaliação"
            sis.alvo_avaliacao -> sis.alvo_consulta "Testa recuperação e acesso por perfil"
            sis.alvo_avaliacao -> sis.alvo_bfa "Executa gabarito, intenção e sensíveis"
            sis.alvo_avaliacao -> x_llm "Pede julgamento das respostas"
            autolayout tb 140 110
        }

        container sis "container-h-alvo-base-avaliacao" {
            title "Container diagram for Políticas Bytebank - alvo documental (jornada alvo-base-avaliacao)"
            description "visão filtrada — jornada: alvo-base-avaliacao. Tracejado = assíncrono."
            include *
            include a_autora
            autolayout lr 120 110
        }

        dynamic sis "dynamic-h-alvo-base-avaliacao" {
            title "Dynamic diagram for Políticas Bytebank - alvo documental (jornada alvo-base-avaliacao)"
            description "Ordem das interações, numeradas. Tracejado = assíncrono."
            a_autora -> sis.alvo_ingestao "Executa a carga das políticas"
            sis.alvo_ingestao -> sis.alvo_consulta "Envia lote de trechos e metadados"
            sis.alvo_consulta -> sis.alvo_indice "Gera vetores e substitui o índice"
            a_autora -> sis.alvo_avaliacao "Executa a avaliação"
            sis.alvo_avaliacao -> sis.alvo_consulta "Testa recuperação e acesso por perfil"
            sis.alvo_avaliacao -> sis.alvo_bfa "Executa gabarito, intenção e sensíveis"
            sis.alvo_avaliacao -> x_llm "Pede julgamento das respostas"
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
