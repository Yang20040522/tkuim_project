-- 2026-12-17 delivery compatibility patch; apply manually AFTER V001..V005.
-- This new file belongs to the delivery bundle, not an already deployed backend migration.
-- No columns/data are deleted; V3 remains restricted to standing_knee_raise.
-- V4 action definitions are validated by the existing backend ResearchActionRegistry.
-- Actual MySQL execution is NOT VERIFIED in this delivery session.
-- Review/backup and validate on an isolated database before any real deployment.
ALTER TABLE research_samples
  DROP CHECK chk_research_sample_v3,
  ADD CONSTRAINT chk_research_sample_v3 CHECK (
    schema_version IS NULL OR (
      modality IS NOT NULL AND modality = 'body'
      AND source IS NOT NULL AND source IN ('phone', 'tv_pi')
      AND session_id IS NOT NULL AND attempt_id IS NOT NULL
      AND exercise_type IS NOT NULL AND exercise_type IN ('DEFAULT', 'CUSTOM')
      AND exercise_id IS NOT NULL AND action_id IS NOT NULL
      AND (
        (schema_version = 3 AND action_id = 'standing_knee_raise')
        OR (schema_version = 4 AND CHAR_LENGTH(TRIM(action_id)) > 0)
      )
    )
  );
