select er.subject, er.template_id, er.variables, er.status, er.attachments, er.created_at 
from email_replications er where er.application = 'microsservico-agrupamento-guias'