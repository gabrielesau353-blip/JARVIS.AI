
"""JARVIS AI - Automated Core Tests."""

import pytest

from tools.calculator import CalculatorEngine
from tools.planner import PlanningEngine


@pytest.fixture
def calculator():
    return CalculatorEngine()


@pytest.fixture
def planner():
    return PlanningEngine()


def test_basic_addition(calculator):
    result = calculator.calculate("10 + 5")
    assert result["result"] == 15


def test_multiplication(calculator):
    result = calculator.calculate("8 * 7")
    assert result["result"] == 56


def test_square_root(calculator):
    result = calculator.calculate("sqrt(81)")
    assert result["result"] == 9


def test_pi_constant(calculator):
    result = calculator.calculate("pi")
    assert result["result"] == pytest.approx(3.141592653589793)


def test_division_by_zero(calculator):
    with pytest.raises(ValueError):
        calculator.calculate("10 / 0")


def test_unsafe_expression(calculator):
    with pytest.raises(ValueError):
        calculator.calculate("__import__('os')")


def test_empty_expression(calculator):
    with pytest.raises(ValueError):
        calculator.calculate("")


def test_create_plan(planner):
    plan = planner.create_plan(
        objective="Build JARVIS AI",
        steps=[
            {
                "title": "Create architecture",
                "description": "Organize project files",
                "priority": 1
            },
            {
                "title": "Build interface",
                "description": "Create Streamlit interface",
                "priority": 2
            }
        ]
    )

    assert plan.objective == "Build JARVIS AI"
    assert len(plan.steps) == 2


def test_complete_plan_step(planner):
    plan = planner.create_plan(
        objective="Test project",
        steps=[
            {
                "title": "First task",
                "description": "Complete the first task",
                "priority": 1
            }
        ]
    )

    planner.complete_step(plan, 0)

    assert plan.steps[0].completed is True


def test_plan_progress(planner):
    plan = planner.create_plan(
        objective="Test progress",
        steps=[
            {
                "title": "Task 1",
                "description": "First task"
            },
            {
                "title": "Task 2",
                "description": "Second task"
            }
        ]
    )

    planner.complete_step(plan, 0)

    progress = planner.get_progress(plan)

    assert progress["completed_steps"] == 1
    assert progress["pending_steps"] == 1
    assert progress["percentage"] == 50.0
      
