"""
多智能体框架 - 智能体模块
"""
from backend.agents.base import BaseAgent
from backend.agents.profile_agent import ProfileAgent
from backend.agents.document_agent import DocumentAgent
from backend.agents.mindmap_agent import MindmapAgent
from backend.agents.quiz_agent import QuizAgent
from backend.agents.code_agent import CodeAgent
from backend.agents.tutor_agent import TutorAgent
from backend.agents.orchestrator import OrchestratorAgent

__all__ = [
    "BaseAgent",
    "ProfileAgent",
    "DocumentAgent",
    "MindmapAgent",
    "QuizAgent",
    "CodeAgent",
    "TutorAgent",
    "OrchestratorAgent",
]
