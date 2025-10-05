from flask import Flask, request, render_template
import sqlite3
from sqlite3 import Error

app = Flask(__name__)
DATABASE = "f1_database.db"


# Database connection
def create_connection():
    """Create and return a connection to the SQLite database."""
    try:
        return sqlite3.connect(DATABASE)
    except Error as e:
        print(e)
        return None


# Reusable data functions
def get_data(category, filter_value=None):
    """Return dataset depending on category (drivers/teams)."""
    con = create_connection()
    cur = con.cursor()

    if category == "drivers":
        if filter_value:
            cur.execute(
                """SELECT first_name, last_name, team, nationality, position, points, year
                   FROM f1_info
                   WHERE first_name LIKE ? OR last_name LIKE ?""",
                (f"%{filter_value}%", f"%{filter_value}%"),
            )
        else:
            cur.execute(
                "SELECT first_name, last_name, team, nationality, position, points, year FROM f1_info"
            )
        data = cur.fetchall()

    elif category == "teams":
        if filter_value:
            cur.execute(
                """SELECT first_name, last_name, team, nationality, position, points, year
                   FROM f1_info
                   WHERE team LIKE ?""",
                (f"%{filter_value}%",),
            )
            data = cur.fetchall()
        else:
            cur.execute("SELECT DISTINCT team FROM f1_info ORDER BY team ASC")
            data = [row[0] for row in cur.fetchall()]

    else:
        data = []

    con.close()
    return data


def search_f1(term):
    """Search across first_name, last_name, team, and nationality."""
    con = create_connection()
    cur = con.cursor()
    cur.execute(
        """SELECT first_name, last_name, team, nationality, position, points, year
           FROM f1_info
           WHERE first_name LIKE ? OR last_name LIKE ? OR team LIKE ? OR nationality LIKE ?""",
        (f"%{term}%", f"%{term}%", f"%{term}%", f"%{term}%"),
    )
    results = cur.fetchall()
    con.close()
    return results


# Routes
@app.route("/")
def render_home():
    return render_template("index.html", title="F1 Stats Home")


@app.route("/stats/<category>")
def render_stats(category):
    """Unified page for drivers and teams."""
    filter_value = request.args.get("filter")
    data = get_data(category, filter_value)
    return render_template("stats.html", title=f"F1 {category.title()}", category=category, data=data)


@app.route("/search", methods=["GET"])
def render_search():
    query = request.args.get("q", "")
    results = search_f1(query) if query else []
    return render_template("stats.html", title=f"Search Results for '{query}'", category="drivers", data=results)


if __name__ == "__main__":
    app.run(debug=True)
