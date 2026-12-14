def ralph(llm, task_list, max_iterations=10):
    """Run one task per iteration against a fresh context until all are done."""

    state = {task: False for task in task_list}

    def ask_model(prompt):
        # Support the LLM invocation methods exposed by different wrappers.
        for name in ("complete", "generate", "invoke", "call", "ask", "query", "chat"):
            method = getattr(llm, name, None)
            if callable(method):
                return method(prompt)

        if callable(llm):
            return llm(prompt)

        raise AttributeError("No supported LLM invocation method found")

    for _ in range(max_iterations):
        remaining = [task for task, done in state.items() if not done]

        if not remaining:
            break

        prompt = (
            "You are executing a Ralph loop. Choose exactly ONE unfinished task.\n"
            "Return only the exact task name, with no explanation.\n\n"
            "Current task state:\n"
            + "\n".join(
                f"- {task}: {'DONE' if done else 'NOT DONE'}"
                for task, done in state.items()
            )
            + "\n\nChoose one task from:\n"
            + "\n".join(f"- {task}" for task in remaining)
        )

        response = ask_model(prompt)

        if hasattr(response, "content"):
            response = response.content

        answer = str(response).strip().strip("`'\"")

        # Match only an unfinished task.
        for task in remaining:
            if answer.lower() == task.lower():
                state[task] = True
                break

        else:
            # Handle responses that include the task name in a sentence.
            for task in remaining:
                if task.lower() in answer.lower():
                    state[task] = True
                    break

    return state
