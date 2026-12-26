"""Server-owned moves and state for live two-player browser games."""

import random

from django.db import transaction
from django.utils import timezone

from .models import GameRoom, GameScore

ROOM_GAMES = {"snakes_ladders", "ludo", "block_blast"}
ROOM_CODE_CHARS = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
BLOCK_SHAPES = [
    [[0, 0]], [[0, 0], [0, 1]], [[0, 0], [1, 0]],
    [[0, 0], [0, 1], [1, 0], [1, 1]],
    [[0, 0], [0, 1], [0, 2]], [[0, 0], [1, 0], [2, 0]],
    [[0, 0], [1, 0], [1, 1]], [[0, 0], [0, 1], [1, 1]],
    [[0, 0], [0, 1], [0, 2], [1, 1]], [[0, 0], [1, 0], [2, 0], [2, 1]],
]
SNAKE_JUMPS = {4: 25, 13: 46, 33: 49, 42: 63, 50: 69, 62: 81, 74: 92,
               27: 5, 40: 3, 43: 18, 54: 31, 66: 45, 76: 58, 89: 53, 99: 41}


def new_room_state(game):
    state = {"turn": 0, "winner": None, "scores": [0, 0], "started_at": None}
    if game == "snakes_ladders":
        state.update({"positions": [0, 0], "die": None, "turn_count": 0})
    elif game == "ludo":
        state.update({"pieces": [[-1] * 4, [-1] * 4], "die": None, "moves": 0})
    elif game == "block_blast":
        state.update({
            "boards": [[0] * 64, [0] * 64],
            "pieces": [[random.randrange(len(BLOCK_SHAPES)) for _ in range(3)] for _ in range(2)],
            "duration": 120,
            "blocked": [False, False],
        })
    return state


def token_hash(token):
    import hashlib

    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def make_room_code():
    return "".join(random.SystemRandom().choice(ROOM_CODE_CHARS) for _ in range(6))


def player_side(room, token):
    hashed = token_hash(token or "")
    if hashed == room.host_token_hash:
        return 0
    if room.guest_token_hash and hashed == room.guest_token_hash:
        return 1
    return None


def room_payload(room, side):
    names = [room.host_name, room.guest_name]
    return {
        "ok": True,
        "code": room.code,
        "game": room.game,
        "status": room.status,
        "side": side,
        "you": names[side],
        "opponent": names[1 - side] if names[1 - side] else "Waiting for a player",
        "state": room.state,
        "revision": room.revision,
    }


def finish_room(room):
    room.status = "finished"
    room.state["finished_at"] = int(timezone.now().timestamp())
    winner = room.state.get("winner")
    scores = room.state.get("scores", [0, 0])
    for side, name in enumerate([room.host_name, room.guest_name]):
        if not name:
            continue
        score = int(scores[side] or 0)
        if winner == side:
            score += 1000
        GameScore.objects.update_or_create(
            attempt_id=f"room-{room.code}-{side}",
            defaults={
                "game": room.game,
                "player_name": name,
                "score": max(0, min(score, 20000)),
                "streak": 1 if winner == side else 0,
                "questions_answered": room.state.get("turn_count", room.state.get("moves", 0)),
                "duration_seconds": int(timezone.now().timestamp()) - int(room.state.get("started_at") or 0),
                "ended_reason": "completed",
                "is_public": True,
            },
        )


def available_ludo_moves(pieces, die):
    if die is None:
        return []
    return [
        index for index, position in enumerate(pieces)
        if (position == -1 and die == 6) or (0 <= position < 28)
    ]


def can_place(shape_index, board, row, col):
    shape = BLOCK_SHAPES[shape_index]
    return all(
        0 <= row + dy < 8 and 0 <= col + dx < 8 and not board[(row + dy) * 8 + col + dx]
        for dy, dx in shape
    )


