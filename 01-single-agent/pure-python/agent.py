"""01-single-agent, pure-python: the simplest agent, with no framework.

The model decides an eligibility case for the synthetic Westland program
(shared/data/policy-manual/). Our code runs the loop, the tools and the checks:
  - two tools: read_policy and check_income_limit
  - an allow-list (only those two can run) and a turn cap
  - the final answer must validate as a Determination; anything else
    becomes a Failure with a reason (fail loudly, never half an answer)

Run from this folder:
    uv run python agent.py          # case C001
    uv run python agent.py C003     # any case in shared/data/cases/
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
# 01-single-agent/pure-python/ to the repo root, so this works from any folder.
ENV_FILE = Path(__file__).resolve().parents[2] / ".env"
config = dotenv_values(ENV_FILE, interpolate=False)
API_KEY = config.get("OPENAI_API_KEY")
MODEL = config.get("OPENAI_MODEL")
if not API_KEY or not MODEL:
    sys.exit(f"Set OPENAI_API_KEY and OPENAI_MODEL in {ENV_FILE}")

client = OpenAI(api_key=API_KEY)

MAX_TURNS = 6  # model calls per case; a confused model can't loop forever
POLICY_DIR = DATA_DIR / "policy-manual"
CASES_DIR = DATA_DIR / "cases"


# --- tools: plain functions that return a string the model reads -------------
def read_policy() -> str:
    """The whole policy manual. It's short, so no search is needed (see 05-rag)."""
    return (POLICY_DIR / "policy.md").read_text(encoding="utf-8")


def check_income_limit(household_size: int, monthly_income: float) -> str:
    """Rule R3 done in code, not by the model: math is a job for code."""
    table = json.loads((POLICY_DIR / "income_limits.json").read_text(encoding="utf-8"))
    limits = table["limits_by_household_size"]
    largest = max(int(size) for size in limits)
    if household_size < 1:
        return json.dumps({"error": "household_size must be at least 1"})
    if household_size <= largest:
        limit = limits[str(household_size)]
    else:
        limit = limits[str(largest)] + (household_size - largest) * table["each_additional_person"]
    margin_pct = round(abs(monthly_income - limit) / limit * 100, 1)
    return json.dumps(
        {
            "rule": table["rule"],
            "limit": limit,
            "within_limit": monthly_income <= limit,
            "within_review_band": margin_pct <= table["review_band_pct"],
        }
    )


# The allow-list: only functions named here can ever run.
TOOLS = {"read_policy": read_policy, "check_income_limit": check_income_limit}

TOOL_SCHEMAS = [
    {
        "type": "function",
        "name": "read_policy",
        "description": "Read the program's policy manual (rules R1-R6). Read it before deciding.",
        "strict": True,
        "parameters": {"type": "object", "properties": {}, "required": [], "additionalProperties": False},
    },
    {
        "type": "function",
        "name": "check_income_limit",
        "description": (
            "Apply rule R3: compare monthly income with the limit for the household size. "
            "Always use this instead of doing the math yourself. "
            "Do not call it when income is not reported."
        ),
        "strict": True,
        "parameters": {
            "type": "object",
            "properties": {
                "household_size": {"type": "integer"},
                "monthly_income": {"type": "number"},
            },
            "required": ["household_size", "monthly_income"],
            "additionalProperties": False,
        },
    },
]

# The output contract goes into the prompt as a JSON schema; Pydantic checks it.
INSTRUCTIONS = f"""You decide eligibility cases for the Westland Household \
Assistance Program. Use only the policy manual (read it with read_policy) and \
the case you are given. Use check_income_limit for any income comparison.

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
