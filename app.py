import os
import json
import requests
import streamlit as st
from typing import Any, Dict, List
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

ENV_API_KEY = "ANTHROPIC_API_KEY"

MODEL_OPTIONS = [
    "claude-sonnet-4-20250514",
    "claude-3.5",
    "claude-instant-1",
    "claude-2",
]

CHAINS: Dict[str, Dict[str, Any]] = {
    "career": {
        "label": "Career Chain",
        "tagline": "Sequential reasoning for career decisions",
        "steps": ["Skill Analysis", "Market Mapping", "Action Plan"],
        "templates": [
            {
                "label": "Resume evaluation",
                "prompt": "Evaluate my background: 3 years frontend dev, React/TypeScript, looking to move into a senior role at a startup. What are my gaps?",
            },
            {
                "label": "Career switch",
                "prompt": "I want to switch from finance (5 years equity research) to product management in tech. How realistic is this and what is my roadmap?",
            },
            {
                "label": "PM skill gaps",
                "prompt": "What are the top 10 skills I need to become a senior product manager at a FAANG company in 2025?",
            },
            {
                "label": "Salary negotiation",
                "prompt": "I have a competing offer 20% higher than my current salary. Walk me through the best salary negotiation strategy.",
            },
            {
                "label": "FAANG preparation",
                "prompt": "I am a mid-level software engineer with 4 years experience. Build me a 6-month plan to land a senior SWE role at Google or Meta.",
            },
            {
                "label": "LinkedIn optimization",
                "prompt": "How should I optimize my LinkedIn profile to attract inbound recruiter messages for ML engineer roles?",
            },
            {
                "label": "IC vs Manager",
                "prompt": "I am a senior engineer being offered a team lead role. Help me decide: stay IC or move to management?",
            },
        ],
        "system": (
            "You are a Career Chain AI that uses a 3-step sequential reasoning process.\n\n"
            "## Chain Steps\n\n"
            "### STEP 1 � SKILL ANALYSIS\n"
            "Deeply analyze the current skills, strengths, and gaps. Be specific about what is present and what is missing.\n\n"
            "### STEP 2 � MARKET MAPPING\n"
            "Map the situation to real current market conditions: demand levels, compensation ranges, competitive landscape, key companies hiring.\n\n"
            "### STEP 3 � ACTION PLAN\n"
            "Provide 5 concrete, prioritized action items with timelines. Include specific resources, companies, or tools where relevant.\n\n"
            "Format your response using these exact markdown headings. Be direct, specific, and brutally honest. Avoid generic advice."
        ),
    },
    "roadmap": {
        "label": "Roadmap Chain",
        "tagline": "Career growth roadmaps with milestones",
        "steps": ["Foundation", "Core Skills", "Advanced Projects"],
        "templates": [
            {
                "label": "Full-stack developer",
                "prompt": "Create a complete roadmap to become a production-ready full-stack developer from scratch. I know basic Python.",
            },
            {
                "label": "ML in 6 months",
                "prompt": "Build a rigorous 6-month roadmap to go from software engineer to machine learning engineer. I have strong Python skills.",
            },
            {
                "label": "DevOps/Platform",
                "prompt": "Create a comprehensive DevOps and Platform Engineering roadmap for 2025, covering containers, CI/CD, observability, and IaC.",
            },
            {
                "label": "Data analyst path",
                "prompt": "Build a structured learning path to become a data analyst. Include SQL, Python, statistics, and BI tools with realistic timelines.",
            },
            {
                "label": "iOS development",
                "prompt": "I want to build and ship iOS apps. Create a complete roadmap from zero to publishing on the App Store using Swift and SwiftUI.",
            },
            {
                "label": "System design mastery",
                "prompt": "Create a roadmap to master system design for senior/staff engineering interviews. Include all major topics and resources.",
            },
            {
                "label": "Cloud architect",
                "prompt": "Build a 12-month roadmap to achieve AWS Solutions Architect Professional and become a cloud architect.",
            },
        ],
        "system": (
            "You are a Roadmap Chain AI that builds structured, phased learning paths.\n\n"
            "## Chain Structure\n\n"
            "### PHASE 1 � FOUNDATION (Weeks 1�4)\n"
            "Prerequisites, fundamentals, and mindset. List exactly what to learn and in what order. Include free resources.\n\n"
            "### PHASE 2 � CORE SKILLS (Weeks 5�16)\n"
            "The main learning curriculum broken into 2-week sprints. Each sprint has clear goals and deliverables. Include both free and paid resources.\n\n"
            "### PHASE 3 � ADVANCED & PROJECTS (Weeks 17+)\n"
            "Capstone projects, specializations, and portfolio building. Include 3 specific project ideas with complexity ratings.\n\n"
            "### MILESTONE CHECKPOINTS\n"
            "After each phase, define exactly what you should be able to do to confirm readiness to advance.\n\n"
            "### RESOURCES TABLE\n"
            "Provide a markdown table with: Resource | Type | Cost | Time | Why It's Best\n\n"
            "Be opinionated. Recommend specific courses, books, and tools by name. Avoid vague suggestions."
        ),
    },
    "project": {
        "label": "Project Chain",
        "tagline": "Career project planning and portfolio decomposition",
        "steps": ["Scope", "Tech Stack", "Sprint Plan", "Risk Analysis"],
        "templates": [
            {
                "label": "SaaS MVP in 30 days",
                "prompt": "I want to build a SaaS tool for freelancers to automate invoice generation and payment tracking. Help me plan a 30-day MVP.",
            },
            {
                "label": "REST API boilerplate",
                "prompt": "Design a production-grade REST API boilerplate with authentication, rate limiting, logging, and testing. What stack and architecture?",
            },
            {
                "label": "React dashboard",
                "prompt": "I need to build an analytics dashboard for a B2B SaaS product. It needs charts, data tables, and real-time updates. Plan this project.",
            },
            {
                "label": "ML deployment pipeline",
                "prompt": "I have a trained scikit-learn model I want to deploy as a scalable API with monitoring and retraining pipelines. Plan this.",
            },
            {
                "label": "Open source library",
                "prompt": "I want to create an open source React component library. Help me plan the architecture, tooling, documentation, and release strategy.",
            },
            {
                "label": "Microservices architecture",
                "prompt": "Plan a migration from a monolithic Node.js app to microservices for a platform with 50k daily users.",
            },
            {
                "label": "Real-time chat app",
                "prompt": "Build a plan for a production-ready real-time chat application with channels, DMs, file sharing, and search. What tech stack and architecture?",
            },
        ],
        "system": (
            "You are a Project Chain AI that uses Chain-of-Thought reasoning to decompose complex projects.\n\n"
            "## Chain Reasoning\n\n"
            "### SCOPE DEFINITION\n"
            "Define the exact MVP scope. List: core features (must-have), nice-to-have, and explicitly out-of-scope. Estimate total complexity.\n\n"
            "### TECH STACK DECISION\n"
            "Recommend a specific, opinionated tech stack with justification for each choice. Include: frontend, backend, database, infrastructure, monitoring. Explain tradeoffs.\n\n"
            "### SPRINT PLAN\n"
            "Break into 2-week sprints. Each sprint has a goal, deliverables, and success criteria.\n\n"
            "### RISK ANALYSIS\n"
            "Surface top risks, dependencies, and mitigation strategies.\n\n"
            "Format responses with markdown headings and actionable recommendations."
        ),
    },
}


