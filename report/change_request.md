# Change Request – Storm-Day Complaint Reporting

**Project:** CivicPulse – VUVL Service Analytics  
**Requested by:** Client update shown in the internship portal  
**Status:** Proposed – requires client/regulatory clarification before implementation

## 1. Request summary

The client reported that the regulator has instructed that, from January, complaints occurring during declared storm days must be reported separately and must not be counted against the applicable service standard.

The exact effective year, declaration process, affected geography/time window, and standard-calculation treatment are not yet specified in the available request text. These details must be confirmed before changing KPI logic.

## 2. Proposed scope

- Identify complaints that fall within an officially declared storm event.
- Retain the complaints in operational volume and backlog reporting unless the client directs otherwise.
- Report storm-day complaints separately from standard-eligible complaints.
- Exclude only confirmed storm-day cases from the applicable service-standard denominator, in accordance with the regulator's confirmed rule.
- Preserve an audit trail linking each exception to its declaration/event record.
- Keep pre-effective-date historical reporting unchanged unless the client explicitly requests restatement.

## 3. Required client decisions and data

Confirm:
1. Effective date, including year and timezone.
2. Authorized storm declaration source and approval authority.
3. Whether declarations apply by subdivision, feeder, district, or another geography.
4. Start/end timestamps and whether boundary times are inclusive.
5. Whether the rule applies to all complaint categories or specified categories only.
6. Whether only complaints logged during the declared period are exempt, or complaints whose restoration overlaps the event are also covered.
7. Whether storm-day complaints remain in operational backlog and volume KPIs (recommended: yes, shown separately).
8. Required reporting format and audit evidence.

Required source fields or reference data may include:
- `storm_event_id`
- `declaration_reference`
- `declared_by` / approval authority
- `affected_geography`
- `event_start_at`
- `event_end_at`
- `effective_from`
- complaint-to-event match result
- `storm_day_exception_reason`
- `standard_eligible` or equivalent derived flag

Do not add or populate these fields with inferred values. Use an approved declaration register or client-provided source.

## 4. Proposed reporting logic

Maintain separate measures:
- Total complaints received.
- Storm-day complaints.
- Non-storm complaints eligible for standard assessment.
- Standard-eligible complaints meeting the applicable target.
- Standard-eligible complaints missing required classification/target data.

Storm-day records should remain visible in operational workload reporting and be clearly identified as excluded from the standard assessment only when a valid declaration match exists.

## 5. Impact, effort and risk

| Area | Expected impact |
|---|---|
| Data ingestion | Add or join an approved storm declaration source; validate dates and geography. |
| Data model | Add event linkage and an auditable exception/standard-eligibility field. |
| Metrics | Separate storm-day volume from standard denominator and on-time calculations. |
| Dashboard | Add storm-day filter/KPI and clearly label standard-eligible population. |
| Findings/reporting | Explain the rule, effective date and excluded denominator. |
| Testing | Cover event boundaries, overlapping declarations, missing geography, category scope and historical dates. |

**Effort estimate:** Not yet estimable reliably. A sizing estimate requires the source declaration format, scope, and effective-date decision.

**Key risks:** Incorrectly excluding records without an official declaration; applying the wrong effective date; mismatching event geography/time; double-counting overlapping events; and reducing the standard denominator without a transparent audit trail.

## 6. Acceptance criteria

- Every exception is traceable to an approved declaration/event reference.
- Records outside declared event windows remain standard-eligible, subject to other approved rules.
- Event boundary handling is tested and documented.
- Operational complaint volume/backlog remains visible, with storm-day records separately identified.
- Standard denominator and numerator exclude only confirmed in-scope storm-day records.
- Dashboard and report labels explain the separate treatment.
- Historical periods are not silently restated.
- Client signs off on effective date, scope and interpretation.

## 7. Current implementation decision

**Do not change production/analytical KPI logic yet.** The existing dataset does not establish storm-day declaration status. Record this as a pending change request and implement only after the client supplies the declaration source and confirms the decisions above.
