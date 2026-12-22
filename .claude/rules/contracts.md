---
paths:
  - "shared/agent_shared/contracts.py"
---
# Changing the contracts
- Every version of every pattern imports these contracts. Before changing a field, list the version folders that use it.
- After the change, run the tests in each affected version folder, and update any README that shows the changed field.