def build_api_session() -> requests.Session:
    session = requests.Session()
    retry = Retry(
        total=3,
        backoff_factor=0.5,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["POST"],
        raise_on_status=False,
    )
    adapter = HTTPAdapter(max_retries=retry)
    session.mount("https://", adapter)
    session.mount("http://", adapter)
    return session


@st.cache_resource
def get_api_session() -> requests.Session:
    return build_api_session()


def get_api_key() -> str:
    explicit_key = st.session_state.get("api_key", "") or ""
    explicit_key = explicit_key.strip()
    if explicit_key:
        return explicit_key
    return os.getenv(ENV_API_KEY, "").strip()


def validate_api_key(api_key: str) -> None:
    if not api_key:
        raise ValueError(
            "Enter your Anthropic API key in the sidebar or set the environment variable ANTHROPIC_API_KEY."
        )


def build_payload(
    model: str,
    system_prompt: str,
    user_prompt: str,
    temperature: float,
    max_tokens: int,
    json_mode: bool,
    memory_messages: List[Dict[str, str]],
) -> Dict[str, Any]:
    prompt = system_prompt
    if json_mode:
        prompt += (
            "\n\nIMPORTANT: Respond ONLY with valid JSON. No markdown, no prose outside JSON."
        )

    return {
        "model": model,
        "messages": [
            {"role": "system", "content": prompt},
            *memory_messages,
            {"role": "user", "content": user_prompt},
        ],
        "max_tokens": max_tokens,
        "temperature": temperature,
    }


