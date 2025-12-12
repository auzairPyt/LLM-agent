"""
Streamlit UI for Agent Execution Core

A simple web interface to interact with the LLM agent and visualize execution traces.

Run with: streamlit run streamlit_app.py
"""
import streamlit as st
import asyncio
import json
from datetime import datetime
from src.agent.core import Agent
from src.tools.web_search import WebSearchTool
from src.tools.math import MathTool
from src.tools.governance import GovernanceNoteTool
from src.storage.in_memory import governance_storage


# Page config
st.set_page_config(
    page_title="Agent Execution Core",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Title
st.title("🤖 Agent Execution Core")
st.markdown("**LLM Agent System for O Ecosystem**")
st.markdown("---")


# Initialize agent (cached)
@st.cache_resource
def get_agent():
    """Initialize and cache the agent."""
    tools = [
        WebSearchTool(use_mock=True),
        MathTool(),
        GovernanceNoteTool()
    ]
    return Agent(tools=tools)


def format_trace_step(step):
    """Format a trace step for display."""
    if step.action == "tool_call":
        return f"""
**Step {step.step_number}: Tool Call** 🔧
- **Tool**: `{step.tool_name}`
- **Arguments**:
```json
{json.dumps(step.tool_arguments, indent=2)}
```
- **Result**:
```
{json.dumps(step.tool_result, indent=2) if isinstance(step.tool_result, (dict, list)) else step.tool_result}
```
- **Time**: {step.timestamp.strftime('%H:%M:%S')}
"""
    elif step.action == "final_answer":
        return f"""
**Step {step.step_number}: Final Answer** ✅
- **Response**: {step.reasoning}
- **Time**: {step.timestamp.strftime('%H:%M:%S')}
"""
    elif step.action == "error":
        return f"""
**Step {step.step_number}: Error** ❌
- **Error**: {step.error}
- **Time**: {step.timestamp.strftime('%H:%M:%S')}
"""


# Sidebar - Configuration
with st.sidebar:
    st.header("⚙️ Configuration")

    # Tool selection
    st.subheader("Available Tools")
    use_web_search = st.checkbox("🔍 Web Search", value=True)
    use_math = st.checkbox("🔢 Math Evaluation", value=True)
    use_governance = st.checkbox("📝 Governance Notes", value=True)

    # Get selected tools
    selected_tools = []
    if use_web_search:
        selected_tools.append("web_search")
    if use_math:
        selected_tools.append("math_eval")
    if use_governance:
        selected_tools.append("add_governance_note")

    st.markdown("---")

    # Agent settings
    st.subheader("Agent Settings")
    max_steps = st.slider("Max Steps", 1, 20, 10)

    st.markdown("---")

    # Quick examples
    st.subheader("💡 Quick Examples")
    if st.button("Calculate (15 + 25) * 2"):
        st.session_state.goal_input = "Calculate (15 + 25) * 2"
    if st.button("Search AI frameworks"):
        st.session_state.goal_input = "Search for AI governance frameworks"
    if st.button("Multi-tool example"):
        st.session_state.goal_input = "Search for AI frameworks, count results, and add a note to proposal DEMO-001"


# Main content - tabs
tab1, tab2, tab3 = st.tabs(["🎯 Run Task", "📊 Execution Trace", "📝 Governance Notes"])

# Tab 1: Run Task
with tab1:
    st.header("Execute Agent Task")

    # Input form
    with st.form("task_form"):
        goal = st.text_area(
            "Task Goal",
            value=st.session_state.get("goal_input", ""),
            height=100,
            placeholder="Enter your task goal here... (e.g., 'Calculate 2+2 and explain the result')"
        )

        context = st.text_input(
            "Additional Context (Optional)",
            placeholder="Any additional context for the task..."
        )

        col1, col2 = st.columns([1, 4])
        with col1:
            submit = st.form_submit_button("▶️ Run Agent", type="primary", use_container_width=True)
        with col2:
            if not selected_tools:
                st.warning("⚠️ No tools selected! Agent may not be able to complete tasks.")

    # Execute task
    if submit and goal:
        with st.spinner("🤖 Agent is thinking..."):
            try:
                # Get agent
                agent = get_agent()

                # Run async task
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                result = loop.run_until_complete(
                    agent.run(
                        goal=goal,
                        context=context if context else None,
                        tool_names=selected_tools if selected_tools else None
                    )
                )
                loop.close()

                # Store in session state
                st.session_state.last_result = result

                # Display result
                st.success("✅ Task completed!")

                # Result summary
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Status", result.status.upper())
                with col2:
                    st.metric("Execution Time", f"{result.execution_time:.2f}s")
                with col3:
                    st.metric("Steps", len(result.trace))

                st.markdown("---")

                # Output
                st.subheader("📤 Agent Output")
                st.info(result.output)

            except Exception as e:
                st.error(f"❌ Error: {str(e)}")
                st.exception(e)


# Tab 2: Execution Trace
with tab2:
    st.header("Execution Trace")

    if "last_result" in st.session_state:
        result = st.session_state.last_result

        # Summary
        st.subheader("📊 Summary")
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Steps", len(result.trace))
        with col2:
            tool_calls = sum(1 for step in result.trace if step.action == "tool_call")
            st.metric("Tool Calls", tool_calls)
        with col3:
            st.metric("Status", result.status)
        with col4:
            st.metric("Duration", f"{result.execution_time:.2f}s")

        st.markdown("---")

        # Detailed trace
        st.subheader("🔍 Step-by-Step Trace")

        for step in result.trace:
            with st.expander(
                f"Step {step.step_number}: {step.action.replace('_', ' ').title()}",
                expanded=True
            ):
                st.markdown(format_trace_step(step))

        # Download trace
        st.markdown("---")
        trace_json = json.dumps(
            [step.model_dump(mode='json') for step in result.trace],
            indent=2,
            default=str
        )
        st.download_button(
            label="📥 Download Trace (JSON)",
            data=trace_json,
            file_name=f"trace_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            mime="application/json"
        )

    else:
        st.info("👈 Run a task first to see the execution trace here.")


# Tab 3: Governance Notes
with tab3:
    st.header("Governance Notes")

    # Display all proposals
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    proposals = loop.run_until_complete(governance_storage.get_all_proposals())
    loop.close()

    if proposals:
        st.subheader(f"📋 Proposals with Notes ({len(proposals)})")

        for proposal_id in proposals:
            with st.expander(f"📄 {proposal_id}", expanded=True):
                # Get notes
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                notes = loop.run_until_complete(governance_storage.get_notes(proposal_id))
                loop.close()

                st.markdown(f"**Total Notes**: {len(notes)}")
                st.markdown("---")

                for i, note in enumerate(notes, 1):
                    st.markdown(f"**Note {i}:**")
                    st.text(note)
                    st.markdown("---")
    else:
        st.info("No governance notes yet. Use the agent to add notes to proposals!")

    st.markdown("---")

    # Manual note entry
    st.subheader("➕ Add Manual Note")
    with st.form("manual_note_form"):
        col1, col2 = st.columns(2)
        with col1:
            proposal_id = st.text_input("Proposal ID", placeholder="e.g., PROP-2024-001")
        with col2:
            note = st.text_input("Note", placeholder="Enter your note here...")

        if st.form_submit_button("Add Note"):
            if proposal_id and note:
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                loop.run_until_complete(governance_storage.add_note(proposal_id, note))
                loop.close()

                st.success(f"✅ Note added to {proposal_id}")
                st.rerun()
            else:
                st.error("❌ Both Proposal ID and Note are required")


# Footer
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center'>
        <p>🤖 <strong>Agent Execution Core</strong> | Built for O.Foundation / O.XYZ</p>
        <p><em>Sovereign AI & $OI Ecosystem</em></p>
    </div>
    """,
    unsafe_allow_html=True
)