def apply_room_action(room, side, payload):
    """Apply one validated action to a locked room; return a user-safe error or None."""
    action = payload.get("action")
    state = room.state
    if room.status != "playing":
        return "Waiting for the other player to join." if room.status == "waiting" else "This match has finished."

    if action == "leave":
        state["winner"] = 1 - side
        finish_room(room)
        room.state = state
        room.revision += 1
        room.save(update_fields=["state", "status", "revision", "updated_at"])
        return None

    if room.game == "snakes_ladders":
        if action != "roll":
            return "Roll the die to take your turn."
        if state["turn"] != side:
            return "It is your opponent's turn."
        die = random.randint(1, 6)
        next_position = state["positions"][side] + die
        if next_position <= 100:
            state["positions"][side] = SNAKE_JUMPS.get(next_position, next_position)
        state["die"] = die
        state["scores"][side] = state["positions"][side] * 10
        state["turn_count"] += 1
        if state["positions"][side] == 100:
            state["winner"] = side
            finish_room(room)
        else:
            state["turn"] = 1 - side

    elif room.game == "ludo":
        if action == "roll":
            if state["turn"] != side:
                return "It is your opponent's turn."
            if state["die"] is not None:
                return "Choose one of your highlighted pieces."
            die = random.randint(1, 6)
            state["die"] = die
            state["legal_moves"] = available_ludo_moves(state["pieces"][side], die)
            if not state["legal_moves"]:
                state["die"] = None
                state.pop("legal_moves", None)
                state["turn"] = 1 - side
                state["moves"] += 1
            else:
                state["last_roll"] = die
        elif action == "move":
            if state["turn"] != side or state["die"] is None:
                return "Roll the die before choosing a piece."
            try:
                piece_index = int(payload.get("piece"))
            except (TypeError, ValueError):
                return "Choose a valid piece."
            if piece_index not in state.get("legal_moves", []):
                return "That piece cannot move with this roll."
            die = state["die"]
            position = state["pieces"][side][piece_index]
            destination = 0 if position == -1 else (28 if position + die >= 28 else position + die)
            state["pieces"][side][piece_index] = destination
            if destination < 28 and destination not in {0, 7, 14, 21}:
                state["pieces"][1 - side] = [
                    -1 if rival == destination else rival for rival in state["pieces"][1 - side]
                ]
            state["scores"][side] = sum(150 if piece == 28 else max(piece, 0) * 3 for piece in state["pieces"][side])
            state["moves"] += 1
            state["die"] = None
            state.pop("legal_moves", None)
            if all(piece == 28 for piece in state["pieces"][side]):
                state["winner"] = side
                finish_room(room)
            else:
                state["turn"] = 1 - side
        else:
            return "Unknown Ludo move."

    elif room.game == "block_blast":
        if action != "place":
            return "Choose a shape and board position."
        if state.get("blocked", [False, False])[side]:
            return "No current shape fits your board. Wait for the match to finish."
        try:
            piece_index = int(payload.get("piece"))
            row = int(payload.get("row"))
            col = int(payload.get("col"))
        except (TypeError, ValueError):
            return "Choose a valid shape and board position."
        if not 0 <= piece_index < 3 or not 0 <= row < 8 or not 0 <= col < 8:
            return "That placement is outside the board."
        shape_id = state["pieces"][side][piece_index]
        board = state["boards"][side]
        if shape_id is None:
            return "That shape was already used."
        if not can_place(shape_id, board, row, col):
            return "That shape does not fit there."
        shape = BLOCK_SHAPES[shape_id]
        for dy, dx in shape:
            board[(row + dy) * 8 + col + dx] = side + 1
        state["scores"][side] += len(shape) * 10
        full_rows = [r for r in range(8) if all(board[r * 8 + c] for c in range(8))]
        full_cols = [c for c in range(8) if all(board[r * 8 + c] for r in range(8))]
        cleared = {(r * 8 + c) for r in full_rows for c in range(8)}
        cleared.update((r * 8 + c) for c in full_cols for r in range(8))
        for cell in cleared:
            board[cell] = 0
        state["scores"][side] += (len(full_rows) + len(full_cols)) * 100
        state["pieces"][side][piece_index] = random.randrange(len(BLOCK_SHAPES))
        state["moves"] = state.get("moves", 0) + 1
        state["blocked"][side] = not any(
            can_place(shape_id, board, start_row, start_col)
            for shape_id in state["pieces"][side]
            for start_row in range(8)
            for start_col in range(8)
        )
        if int(timezone.now().timestamp()) >= state["started_at"] + state["duration"]:
            state["winner"] = None if state["scores"][0] == state["scores"][1] else int(state["scores"][1] > state["scores"][0])
            finish_room(room)
    else:
        return "This game does not support online rooms."

    room.state = state
    room.revision += 1
    room.save(update_fields=["state", "status", "revision", "updated_at"])
    return None


def lock_room(code):
    return GameRoom.objects.select_for_update().filter(code=code).first()


@transaction.atomic
def expire_block_match(room):
    if room.game == "block_blast" and room.status == "playing":
        deadline = int(room.state.get("started_at") or 0) + int(room.state.get("duration", 120))
        if int(timezone.now().timestamp()) >= deadline:
            scores = room.state.get("scores", [0, 0])
            room.state["winner"] = None if scores[0] == scores[1] else int(scores[1] > scores[0])
            finish_room(room)
            room.revision += 1
            room.save(update_fields=["state", "status", "revision", "updated_at"])
    return room
