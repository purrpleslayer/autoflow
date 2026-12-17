# AutoFlow

AI-powered workflow automation for multi-site automotive repair
businesses, focused on reducing repetitive administrative work.

## Features

### Customer Enquiry Processing
- Receive customer enquiries through a web form.
- Extract vehicle details, damage descriptions and repair requests using an LLM.
- Validate extracted data and identify missing information.
- Generate unique job IDs and store enquiry records.

### Job Tracking
- Maintain a centralised record of repair jobs across workshop locations.
- Validate and update job status transitions.
- Maintain a timestamped history of status changes and staff notes.

### Customer Communication
- Generate customer acknowledgement and follow-up drafts using an LLM.
- Request clarification when enquiry information is incomplete.
- Store generated messages for manual staff review.

### Operational Reporting
- Calculate operational metrics using a standalone Python REST API.
- Aggregate repair job statistics across workshop locations.
- Generate and store scheduled operational reports.
- Support on-demand report generation.

## Technologies

- **n8n** - Workflow automation
- **OpenAI API** - Data extraction and text generation.
- **JavaScript** - Data validation and workflow business logic.
- **Python** - Operational reporting and REST API.
- **n8n Data Tables** - Persistent data storage.
- **Docker Compose** - Container management.

## Architecture

AutoFlow consists of three independent n8n workflows and a
containerised Python reporting service.

| Workflow | Responsibility |
| --- | --- |
| Customer Enquiry Processing | Enquiry intake, extraction, validation, storage and response generation |
| Repair Job Tracking | Status transition validation, job updates and status history |
| Operational Reporting | Data aggregation, report generation and scheduled execution |


## Setup

### Prerequisites

- Git
- Docker Engine and Docker Compose
- OpenAI API key with available API credits


### 1. Clone the repository

```bash
git clone https://github.com/purrpleslayer/autoflow.git
cd autoflow
```

### 2. Start the services

```bash
docker compose up -d
docker compose ps
```

### 3. Access n8n

Open http://localhost:5678 and create a local n8n account.

### 4. Configure OpenAI credentials

Create an OpenAI credential in n8n using your own API key.

### 5. Create the data tables

Create the required data tables within your personal n8n project.

See [Data Table Schemas](docs/data_tables.md) for the required
table names, column names and data types.


### 6. Import the workflows

Import the JSON files from the `workflows/` directory using
the n8n workflow editor:

- `customer_enquiry.json`
- `job_tracking.json`
- `operational_reporting.json`

Select your OpenAI credential in each OpenAI Chat Model node.

Reselect the corresponding local data table in each Data Table
node, as table identifiers may differ between installations.

### 7. Execute the workflows

#### Customer Enquiry Processing

![Customer Enquiry Processing](docs/images/customer_enquiry.png)

Execute the workflow and submit a customer enquiry through
the generated form.

The workflow creates a repair job and stores a generated
customer response draft.

#### Repair Job Tracking

![Repair Job Tracking](docs/images/job_tracking.png)

Execute the workflow and provide an existing job ID, a new
status and optional staff notes.

Valid transitions update the repair job and create a status
history record.

#### Operational Reporting

![Operational Reporting](docs/images/operational_reporting.png)

Execute the workflow manually to generate a report.

Publish the workflow to enable automatic daily report generation.

Reports are scheduled for 8 AM in the Adelaide timezone.

## Stopping the Services

```bash
docker compose down
```

Workflow configurations, credentials and stored records persist
in the Docker volume.


## Limitations

- Designed as a locally hosted proof of concept.
- Customer communications are drafts and are not sent automatically.
- Reports represent snapshots of current operational activity.
- Production-level authentication and access controls are
  outside the current project scope.