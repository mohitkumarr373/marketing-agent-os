import os
import re
import logging
import pandas as pd
from src.agents import MarketingCrewManager
from src.memory_manager import MemoryManager
from src.guardrails import GuardrailsManager
from src.execution import ExecutionConnector

logging.basicConfig(level=logging.INFO)

class MarketingPipeline:
    """
    Orchestrates the entire execution flow:
    Ingestion -> Agent Planning & Copy Generation -> Guardrails Safety Scan -> Execution -> Memory Storage
    """
    def __init__(self):
        self.memory = MemoryManager()
        self.guardrails = GuardrailsManager(
            enable_guardrails=os.getenv("ENABLE_GUARDRAILS", "true").lower() == "true"
        )
        self.executor = ExecutionConnector()
        self.crew_manager = MarketingCrewManager()

    def run(self, customer_data_path="data/customer_data.csv"):
        logging.info("Starting Marketing Agent OS Pipeline...")
        
        # 1. Ingest customer data and check shape
        if not os.path.exists(customer_data_path):
            raise FileNotFoundError(f"Customer data file not found: {customer_data_path}")
        
        df = pd.read_csv(customer_data_path)
        logging.info(f"Successfully loaded customer database. Shape: {df.shape}")
        
        # 2. Retrieve brand memory guidelines
        brand_memory = self.memory.search_memories("brand_identity", "tone rules compliance")
        logging.info(f"Retrieved brand memory guidelines: '{brand_memory or 'No existing rules. Using defaults.'}'")
        
        # 3. Kickoff AI Agents
        crew = self.crew_manager.build_crew(customer_data_path)
        logging.info("Kicking off CrewAI agents process. This runs sequentially...")
        raw_output = crew.kickoff()
        
        # 4. Parse Generated Campaigns for Guardrail scans
        # We search the output for segments to validate separately.
        # If parsing fails, we scan the whole block as a single entity.
        segments = ["High-Value VIPs", "Churn-Risk Customers", "Frequent Tech Buyers"]
        guardrail_logs = []
        
        for seg in segments:
            # Look for channel specific blocks in the AI's output
            email_copy = self._extract_section(raw_output, f"{seg}.*?Email")
            sms_copy = self._extract_section(raw_output, f"{seg}.*?SMS")
            
            # Check Email Copy
            if email_copy:
                res_email = self.guardrails.validate_campaign(seg, "email", email_copy)
                res_email["segment"] = seg
                res_email["channel"] = "email"
                guardrail_logs.append(res_email)
            
            # Check SMS Copy
            if sms_copy:
                res_sms = self.guardrails.validate_campaign(seg, "sms", sms_copy)
                res_sms["segment"] = seg
                res_sms["channel"] = "sms"
                guardrail_logs.append(res_sms)
        
        # Fallback if specific extraction yielded nothing (e.g. LLM formatted differently)
        if not guardrail_logs:
            logging.warning("Could not isolate segment-specific blocks in output. Scanning entire block.")
            res_all = self.guardrails.validate_campaign("All Segments", "email", raw_output)
            res_all["segment"] = "All Segments"
            res_all["channel"] = "email"
            guardrail_logs.append(res_all)

        # 5. Export campaign execution report
        report_file = self.executor.export_campaign_report(raw_output, guardrail_logs)
        
        # 6. Store campaign history in Memory (Mem0) for future optimization
        campaign_summary = f"Executed marketing campaign at {report_file}. Segments targeted: {', '.join(segments)}."
        self.memory.add_memory(
            user_id="campaign_history",
            memory_text=campaign_summary,
            metadata={"status": "executed", "report_path": report_file}
        )
        
        # 7. Mock API triggers for passed campaigns
        all_passed = True
        for log in guardrail_logs:
            if log["passed"]:
                self.executor.mock_api_sync(log["segment"], log["channel"], "Copy passed validation checks.")
            else:
                all_passed = False
                logging.error(f"Execution BLOCKED for {log['segment']} - {log['channel']} due to guardrail violations.")
                
        logging.info("Marketing Agent OS Pipeline finished.")
        return {
            "status": "success" if all_passed else "success_with_blocked_items",
            "report_path": report_file,
            "all_campaigns_approved": all_passed
        }

    def _extract_section(self, text, pattern):
        """Helper to find and return text fragments corresponding to segments."""
        match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
        if match:
            # Capture surrounding text up to 1000 characters
            start = match.start()
            return text[start:start+1000]
        return ""
