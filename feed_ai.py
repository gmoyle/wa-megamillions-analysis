#!/usr/bin/env python3
# Generic client to send the RAG bundle to an AI system via REST.
# IMPORTANT: Do not hardcode secrets. Set AI_API_KEY in your environment.
# Usage:
#   export AI_API_KEY=$(security find-generic-password -s my_ai_key -w)
#   python feed_ai.py --endpoint https://api.example.com/v1/chat/completions
#                      --model gpt-5-labs --system-file lottery_ai_export/rag_bundle/system_prompt.txt
#                      --files lottery_ai_export/rag_bundle/context_summary.md \
#                              lottery_ai_export/anomalies.json \
#                              lottery_ai_export/frequencies.json \
#                              lottery_ai_export/temporal_yearly.json \
#                              lottery_ai_export/patterns_aggregate.json

import argparse
import os
import json
import base64
import mimetypes
import sys
import requests

DEFAULT_FILES = [
    "lottery_ai_export/rag_bundle/context_summary.md",
    "lottery_ai_export/rag_bundle/system_prompt.txt",
    "lottery_ai_export/anomalies.json",
    "lottery_ai_export/frequencies.json",
    "lottery_ai_export/temporal_yearly.json",
    "lottery_ai_export/temporal_monthly.json",
    "lottery_ai_export/temporal_dow.json",
    "lottery_ai_export/patterns_aggregate.json"
]


def encode_file(path):
    mime, _ = mimetypes.guess_type(path)
    with open(path, 'rb') as f:
        data = f.read()
    return {
        "name": os.path.basename(path),
        "mime": mime or "application/octet-stream",
        "content": base64.b64encode(data).decode('utf-8')
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--endpoint", required=True)
    parser.add_argument("--model", required=True)
    parser.add_argument("--system-file", required=True)
    parser.add_argument("--files", nargs="*", default=DEFAULT_FILES)
    parser.add_argument("--question", default="Analyze the data for unusual structures and propose verification steps.")
    args = parser.parse_args()

    api_key = os.environ.get("AI_API_KEY")
    if not api_key:
        print("It seems like your query includes a redacted secret that I can't access. Set AI_API_KEY in your environment.")
        sys.exit(1)

    system_prompt = open(args.system_file, 'r').read()

    attachments = [encode_file(p) for p in args.files if os.path.exists(p)]

    payload = {
        "model": args.model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": args.question}
        ],
        "attachments": attachments,
        "temperature": 0.2
    }

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    resp = requests.post(args.endpoint, headers=headers, data=json.dumps(payload))
    print("Status:", resp.status_code)
    try:
        print(resp.json())
    except Exception:
        print(resp.text)

if __name__ == "__main__":
    main()

