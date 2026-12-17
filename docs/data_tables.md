# Data Table Schemas

AutoFlow uses n8n Data Tables for persistent storage across
its automation workflows.

Create the following tables within the same n8n project as
the imported workflows.

Column names must match the schemas exactly.

n8n automatically creates the internal `id`, `createdAt`
and `updatedAt` columns. These do not need to be added manually.

## repair_jobs

Stores customer enquiries and repair job records.

| Column | Type |
| --- | --- |
| job_id | String |
| customer_name | String |
| customer_email | String |
| site | String |
| original_enquiry | String |
| vehicle_make | String |
| vehicle_model | String |
| vehicle_year | Number |
| damage_description | String |
| repair_request | String |
| request_type | String |
| preferred_appointment | String |
| status | String |
| missing_fields | String |
| invalid_fields | String |

Missing vehicle information may be stored as null.

The `missing_fields` and `invalid_fields` columns contain
serialised JSON arrays.

The `invalid_fields` column may also contain the
`ai_extraction_failed` flag when AI extraction fails
after retrying.

### Job Statuses

- needs_review
- pending_assessment
- quoted
- booked
- in_repair
- completed
- cancelled

### Permitted Status Transitions

| Current Status | Permitted Next Statuses |
| --- | --- |
| needs_review | pending_assessment, cancelled |
| pending_assessment | quoted, needs_review, cancelled |
| quoted | booked, cancelled |
| booked | in_repair, cancelled |
| in_repair | completed |
| completed | None |
| cancelled | None |

## job_status_history

Maintains a history of successful repair status transitions.

The automatically generated `createdAt` column records
when each status history entry was created.

| Column | Type |
| --- | --- |
| job_id | String |
| previous_status | String |
| new_status | String |
| staff_notes | String |

## customer_messages

Stores generated customer communication drafts and
standard acknowledgement drafts generated during AI failures.

| Column | Type |
| --- | --- |
| job_id | String |
| recipient_email | String |
| subject | String |
| message_type | String |
| body | String |
| review_status | String |

New messages are stored with a review status of
`pending_review`. Messages are not sent automatically.

## operational_reports

Stores timestamped operational report snapshots.

Each report contains an overall summary and separate
statistics for each workshop represented in the job records.

| Column | Type |
| --- | --- |
| generated_at | String |
| site | String |
| total_jobs | Number |
| needs_review | Number |
| pending_assessment | Number |
| quotes_awaiting_assessment | Number |
| quoted | Number |
| booked | Number |
| in_repair | Number |
| completed | Number |
| cancelled | Number |