import os
import json
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)

class ExecutionConnector:
    """
    Simulates the execution of marketing campaigns (e.g., syncing cohorts to Klaviyo/Slack,
    exporting payloads, or running API Webhooks).
    """
    def __init__(self, output_dir="outputs"):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def export_campaign_report(self, raw_report: str, guardrail_results: list) -> str:
        """
        Exports the final consolidated campaign text report and compliance checks.
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"campaign_report_{timestamp}.md"
        filepath = os.path.join(self.output_dir, filename)
        
        # Build document structure
        content = []
        content.append("# AI Marketing OS: Campaign Execution Report")
        content.append(f"**Execution Time:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        content.append("\n## 1. Compliance Guardrails Log")
        
        all_passed = True
        for res in guardrail_results:
            status = "PASSED" if res["passed"] else "FAILED"
            content.append(f"- **Segment:** `{res['segment']}` | **Channel:** `{res['channel']}` | **Status:** `{status}`")
            if res["errors"]:
                all_passed = False
                for err in res["errors"]:
                    content.append(f"  - ❌ *Error:* {err}")
            if res["warnings"]:
                for warn in res["warnings"]:
                    content.append(f"  - ⚠️ *Warning:* {warn}")
        
        content.append(f"\n**Overall Compliance Status:** {'✅ APPROVED' if all_passed else '❌ REJECTED'}")
        content.append("\n---\n")
        content.append("## 2. Generated Creative Materials")
        content.append(raw_report)
        
        with open(filepath, "w") as f:
            f.write("\n".join(content))
        
        logging.info(f"Campaign execution report exported to: {filepath}")
        return filepath

    def mock_api_sync(self, segment: str, channel: str, copy: str) -> bool:
        """
        Mocks syncing data/campaign details to a remote endpoint.
        """
        logging.info(f"Initiating Mock Sync to external server for segment: '{segment}' via channel: '{channel}'...")
        # Simulate API request payload
        payload = {
            "sync_event": "marketing_campaign_trigger",
            "segment_name": segment,
            "channel": channel,
            "message_body": copy,
            "sent_at": datetime.utcnow().isoformat()
        }
        
        # In a real setup, this would be requests.post("https://api.multiwoven.com/syncs", json=payload)
        logging.info(f"Successfully simulated sync dispatch. Payload size: {len(json.dumps(payload))} bytes.")
        return True
