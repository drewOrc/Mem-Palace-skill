# Database Migration Plan (Firebase → PostgreSQL)

> Date: 2026-03-25
> Source: Infrastructure team planning
> Type: decision-record

## Key Content

Plan to migrate from Firebase Realtime Database to PostgreSQL + Redis. Motivation: cost (Firebase $8k/month → Postgres $2k + ops), schema flexibility, and offline support (Firebase has limits).

**Timeline:**
- Week 1-2: Set up PostgreSQL cluster on AWS RDS, load test with production schema
- Week 3: Implement dual-write pattern (new queries hit Postgres, fallback to Firebase)
- Week 4-5: Data validation and backfill
- Week 6: Cutover, monitor

**Risk Mitigation:**
- Blue-green deployment (two DB versions running in parallel for 1 week)
- Rollback plan: revert writes to Firebase if Postgres shows data corruption
- Load testing: 10x production traffic on new stack

**Dependencies:**
- Q2 budget approval (currently pending, expected late April)
- Offline mode support design (blocks on user-research findings about offline demand)

## Connection to Current Work

This migration unblocks offline mode requirement identified in user research ([survey-results](../user-research/2026-04-05_survey-results.md) shows 68% offline demand). Also reduces API latency by avoiding Firebase's network roundtrips. Currently paused pending budget approval.

## References

- Infrastructure RFC: docs/rfc/migration-firebase-postgres.md
- Load test results: results/load_test_2026-03-20.txt
- Cost analysis: spreadsheets/migration-costs-2026.xlsx