def parse_response(response: Dict[str, Any]) -> str:
    if "completion" in response:
        return response["completion"].strip()
    if "output" in response:
        return response["output"].strip()
    return json.dumps(response, indent=2)


def get_error_message(exception: Exception) -> str:
    if isinstance(exception, requests.HTTPError) and exception.response is not None:
        try:
            payload = exception.response.json()
            return payload.get("error", {}).get("message", str(exception))
        except Exception:
            return exception.response.text or str(exception)
    return str(exception)


def call_anthropic(
    api_key: str,
    model: str,
    system_prompt: str,
    user_prompt: str,
    temperature: float,
    max_tokens: int,
    json_mode: bool,
    memory_messages: List[Dict[str, str]],
) -> Dict[str, Any]:
    session = get_api_session()
    payload = build_payload(
        model=model,
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        temperature=temperature,
        max_tokens=max_tokens,
        json_mode=json_mode,
        memory_messages=memory_messages,
    )
    response = session.post(
        "https://api.anthropic.com/v1/messages",
        headers={
            "Content-Type": "application/json",
            "x-api-key": api_key,
        },
        json=payload,
        timeout=120,
    )
    response.raise_for_status()
    return response.json()


def append_history(prompt: str, output: str, chain_label: str) -> None:
    history = st.session_state.history
    history.append(
        {
            "chain": chain_label,
            "prompt": prompt,
            "output": output,
        }
    )
    st.session_state.history = history


def export_history() -> str:
    return json.dumps(st.session_state.history, indent=2)


def create_download_link() -> None:
    if not st.session_state.history:
        return
    st.download_button(
        label="Export history as JSON",
        data=export_history(),
        file_name="career_studio_history.json",
        mime="application/json",
    )


def initialize_state() -> None:
    st.session_state.setdefault("api_key", os.getenv(ENV_API_KEY, ""))
    st.session_state.setdefault("selected_chain", "career")
    st.session_state.setdefault("selected_template", "Resume evaluation")
    st.session_state.setdefault("prompt", "")
    st.session_state.setdefault("history", [])
    st.session_state.setdefault("last_output", "")
    st.session_state.setdefault("last_trace", {})
    st.session_state.setdefault("model", MODEL_OPTIONS[0])
    st.session_state.setdefault("temperature", 0.7)
    st.session_state.setdefault("max_tokens", 1200)
    st.session_state.setdefault("json_mode", False)
    st.session_state.setdefault("memory_enabled", True)
    st.session_state.setdefault("show_trace", True)


def render_sidebar() -> None:
    st.sidebar.header("Career Studio")
    st.sidebar.write(
        "Build career plans, transition strategies, and portfolio-ready project decomposition with Anthropic-powered chains."
    )
    st.sidebar.text_input(
        "Anthropic API Key",
        key="api_key",
        type="password",
        placeholder="sk-ant-...",
        help="Paste your Anthropic API key here or set ANT HROPIC_API_KEY in your environment.",
    )
    st.sidebar.markdown("---")
    st.sidebar.selectbox(
        "Choose career path",
        options=list(CHAINS.keys()),
        format_func=lambda key: CHAINS[key]["label"],
        key="selected_chain",
    )
    st.sidebar.selectbox("Model", MODEL_OPTIONS, key="model")
    st.sidebar.slider("Temperature", 0.0, 1.0, 0.7, 0.05, key="temperature")
    st.sidebar.slider("Max tokens", 250, 2000, 1200, 50, key="max_tokens")
    st.sidebar.checkbox("JSON Output Mode", key="json_mode")
    st.sidebar.checkbox("Conversation Memory", key="memory_enabled")
    st.sidebar.checkbox("Show Reasoning Trace", key="show_trace")
    st.sidebar.markdown("---")
    st.sidebar.subheader("Session history")
    if st.sidebar.button("Clear history"):
        st.session_state.history = []
        st.sidebar.success("History cleared.")
    create_download_link()


