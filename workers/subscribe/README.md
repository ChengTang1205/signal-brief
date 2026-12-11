# Newsletter delivery

Before deploying this Worker to an existing D1 database, apply
`migrations/0001_digest_deliveries.sql` to that database. New installations may
initialize `schema.sql` first. The migration is idempotent. Do not enable Resend
as part of applying the schema.

Scheduled batches run every 15 minutes from 08:00 to 12:00 HKT. Only a
nonempty published edition dated today in HKT can be sent. Each run attempts up
to 16 recipients; unfinished work is picked up during subsequent runs.
Transient provider failures retry at most three times, with an expiring D1
lease and a stable Resend idempotency key and request body for each
edition/recipient pair. Successful and permanent-failure records keep no
email body. Obsolete retries are not carried over to the next day. Unfinished
or exceptional days can be inspected in D1 and Worker logs; the owner-only
manual endpoint can run another batch today without re-sending completed
deliveries. It does not accept a force resend override. A welcome email also
requires today's edition, and its queueing is not confirmation of delivery.

For local verification with Node 22+ from the repository root:
`node --test tests/newsletter.test.mjs`.
