# Old Server Setup (Firebase Realtime DB)

> Date: 2026-02-15
> Source: Infrastructure setup task
> Type: decision-record
> Status: ARCHIVED (superseded by migration plan, see ../../../wings/infrastructure/2026-03-25_migration-plan.md)

## Key Content

Initial Firebase Realtime Database setup for MVP launch. Chose Firebase for:
- Zero ops overhead (managed service)
- Built-in real-time sync
- Easy authentication
- Fast time to market

Configuration: Multi-region replication, Firebase Security Rules for auth, backup enabled.

**Costs:** $8k/month at peak usage (Feb 2026).

## Why Archived

This decision has been superseded by the migration to PostgreSQL + Redis. Firebase served us well for MVP, but cost and schema flexibility requirements drove the shift. Keeping this note for historical reference — it documents why we started with Firebase and when cost became a problem.

See the current infrastructure note: [migration-plan](../../../wings/infrastructure/2026-03-25_migration-plan.md).

## References

- Original Firebase setup: docs/firebase-config-2025.json (kept in private archive)
- Cost breakdown: spreadsheets/firebase-costs-historical.xlsx
