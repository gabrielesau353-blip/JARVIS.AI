
"""JARVIS AI - Intelligent Planning Engine."""

from dataclasses import dataclass, field


@dataclass
class PlanStep:
    title: str
    description: str
    priority: int = 1
    completed: bool = False


@dataclass
class ProjectPlan:
    objective: str
    steps: list[PlanStep] = field(default_factory=list)


class PlanningEngine:
    """Manages structured project plans."""

    def create_plan(
        self,
        objective: str,
        steps: list[dict]
    ) -> ProjectPlan:

        if not isinstance(objective, str) or not objective.strip():
            raise ValueError("A valid objective is required.")

        if not isinstance(steps, list) or not steps:
            raise ValueError("At least one step is required.")

        if len(steps) > 100:
            raise ValueError("A plan cannot exceed 100 steps.")

        validated_steps = []

        for item in steps:

            if not isinstance(item, dict):
                raise TypeError("Each step must be a dictionary.")

            title = item.get("title")
            description = item.get("description")
            priority = item.get("priority", 1)

            if not isinstance(title, str) or not title.strip():
                raise ValueError("Every step needs a title.")

            if not isinstance(description, str) or not description.strip():
                raise ValueError("Every step needs a description.")

            if (
                isinstance(priority, bool)
                or not isinstance(priority, int)
                or not 1 <= priority <= 5
            ):
                raise ValueError("Priority must be between 1 and 5.")

            validated_steps.append(
                PlanStep(
                    title=title.strip(),
                    description=description.strip(),
                    priority=priority
                )
            )

        return ProjectPlan(
            objective=objective.strip(),
            steps=validated_steps
        )

    def complete_step(
        self,
        plan: ProjectPlan,
        step_index: int
    ) -> ProjectPlan:

        if not isinstance(plan, ProjectPlan):
            raise TypeError("A valid project plan is required.")

        if not isinstance(step_index, int) or isinstance(step_index, bool):
            raise TypeError("Step index must be an integer.")

        if not 0 <= step_index < len(plan.steps):
            raise IndexError("The selected step does not exist.")

        plan.steps[step_index].completed = True

        return plan

    def get_progress(self, plan: ProjectPlan) -> dict:

        if not isinstance(plan, ProjectPlan):
            raise TypeError("A valid project plan is required.")

        total = len(plan.steps)

        completed = sum(
            1 for step in plan.steps if step.completed
        )

        return {
            "objective": plan.objective,
            "total_steps": total,
            "completed_steps": completed,
            "pending_steps": total - completed,
            "percentage": round(completed / total * 100, 2)
            if total else 0
              }
      
