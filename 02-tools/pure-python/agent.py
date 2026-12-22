"""02-tools, pure-python: an agent with two tools, with no framework.

The model decides a Utah SNAP application (synthetic case, real FY2025-FY2027
standards; shared/data/). Our code runs the loop, the tools and the checks:
  - two tools: read_policy and get_standards
  - an allow-list (only those two can run) and a turn cap
  - the final answer must validate as a Determination; anything else
    becomes a Failure with a reason (fail loudly, never half an answer)

Run from this folder:
    uv run python agent.py          # case C001
    uv run python agent.py C005     # any case in shared/data/cases/
"""

import json
import sys
from pathlib import Path

from dotenv import dotenv_values
from openai import OpenAI
from pydantic import ValidationError

from agent_shared import DATA_DIR
from agent_shared.contracts import ApplicantCase, Determination, Failure

sys.stdout.reconfigure(encoding="utf-8")  # so emoji don't crash the Windows console

# --- settings ---------------------------------------------------------------
# One .env at the repo root, shared by every exercise. parents[2] climbs from
# 02-tools/pure-python/ to the repo root, so this works from any folder.
ENV_FILE = Path(__file__).resolve().parents[2] / ".env"
config = dotenv_values(ENV_FILE, interpolate=False)
API_KEY = config.get("OPENAI_API_KEY")
MODEL = config.get("OPENAI_MODEL")
if not API_KEY or not MODEL:
    sys.exit(f"Set OPENAI_API_KEY and OPENAI_MODEL in {ENV_FILE}")

MAX_TURNS = 8  # model calls per case; a confused model can't loop forever
TIMEOUT_SECONDS = 60  # per attempt; the SDK default is 10 minutes

client = OpenAI(api_key=API_KEY, timeout=TIMEOUT_SECONDS)

POLICY_DIR = DATA_DIR / "policy-manual"
CASES_DIR = DATA_DIR / "cases"


# --- tools: plain functions that return a string the model reads -------------
def read_policy() -> str:
    """The whole policy manual. It fits in the prompt, so no search (see 05-rag)."""
    return (POLICY_DIR / "snap-policy-manual.md").read_text(encoding="utf-8")


def get_standards(fiscal_year: int) -> str:
    """The income limits, deductions and allotments for one fiscal year."""
    path = POLICY_DIR / "standards" / f"fy{fiscal_year}.json"
    if not path.is_file():
        return json.dumps({"error": f"no standards for FY{fiscal_year}", "available": [2025, 2026, 2027]})
    return path.read_text(encoding="utf-8")


# The allow-list: only functions named here can ever run.
TOOLS = {"read_policy": read_policy, "get_standards": get_standards}

TOOL_SCHEMAS = [
    {
        "type": "function",
        "name": "read_policy",
        "description": "Read the SNAP policy manual (sections SNAP-100 to SNAP-900). Read it before deciding.",
        "strict": True,
        "parameters": {"type": "object", "properties": {}, "required": [], "additionalProperties": False},
    },
    {
        "type": "function",
        "name": "get_standards",
        "description": (
            "Get the SNAP standards (income limits, deductions, allotments, asset limits, "
            "Utah utility allowances) for one federal fiscal year. The fiscal year starts "
            "October 1, so an application dated 2026-11-09 uses FY2027."
        ),
        "strict": True,
        "parameters": {
            "type": "object",
            "properties": {"fiscal_year": {"type": "integer"}},
            "required": ["fiscal_year"],
            "additionalProperties": False,
        },
    },
]

# The output contract goes into the prompt as a JSON schema; Pydantic checks it.
INSTRUCTIONS = f"""You decide Utah SNAP applications. Use only the policy \
manual (read_policy), the standards for the case's fiscal year (get_standards) \
and the case you are given. Follow the manual's sections in order and cite them.

When you are done, reply with only a JSON object matching this schema:
{json.dumps(Determination.model_json_schema())}"""


# --- the agent loop -----------------------------------------------------------
def run_agent(case: ApplicantCase) -> Determination | Failure:
    input_items = [
        {"role": "system", "content": INSTRUCTIONS},
        {"role": "user", "content": f"Decide this case:\n{case.model_dump_json()}"},
    ]

    for turn in range(1, MAX_TURNS + 1):
        response = client.responses.create(
            model=MODEL,
            input=input_items,
            tools=TOOL_SCHEMAS,
            text={"format": {"type": "json_object"}},  # final answer must be JSON
        )
        calls = [item for item in response.output if item.type == "function_call"]

        if not calls:
            # The model has answered: validate it against the contract.
            try:
                result = Determination.model_validate_json(response.output_text)
            except ValidationError as e:
                problems = "; ".join(f"{'.'.join(map(str, err['loc']))}: {err['msg']}" for err in e.errors())
                return Failure(reason=f"answer did not match Determination - {problems}")
            # Escalate in code too, rather than trusting the model to do it.
            if result.decision == "pending" or result.confidence < 0.7:
                result.needs_human_review = True
            return result

        input_items.extend(response.output)
        for call in calls:
            if call.name not in TOOLS:
                print(f"  [turn {turn}] blocked {call.name}", file=sys.stderr)
                output = json.dumps({"error": f"tool {call.name} is not allowed"})
            else:
                args = json.loads(call.arguments)
                print(f"  [turn {turn}] {call.name}({args})", file=sys.stderr)
                output = TOOLS[call.name](**args)
            input_items.append(
                {"type": "function_call_output", "call_id": call.call_id, "output": output}
            )

    return Failure(reason=f"no answer within {MAX_TURNS} turns")


if __name__ == "__main__":
    case_id = sys.argv[1] if len(sys.argv) > 1 else "C001"
    case_file = CASES_DIR / f"{case_id}.json"
    if not case_file.is_file():
        sys.exit(f"No case file {case_file}")
    case = ApplicantCase.model_validate_json(case_file.read_text(encoding="utf-8"))
    print(run_agent(case).model_dump_json(indent=2))
