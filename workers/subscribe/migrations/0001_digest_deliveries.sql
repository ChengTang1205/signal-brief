-- A daily delivery is unique per subscriber, including across Worker retries.
CREATE TABLE IF NOT EXISTS digest_deliveries (
  edition_date TEXT NOT NULL,
  subscriber_id INTEGER NOT NULL,
  status TEXT NOT NULL CHECK (status IN ('sending', 'retry', 'sent', 'failed')),
  attempts INTEGER NOT NULL,
  next_attempt_ms INTEGER NOT NULL,
  lease_token TEXT,
  request_body TEXT,
  PRIMARY KEY (edition_date, subscriber_id)
);

CREATE INDEX IF NOT EXISTS idx_digest_pending_payloads
  ON digest_deliveries(edition_date) WHERE request_body IS NOT NULL;
