import json
from typing import Any

import httpx


class ProjectAIAgent:
    """Project insight service with local LLM-powered chat via Ollama."""

    OLLAMA_URL = "http://localhost:11434/api/generate"
    MODEL_NAME = "llama3.2:3b"

    def generate_project_summary(self, project: dict[str, Any]) -> str:
        tasks = project.get("tasks", [])
        if not tasks:
            return "No tasks are available for this project yet."

        total = len(tasks)
        completed = sum(task.get("status") == "Completed" for task in tasks)
        overdue = sum(task.get("is_overdue", False) for task in tasks)
        completion_rate = round(completed / total * 100)

        return (
            f"Project: {project.get('name', 'Unnamed Project')}\n"
            f"Total Tasks: {total}\n"
            f"Completed Tasks: {completed}\n"
            f"Completion Rate: {completion_rate}%\n"
            f"Overdue Tasks: {overdue}"
        )

    def generate_recommendations(self, project: dict[str, Any]) -> list[str]:
        tasks = project.get("tasks", [])
        recommendations = []
        overdue_tasks = [
            task for task in tasks if task.get("is_overdue", False)
        ]
        high_priority_tasks = [
            task for task in tasks
            if task.get("priority") == "High"
            and task.get("status") != "Completed"
        ]

        if overdue_tasks:
            recommendations.append(
                f"Review {len(overdue_tasks)} overdue task(s) and set revised deadlines."
            )
        if high_priority_tasks:
            recommendations.append(
                f"Review {len(high_priority_tasks)} outstanding high-priority task(s)."
            )
        if not recommendations:
            recommendations.append(
                "No immediate issues identified by the basic checks. "
                "Continue monitoring project progress."
            )
        return recommendations

    def generate_chat_response(
        self, question: str, project: dict[str, Any]
    ) -> str:
        prompt = f"""
You are an experienced AI Project Management Copilot.
Analyse the supplied project information and answer the user's question.

PROJECT INFORMATION:
{json.dumps(project, indent=2)}

USER QUESTION:
{question}

Instructions:
1. Use only the supplied project information.
2. Identify relevant delays, risks, and task priorities.
3. Give practical, actionable recommendations.
4. Do not invent project details or task progress.
5. If information is insufficient, clearly say so.
6. Keep the response professional and concise.

Answer:
"""
        try:
            response = httpx.post(
                self.OLLAMA_URL,
                json={
                    "model": self.MODEL_NAME,
                    "prompt": prompt,
                    "stream": False,
                },
                timeout=120.0,
            )
            response.raise_for_status()
            answer = response.json().get("response", "").strip()
            return answer or "The AI model returned an empty response."
        except httpx.TimeoutException:
            return "The AI model timed out. Please try again."
        except httpx.HTTPError as error:
            return (
                "Could not communicate with Ollama. Check that Ollama is running "
                f"and '{self.MODEL_NAME}' is available. Details: {error}"
            )
