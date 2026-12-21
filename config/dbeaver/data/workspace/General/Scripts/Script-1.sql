--LLM EXECUTION
select * from llm_execution le where le.executor_id = '1556445' limit 10

--ATENDIMENTO
select * from atendimento a where a.ticket_id = '25307756'

select * from atendimento a where a.id = 104447

SELECT COUNT(*) AS total_distintos FROM atendimento a where a.created_at >= '2025-05-01'

--PROMPT REQUEST
select * from prompt_request pr where pr.id = 1556445

--AGENTE
select * from agente a where a.id_agente = '5902445714588'

--ATENDIMENTO_AGENTE
select * from atendimento_agente ag where ag.id_atendimento = '109996'

--PROVEDOR
select * from provedor_ia pi
