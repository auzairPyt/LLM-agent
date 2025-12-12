"""
Setup file for Agent Execution Core
"""
from setuptools import setup, find_packages

setup(
    name="agent-execution-core",
    version="1.0.0",
    description="LLM Agent Execution Core for O Ecosystem",
    packages=find_packages(),
    python_requires=">=3.11",
    install_requires=[
        "fastapi==0.109.0",
        "uvicorn[standard]==0.27.0",
        "pydantic==2.5.3",
        "pydantic-settings==2.1.0",
        "openai==1.10.0",
        "requests==2.31.0",
        "httpx==0.26.0",
        "pytest==7.4.4",
        "pytest-asyncio==0.23.3",
        "pytest-cov==4.1.0",
        "python-dotenv==1.0.0",
    ],
)
