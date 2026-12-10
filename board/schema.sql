-- The board's store. The eleven kinds of record of the design document, section 4.1, and nothing else.
-- A rule that can live here as a constraint lives here: the database refuses what breaks it, whoever asks.

CREATE TABLE pages (
  id          VARCHAR(12)  NOT NULL PRIMARY KEY,
  title       VARCHAR(300) NOT NULL,
  description MEDIUMTEXT,
  orders      VARCHAR(8)   NOT NULL DEFAULT 'off',
  priority    TINYINT,
  position    INT          NOT NULL DEFAULT 0,
  source      VARCHAR(200),
  created_at  DATETIME     NOT NULL,
  CONSTRAINT page_title    CHECK (CHAR_LENGTH(TRIM(title)) > 0),
  CONSTRAINT page_orders   CHECK (orders IN ('off', 'copy', 'design')),
  CONSTRAINT page_priority CHECK (priority IS NULL OR priority BETWEEN 0 AND 4)
);

CREATE TABLE tasks (
  id                VARCHAR(12)  NOT NULL PRIMARY KEY,
  parent_id         VARCHAR(12),
  origin            VARCHAR(8)   NOT NULL,
  page_id           VARCHAR(12),
  title             VARCHAR(300) NOT NULL,
  body              MEDIUMTEXT   NOT NULL,
  owner             VARCHAR(40)  NOT NULL,
  status            VARCHAR(10)  NOT NULL DEFAULT 'open',
  flag              VARCHAR(300),
  needs_editor      BOOLEAN      NOT NULL DEFAULT FALSE,
  needs_batch_unity BOOLEAN      NOT NULL DEFAULT FALSE,
  areas             VARCHAR(100),
  work              VARCHAR(8),
  repo              VARCHAR(8)   NOT NULL DEFAULT 'game',
  orders            VARCHAR(8),
  priority          TINYINT,
  split_why         TEXT,
  split_checked     TEXT,
  started_by        VARCHAR(10),
  outcome           MEDIUMTEXT,
  branch            VARCHAR(200),
  pull_request      INT,
  queued_at         DATETIME(6),
  queued_by         VARCHAR(10),
  kept_out          BOOLEAN      NOT NULL DEFAULT FALSE,
  source            VARCHAR(200),
  created_by        VARCHAR(80)  NOT NULL,
  created_at        DATETIME     NOT NULL,
  closed_at         DATETIME,
  CONSTRAINT task_title          CHECK (CHAR_LENGTH(TRIM(title)) > 0),
  CONSTRAINT task_owner          CHECK (CHAR_LENGTH(TRIM(owner)) > 0),
  CONSTRAINT task_origin         CHECK (origin IN ('root', 'split', 'found', 'review')),
  CONSTRAINT task_status         CHECK (status IN ('open', 'running', 'asking', 'review', 'deferred', 'closed')),
  CONSTRAINT root_has_no_parent  CHECK ((origin = 'root' AND parent_id IS NULL) OR (origin <> 'root' AND parent_id IS NOT NULL)),
  CONSTRAINT root_has_a_page     CHECK (parent_id IS NOT NULL OR page_id IS NOT NULL),
  CONSTRAINT closed_has_outcome  CHECK (status <> 'closed' OR (outcome IS NOT NULL AND CHAR_LENGTH(TRIM(outcome)) > 0)),
  CONSTRAINT split_says_why      CHECK (origin <> 'split' OR (split_why IS NOT NULL AND split_checked IS NOT NULL)),
  CONSTRAINT flag_on_unstarted   CHECK (flag IS NULL OR status IN ('open', 'deferred')),
  CONSTRAINT task_work           CHECK (work IS NULL OR work IN ('copy', 'design')),
  CONSTRAINT task_repo           CHECK (repo IN ('game', 'board')),
  CONSTRAINT task_orders         CHECK (orders IS NULL OR orders IN ('off', 'copy', 'design')),
  CONSTRAINT task_priority       CHECK (priority IS NULL OR priority BETWEEN 0 AND 4),
  CONSTRAINT task_started_by     CHECK (started_by IS NULL OR started_by IN ('george', 'autopilot')),
  CONSTRAINT task_queued_by      CHECK ((queued_at IS NULL AND queued_by IS NULL) OR (queued_at IS NOT NULL AND queued_by IN ('george', 'autopilot'))),
  CONSTRAINT task_parent FOREIGN KEY (parent_id) REFERENCES tasks (id),
  CONSTRAINT task_page   FOREIGN KEY (page_id)   REFERENCES pages (id)
);

