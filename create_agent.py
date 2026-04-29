#!/usr/bin/env python3
"""Create a Conversational Analytics agent from a YAML config file.

Reads agent configuration (data sources, system instruction, verified queries)
from a YAML config, creates the agent via the CA API, and writes the resulting
agent ID back to the config file.

Usage:
    python3 create_agent.py                          # use default agent_config.yaml
    python3 create_agent.py --config my_config.yaml  # use custom config
    python3 create_agent.py --dry-run                # preview without creating
"""

import argparse
import os
import re
import sys

import yaml
from google.cloud import geminidataanalytics


def load_config(config_path):
    with open(config_path, "r") as f:
        return yaml.safe_load(f)


def load_instruction(config, config_dir):
    instruction_file = config.get("instruction_file")
    if not instruction_file:
        return ""
    path = os.path.join(config_dir, instruction_file)
    if not os.path.exists(path):
        print(f"Error: instruction file not found: {path}")
        sys.exit(1)
    with open(path, "r") as f:
        return f.read()


def parse_verified_queries(config, config_dir):
    queries_file = config.get("verified_queries_file")
    if not queries_file:
        return []
    path = os.path.join(config_dir, queries_file)
    if not os.path.exists(path):
        print(f"Warning: verified queries file not found: {path}, skipping.")
        return []

    with open(path, "r") as f:
        content = f.read()

    sections = re.split(r"^## ", content, flags=re.MULTILINE)[1:]
    queries = []
    for section in sections:
        q_match = re.search(r"\*\*Question:\*\*\s*(.+?)(?:\n\n|\n```)", section, re.DOTALL)
        sql_match = re.search(r"```sql\n(.+?)```", section, re.DOTALL)
        if q_match and sql_match:
            question = q_match.group(1).strip()
            sql = sql_match.group(1).strip()
            queries.append({"question": question, "sql": sql})

    return queries


def build_agent(config, instruction, verified_queries):
    project_id = config["project"]
    table_refs = []
    for ds in config.get("datasources", []):
        table_refs.append(
            geminidataanalytics.BigQueryTableReference(
                project_id=project_id,
                dataset_id=ds["dataset_id"],
                table_id=ds["table_id"],
            )
        )

    example_queries = []
    for vq in verified_queries:
        example_queries.append(
            geminidataanalytics.ExampleQuery(
                natural_language_question=vq["question"],
                sql_query=vq["sql"],
            )
        )

    context = geminidataanalytics.Context(
        system_instruction=instruction,
        datasource_references=geminidataanalytics.DatasourceReferences(
            bq=geminidataanalytics.BigQueryTableReferences(
                table_references=table_refs,
            )
        ),
        example_queries=example_queries,
    )

    agent = geminidataanalytics.DataAgent(
        display_name=config.get("display_name", ""),
        description=config.get("description", ""),
        data_analytics_agent=geminidataanalytics.DataAnalyticsAgent(
            published_context=context,
        ),
    )
    return agent


def write_agent_id_to_config(config_path, agent_id):
    with open(config_path, "r") as f:
        content = f.read()

    content = re.sub(
        r"^(agent_id:).*$",
        f"\\1 {agent_id}",
        content,
        count=1,
        flags=re.MULTILINE,
    )

    with open(config_path, "w") as f:
        f.write(content)


def main():
    parser = argparse.ArgumentParser(
        description="Create a Conversational Analytics agent from config"
    )
    parser.add_argument(
        "--config",
        default=os.path.join(os.path.dirname(__file__), "agent_config.yaml"),
        help="Path to YAML config file (default: agent_config.yaml)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview agent configuration without creating",
    )
    args = parser.parse_args()

    config_path = os.path.abspath(args.config)
    if not os.path.exists(config_path):
        print(f"Error: config file not found: {config_path}")
        sys.exit(1)

    config = load_config(config_path)
    config_dir = os.path.dirname(config_path)

    project = config["project"]
    location = config.get("location", "global")
    parent = f"projects/{project}/locations/{location}"

    print(f"Config:       {config_path}")
    print(f"Project:      {project}")
    print(f"Location:     {location}")
    print(f"Display name: {config.get('display_name', '')}")

    instruction = load_instruction(config, config_dir)
    print(f"Instruction:  {len(instruction)} chars")

    verified_queries = parse_verified_queries(config, config_dir)
    print(f"Verified queries: {len(verified_queries)}")

    datasources = config.get("datasources", [])
    print(f"Data sources: {len(datasources)} tables")
    for ds in datasources:
        print(f"  - {project}.{ds['dataset_id']}.{ds['table_id']}")

    if verified_queries:
        print("\nVerified queries:")
        for i, vq in enumerate(verified_queries, 1):
            q_preview = vq["question"][:80]
            print(f"  Q{i}: {q_preview}{'...' if len(vq['question']) > 80 else ''}")

    if args.dry_run:
        print("\n[DRY RUN] Agent would be created with the above configuration.")
        return

    if config.get("agent_id"):
        print(f"\nWarning: agent_id already set to '{config['agent_id']}' in config.")
        resp = input("Create a new agent anyway? [y/N] ")
        if resp.lower() != "y":
            print("Aborted.")
            return

    agent = build_agent(config, instruction, verified_queries)
    client = geminidataanalytics.DataAgentServiceClient()

    print("\nCreating agent...")
    try:
        created = client.create_data_agent_sync(
            parent=parent,
            data_agent=agent,
        )
    except Exception as e:
        print(f"Error creating agent: {e}")
        sys.exit(1)

    agent_id = created.name.split("/")[-1]
    print(f"Agent created successfully!")
    print(f"  Name:       {created.display_name}")
    print(f"  Agent ID:   {agent_id}")
    print(f"  Resource:   {created.name}")
    print(f"  Created at: {created.create_time}")

    write_agent_id_to_config(config_path, agent_id)
    print(f"\nAgent ID written back to {config_path}")


if __name__ == "__main__":
    main()
