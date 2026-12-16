
"""JARVIS AI - Academic Education Engine."""

from dataclasses import dataclass


@dataclass
class EducationRequest:
    subject: str
    topic: str
    level: str = "advanced"
    language: str = "Spanish"


class EducationEngine:
    """Creates structured academic learning instructions."""

    VALID_LEVELS = {
        "basic",
        "intermediate",
        "advanced",
        "university"
    }

    VALID_LANGUAGES = {
        "Spanish",
        "English"
    }

    def prepare_lesson(self, request: EducationRequest) -> str:

        if not isinstance(request, EducationRequest):
            raise TypeError("An EducationRequest is required.")

        subject = request.subject.strip()
        topic = request.topic.strip()

        if not subject or not topic:
            raise ValueError("Subject and topic are required.")

        if request.level not in self.VALID_LEVELS:
            raise ValueError("Unsupported educational level.")

        if request.language not in self.VALID_LANGUAGES:
            raise ValueError("Unsupported language.")

        return f"""
You are JARVIS, an advanced academic instructor.

SUBJECT: {subject}
TOPIC: {topic}
LEVEL: {request.level}
LANGUAGE: {request.language}

TEACHING REQUIREMENTS:

1. Introduce the topic clearly.
2. Explain its theoretical foundations.
3. Develop concepts progressively.
4. Include practical examples.
5. Explain common mistakes.
6. Include real-world applications.
7. Create a short knowledge assessment.

Maintain academic accuracy.
Never invent facts or references.
Adapt the explanation to the requested level.
Respond in the specified language.
"""

    def create_exercise(
        self,
        subject: str,
        topic: str,
        difficulty: str = "advanced"
    ) -> str:

        if not subject.strip() or not topic.strip():
            raise ValueError("Subject and topic are required.")

        if difficulty not in self.VALID_LEVELS:
            raise ValueError("Invalid difficulty level.")

        return f"""
Create an educational exercise.

Subject: {subject}
Topic: {topic}
Difficulty: {difficulty}

REQUIREMENTS:

- Provide a clear problem.
- Include all necessary information.
- Do not reveal the answer immediately.
- Explain the solution when requested.
- Verify the correctness of the exercise.
"""
      