CREATE TABLE waits (
  task_id  VARCHAR(12) NOT NULL,
  waits_on VARCHAR(12) NOT NULL,
  PRIMARY KEY (task_id, waits_on),
  CONSTRAINT wait_not_on_itself CHECK (task_id <> waits_on),
  CONSTRAINT wait_task FOREIGN KEY (task_id)  REFERENCES tasks (id),
  CONSTRAINT wait_on   FOREIGN KEY (waits_on) REFERENCES tasks (id)
);

CREATE TABLE questions (
  id          VARCHAR(12)  NOT NULL PRIMARY KEY,
  task_id     VARCHAR(12)  NOT NULL,
  title       VARCHAR(300) NOT NULL,
  body        MEDIUMTEXT   NOT NULL,
  proposals   VARCHAR(1000),                 -- the proposals it puts to George, by id, space-separated: his answer decides each
  state       VARCHAR(8)   NOT NULL DEFAULT 'open',
  answer      MEDIUMTEXT,
  asked_by    VARCHAR(80)  NOT NULL,
  asked_at    DATETIME     NOT NULL,
  answered_at DATETIME,
  CONSTRAINT question_state  CHECK (state IN ('open', 'answered')),
  CONSTRAINT answered_has_answer CHECK ((state = 'open' AND answer IS NULL) OR (state = 'answered' AND answer IS NOT NULL AND CHAR_LENGTH(TRIM(answer)) > 0)),
  CONSTRAINT question_task FOREIGN KEY (task_id) REFERENCES tasks (id)
);

CREATE TABLE runs (
  id           VARCHAR(40)  NOT NULL PRIMARY KEY,
  task_id      VARCHAR(12)  NOT NULL,
  kind         VARCHAR(8)   NOT NULL,
  role         VARCHAR(40)  NOT NULL,
  started_by   VARCHAR(10)  NOT NULL,
  started_at   DATETIME     NOT NULL,
  ended_at     DATETIME,
  declared     VARCHAR(8),
  answers      MEDIUMTEXT,
  ended_as     VARCHAR(8),
  context_peak INT,
  cost_usd     DECIMAL(10, 4),
  workspace    VARCHAR(300),
  session      VARCHAR(40),
  task_kind    VARCHAR(8),
  turns        INT,
  warn_limit   INT,
  stop_limit   INT,
  warn_turn    INT,
  commits_after_warn INT,
  stop_turn    INT,
  refused      INT,
  handoff_tokens INT,
  CONSTRAINT run_task_kind  CHECK (task_kind IS NULL OR task_kind IN ('new', 'fix', 'rest', 'follow')),
  CONSTRAINT run_kind       CHECK (kind IN ('work', 'review', 'talk')),
  CONSTRAINT run_started_by CHECK (started_by IN ('george', 'autopilot')),
  CONSTRAINT run_declared   CHECK (declared IS NULL OR declared IN ('done', 'split', 'asking')),
  CONSTRAINT run_ended_as   CHECK (ended_as IS NULL OR ended_as IN ('done', 'split', 'asking', 'badly', 'crashed', 'stopped', 'usage')),
  CONSTRAINT run_task FOREIGN KEY (task_id) REFERENCES tasks (id)
);

CREATE TABLE findings (
  id          VARCHAR(12) NOT NULL PRIMARY KEY,
  run_id      VARCHAR(40) NOT NULL,
  task_id     VARCHAR(12) NOT NULL,
  severity    CHAR(2)     NOT NULL,
  text        MEDIUMTEXT  NOT NULL,
  state       VARCHAR(8)  NOT NULL DEFAULT 'open',
  fix_task_id VARCHAR(12),
  answer      VARCHAR(8),
  answer_note MEDIUMTEXT,
  CONSTRAINT finding_severity CHECK (severity IN ('P0', 'P1', 'P2', 'P3')),
  CONSTRAINT finding_state    CHECK (state IN ('open', 'fixed', 'accepted')),
  CONSTRAINT finding_answer   CHECK (answer IS NULL OR answer IN ('fixed', 'not', 'held')),
  CONSTRAINT answer_says_why  CHECK (answer IS NULL OR answer = 'fixed' OR (answer_note IS NOT NULL AND CHAR_LENGTH(TRIM(answer_note)) > 0)),
  CONSTRAINT finding_run  FOREIGN KEY (run_id)      REFERENCES runs (id),
  CONSTRAINT finding_task FOREIGN KEY (task_id)     REFERENCES tasks (id),
  CONSTRAINT finding_fix  FOREIGN KEY (fix_task_id) REFERENCES tasks (id)
);

CREATE TABLE decisions (
  id         VARCHAR(12)  NOT NULL PRIMARY KEY,
  decided_on DATE         NOT NULL,
  title      VARCHAR(300) NOT NULL,
  words      MEDIUMTEXT   NOT NULL,
  reason     MEDIUMTEXT,
  source     VARCHAR(200),
  created_at DATETIME     NOT NULL,
  CONSTRAINT decision_words CHECK (CHAR_LENGTH(TRIM(words)) > 0)
);

