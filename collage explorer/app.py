from flask import Flask, render_template, session, request, jsonify, redirect, url_for
from uuid import uuid4

# Core game narrative and decision tree
GAME = {
	"campus_gate": {
		"text": "You stand at the grand gates of the College. Where will you go?",
		"options": [
			{"id": "library", "label": "Go to the Library"},
			{"id": "cafeteria", "label": "Visit the Cafeteria"},
			{"id": "sports", "label": "Head to the Sports Ground"},
			{"id": "cultural", "label": "Enter the Cultural Club"},
		],
	},
	"library": {
		"text": "Quiet aisles and the scent of old pages. A quest whispers among the stacks...",
		"options": [
			{"id": "search_rare", "label": "Search for the rare book"},
			{"id": "study", "label": "Study quietly"},
			{"id": "back", "label": "Return to Campus Gate"},
		],
	},
	"cafeteria": {
		"text": "The cafeteria buzzes with chatter and clatter. What's the move?",
		"options": [
			{"id": "join_club", "label": "Chat and join a club"},
			{"id": "enjoy_food", "label": "Enjoy signature snacks"},
			{"id": "back", "label": "Return to Campus Gate"},
		],
	},
	"sports": {
		"text": "Cheers erupt from the stands. The field calls to you.",
		"options": [
			{"id": "practice", "label": "Practice your favorite sport"},
			{"id": "watch", "label": "Watch the inter-college match"},
			{"id": "back", "label": "Return to Campus Gate"},
		],
	},
	"cultural": {
		"text": "Music, rhythm, and colors. The Cultural Club is alive!",
		"options": [
			{"id": "dance", "label": "Join the dance troupe"},
			{"id": "singing", "label": "Try a singing solo"},
			{"id": "organize", "label": "Organize a cultural event"},
			{"id": "back", "label": "Return to Campus Gate"},
		],
	},
}

# Outcome nodes (endings)
ENDINGS = {
	"rare_success": {
		"title": "Archivist of Legends",
		"text": "You find the rare tome tucked behind a false panel. The librarian crowns you the Archivist of Legends!",
		"achievement": "Found the Rare Tome",
	},
	"rare_fail": {
		"title": "Dusty Detour",
		"text": "You search for hours but only find dust bunnies. Maybe next time.",
		"achievement": None,
	},
	"studied": {
		"title": "Quiet Triumph",
		"text": "You master a tricky concept. Confidence +10.",
		"achievement": "Bookworm",
	},
	"club_joined": {
		"title": "New Connections",
		"text": "You join a vibrant club and make instant friends.",
		"achievement": "Club Buddy",
	},
	"foodie": {
		"title": "Snack Star",
		"text": "The chef notices your love for food and names a combo after you!",
		"achievement": "Cafeteria Celebrity",
	},
	"sports_practice": {
		"title": "Field Focus",
		"text": "Your practice pays off. The coach invites you to tryouts.",
		"achievement": "Athlete in Making",
	},
	"sports_watch": {
		"title": "Tactical Eye",
		"text": "You learn strategies from the stands, making friends with superfans.",
		"achievement": None,
	},
	"dance_star": {
		"title": "Stage Blaze",
		"text": "Your freestyle sets the stage on fire. You trend on campus!",
		"achievement": "Dance Dynamo",
	},
	"singing_star": {
		"title": "Voice of the Fest",
		"text": "You hit the high note and the crowd goes wild.",
		"achievement": "Melody Maker",
	},
	"event_master": {
		"title": "Master Organizer",
		"text": "The event runs flawlessly under your lead. You earn campus-wide respect.",
		"achievement": "Event Maestro",
	},
}


def create_app():
	app = Flask(__name__)
	app.config["SECRET_KEY"] = str(uuid4())

	@app.route("/")
	def index():
		# Initialize game state if not present
		if "game_state" not in session:
			session["game_state"] = {
				"location": "campus_gate",
				"history": [],
				"achievements": [],
			}
		return render_template("index.html")

	@app.route("/state")
	def state():
		gs = session.get("game_state")
		if not gs:
			return redirect(url_for("index"))
		location = gs.get("location", "campus_gate")
		node = GAME.get(location)
		return jsonify({
			"location": location,
			"node": node,
			"history": gs.get("history", []),
			"achievements": gs.get("achievements", []),
			"is_ending": False,
		})

	@app.route("/choice", methods=["POST"])
	def choice():
		payload = request.get_json(silent=True) or {}
		choice_id = payload.get("id")
		gs = session.get("game_state") or {}
		location = gs.get("location", "campus_gate")

		# Navigation logic
		if location == "campus_gate":
			if choice_id == "library":
				gs["location"] = "library"
			elif choice_id == "cafeteria":
				gs["location"] = "cafeteria"
			elif choice_id == "sports":
				gs["location"] = "sports"
			elif choice_id == "cultural":
				gs["location"] = "cultural"
			else:
				pass
		elif location == "library":
			if choice_id == "search_rare":
				ending_key = "rare_success" if uuid4().int % 2 == 0 else "rare_fail"
				return _enter_ending(gs, ending_key)
			elif choice_id == "study":
				return _enter_ending(gs, "studied")
			elif choice_id == "back":
				gs["location"] = "campus_gate"
		elif location == "cafeteria":
			if choice_id == "join_club":
				return _enter_ending(gs, "club_joined")
			elif choice_id == "enjoy_food":
				return _enter_ending(gs, "foodie")
			elif choice_id == "back":
				gs["location"] = "campus_gate"
		elif location == "sports":
			if choice_id == "practice":
				return _enter_ending(gs, "sports_practice")
			elif choice_id == "watch":
				return _enter_ending(gs, "sports_watch")
			elif choice_id == "back":
				gs["location"] = "campus_gate"
		elif location == "cultural":
			if choice_id == "dance":
				return _enter_ending(gs, "dance_star")
			elif choice_id == "singing":
				return _enter_ending(gs, "singing_star")
			elif choice_id == "organize":
				return _enter_ending(gs, "event_master")
			elif choice_id == "back":
				gs["location"] = "campus_gate"

		# Log history
		gs.setdefault("history", []).append({
			"from": location,
			"choice": choice_id,
			"to": gs.get("location")
		})
		session["game_state"] = gs
		node = GAME.get(gs["location"]) 
		return jsonify({
			"location": gs["location"],
			"node": node,
			"history": gs.get("history", []),
			"achievements": gs.get("achievements", []),
			"is_ending": False,
		})

	def _enter_ending(gs, ending_key):
		ending = ENDINGS[ending_key]
		ach = ending.get("achievement")
		if ach and ach not in gs.setdefault("achievements", []):
			gs["achievements"].append(ach)
		session["game_state"] = gs
		return jsonify({
			"ending_key": ending_key,
			"ending": ending,
			"achievements": gs.get("achievements", []),
			"is_ending": True,
		})

	@app.route("/restart", methods=["POST"])
	def restart():
		session["game_state"] = {
			"location": "campus_gate",
			"history": [],
			"achievements": [],
		}
		return jsonify({"ok": True})

	return app


if __name__ == "__main__":
	app = create_app()
	app.run(host="0.0.0.0", port=5000, debug=True)


