-- Read-only final-schema smoke; NOT a complete MySQL type/constraint-definition audit.
-- Execute ONLY after selecting your own initialized schema. Never writes data.
SELECT VERSION() AS mysql_version, DATABASE() AS selected_schema, @@session.time_zone AS session_timezone;
SELECT 'tables' AS item, COUNT(*) AS actual, 29 AS expected FROM information_schema.TABLES
 WHERE TABLE_SCHEMA=DATABASE() AND TABLE_TYPE='BASE TABLE'
UNION ALL SELECT 'columns', COUNT(*), 257 FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE()
UNION ALL SELECT 'foreign_keys', COUNT(*), 34 FROM information_schema.REFERENTIAL_CONSTRAINTS WHERE CONSTRAINT_SCHEMA=DATABASE()
UNION ALL SELECT 'checks', COUNT(*), 18 FROM information_schema.TABLE_CONSTRAINTS WHERE CONSTRAINT_SCHEMA=DATABASE() AND CONSTRAINT_TYPE='CHECK'
UNION ALL SELECT 'generated_columns', COUNT(*), 2 FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND EXTRA LIKE '%GENERATED%';
WITH expected_names AS (
  SELECT 'users' AS table_name
  UNION ALL SELECT 'exercise' AS table_name
  UNION ALL SELECT 'exercise_result' AS table_name
  UNION ALL SELECT 'user_bindings' AS table_name
  UNION ALL SELECT 'friend_requests' AS table_name
  UNION ALL SELECT 'friendships' AS table_name
  UNION ALL SELECT 'password_reset_requests' AS table_name
  UNION ALL SELECT 'chat_conversations' AS table_name
  UNION ALL SELECT 'chat_messages' AS table_name
  UNION ALL SELECT 'custom_rehab_exercises' AS table_name
  UNION ALL SELECT 'custom_exercise_assignments' AS table_name
  UNION ALL SELECT 'exercise_assignments' AS table_name
  UNION ALL SELECT 'rehab_plans' AS table_name
  UNION ALL SELECT 'rehab_plan_items' AS table_name
  UNION ALL SELECT 'training_history' AS table_name
  UNION ALL SELECT 'training_history_video' AS table_name
  UNION ALL SELECT 'training_session_results' AS table_name
  UNION ALL SELECT 'user_avatars' AS table_name
  UNION ALL SELECT 'research_consents' AS table_name
  UNION ALL SELECT 'research_samples' AS table_name
  UNION ALL SELECT 'research_annotations' AS table_name
  UNION ALL SELECT 'research_annotation_revisions' AS table_name
  UNION ALL SELECT 'research_audit' AS table_name
  UNION ALL SELECT 'research_grants' AS table_name
  UNION ALL SELECT 'research_review_requests' AS table_name
  UNION ALL SELECT 'research_grant_audit' AS table_name
  UNION ALL SELECT 'research_export_audit' AS table_name
  UNION ALL SELECT 'research_retention_policies' AS table_name
  UNION ALL SELECT 'research_retention_events' AS table_name
)
SELECT e.table_name, CASE WHEN t.TABLE_NAME IS NULL THEN 'MISSING' ELSE 'PRESENT' END AS status
 FROM expected_names e LEFT JOIN information_schema.TABLES t
 ON t.TABLE_SCHEMA=DATABASE() AND t.TABLE_NAME=e.table_name AND t.TABLE_TYPE='BASE TABLE'
 ORDER BY e.table_name;
SELECT CONSTRAINT_NAME, CHECK_CLAUSE FROM information_schema.CHECK_CONSTRAINTS
 WHERE CONSTRAINT_SCHEMA=DATABASE() AND CONSTRAINT_NAME='chk_research_sample_v3';
SHOW TABLES;
