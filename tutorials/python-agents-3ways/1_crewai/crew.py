# A two-agent crew: a planner writes a short build plan, then the coder from
# agent.py follows it.

# Importing from agent.py also runs its settings code: load_dotenv() and the
# checks for OPENAI_API_KEY and OPENAI_MODEL_NAME. So this file does not
# repeat them.
from agent import coder, list_files, read_file
from crewai import Agent, Crew, Task  # the three building blocks described in agent.py

# The planner gets only the read-only tools: it can look around but not change
# anything. Writing files and running commands is left to the coder.

planner = Agent(
    role="Tech Lead",
    goal="Break the user's request into a short, concrete build plan.",
    backstory="A pragmatic tech lead who writes plans a junior dev can follow.",
    tools=[list_files, read_file],
    verbose=True,
)


def main():
    request = input("What should the crew build? ")

    plan_task = Task(
        description=f"Look at the files in this folder, then write a step by step plan for: {request}",
        expected_output="A numbered build plan, 5 steps or fewer.",
        agent=planner,
    )
    build_task = Task(
        description="Follow the plan exactly and build it.",
        expected_output="A short summary of what was built and which files changed.",
        agent=coder,
        context=[plan_task],  # the coder receives the planner's output
    )

    crew = Crew(agents=[planner, coder], tasks=[plan_task, build_task])
    result = crew.kickoff()
    print(f"\n{result}")


if __name__ == "__main__":
    main()
