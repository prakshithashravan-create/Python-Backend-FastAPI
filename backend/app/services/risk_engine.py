from datetime import date, timedelta


def analyze_project_risks(project, today: date | None = None):
    """Apply deterministic rules to incomplete project tasks.

    Args:
        project: ORM project object with a `tasks` relationship.
        today: Optional date override, useful for deterministic tests.

    Returns:
        A list of risk dictionaries. A task can match multiple rules.
    """
    analysis_date = today or date.today()
    risks = []

    for task in project.tasks:
        if task.status == "Completed":
            continue

        if task.due_date and task.due_date < analysis_date:
            days_overdue = (analysis_date - task.due_date).days
            risks.append({
                "task_id": task.id,
                "task_title": task.title,
                "risk_type": "Overdue Task",
                "severity": "High",
                "description": f"Task is overdue by {days_overdue} days.",
                "recommendation": (
                    "Contact the task owner and establish a revised "
                    "completion date."
                ),
            })
        elif task.due_date and task.due_date <= analysis_date + timedelta(days=7):
            risks.append({
                "task_id": task.id,
                "task_title": task.title,
                "risk_type": "Upcoming Deadline",
                "severity": "Medium",
                "description": "Task deadline is within the next 7 days.",
                "recommendation": (
                    "Review task progress and confirm completion readiness."
                ),
            })

        if task.priority == "High":
            risks.append({
                "task_id": task.id,
                "task_title": task.title,
                "risk_type": "High Priority Task",
                "severity": "Medium",
                "description": "Task has been marked as high priority.",
                "recommendation": (
                    "Monitor progress and ensure appropriate resources "
                    "are allocated."
                ),
            })

    return risks
