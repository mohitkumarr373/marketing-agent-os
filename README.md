# AI Marketing Agent OS

An AI-driven multi-agent system that ingests customer and business data, extracts behavioral insights, defines segment strategies, writes personalized marketing copy, validates output safety/compliance using guardrails, and schedules campaigns.

Built using **CrewAI**, **Mem0**, and custom **Guardrails** systems.

---

## 🚀 Features

*   **Ingestion**: Parses structured customer and transaction data (CSV/SQL).
*   **Orchestration**: Directs a team of 3 autonomous agents (Data Analyst, Marketing Strategist, Copywriter) to sequentially process campaigns.
*   **Persistent Memory**: Integrates **Mem0** (Cloud or simulated local DB) to retain guidelines, context, and campaign histories.
*   **Guardrails Safety**: Scans generated drafts to prevent PII leakage, CAN-SPAM opt-out failures, and toxic/spammy brand expressions.
*   **Execution Sync**: Emulates syncing segments and campaign copies back to webhook targets or platforms like Multiwoven.

---

## 📂 File Structure

```
marketing-agent-os/
├── config/
│   ├── agents.yaml           # YAML specifying agent roles and backstories
│   └── tasks.yaml            # YAML specifying sequential execution tasks
├── data/
│   └── customer_data.csv     # Mock customer profile metrics
├── src/
│   ├── __init__.py           # Package initializer
│   ├── agents.py             # CrewAI and LiteLLM initialization wrapper
│   ├── execution.py          # Export reports & simulate sync adapters
│   ├── guardrails.py         # CAN-SPAM, character counts, and safety checkers
│   ├── memory_manager.py     # Mem0 interface with local JSON fallbacks
│   └── pipeline.py           # Core pipeline orchestration flow
├── .env.example              # Template environment file
├── requirements.txt          # Python dependencies
└── run.py                    # Entrypoint execution CLI
```

---

## 🛠️ Installation & Setup

1.  **Clone this repository**:
    ```bash
    git clone https://github.com/mohitkumarr373/marketing-agent-os.git
    cd marketing-agent-os
    ```

2.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Setup Keys**:
    Create a `.env` file from the template:
    ```bash
    cp .env.example .env
    ```
    Add your API credentials inside `.env`:
    ```env
    OPENAI_API_KEY=sk-...
    MODEL_NAME=gpt-4o-mini
    ```

4.  **Run the Campaign pipeline**:
    ```bash
    python run.py
    ```

Check the generated Markdown files under `outputs/` for the final validated creatives and compliance logs.
