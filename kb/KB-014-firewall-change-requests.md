---
id: KB-014
title: Firewall change requests
audience: it
owner: IT Service Desk
last_updated: 2026-10-26
---

## Who can request a change

Any member of IT can raise a request. The request must name a service owner, who confirms the change is needed. Requests from outside IT must be raised through the Service Desk.

## What to include

1. Source and destination (IP address or server name).
2. Port and protocol (for example TCP 443).
3. The business reason.
4. The service owner's name.
5. Start date, and an end date if the access is temporary.

## Approval

| Type of change | Approval needed |
|---|---|
| Standard (for example, a known port between internal servers) | Network Team Leader |
| Normal (any new access to or from the internet) | Change Advisory Board (CAB) |
| Emergency (active security incident) | IT Manager, reviewed by CAB afterwards |

Rules that allow "any" source, destination or port are not approved unless the IT Security Manager signs off.

## Implementation

Changes are made during the Sunday 2am to 6am window, unless they are emergency changes. The Network Team applies the rule to the test environment first where possible, then production, and records the rule id in the change request.

## Testing and review

1. The requester confirms the connection works after the change.
2. The Network Team checks the firewall logs for blocked or unexpected traffic.
3. Temporary rules are removed on their end date. All rules are reviewed every 6 months, and rules with no owner or no recent traffic are flagged for removal.

## Rolling back

If the change causes a problem, the Network Team removes the rule and reports it on the change request.