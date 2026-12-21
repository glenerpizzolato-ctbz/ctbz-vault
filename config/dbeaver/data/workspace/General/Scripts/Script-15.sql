SELECT DISTINCT ON (t.topic) *
FROM task_scheduler t
ORDER BY t.topic, t.id DESC;