---
paths:
  - "shared/agent_shared/contracts.py"
---
# Changing the contracts
- Every version of every pattern imports these contracts. Before changing a field, list the version folders that use it.
- A schema change can break the 08-evals golden cases. Never edit 08-evals/golden/; stop and propose the new cases for me to set by hand.
- After the change, run the tests in each affected version folder.