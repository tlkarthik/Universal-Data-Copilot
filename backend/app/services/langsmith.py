"""
LangSmith tracing integration for debugging AI agent execution
"""
import os
from typing import Optional

class LangSmithService:
    """Service for LangSmith tracing integration"""

    def __init__(self):
        self.enabled = bool(os.getenv('LANGSMITH_API_KEY'))
        self.project = os.getenv('LANGSMITH_PROJECT', 'data-copilot')
        self.org = os.getenv('LANGSMITH_ORG', 'default')

        if self.enabled:
            try:
                from langsmith import Client
                from langchain.callbacks import LangChainTracer

                self.client = Client()
                self.tracer = LangChainTracer(project_name=self.project)
            except ImportError:
                self.enabled = False
                self.tracer = None
        else:
            self.tracer = None

    def get_tracer(self):
        """Get LangSmith tracer for callbacks"""
        return self.tracer if self.enabled else None

    def get_trace_url(self, run_id: str) -> Optional[str]:
        """Get trace URL for a specific run"""
        if not self.enabled or not run_id:
            return None
        return f"https://smith.langchain.com/o/{self.org}/p/{self.project}/r/{run_id}"

    def is_enabled(self) -> bool:
        """Check if LangSmith is enabled"""
        return self.enabled

# Global instance
langsmith_service = LangSmithService()
