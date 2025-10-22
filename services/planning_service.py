from models import Planning, Coach, db
from datetime import datetime

def assign_coach(date, session):
    # On prend le coach avec le moins de sessions planifiées ce jour
    coaches = Coach.query.all()
    best_coach = None
    min_sessions = float('inf')
    for c in coaches:
        sessions_count = Planning.query.filter_by(coach_id=c.id, date=date).count()
        if sessions_count < min_sessions:
            min_sessions = sessions_count
            best_coach = c
    if best_coach:
        planning = Planning(date=date, session=session, coach_id=best_coach.id)
        db.session.add(planning)
        db.session.commit()
        return planning
    return None