CREATE TABLE rules (
  id            VARCHAR(12)  NOT NULL PRIMARY KEY,
  area          VARCHAR(40)  NOT NULL DEFAULT 'direction',
  code          VARCHAR(20),
  section       VARCHAR(120),
  text          MEDIUMTEXT   NOT NULL,
  why           MEDIUMTEXT,
  decision_id   VARCHAR(12),
  applies_to    VARCHAR(40)  NOT NULL DEFAULT 'all',
  enforced_kind VARCHAR(8),
  enforced_name VARCHAR(200),
  status        VARCHAR(10)  NOT NULL DEFAULT 'in force',
  task_id       VARCHAR(12),
  replaces      VARCHAR(12),
  set_at        DATETIME     NOT NULL,
  retired_at    DATETIME,
  accepted_at   DATETIME,      -- George accepted a session's rule: it is in force, or comes into force when its task lands
  CONSTRAINT rule_text     CHECK (CHAR_LENGTH(TRIM(text)) > 0),
  CONSTRAINT rule_reason   CHECK (decision_id IS NOT NULL OR (why IS NOT NULL AND CHAR_LENGTH(TRIM(why)) > 0)),
  CONSTRAINT rule_status   CHECK (status IN ('proposed', 'in force', 'retired', 'dropped')),
  CONSTRAINT rule_ended    CHECK ((status IN ('retired', 'dropped') AND retired_at IS NOT NULL) OR (status IN ('proposed', 'in force') AND retired_at IS NULL)),
  CONSTRAINT rule_enforced CHECK (enforced_kind IS NULL OR enforced_kind = 'judged' OR (enforced_kind IN ('test', 'zone') AND enforced_name IS NOT NULL)),
  CONSTRAINT rule_decision FOREIGN KEY (decision_id) REFERENCES decisions (id),
  CONSTRAINT rule_task     FOREIGN KEY (task_id) REFERENCES tasks (id)
);

CREATE TABLE ledger_entries (
  ledger   VARCHAR(40)  NOT NULL,
  place    INT          NOT NULL,
  name     VARCHAR(40),
  about    VARCHAR(40),
  kind     VARCHAR(40),
  text     MEDIUMTEXT   NOT NULL,
  task_id  VARCHAR(12),
  added_at DATETIME     NOT NULL,
  PRIMARY KEY (ledger, place),
  CONSTRAINT entry_text   CHECK (CHAR_LENGTH(TRIM(text)) > 0),
  CONSTRAINT entry_new    CHECK (task_id IS NULL OR (kind IS NOT NULL AND ((name IS NULL AND about IS NOT NULL) OR (name IS NOT NULL AND about IS NULL)))),
  CONSTRAINT entry_task   FOREIGN KEY (task_id) REFERENCES tasks (id)
);

CREATE TABLE balance_entries (
  id         VARCHAR(12)  NOT NULL PRIMARY KEY,
  code       VARCHAR(40)  NOT NULL UNIQUE,
  slug       VARCHAR(80)  NOT NULL,
  title      VARCHAR(300) NOT NULL,
  entry_date DATE         NOT NULL,
  body       MEDIUMTEXT   NOT NULL,
  task_id    VARCHAR(12),
  created_at DATETIME     NOT NULL,
  published_at DATETIME,                   -- when its work reached the game's main, or at once for George's: from then every batch writes it
  on_main    VARCHAR(40),                  -- the git blob of its file the board last wrote to the game's main or brought in from it
  CONSTRAINT balance_title CHECK (CHAR_LENGTH(TRIM(title)) > 0),
  CONSTRAINT balance_body  CHECK (CHAR_LENGTH(TRIM(body)) > 0),
  CONSTRAINT balance_task  FOREIGN KEY (task_id) REFERENCES tasks (id)
);

CREATE TABLE settings (
  name       VARCHAR(60)  NOT NULL PRIMARY KEY,
  value      VARCHAR(300) NOT NULL,
  changed_at DATETIME     NOT NULL
);

CREATE TABLE events (
  id      BIGINT       NOT NULL AUTO_INCREMENT PRIMARY KEY,
  at      DATETIME(3)  NOT NULL,
  actor   VARCHAR(80)  NOT NULL,
  kind    VARCHAR(40)  NOT NULL,
  task_id VARCHAR(12),
  details MEDIUMTEXT
);

-- The number of this schema. board/migrations.py brings an older store up to it.
INSERT INTO settings (name, value, changed_at) VALUES ('schema', '14', NOW());
