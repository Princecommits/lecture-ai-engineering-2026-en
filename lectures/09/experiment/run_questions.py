#!/usr/bin/env python3
"""Run the stored Lec 9 questions against open-quri's local streaming API."""

import argparse
import json
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path
from typing import Any


def ask(base_url: str, question: str) -> dict[str, Any]:
    payload = json.dumps(
        {"message": question, "request_token": str(uuid.uuid4())}
    ).encode("utf-8")
    request = urllib.request.Request(
        f"{base_url.rstrip('/')}/v1/chat",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    result: dict[str, Any] = {
        "answer": "",
        "citations": [],
        "tool_calls": [],
        "tool_outputs": [],
        "errors": [],
        "completed": False,
    }
    received_done = False

    with urllib.request.urlopen(request, timeout=300) as response:
        for raw_line in response:
            line = raw_line.decode("utf-8").strip()
            if not line.startswith("data: "):
                continue
            data = line[6:]
            if data == "[DONE]":
                received_done = True
                continue
            event = json.loads(data)
            match event.get("type"):
                case "text-delta":
                    result["answer"] += event.get("delta", "")
                case "source-document":
                    result["citations"].append(
                        {
                            "title": event.get("title"),
                            "excerpt": event.get("excerpt"),
                            "page_number": event.get("pageNumber"),
                        }
                    )
                case "tool-input-available":
                    result["tool_calls"].append(
                        {
                            "tool": event.get("toolName"),
                            "input": event.get("input"),
                        }
                    )
                case "tool-output-available":
                    result["tool_outputs"].append(event.get("output"))
                case "error":
                    result["errors"].append(
                        {
                            "code": event.get("errorCode"),
                            "message": event.get("errorText"),
                        }
                    )
    result["completed"] = received_done and not result["errors"]
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--questions", type=Path, default=Path(__file__).with_name("questions.json"))
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--base-url", default="http://127.0.0.1:8001")
    parser.add_argument("--delay-seconds", type=float, default=30)
    parser.add_argument("--retry-delay-seconds", type=float, default=65)
    parser.add_argument("--ids", nargs="*", help="Run only these question IDs")
    args = parser.parse_args()

    questions = json.loads(args.questions.read_text(encoding="utf-8"))
    if args.ids is not None:
        selected_ids = set(args.ids)
        questions = [question for question in questions if question["id"] in selected_ids]
        missing_ids = selected_ids - {question["id"] for question in questions}
        if missing_ids:
            parser.error(f"Unknown question IDs: {', '.join(sorted(missing_ids))}")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    completed_ids: set[str] = set()
    if args.output.exists():
        for line in args.output.read_text(encoding="utf-8").splitlines():
            record = json.loads(line)
            if record.get("completed"):
                completed_ids.add(record["id"])

    with args.output.open("a", encoding="utf-8") as output:
        for index, question in enumerate(questions):
            if question["id"] in completed_ids:
                continue
            for attempt in range(1, 3):
                if attempt > 1:
                    print(
                        f"{question['id']}: waiting {args.retry_delay_seconds:g}s before retry",
                        flush=True,
                    )
                    time.sleep(args.retry_delay_seconds)
                try:
                    result = ask(args.base_url, question["question"])
                except urllib.error.HTTPError as error:
                    result = {
                        "answer": "",
                        "citations": [],
                        "tool_calls": [],
                        "tool_outputs": [],
                        "errors": [
                            {
                                "status": error.code,
                                "message": error.read().decode("utf-8", errors="replace"),
                            }
                        ],
                        "completed": False,
                    }
                except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as error:
                    result = {
                        "answer": "",
                        "citations": [],
                        "tool_calls": [],
                        "tool_outputs": [],
                        "errors": [{"message": str(error)}],
                        "completed": False,
                    }

                record = {
                    "id": question["id"],
                    "question": question["question"],
                    "attempt": attempt,
                    **result,
                }
                output.write(json.dumps(record, ensure_ascii=False) + "\n")
                output.flush()
                print(
                    f"{question['id']}: completed={result['completed']} "
                    f"citations={len(result['citations'])} errors={len(result['errors'])}",
                    flush=True,
                )
                if result["completed"]:
                    completed_ids.add(question["id"])
                    break
            if question["id"] not in completed_ids:
                print(f"{question['id']}: failed after two attempts", flush=True)
            if index < len(questions) - 1:
                time.sleep(args.delay_seconds)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
