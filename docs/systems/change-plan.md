# Change, implementation and rollback plan

## Release authority and scope

The maintainer controls an independent public-data application. There is no clinical change advisory board or hospital deployment. Requirements, data scope, dependencies and static artifacts form one release baseline. Normal publication preserves earlier commits and tags.

## Preflight and implementation

1. Review changed source distributions, units, periods and license notices. Keep raw files and checksums; never replace evidence with hand-entered results.
2. Back up the local workflow database using SQLite's online backup API (or PostgreSQL `pg_dump`) while documenting the snapshot time. A filesystem copy of a live SQLite file alone may omit WAL transactions.
3. Apply the versioned hospital-profile schema change and ingest in the documented transaction. Reconcile counts, source values, nulls, keys and official references. Do not continue if required columns or hashes differ unexpectedly.
4. Build clinical, operational and interface evidence. Review artifacts and regenerate the allowlisted public snapshot. Review the public-data diff before publishing.
5. Run both application builds, unit/integration/browser checks, dependency scans, public-content checks and PostgreSQL/dbt verification. Record unexecuted environments explicitly.
6. Publish a reviewed Git commit, allow CI to finish, deploy the static site and smoke-test its actual repository subpath. Create the release tag and artifact links only for the verified commit.

## Go / no-go criteria

No-go: source reconciliation failure, unknown patient-level content, exposed credential, unauthorized write surface, broken principal workflow, invalid report link or materially incorrect method statement. A known limitation with a truthful user-facing boundary is different from a passing feature. Cosmetic issues may be deferred only when documented and nonblocking.

## Rollback

For a static-site regression, revert the offending changes with a new commit and rerun deployment. Preserve tags and history; do not force-push. Keep the prior reviewed snapshot and report hashes available. Verify the live site after rollback.

For a local database regression, stop application writes, preserve the failed database and logs, restore the verified pre-change backup to a separate path, run integrity/foreign-key/count checks, and start the app against the restored copy. Do not apply a reverse schema mutation blindly. Workflow notes created after the backup need explicit reconciliation before reopening writes. Recovery time and recovery point objectives have not been measured.

## Training and communication

Use the [training guide](training.md) before changing data or interpreting a chart. Release notes describe observable changes, migrations, verified checks and limits. There is no automated stakeholder notification or email delivery. Any future operational rollout requires named owners, clinical validation, support hours, incident escalation, access review and a separate deployment assessment.
