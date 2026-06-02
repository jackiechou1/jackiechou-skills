# Browser Worker Bridge

Use browser jobs when generation must happen inside a website session instead of a direct API.

## Recommended flow

1. emit a pending queue item
2. claim the task explicitly
3. export a browser job spec from the claimed item
4. let the external browser worker submit the task
5. write success or failure back through the result manifest flow

## Why claim first

Claiming first prevents duplicate submissions when multiple workers or humans are watching the same queue.

## Browser job contents

A browser job spec should include:

- `task_id`
- `provider`
- `claim_file`
- `entry_url`
- request payload
- preferred success and failure commands
