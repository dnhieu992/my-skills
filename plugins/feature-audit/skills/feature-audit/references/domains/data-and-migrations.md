# Domain: data and migrations

Tags: migration, schema, backfill, import, export, serialization, file-format, database

## Migrations
- Safe to run twice? Safe to interrupt halfway and re-run? Inside a transaction where the database supports it?
- How long on the largest real table? Does it lock the table while the app is serving?
- Rollback: is there a down path? If not, is the old app version still able to read the new schema during a rollback?
- Order: does the app code expect the migration already ran? What if it starts before the migration finishes?

## Existing data
- Old rows with nulls, legacy values, duplicates, or values the new validation rejects: what happens to them?
- Changed formulas (IDs, hashes, slugs, normalization): do existing references still resolve?
- Unique constraints added on columns that already contain duplicates?

## Queries
- Any "first" or "latest" without an explicit `ORDER BY`?
- Pagination: offset pagination with concurrent inserts skips or repeats rows; is that acceptable?
- Time columns: stored with or without timezone? Read and written in the same zone by every service and driver?
- N+1 queries or unbounded result sets that grow with data age?

## Formats and serialization
- Files or messages written by the old version: can the new version read them? And the reverse during a mixed deploy?
- Number precision (floats for money, 64-bit IDs in JavaScript), encoding (UTF-8 vs others, BOM), line endings, CSV quoting.
- Large imports: memory use, partial failure, retry without duplicating rows.

## Deletion and retention
- Soft vs hard delete: do other features still query deleted rows?
- Cascades: does deleting one thing silently delete more than intended?
- Retention jobs: can they delete data still referenced elsewhere?
