# Permanent bilingual daily archive

The seven-date input JSON cache still drives the interactive terminal, weekly digest and timelines. It is not the permanent archive. The scheduled main-branch build optionally restores a private R2 snapshot containing only the indexed dated Chinese/English pages and their shared dated PNGs. It regenerates the current listing and sitemap, then validates and saves the next snapshot before deploying. If an enabled archive cannot be downloaded, validated or uploaded, the job stops before deployment rather than silently replacing the site with a truncated archive. No automatic backfill is attempted.

## Enable once, before the first production run of this change

1. Create a **private** Cloudflare R2 bucket. Give an R2 S3 API credential Object Read & Write access scoped to that bucket. Do not set lifecycle expiry on the archive object.
2. Initialize the object once. Prefer packing a trusted prior `dist` output that already contains the full bilingual index, dated images, `data/dates.json` and sitemap; use the same `SITE_BASE_URL` that generated it. Empty initialization is for a fresh rollout only. Do **not** overwrite an existing object to work around a failed restore.

   ```sh
   python3 brief_runner/daily_archive_snapshot.py save /tmp/daily-v1.zip --app-dir /path/to/verified/dist
   # OR for a new archive with no earlier pages to carry over:
   python3 brief_runner/daily_archive_snapshot.py init /tmp/daily-v1.zip

   # Set AWS credentials securely in the shell and use the S3 endpoint shown in R2.
   AWS_DEFAULT_REGION=auto aws --endpoint-url "$R2_ENDPOINT" s3 cp \
     /tmp/daily-v1.zip "s3://${R2_BUCKET}/signal-brief/daily-v1.zip"
   ```

3. In GitHub Actions, set secrets `DAILY_ARCHIVE_R2_ACCESS_KEY_ID` and `DAILY_ARCHIVE_R2_SECRET_ACCESS_KEY`, and variables `DAILY_ARCHIVE_R2_ENDPOINT` and `DAILY_ARCHIVE_R2_BUCKET`. Set the **bucket variable last** so a scheduled run cannot start against a half-configured bucket. Use a separate bucket for a different site/repository. Without the bucket variable, the workflow logs a warning and retains legacy behavior; dated links are not durable in that mode.
4. When intentionally deploying, check that the restore and save steps succeeded and sample an old Chinese URL, its English sibling, the dated image and both sitemap entries. The ZIP is stored privately, not in the published site or seven-day cache. It grows with the archive; monitor its size and keep an independent backup if recovery from bucket deletion or erroneous writes is needed.

If the first download is missing or fails, investigate the key, permissions and bucket before retrying. If validation fails, inspect the logs and recover the last known-good snapshot rather than blanking the bucket. Missing older issues cannot be reconstructed without a verified prior build or issue inputs.
