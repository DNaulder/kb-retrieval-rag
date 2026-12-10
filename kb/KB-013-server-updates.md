---
id: KB-013
title: Server Updates
audience: it
owner: IT Service Desk
last_updated: 2026-10-26
---

## Scope

All Windows and Linux servers in the production, pre-production and test environments, including virtual machines and database servers.

## Update schedule

| Environment | Patched | Window |
|---|---|---|
| Test | First Tuesday after patch release | Business hours |
| Pre-production | One week after test | Wednesday 6pm to 9pm |
| Production | One week after pre-production | Sunday 2am to 6am |

## Before updating

1. Check that the latest backup completed successfully (see the Backups article).
2. Raise a change request and get approval from the Change Advisory Board (CAB).
3. Notify service owners at least 3 working days before the production window.

## Emergency patches

Security updates rated critical may be applied outside the schedule. These need approval from the IT Manager, and the same checks apply.

## After updating

1. Confirm the server restarted and all services are running.
2. Check monitoring for errors for 30 minutes.
3. Close the change request with the result.

## Rolling back

If a server fails verification, restore from the pre-update snapshot or backup and report the failure to the Service Desk Team Leader.