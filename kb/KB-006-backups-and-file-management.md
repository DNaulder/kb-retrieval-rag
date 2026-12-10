---
id: KB-006
title: Backups and File recovery
audience: it
owner: IT Service Desk
last_updated: 2026-10-16
---

## what is backed up

Our backups are separated into 3 Tiers (tier 1 being the most critical)

Tier 1
Database 1
Database 2

Tier 2
File Share
Email

Tier 3
Dev Server

## Schedule

| Tier | Frequency | Retention |
|---|---|---|
| 1 | Continuous transaction logs; daily incremental; weekly full | 30 days of logs; yearly full backups |
| 2 | 4-hourly snapshots; daily incremental; weekly full | 30 days incremental; yearly full |
| 3 | Daily incremental; weekly full | 7 days incremental; 3 months full |

## Restoring a file

To restore a file open the backup tool. Select the recovery point.
Select whether to replace the existing file or restore a copy.
Verify that the file has been restored.
