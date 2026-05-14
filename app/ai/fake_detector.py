
import re


class FakeJobDetector:

    def __init__(self):

        self.suspicious_keywords = [
            "urgent hiring",
            "quick money",
            "easy money",
            "crypto",
            "bitcoin",
            "investment",
            "payment required",
            "registration fee",
            "send money",
            "telegram only",
            "whatsapp only",
            "immediate joining",
            "work from home and earn",
            "limited slots"
        ]

        self.suspicious_domains = [
            "gmail.com",
            "yahoo.com",
            "hotmail.com",
            "outlook.com"
        ]

    def analyze(self, text):

        text_lower = text.lower()

        risk_score = 0
        reasons = []

        # Keyword checks
        for keyword in self.suspicious_keywords:

            if keyword in text_lower:
                risk_score += 10
                reasons.append(
                    f"Suspicious keyword: {keyword}"
                )

        # Email extraction
        emails = re.findall(
            r'[\w\.-]+@[\w\.-]+',
            text
        )

        for email in emails:

            domain = email.split("@")[-1]

            if domain in self.suspicious_domains:

                risk_score += 15

                reasons.append(
                    f"Non-corporate email used: {email}"
                )

        # Unrealistic salary detection
        salary_patterns = re.findall(
            r'\$?\d{4,}',
            text.replace(",", "")
        )

        for salary in salary_patterns:

            try:

                value = int(
                    salary.replace("$", "")
                )

                if value > 15000:

                    risk_score += 15

                    reasons.append(
                        f"Unrealistic salary detected: {salary}"
                    )

            except:
                pass

        # Determine result
        if risk_score >= 60:

            result = "HIGH RISK SCAM"

        elif risk_score >= 30:

            result = "POSSIBLY FAKE"

        else:

            result = "LIKELY REAL"

        confidence = min(risk_score, 100)

        return {
            "result": result,
            "confidence": confidence,
            "reasons": reasons
        }