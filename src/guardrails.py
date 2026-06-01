import re
import logging

logging.basicConfig(level=logging.INFO)

class GuardrailsManager:
    """
    Handles prompt and output moderation.
    Ensures generated campaign materials comply with legal requirements (anti-spam, PII leakage)
    and brand safety guidelines.
    """
    def __init__(self, enable_guardrails: bool = True, min_safety_score: float = 0.7):
        self.enabled = enable_guardrails
        self.min_safety_score = min_safety_score
        
        # Blacklisted words (offensive, overly spammy, or misleading words)
        self.blacklist_words = [
            "buy now click fast", "make million dollars", "100% free cash",
            "double your income", "viagra", "lottery winner", "congratulations you won"
        ]

    def validate_campaign(self, segment_name: str, channel: str, copy: str) -> dict:
        """
        Validates campaign copy against guardrails.
        Returns a dictionary indicating status (passed/failed) and lists of errors/warnings.
        """
        if not self.enabled:
            return {"passed": True, "errors": [], "warnings": ["Guardrails disabled by config."]}
        
        errors = []
        warnings = []
        
        # 1. Anti-Spam Compliance (CAN-SPAM act rules for email)
        if channel.lower() == "email":
            # Emails must have an unsubscribe mechanism
            unsubscribe_patterns = [r"unsubscribe", r"opt-out", r"optout", r"remove me", r"\[unsubscribe link\]"]
            has_unsubscribe = any(re.search(pat, copy, re.IGNORECASE) for pat in unsubscribe_patterns)
            if not has_unsubscribe:
                errors.append("CAN-SPAM Compliance Failure: Email copy must include an unsubscribe option.")

        # 2. PII Leakage Check (checking for standard pattern leaks like credit cards)
        # Credit Card (simple regex)
        cc_pattern = r"\b(?:\d[ -]*?){13,16}\b"
        if re.search(cc_pattern, copy):
            errors.append("Security Failure: Potential credit card number detected in generated copy.")
        
        # Social Security / national ID patterns
        ssn_pattern = r"\b\d{3}-\d{2}-\d{4}\b"
        if re.search(ssn_pattern, copy):
            errors.append("Security Failure: Potential SSN detected in generated copy.")

        # 3. Overly Spammy/Blacklisted Language Check
        for word in self.blacklist_words:
            if word.lower() in copy.lower():
                errors.append(f"Brand Failure: Copy contains blacklisted or spam-trigger phrase: '{word}'")

        # 4. Character Limit Warnings for SMS
        if channel.lower() in ["sms", "push"]:
            # SMS messages are usually limited to 160 characters
            if len(copy) > 160:
                warnings.append(f"SMS length warning: Copy is {len(copy)} characters, which exceeds the single SMS limit (160 characters). It will be split into multiple segments.")

        passed = len(errors) == 0
        
        logging.info(f"Guardrails scan complete for segment: {segment_name}. Status: {'PASSED' if passed else 'FAILED'}")
        
        return {
            "passed": passed,
            "errors": errors,
            "warnings": warnings,
            "safety_score": 1.0 if passed else max(0.0, 1.0 - (0.2 * len(errors)))
        }

    def sanitize_copy(self, copy: str) -> str:
        """
        Runs automated string cleanups (e.g. replacing placeholder discrepancies).
        """
        # Clean double spaces or common AI artifacts
        sanitized = re.sub(r' +', ' ', copy)
        return sanitized.strip()
