
class Planner:

    def create_plan(self, task: str) -> list:
        text = task.lower()

        debugging_keywords = [
            "bug",
            "fix",
            "debug",
            "failing",
            "failure",
            "repair",
        ]

        if any(word in text for word in debugging_keywords):
            steps = [
                "Explore the workspace",
                "Inspect relevant source code and tests",
                "Establish a baseline using existing tests",
                "Identify the root cause",
                "Apply minimal approved changes",
                "Verify the implementation",
                "Summarize results",
            ]

        elif any(
            word in text
            for word in ["implement", "create", "build"]
        ):
            steps = [
                "Understand the requirements",
                "Inspect existing project structure",
                "Design the implementation",
                "Implement approved changes",
                "Verify the implementation",
                "Summarize results",
            ]

        else:
            steps = [
                "Understand the task",
                "Gather relevant information",
                "Perform necessary actions",
                "Summarize results",
            ]

        return [
            {
                "id": index + 1,
                "description": step,
                "status": "pending",
            }
            for index, step in enumerate(steps)
        ]
