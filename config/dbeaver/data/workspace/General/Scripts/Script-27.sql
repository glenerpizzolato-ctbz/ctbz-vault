select * from controle_notificacao c where c.tipo_notificacao ='EMAIL' and c.status = 'AGUARDANDO_NOTIFICACAO'

select * from controle_notificacao c where c.grupo_guia_id = 71795

--adicionar contato: {"nome": "GLENER PIZZOLATO", "email": "glener.pizzolato@contabilizei.com.br", "telefone": "55996981032"}
select * from grupo_guia gg where gg.id = 71795



select c.id, c.tipo_notificacao, c.status, c.email, c.data_envio_notificacao,c.grupo_guia_id, c.nome_responsavel, c.external_id
from controle_notificacao c where c.grupo_guia_id = 71795