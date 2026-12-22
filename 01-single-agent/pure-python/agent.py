"""01-single-agent, pure-python: one chat call. No tools, no loop.

Everything the model needs goes into the prompt: the SNAP policy manual, the
standards for FY2025-FY2027, and one case. The model answers once, and our
code checks the answer against the Determination contract.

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

# --- settings: one .env at the repo root, shared by every exercise ------------
ENV_FILE = Path(__file__).resolve().parents[2] / ".env"
config = dotenv_values(ENV_FILE, interpolate=False)
API_KEY = config.get("OPENAI_API_KEY")
MODEL = config.get("OPENAI_MODEL")
if not API_KEY or not MODEL:
    sys.exit(f"Set OPENAI_API_KEY and OPENAI_MODEL in {ENV_FILE}")

TIMEOUT_SECONDS = 60  # per attempt; the SDK default is 10 minutes

client = OpenAI(api_key=API_KEY, timeout=TIMEOUT_SECONDS)
POLICY_DIR = DATA_DIR / "policy-manual"

# --- the prompt: instructions, the manual and every year's standards ----------
# With no tools, the model can only use what we put here. The manual and all
# three standards files are small enough to send in full every time.
manual = (POLICY_DIR / "snap-policy-manual.md").read_text(encoding="utf-8")
standards = "\n\n".join(
    f"### {path.stem}\n{path.read_text(encoding='utf-8')}"
    for path in sorted((POLICY_DIR / "standards").glob("fy*.json"))
)
INSTRUCTIONS = f"""You decide Utah SNAP applications using only the policy manual
and standards below. Follow the manual's sections in order and cite them.
Reply with only a JSON object matching this schema:
{json.dumps(Determination.model_json_schema())}

## Policy manual
{manual}

## Standards
{standards}"""


def decide(case: ApplicantCase) -> Determination | Failure:
    # One request, one answer. json_object makes the model reply with JSON.
    response = client.responses.create(
        model=MODEL,
        instructions=INSTRUCTIONS,
        input=f"Decide this case:\n{case.model_dump_json()}",
        text={"format": {"type": "json_object"}},
    )
    # The contract check: a valid Determination, or a Failure with a reason.
    try:
        return Determination.model_validate_json(response.output_text)
    except ValidationError as e:
        return Failure(reason=f"answer did not match Determination: {e.error_count()} errors")


if __name__ == "__main__":
    case_id = sys.argv[1] if len(sys.argv) > 1 else "C001"
    case_file = DATA_DIR / "cases" / f"{case_id}.json"
    if not case_file.is_file():
        sys.exit(f"No case file {case_file}")
    case = ApplicantCase.model_validate_json(case_file.read_text(encoding="utf-8"))
    print(decide(case).model_dump_json(indent=2))
