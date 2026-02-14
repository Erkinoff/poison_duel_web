from flask import Flask, render_template
from flask_socketio import SocketIO, emit
import random

app = Flask(name)
app.config['SECRET_KEY'] = 'secret!'
socketio = SocketIO(app, async_mode='eventlet')

players = []
poison_box = None
current_turn_index = 0
round_active = False

@app.route("/")
def index():
    return render_template("duel.html")

@socketio.on("join")
def join(data):
    username = data["username"]
    if username in players:
        return
    if len(players) >= 2:
        emit("room_full")
        return
    players.append(username)
    emit("update_players", players, broadcast=True)
    if len(players) == 2:
        emit("ready_to_start", broadcast=True)

@socketio.on("start_game")
def start_game():
    global poison_box, round_active, current_turn_index
    poison_box = random.randint(1, 10)
    round_active = True
    current_turn_index = 0
    emit("game_started", {"turn": players[current_turn_index]}, broadcast=True)

@socketio.on("player_choice")
def player_choice(data):
    global current_turn_index, round_active, poison_box
    if not round_active:
        return
    username = data["username"]
    number = data["number"]
    if username != players[current_turn_index]:
        return
    if number == poison_box:
        round_active = False
        loser = username
        winner = players[1 - current_turn_index]
        emit("game_over", {"winner": winner, "loser": loser, "poison": poison_box}, broadcast=True)
        return
    current_turn_index = 1 - current_turn_index
    emit("next_turn", {"turn": players[current_turn_index]}, broadcast=True)

if name == "main":
    socketio.run(app, host="0.0.0.0", port=5000)