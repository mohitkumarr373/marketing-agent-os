import os
import yaml
from dotenv import load_dotenv
from crewai import Agent, Task, Crew, Process
from langchain_openai import ChatOpenAI

load_dotenv()

class MarketingCrewManager:
    """
    Loads and configures agents and tasks from YAML configurations.
    Orchestrates the CrewAI process.
    """
    def __init__(self, agents_config_path="config/agents.yaml", tasks_config_path="config/tasks.yaml"):
        self.agents_config_path = agents_config_path
        self.tasks_config_path = tasks_config_path
        
        self.agents_config = self._load_yaml(self.agents_config_path)
        self.tasks_config = self._load_yaml(self.tasks_config_path)
        
        # Configure LLM
        model_name = os.getenv("MODEL_NAME", "gpt-4o-mini")
        api_key = os.getenv("OPENAI_API_KEY")
        
        # Fallback support if API key is not yet set
        if not api_key or api_key.startswith("your_"):
            print("[Warning] OPENAI_API_KEY is not configured. Running with mock/empty key configuration.")
            api_key = "mock-key"
            
        self.llm = ChatOpenAI(
            model=model_name,
            openai_api_key=api_key,
            temperature=0.7
        )

    def _load_yaml(self, path):
        if not os.path.exists(path):
            raise FileNotFoundError(f"Configuration file not found: {path}")
        with open(path, "r") as f:
            return yaml.safe_load(f)

    def build_crew(self, customer_data_path: str) -> Crew:
        """
        Creates and connects agents and tasks.
        Returns a Crew instance ready to kickoff.
        """
        # 1. Initialize Agents
        analyst = Agent(
            role=self.agents_config["data_analyst"]["role"],
            goal=self.agents_config["data_analyst"]["goal"],
            backstory=self.agents_config["data_analyst"]["backstory"],
            llm=self.llm,
            verbose=True
        )

        strategist = Agent(
            role=self.agents_config["marketing_strategist"]["role"],
            goal=self.agents_config["marketing_strategist"]["goal"],
            backstory=self.agents_config["marketing_strategist"]["backstory"],
            llm=self.llm,
            verbose=True
        )

        copywriter = Agent(
            role=self.agents_config["copywriter"]["role"],
            goal=self.agents_config["copywriter"]["goal"],
            backstory=self.agents_config["copywriter"]["backstory"],
            llm=self.llm,
            verbose=True
        )

        # 2. Initialize Tasks
        # Data Analysis Task
        analysis_desc = self.tasks_config["data_analysis_task"]["description"].format(
            customer_data_path=customer_data_path
        )
        task_analysis = Task(
            description=analysis_desc,
            expected_output=self.tasks_config["data_analysis_task"]["expected_output"],
            agent=analyst
        )

        # Marketing Strategy Task
        task_strategy = Task(
            description=self.tasks_config["campaign_strategy_task"]["description"],
            expected_output=self.tasks_config["campaign_strategy_task"]["expected_output"],
            agent=strategist
        )

        # Copywriting Task
        task_copy = Task(
            description=self.tasks_config["copywriting_task"]["description"],
            expected_output=self.tasks_config["copywriting_task"]["expected_output"],
            agent=copywriter
        )

        # 3. Create Crew
        crew = Crew(
            agents=[analyst, strategist, copywriter],
            tasks=[task_analysis, task_strategy, task_copy],
            process=Process.sequential,
            verbose=True
        )
        
        return crew