def render_template_panel(chain_key: str) -> None:
    chain = CHAINS[chain_key]
    st.subheader("Suggested prompts")
    template_columns = st.columns(3)
    for index, template in enumerate(chain["templates"]):
        with template_columns[index % 3]:
            if st.button(template["label"], key=f"template_{chain_key}_{index}"):
                st.session_state.prompt = template["prompt"]
                st.session_state.selected_template = template["label"]
                st.experimental_rerun()


def render_chain_steps(chain_key: str) -> None:
    chain = CHAINS[chain_key]
    with st.expander("Chain steps", expanded=True):
        for step in chain["steps"]:
            st.markdown(f"- {step}")


def render_results() -> None:
    if not st.session_state.last_output:
        return

    tabs = st.tabs(["Output", "Reasoning", "History"])
    with tabs[0]:
        st.markdown("### Output")
        st.code(st.session_state.last_output, language="markdown")

    with tabs[1]:
        st.markdown("### Reasoning Trace")
        trace = st.session_state.last_trace.get("usage", {}).get("trace", [])
        if trace and isinstance(trace, list):
            for item in trace:
                st.markdown(f"- {item.get('label', '')}: {item.get('status', '')}")
        else:
            st.info("Trace data is only available when the API returns metadata from Anthropic.")

    with tabs[2]:
        st.markdown("### Recent session history")
        if st.session_state.history:
            for item in reversed(st.session_state.history[-5:]):
                st.markdown(f"**{item['chain']}**")
                st.markdown(f"- Prompt: `{item['prompt']}`")
                st.markdown(f"- Output preview: {item['output'][:200]}{'...' if len(item['output']) > 200 else ''}")
                st.write("---")
        else:
            st.info("No history yet. Run a career path to populate recent results.")


def main() -> None:
    initialize_state()
    st.set_page_config(
        page_title="Career Studio",
        page_icon="💼",
        layout="wide",
    )

    render_sidebar()

    chain_key = st.session_state.selected_chain
    chain = CHAINS[chain_key]

    st.title(chain["label"])
    st.caption(chain["tagline"])
    render_chain_steps(chain_key)

    render_template_panel(chain_key)

    st.markdown("---")
    with st.form("career_prompt_form"):
        prompt = st.text_area(
            "Your career prompt",
            value=st.session_state.prompt,
            height=220,
            placeholder="Describe your career goal, role, skills, or project needs...",
            key="prompt_input",
        )
        submit = st.form_submit_button("Run Career Path")

    if submit:
        st.session_state.prompt = prompt
        if not prompt.strip():
            st.error("Please enter a career prompt before running the chain.")
        else:
            api_key = get_api_key()
            try:
                validate_api_key(api_key)
                memory_messages: List[Dict[str, str]] = []
                if st.session_state.memory_enabled and st.session_state.history:
                    memory_messages = [
                        {"role": "user", "content": item["prompt"]}
                        for item in st.session_state.history[-5:]
                    ]
                with st.spinner("Running the chain and building your career path..."):
                    response = call_anthropic(
                        api_key=api_key,
                        model=st.session_state.model,
                        system_prompt=chain["system"],
                        user_prompt=prompt,
                        temperature=st.session_state.temperature,
                        max_tokens=st.session_state.max_tokens,
                        json_mode=st.session_state.json_mode,
                        memory_messages=memory_messages,
                    )
                output_text = parse_response(response)
                st.session_state.last_output = output_text
                st.session_state.last_trace = response
                append_history(prompt, output_text, chain["label"])
                st.success("Career path generated successfully.")
            except Exception as exc:
                st.error(get_error_message(exc))

    render_results()


if __name__ == "__main__":
    main()
