import datetime
from flask import Blueprint, jsonify, request
from database import db
from models import Planning, Coach
from sqlalchemy import desc

planning_bp = Blueprint('planning', __name__, url_prefix='/api/plannings')


@planning_bp.route('/<int:coach_id>', methods=['GET'])
def get_planning_by_coach(coach_id):
    try:
        print(f"🔍 Recherche planning pour coach_id: {coach_id}")

        # Vérifier si le coach existe
        coach = Coach.query.get(coach_id)
        if not coach:
            return jsonify({
                "success": False,
                "error": f"Coach avec ID {coach_id} non trouvé"
            }), 404

        # ✅ CORRECTION : Récupérer TOUS les plannings du coach, triés par date
        plannings = Planning.query.filter_by(coach_id=coach_id) \
            .order_by(Planning.date.asc()) \
            .all()

        print(f"📊 Nombre de plannings trouvés: {len(plannings)}")

        planning_list = []
        for planning in plannings:
            print(f"📅 Planning ID: {planning.id}, Date: {planning.date}, Session: {planning.session}")

            planning_data = {
                'id': planning.id,
                'date': planning.date.isoformat() if planning.date else None,
                'session': planning.session or 'Session non définie',
                'coach_id': planning.coach_id,
                'coach_nom': f"{coach.prenom} {coach.nom}"
            }
            planning_list.append(planning_data)

        return jsonify({
            "success": True,
            "coach_name": f"{coach.prenom} {coach.nom}",
            "count": len(planning_list),
            "plannings": planning_list  # ✅ Retourne TOUS les plannings
        }), 200

    except Exception as e:
        print(f"❌ Erreur récupération planning: {str(e)}")
        return jsonify({
            "success": False,
            "error": f"Erreur récupération planning: {str(e)}"
        }), 500


# Route pour debug - voir tous les plannings de la base
@planning_bp.route('/debug/all', methods=['GET'])
def debug_all_plannings():
    """Route pour voir TOUS les plannings de la base"""
    try:
        all_plannings = Planning.query.order_by(Planning.coach_id, Planning.date).all()

        result = []
        for p in all_plannings:
            coach = Coach.query.get(p.coach_id)
            result.append({
                'id': p.id,
                'date': p.date.isoformat() if p.date else None,
                'session': p.session,
                'coach_id': p.coach_id,
                'coach_name': f"{coach.prenom} {coach.nom}" if coach else 'Inconnu'
            })

        return jsonify({
            "total_plannings": len(all_plannings),
            "plannings_by_coach": result
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# Route pour voir les plannings d'un coach spécifique (version debug)
@planning_bp.route('/debug/coach/<int:coach_id>', methods=['GET'])
def debug_coach_plannings(coach_id):
    """Route debug pour voir exactement ce qui est récupéré pour un coach"""
    try:
        print(f"🔍 DEBUG - Recherche planning pour coach_id: {coach_id}")

        # Compter le nombre total
        total_count = Planning.query.filter_by(coach_id=coach_id).count()
        print(f"📊 DEBUG - Total plannings en base: {total_count}")

        # Récupérer tous
        plannings = Planning.query.filter_by(coach_id=coach_id).all()

        planning_details = []
        for p in plannings:
            planning_details.append({
                'planning_id': p.id,
                'date': p.date.isoformat() if p.date else None,
                'session': p.session,
                'coach_id': p.coach_id
            })

        return jsonify({
            "coach_id": coach_id,
            "total_in_database": total_count,
            "plannings_retrieved": len(plannings),
            "plannings": planning_details
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500