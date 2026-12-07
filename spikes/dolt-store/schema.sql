CREATE TABLE tasks (
  id          VARCHAR(12) PRIMARY KEY,
  parent_id   VARCHAR(12),
  page_id     VARCHAR(12),
  title       VARCHAR(200) NOT NULL,
  body        TEXT,
  owner       VARCHAR(40) NOT NULL,
  status      VARCHAR(16) NOT NULL DEFAULT 'open',
  priority    TINYINT,
  outcome     TEXT,
  created_at  DATETIME NOT NULL,
  closed_at   DATETIME,
  CONSTRAINT status_ok CHECK (status IN ('open','running','held','deferred','closed')),
  CONSTRAINT closed_has_outcome CHECK (status <> 'closed' OR outcome IS NOT NULL)
);
CREATE TABLE questions (
  id          VARCHAR(12) PRIMARY KEY,
  task_id     VARCHAR(12) NOT NULL,
  title       VARCHAR(200) NOT NULL,
  body        TEXT NOT NULL,
  answer      TEXT,
  asked_at    DATETIME NOT NULL,
  answered_at DATETIME
);
