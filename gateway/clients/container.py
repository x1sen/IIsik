from dataclasses import dataclass

from gateway.clients.interfaces import (
    AnalyticsClient,
    AuditClient,
    FileStorageClient,
    HypothesisClient,
    IdeaPortalClient,
    IntegrationClient,
    NotificationClient,
    ProductClient,
    ReportClient,
    ResearchClient,
    RoadmapClient,
    UserClient,
)

@dataclass(frozen=True)
class ServiceClients:
    hypothesis: HypothesisClient
    research: ResearchClient
    report: ReportClient
    roadmap: RoadmapClient
    analytics: AnalyticsClient
    product: ProductClient
    user: UserClient
    notification: NotificationClient
    idea_portal: IdeaPortalClient
    file_storage: FileStorageClient
    audit: AuditClient
    integration: IntegrationClient
