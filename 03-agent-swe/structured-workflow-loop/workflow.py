"""Validate one model-generated plan with at most three corrective retries."""

import argparse
import json
import subprocess
from collections.abc import Callable
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, ValidationError

Text = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=240)
]
MAX_RETRIES = 3


class Plan(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    summary: Text
    steps: list[Text] = Field(min_length=1, max_length=5)
    needs_review: bool


def run(task: str, generate: Callable[[str], str]) -> Plan:
    prompt = (
        f"Plan this task: {task}\nReturn only JSON matching this schema:\n"
        + json.dumps(Plan.model_json_schema())
    )
    correction = ""
    for _ in range(MAX_RETRIES + 1):
        reply = generate(prompt + correction)
        try:
            return Plan.model_validate_json(reply)
        except ValidationError as error:
            # Don't feed previous model text or arbitrary field names back into the prompt.
            fields = Plan.model_fields
            issues = set()
            for item in error.errors(include_input=False):
                loc = item["loc"]
                key = loc[0] if loc and loc[0] in fields else "response"
                issues.add(f"{key}: {item['type']}")
            correction = "\nCorrect these errors: " + ", ".join(sorted(issues))
    raise ValueError(f"No valid plan after {MAX_RETRIES + 1} attempts{correction}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", nargs="?", default="Check email routing")
    parser.add_argument("--command", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    if args.command is None:
        print("Offline demo: two fixture replies", flush=True)
        replies = iter(
            [
                "{}",
                '{"summary":"Review DNS","steps":["Inspect MX"],"needs_review":true}',
            ]
        )

        def generate(prompt: str) -> str:
            return next(replies)
    elif not args.command:
        parser.error("Supply a model command after --command")
    else:

        def generate(prompt: str) -> str:
            return subprocess.run(
                args.command,
                input=prompt,
                encoding="utf-8",
                stdout=subprocess.PIPE,
                timeout=60,
                check=True,
            ).stdout

    print(run(args.task, generate).model_dump_json(indent=2))
