"""The Agents SDK party tricks: handoffs and guardrails.

A triage agent routes work to specialists, and an input guardrail
blocks destructive requests before the main agent ever sees them.
"""

# How this file works:
#   - Handoffs: the Triage agent does no work itself. It reads the request and
#     passes the conversation to one of two specialists: the Coder (can change
#     files and run commands) or the Explainer (read-only).
#   - Guardrail: a small Safety check agent reads every request. If it judges
#     the request destructive, the run is stopped with an exception.
# The tools and settings are reused from agent.py.

# Standard library
import asyncio  # runs async functions; Runner.run() below is async

# Third-party: the OpenAI Agents SDK (installed as openai-agents) and pydantic
from agents import (
    Agent,
    GuardrailFunctionOutput,
    InputGuardrailTripwireTriggered,
    Runner,
    input_guardrail,
)
from agents.extensions.handoff_prompt import RECOMMENDED_PROMPT_PREFIX
from pydantic import BaseModel

# Local: importing agent.py also runs its settings code (load_dotenv() and the
# checks for OPENAI_API_KEY and OPENAI_MODEL_NAME), so this file doesn't repeat it.
from agent import OPENAI_MODEL_NAME, list_files, read_file, run_command, write_file

# -------- guardrail: a tiny agent that screens every request first --------


# A pydantic model describes the exact shape of an answer.
# Passing it as output_type below makes the Safety check agent reply with
# structured data instead of free text: result.final_output is a SafetyCheck
# object, so we can read .is_destructive as a real True/False value.
class SafetyCheck(BaseModel):
    is_destructive: bool  # True means: block this request
    reasoning: str  # the model's short explanation, useful when debugging


# An ordinary agent with no tools. Its only job is to fill in a SafetyCheck.
guardrail_agent = Agent(
    name="Safety check",
    instructions=(
        "Decide if the request asks to delete files, wipe folders, "
        "or run destructive shell commands. Refactoring existing code is fine."
    ),
    output_type=SafetyCheck,
    model=OPENAI_MODEL_NAME
)


# @input_guardrail registers this function as a check on the user's input.
# The SDK calls it with:
#   ctx        - the run's context wrapper (shared state for the run),
#   agent      - the agent the guardrail is attached to (Triage),
#   user_input - the user's message.
# It is `async` because it awaits another agent run.
#
# By default the guardrail runs at the same time as the Triage agent, not
# before it. If the tripwire fires, the SDK stops the run, and a handoff
# waits for the guardrail to pass before the Coder or Explainer starts.
@input_guardrail
async def block_destructive(ctx, agent, user_input) -> GuardrailFunctionOutput:
    # Run the Safety check agent on the same input and wait for its verdict.
    # context=ctx.context passes along any shared state from the main run.
    check = await Runner.run(guardrail_agent, user_input, context=ctx.context)
    # output_info: anything you want to keep for logging or traces.
    # tripwire_triggered=True makes the SDK stop the run and raise
    # InputGuardrailTripwireTriggered, which main() catches below.
    return GuardrailFunctionOutput(
        output_info=check.final_output,
        tripwire_triggered=check.final_output.is_destructive,
    )


# -------- two specialists and a triage agent that hands off between them --------
#
# RECOMMENDED_PROMPT_PREFIX is a short block of text from the SDK that tells
# each agent it is part of a multi-agent system, that handoffs happen by
# calling a tool named transfer_to_<agent name>, and that it shouldn't mention
# transfers to the user. The SDK recommends putting it in every agent that
# takes part in handoffs.
#
# handoff_description is what the Triage agent reads to decide where to send
# a request, much like a tool's docstring.


# The Coder gets all four tools: it can read, write and run commands.
coder = Agent(
    name="Coder",
    handoff_description="Writes, edits, and runs code.",
    instructions=(
        f"{RECOMMENDED_PROMPT_PREFIX}\n\n"
        "You are the Coder. The request has already been routed to you, so do the work "
        "yourself now. Do not announce a transfer or hand it to anyone else. "
        "Complete the coding task with your tools, then summarize what you did."
    ),
    model=OPENAI_MODEL_NAME,
    tools=[list_files, read_file, write_file, run_command],
)

# The Explainer gets only the read-only tools, so it cannot change anything
# even if the model tries to.
explainer = Agent(
    name="Explainer",
    handoff_description="Explains the codebase without changing anything.",
    instructions=(
        f"{RECOMMENDED_PROMPT_PREFIX}\n\n"
        "You are the Explainer. The request has already been routed to you, so answer it "
        "yourself now. Do not announce a transfer or hand it to anyone else. "
        "Answer questions about the code. Read files as needed. Never write or run anything."
    ),
    model=OPENAI_MODEL_NAME,
    tools=[list_files, read_file],
)

# The Triage agent has no tools of its own. handoffs=[...] gives it one
# transfer_to_... tool per specialist; calling one passes the whole
# conversation to that agent, which then finishes the run.
# input_guardrails=[...] attaches the safety check. Input guardrails run only
# for the first agent of a run, which is why they go on Triage.
triage = Agent(
    name="Triage",
    instructions=(
        f"{RECOMMENDED_PROMPT_PREFIX}\n\n"
        "Route the user. Hand off build/edit/run requests to the Coder. "
        "Hand off questions about the code to the Explainer."
    ),
    model=OPENAI_MODEL_NAME,
    handoffs=[coder, explainer],
    input_guardrails=[block_destructive],
)


# `async def` because Runner.run() is async: we `await` it instead of using
# run_sync() as agent.py does.
async def main():
    print("Triage agent ready. Type 'exit' to quit.")
    while True:
        user_input = input("\nYou: ")
        if user_input.strip().lower() in ("exit", "quit"):
            break
        try:
            # Every run starts at Triage. There is no session here, so each
            # message is a fresh conversation: the agents don't remember
            # earlier turns (agent.py's SQLiteSession is what adds memory).
            result = await Runner.run(triage, user_input)
            # last_agent is whichever agent gave the final answer, so you can
            # see where Triage sent the request.
            print(f"\n[{result.last_agent.name}]: {result.final_output}")
        except InputGuardrailTripwireTriggered:
            # Raised when block_destructive returned tripwire_triggered=True.
            print("\n[guardrail]: Blocked. That request looked destructive.")


# asyncio.run() starts the async main() and waits for it to finish.
# This block runs only when the file is started directly.
if __name__ == "__main__":
    asyncio.run(main())
