"""Начальные данные Analytics Service."""
import sqlite3


def seed_analytics_db(conn: sqlite3.Connection) -> None:
    if conn.execute("SELECT COUNT(*) FROM dashboard_metrics").fetchone()[0] > 0:
        conn.execute("UPDATE dashboard_metrics SET metric_type = 'P1_HYPOTHESES_COUNT', value = 1.0 WHERE id = 'met-002' AND metric_type = 'P1_INITIATIVES_COUNT' AND product_id = 'prod-001' AND period = '2026-Q4'")
        conn.execute("UPDATE analytics_read_model SET status = 'IN_BACKLOG' WHERE hypothesis_id = 'hyp-002' AND status = 'CONFIRMED'")
        conn.commit()
        return
    conn.executemany(
        "INSERT INTO dashboard_metrics (id, metric_type, product_id, period, value) VALUES (?, ?, ?, ?, ?)",
        [
            ("met-001", "CONVERSION_RATE", "prod-001", "2026-Q4", 0.42),
            ("met-002", "P1_HYPOTHESES_COUNT", "prod-001", "2026-Q4", 1.0),
            ("met-003", "AVG_VALIDATION_DAYS", "prod-002", "2026-Q4", 11.5),
        ],
    )
    conn.executemany(
        "INSERT INTO analytics_read_model (hypothesis_id, product_id, status, priority, rice_score, updated_at) VALUES (?, ?, ?, ?, ?, ?)",
        [
            ("hyp-001", "prod-001", "VALIDATION", "P1", 144.0, "2026-10-03T09:00:00Z"),
            ("hyp-002", "prod-002", "IN_BACKLOG", "P1", 120.0, "2026-10-14T18:05:00Z"),
        ],
    )
    conn.commit()
