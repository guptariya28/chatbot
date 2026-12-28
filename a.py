# history.py - the 3 chat history routes
import csv
import os
from datetime import datetime

from flask import Blueprint, current_app, request, jsonify, session

from csv_logger import APP_NAMES, CHAT_LOG_FILE_PATH
from push_log import CHAT_LOG_TABLE, get_connection

history_bp = Blueprint("history", __name__)


def get_rows(email, names):
    # all saved messages of ONE user: MySQL (pushed) + CSV (not pushed yet)
    if not email or not names:
        return []

    rows = {}       # MESSAGE_ID -> row, so nothing shows twice

    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        marks = ", ".join(["%s"] * len(names))
        cursor.execute(f"SELECT * FROM {CHAT_LOG_TABLE} "
                       f"WHERE USER_EMAIL = %s AND APP_NAME IN ({marks}) "
                       f"ORDER BY LOG_TIMESTAMP DESC LIMIT 200", tuple([email] + names))
        for row in cursor.fetchall():
            rows[row["MESSAGE_ID"]] = row
    except Exception as error:
        print("History: could not read MySQL:", error)
    finally:
        if conn:
            conn.close()

    if os.path.exists(CHAT_LOG_FILE_PATH):
        with open(CHAT_LOG_FILE_PATH, newline="", encoding="utf-8-sig") as file:
            for row in csv.DictReader(file):
                if row["USER_EMAIL"] == email and row["APP_NAME"] in names:
                    rows[row["MESSAGE_ID"]] = row

    # oldest first
    return sorted(rows.values(), key=lambda row: str(row["LOG_TIMESTAMP"]))


@history_bp.get("/api/history/<category>")
def history_list(category):
    user_name, email = current_app.config["GET_USER"]()

    # the APP_NAME values of this bot
    modes = {}
    for (key, mode), name in APP_NAMES.items():
        if key == category:
            modes[name] = mode

    chats = {}
    for row in get_rows(email, list(modes)):
        chat_key = row["CONVO_ID"] + row["APP_NAME"]
        if chat_key not in chats:                       # first question = title
            chats[chat_key] = {"conversation_id": row["CONVO_ID"],
                               "mode": modes[row["APP_NAME"]],
                               "title": row["QUESTION"]}
        # saved times are India time (+05:30)
        chats[chat_key]["time"] = datetime.fromisoformat(str(row["LOG_TIMESTAMP"]) + "+05:30").timestamp()

    newest = sorted(chats.values(), key=lambda chat: chat["time"], reverse=True)
    return jsonify(newest[:5])


@history_bp.post("/api/history/open")
def history_open():
    data = request.get_json(force=True)
    user_name, email = current_app.config["GET_USER"]()

    name = APP_NAMES.get((data.get("category"), data.get("mode") or ""))
    names = [name] if name else []

    turns = []
    for row in get_rows(email, names):                  # only this user's rows
        if row["CONVO_ID"] == data.get("conversation_id"):
            turns.append({"question": row["QUESTION"],
                          "answer": row["ANSWER"],
                          "sources": None,
                          "message_id": row["MESSAGE_ID"],
                          "time": datetime.fromisoformat(str(row["LOG_TIMESTAMP"]) + "+05:30").timestamp()})

    if not turns:
        return jsonify({"error": "Chat not found"}), 404

    session["conversation_id"] = data.get("conversation_id")    # continue this chat
    return jsonify(turns)


@history_bp.post("/api/new_chat")
def new_chat():
    session.pop("conversation_id", None)
    return jsonify({"ok": True})



app.register_blueprint(history_bp)
app.config["GET_USER"] = get_logged_in_user
            return os.getenv("TEST_USER_NAME", ""), os.getenv("TEST_USER_EMAIL", "")
