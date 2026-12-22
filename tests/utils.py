from datetime import datetime, timezone, timedelta

def _active_regular_client(create_plan, create_client, remaining=8):
    plan = create_plan(classes_count=8, is_unlimited=False, days=30)
    client = create_client(
        plan_id=plan.id,
        is_unlimited_plan=False,
        remaining_classes=remaining,
        plan_started_at=datetime.now(timezone.utc),
        plan_expires_at=datetime.now(timezone.utc) + timedelta(days=30),
    )
    return plan, client