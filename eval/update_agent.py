#!/usr/bin/env python3
"""Update the tencent_demo CA agent's system instruction from business_context.md.

Reads the current agent configuration, replaces the system_instruction with
the contents of business_context.md, and pushes the update via the CA API.

Usage:
    python3 eval/update_agent.py                  # update system instruction only
    python3 eval/update_agent.py --dry-run        # preview without applying
    python3 eval/update_agent.py --show-current   # print current system instruction
"""

import argparse
import os
import sys

from google.cloud import geminidataanalytics
from google.protobuf import field_mask_pb2

PROJECT = "lufeng-demo"
LOCATION = "global"
AGENT_ID = "agent_24cb3d6b-4eab-4b1c-9895-1a0b8fb9cd30"
AGENT_NAME = f"projects/{PROJECT}/locations/{LOCATION}/dataAgents/{AGENT_ID}"

BUSINESS_CONTEXT_PATH = os.path.join(
    os.path.dirname(__file__), "..", "business_context.md"
)


def get_agent(client):
    request = geminidataanalytics.GetDataAgentRequest(name=AGENT_NAME)
    return client.get_data_agent(request=request)


def show_current(client):
    agent = get_agent(client)
    si = agent.data_analytics_agent.published_context.system_instruction
    print(f"Agent: {agent.display_name} ({AGENT_ID})")
    print(f"System instruction length: {len(si)} chars")
    print("=" * 60)
    print(si)


def update_system_instruction(client, new_instruction, dry_run=False):
    agent = get_agent(client)
    old_si = agent.data_analytics_agent.published_context.system_instruction

    print(f"Agent: {agent.display_name} ({AGENT_ID})")
    print(f"Current instruction: {len(old_si)} chars")
    print(f"New instruction:     {len(new_instruction)} chars")

    if old_si == new_instruction:
        print("\nNo changes detected — system instruction is already up to date.")
        return

    if dry_run:
        print("\n[DRY RUN] Would update system instruction. Diff preview:")
        old_lines = old_si.splitlines()
        new_lines = new_instruction.splitlines()
        import difflib
        diff = list(difflib.unified_diff(
            old_lines, new_lines,
            fromfile="current", tofile="new",
            lineterm=""
        ))
        for line in diff[:80]:
            print(line)
        if len(diff) > 80:
            print(f"... ({len(diff) - 80} more diff lines)")
        return

    agent.data_analytics_agent.published_context.system_instruction = new_instruction

    update_mask = field_mask_pb2.FieldMask(
        paths=["data_analytics_agent.published_context.system_instruction"]
    )

    request = geminidataanalytics.UpdateDataAgentRequest(
        data_agent=agent,
        update_mask=update_mask,
    )

    try:
        response = client.update_data_agent_sync(request=request)
        print("\nSystem instruction updated successfully.")
        print(f"Updated at: {response.update_time}")
    except Exception as e:
        print(f"\nError updating agent: {e}")
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description="Update tencent_demo CA agent system instruction from business_context.md"
    )
    parser.add_argument(
        "--dry-run", action="store_true",
        help="Preview changes without applying"
    )
    parser.add_argument(
        "--show-current", action="store_true",
        help="Print current system instruction and exit"
    )
    parser.add_argument(
        "--context-file", default=BUSINESS_CONTEXT_PATH,
        help="Path to business context markdown file (default: business_context.md)"
    )
    args = parser.parse_args()

    client = geminidataanalytics.DataAgentServiceClient()

    if args.show_current:
        show_current(client)
        return

    context_path = os.path.abspath(args.context_file)
    if not os.path.exists(context_path):
        print(f"Error: {context_path} not found.")
        sys.exit(1)

    with open(context_path, "r") as f:
        new_instruction = f.read()

    print(f"Reading context from: {context_path}")
    update_system_instruction(client, new_instruction, dry_run=args.dry_run)


if __name__ == "__main__":
    main()
