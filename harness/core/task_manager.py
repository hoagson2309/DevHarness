
class TaskManager:

    def __init__(self, plan: list):
        self.plan = plan

    def start_next(self):
        for step in self.plan:
            if step["status"] == "in_progress":
                return step

        for step in self.plan:
            if step["status"] == "pending":
                step["status"] = "in_progress"
                return step

        return None

    def complete(self, step_id: int):
        for step in self.plan:
            if step["id"] == step_id:
                step["status"] = "completed"
                return

        raise ValueError(f"Unknown step: {step_id}")

    def fail(self, step_id: int):
        for step in self.plan:
            if step["id"] == step_id:
                step["status"] = "failed"
                return

        raise ValueError(f"Unknown step: {step_id}")

    def progress(self):
        if not self.plan:
            return 0.0

        completed = sum(
            step["status"] == "completed"
            for step in self.plan
        )

        return completed / len(self.plan) * 100

    def render(self):
        return "\n".join(
            f"{step['id']}. {step['description']} "
            f"[{step['status']}]"
            for step in self.plan
        )
