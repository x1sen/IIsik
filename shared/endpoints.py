"""Local HTTP endpoints for the twelve Lab 3 services."""

import os

SERVICES = {
    "analytics": (8001, "Analytics", "seed_analytics_db"),
    "audit": (8002, "Audit", "seed_audit_db"),
    "file_storage": (8003, "FileStorage", "seed_file_storage_db"),
    "hypothesis": (8004, "Hypothesis", "seed_hypothesis_db"),
    "idea_portal": (8005, "IdeaPortal", "seed_idea_db"),
    "integration": (8006, "Integration", "seed_integration_db"),
    "notification": (8007, "Notification", "seed_notification_db"),
    "product": (8008, "Product", "seed_product_db"),
    "report": (8009, "Report", "seed_report_db"),
    "research": (8010, "Research", "seed_research_db"),
    "roadmap": (8011, "Roadmap", "seed_roadmap_db"),
    "user": (8012, "User", "seed_user_db"),
}


def service_port(name: str) -> int:
    return int(os.environ.get(f"PDP_{name.upper()}_PORT", SERVICES[name][0]))


def service_url(name: str) -> str:
    return os.environ.get(f"PDP_{name.upper()}_URL", f"http://127.0.0.1:{service_port(name)}")
