# Aviação — Reservas, check-in e análise de voos

Sistema académico para consultar voos, comprar bilhetes e atribuir assentos no check-in. O projeto combina modelação relacional, regras de integridade em PostgreSQL, uma API REST em Flask e análise de dados com SQL e OLAP.

## O desafio

Uma companhia aérea precisa de manter os dados de voos, vendas e assentos coerentes ao longo de toda a reserva. Por exemplo, no check-in, um assento pode estar disponível e ainda assim ser inválido para o bilhete: tem de pertencer ao avião do voo e corresponder à classe comprada.

## Modelo de dados

O modelo representa a operação de uma companhia aérea, desde o planeamento dos voos até à venda de bilhetes e ao check-in. Cada bilhete associa uma venda a um voo e a uma classe. No check-in, o bilhete passa a ter um assento atribuído.

![Modelo Entidade–Associação do sistema de aviação](./modelo-entidade-associacao.jpg)

## Regras de negócio na base de dados

A implementação em PostgreSQL usa três *triggers* para aplicar as seguintes regras:

| Operação | Regra de integridade |
| --- | --- |
| **Venda de bilhetes** | O número de bilhetes vendidos por voo e por classe tem de respeitar a capacidade do avião nessa classe. |
| **Registo da venda** | A data e hora da venda têm de ser anteriores à partida do voo associado ao bilhete. |
| **Check-in** | O assento atribuído tem de pertencer ao avião do voo e corresponder à classe do bilhete. |

### Da API ao PostgreSQL: o caso do check-in

A API recebe o identificador do bilhete e atribui um assento da classe correspondente. Ao gravar a atribuição, o PostgreSQL verifica a compatibilidade entre o bilhete, o voo e o assento. Assim, a regra também se aplica quando a alteração é feita diretamente na base de dados.

## API REST

| Operação | Funcionalidade |
| --- | --- |
| **Consultar aeroportos** | Listar os aeroportos disponíveis. |
| **Pesquisar voos** | Consultar partidas ou pesquisar os próximos voos com bilhetes disponíveis entre dois aeroportos. |
| **Comprar bilhetes** | Registar uma venda e os bilhetes associados. |
| **Fazer check-in** | Atribuir um assento ao bilhete. |

## Análise de dados

A vista materializada `estatisticas_voos` reúne informação sobre rotas, datas, passageiros, capacidade e vendas por classe. As consultas SQL e OLAP usam essa vista para analisar a procura por rota e agregar as vendas por período, localização e classe.

## Contexto académico

Projeto de grupo da unidade curricular de Bases de Dados, Instituto Superior Técnico, 2024/25.

| Entrega | Âmbito | Classificação |
| --- | --- | --- |
| **[E1 — Modelação](./entrega-1/entrega-bd-01-05.pdf)** | Modelo Entidade–Associação, esquema relacional e restrições de integridade. | **16,9/20** |
| **[E2 — Implementação](./entrega-2/)** | Implementação em PostgreSQL, carregamento de dados, API REST em Flask e análise SQL/OLAP. | **18,2/20** |
