# Creating a Conversational Analytics Agent

This guide explains how to create a [Conversational Analytics](https://cloud.google.com/gemini/data-agents/conversational-analytics-api/build-agent-sdk) agent using `create_agent.py`. The script reads agent configuration from a YAML file, creates the agent via the CA Python SDK, and writes the resulting agent ID back to the config.

## Prerequisites

- A Google Cloud project with the Conversational Analytics API enabled
- Authentication configured (`gcloud auth application-default login`)
- Python dependencies installed:

```bash
pip install google-cloud-geminidataanalytics pyyaml
```

- BigQuery tables already created in the target project

## Config File

All agent configuration is defined in `agent_config.yaml`:

```yaml
# Google Cloud project and location
project: lufeng-demo
location: global

# Agent metadata
display_name: my_agent
description: Description of the agent.

# Agent ID — leave empty, auto-populated after creation
agent_id:

# System instruction file (business context / domain knowledge)
instruction_file: business_context.md

# BigQuery data sources (project_id inherited from top-level 'project')
datasources:
  - dataset_id: my_dataset
    table_id: table_a
  - dataset_id: my_dataset
    table_id: table_b
  - dataset_id: another_dataset
    table_id: table_c

# Verified queries file (optional, golden queries in markdown format)
verified_queries_file: golden_query_refined.md
```

### Config Fields

| Field | Required | Description |
|---|---|---|
| `project` | Yes | Google Cloud project ID. Also used as `project_id` for all BigQuery data sources. |
| `location` | No | API location. Defaults to `global`. |
| `display_name` | Yes | Human-readable agent name. |
| `description` | No | Agent description. |
| `agent_id` | No | Leave empty. The script writes the agent ID here after creation. |
| `instruction_file` | No | Path to a markdown file containing the system instruction (business context, domain rules, SQL conventions). Loaded as the agent's `system_instruction`. |
| `datasources` | Yes | List of BigQuery tables the agent can query. Each entry needs `dataset_id` and `table_id`. |
| `verified_queries_file` | No | Path to a markdown file containing golden/verified queries. Parsed and loaded as the agent's `example_queries`. |

## Preparing the Instruction File

The instruction file (`business_context.md`) contains domain knowledge that guides the agent's SQL generation. This typically includes:

- Metrics definitions (DAU, MAU, retention, ARPPU, etc.)
- Table relationships and join patterns
- Column semantics and naming conventions
- Segmentation rules (e.g., platform classification logic)
- Data quality caveats and edge cases

The entire file content is loaded verbatim as the agent's system instruction.

## Preparing Verified Queries

The verified queries file (`golden_query_refined.md`) provides example question-SQL pairs that the agent uses as reference. The expected markdown format:

```markdown
## Q1: Short Title

**Question:** What is the daily active user count by platform?

\```sql
SELECT platform, COUNT(DISTINCT user_id) AS dau
FROM `project.dataset.table`
WHERE date = CURRENT_DATE() - 1
GROUP BY platform
\```

---

## Q2: Another Query

**Question:** What is the monthly revenue?

\```sql
SELECT FORMAT_DATE('%Y-%m', date) AS month, SUM(revenue) AS total
FROM `project.dataset.table`
GROUP BY month
\```
```

Each `## ` section must contain:
- A `**Question:**` line with the natural language question
- A `` ```sql `` code block with the corresponding BigQuery SQL

## Usage

### Preview (dry run)

Review the parsed configuration without creating the agent:

```bash
python3 create_agent.py --dry-run
```

### Create the agent

```bash
python3 create_agent.py
```

On success, the script prints the agent ID and resource name, and writes the agent ID back to `agent_config.yaml`:

```
Creating agent...
Agent created successfully!
  Name:       my_agent
  Agent ID:   gda-xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
  Resource:   projects/my-project/locations/global/dataAgents/gda-xxx...
  Created at: 2026-04-29 03:27:00.417112+00:00

Agent ID written back to agent_config.yaml
```

### Use a custom config file

```bash
python3 create_agent.py --config path/to/my_config.yaml
```

### Re-running after creation

If `agent_id` is already set in the config, the script will prompt for confirmation before creating a new agent. To create a fresh agent, either clear the `agent_id` field or confirm at the prompt.

## Testing the Agent

Once the agent is created, you can test it directly in the BigQuery UI — deploying the web app is not required.

1. Open the [BigQuery console](https://console.cloud.google.com/bigquery)
2. Navigate to **Conversational Analytics** in the left panel
3. Select your agent from the list
4. Ask natural-language questions and review the generated SQL and results

This is the quickest way to verify the agent works correctly before investing in a custom web app or evaluation pipeline.

## Updating an Existing Agent

To update the system instruction of an existing agent (without recreating it):

```bash
python3 eval/update_agent.py                  # apply changes
python3 eval/update_agent.py --dry-run        # preview diff
python3 eval/update_agent.py --show-current   # print current instruction
```

This reads `business_context.md` and pushes it to the agent specified in `eval/update_agent.py`.

## Running the Evaluation

The evaluation pipeline submits 30 benchmark questions to the agent, compares the SQL output against expected results, and generates an HTML report.

**Important:** The agent ID is hardcoded in the evaluation scripts. Before running, update the `AGENT_ID` variable in the following files to match your agent:

- `eval/run_eval.py` — `DATA_AGENT_ID`
- `eval/update_agent.py` — `AGENT_ID`

```bash
# Run the full evaluation (30 questions, takes ~20-40 minutes)
python3 eval/run_eval.py

# Re-run specific questions only (merges into existing eval_results.json)
python3 eval/run_eval.py --questions 5,18,23

# Generate the HTML report from evaluation results
python3 eval/generate_report.py

# Deploy the report to Cloud Run
bash eval/deploy.sh
```
