#!/usr/bin/env python3
"""
Verification script to check project setup.
Run this to verify all components are properly installed and importable.
"""
import sys
from pathlib import Path

def check_imports():
    """Verify all core modules can be imported."""
    print("=" * 60)
    print("VERIFYING PROJECT SETUP")
    print("=" * 60)
    print()

    errors = []

    # Core imports to check
    imports_to_check = [
        ("Agent Core", "src.agent.core", "Agent"),
        ("Agent State", "src.agent.state", "AgentState"),
        ("Trace Logger", "src.agent.trace", "TraceLogger"),
        ("LLM Base", "src.llm.base", "BaseLLMClient"),
        ("Vercel Client", "src.llm.vercel_client", "VercelAIClient"),
        ("Base Tool", "src.tools.base", "BaseTool"),
        ("Math Tool", "src.tools.math", "MathTool"),
        ("Web Search Tool", "src.tools.web_search", "WebSearchTool"),
        ("Governance Tool", "src.tools.governance", "GovernanceNoteTool"),
        ("Storage", "src.storage.in_memory", "InMemoryStorage"),
        ("Settings", "src.config.settings", "Settings"),
        ("API Models", "src.api.models", "GovernanceNotesResponse"),
        ("Schemas", "src.schemas.agent_schemas", "AgentResult"),
    ]

    print("Checking imports...")
    print()

    for name, module_path, class_name in imports_to_check:
        try:
            module = __import__(module_path, fromlist=[class_name])
            cls = getattr(module, class_name)
            print(f"✅ {name:20} - {module_path}")
        except Exception as e:
            print(f"❌ {name:20} - {module_path}")
            errors.append((name, str(e)))

    print()

    if errors:
        print("=" * 60)
        print("ERRORS FOUND:")
        print("=" * 60)
        for name, error in errors:
            print(f"\n{name}:")
            print(f"  {error}")
        return False
    else:
        print("=" * 60)
        print("✅ ALL CHECKS PASSED!")
        print("=" * 60)
        print()
        print("Next steps:")
        print("1. Copy .env.example to .env")
        print("2. Add your OPENAI_API_KEY to .env")
        print("3. Run: uvicorn src.api.main:app --reload")
        print("4. Try examples: python examples/example_single_tool.py")
        print()
        return True


def check_dependencies():
    """Check if required packages are installed."""
    print("\nChecking dependencies...")
    print()

    required_packages = [
        "fastapi",
        "uvicorn",
        "pydantic",
        "openai",
        "httpx",
        "requests",
        "pytest",
        "python-dotenv"
    ]

    missing = []
    for package in required_packages:
        try:
            __import__(package)
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package} - NOT INSTALLED")
            missing.append(package)

    print()

    if missing:
        print("Missing packages. Install with:")
        print("pip install -r requirements.txt")
        return False

    return True


if __name__ == "__main__":
    # Add project root to path
    project_root = Path(__file__).parent
    sys.path.insert(0, str(project_root))

    deps_ok = check_dependencies()
    imports_ok = check_imports()

    if deps_ok and imports_ok:
        sys.exit(0)
    else:
        sys.exit(1)
