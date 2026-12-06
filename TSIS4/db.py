
import psycopg2
from config import DB_CONFIG


def get_connection():
    return psycopg2.connect(**DB_CONFIG)


def save_result(username, score, level):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO players (username)
        VALUES (%s)
        ON CONFLICT (username) DO NOTHING
    """, (username,))

    cur.execute("""
        INSERT INTO game_sessions
        (player_id, score, level_reached)
        VALUES (
            (SELECT id FROM players WHERE username = %s),
            %s, %s
        )
    """, (username, score, level))

    conn.commit()
    cur.close()
    conn.close()


def get_personal_best(username):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT COALESCE(MAX(g.score), 0)
        FROM game_sessions g
        JOIN players p ON g.player_id = p.id
        WHERE p.username = %s
    """, (username,))

    best = cur.fetchone()[0]

    cur.close()
    conn.close()

    return best


def get_leaderboard():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT p.username, g.score,
               g.level_reached, g.played_at
        FROM game_sessions g
        JOIN players p ON g.player_id = p.id
        ORDER BY g.score DESC, g.played_at ASC
        LIMIT 10
    """)

    results = cur.fetchall()

    cur.close()
    conn.close()

    return results
