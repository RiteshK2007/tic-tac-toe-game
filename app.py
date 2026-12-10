
import os

from flask import (
    Flask, render_template, request,
    redirect, url_for, session
)

app = Flask(__name__)

# Secret key for secure Flask sessions.
# We will set a stronger secret on Render later.
app.secret_key = os.environ.get(
    "SECRET_KEY",
    "local-development-key-change-before-deploy"
)


def new_game(mode="ai"):
    session["board"] = [""] * 9
    session["player"] = "X"
    session["mode"] = mode
    session["game_over"] = False

    if mode == "ai":
        session["message"] = "Your turn! You are X"
    else:
        session["message"] = "Player X's turn"


def check_winner(board):
    combinations = [
        [0, 1, 2],
        [3, 4, 5],
        [6, 7, 8],
        [0, 3, 6],
        [1, 4, 7],
        [2, 5, 8],
        [0, 4, 8],
        [2, 4, 6]
    ]

    for a, b, c in combinations:
        if board[a] == board[b] == board[c] != "":
            return board[a]

    return None


# Minimax AI algorithm
def minimax(board, ai_turn):
    winner = check_winner(board)

    if winner == "O":
        return 10

    if winner == "X":
        return -10

    if "" not in board:
        return 0

    if ai_turn:
        best_score = -100

        for i in range(9):
            if board[i] == "":
                board[i] = "O"
                score = minimax(board, False)
                board[i] = ""
                best_score = max(best_score, score)

        return best_score

    else:
        best_score = 100

        for i in range(9):
            if board[i] == "":
                board[i] = "X"
                score = minimax(board, True)
                board[i] = ""
                best_score = min(best_score, score)

        return best_score


def ai_move(board):
    best_score = -100
    best_move = None

    for i in range(9):
        if board[i] == "":
            board[i] = "O"
            score = minimax(board, False)
            board[i] = ""

            if score > best_score:
                best_score = score
                best_move = i

    if best_move is not None:
        board[best_move] = "O"


@app.route("/", methods=["GET", "POST"])
def home():

    # Give every new visitor a separate game.
    if "board" not in session:
        new_game()

    if request.method == "POST":

        if "change_mode" in request.form:

            selected_mode = request.form.get("mode")

            if selected_mode in ["ai", "two"]:
                new_game(selected_mode)

        elif "reset" in request.form:

            new_game(session.get("mode", "ai"))

        elif "cell" in request.form:

            if not session["game_over"]:

                try:
                    index = int(request.form["cell"])
                    board = session["board"].copy()
                    player = session["player"]
                    mode = session["mode"]

                    if 0 <= index < 9 and board[index] == "":

                        board[index] = player
                        winner = check_winner(board)

                        if winner:

                            if mode == "ai":
                                message = "You Win!" if winner == "X" else "AI Wins!"
                            else:
                                message = "Player " + winner + " Wins!"

                            session["game_over"] = True

                        elif "" not in board:

                            message = "It's a Draw!"
                            session["game_over"] = True

                        elif mode == "ai":

                            ai_move(board)

                            winner = check_winner(board)

                            if winner == "O":
                                message = "AI Wins! Better luck next time."
                                session["game_over"] = True

                            elif "" not in board:
                                message = "It's a Draw!"
                                session["game_over"] = True

                            else:
                                session["player"] = "X"
                                message = "Your turn! You are X"

                        else:

                            player = "O" if player == "X" else "X"
                            session["player"] = player
                            message = "Player " + player + "'s turn"

                        session["board"] = board
                        session["message"] = message

                except ValueError:
                    pass

        return redirect(url_for("home"))

    return render_template(
        "index.html",
        board=session["board"],
        message=session["message"],
        game_over=session["game_over"],
        mode=session["mode"]
    )


if __name__ == "__main__":
    app.run(debug=True)
