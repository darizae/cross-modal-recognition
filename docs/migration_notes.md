# Migration Notes

- Behavioral reference came from `../mxbi/src/mxbi/tasks/cross_modal`.
- The old launcher tab was replaced by a task-local dialog in this repo.
- The new runtime is a `mxbiflow` scene class created without theater/session constructor injection.
- Reward delivery is handled directly inside the scene on correct responses.
