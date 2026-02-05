import os
print("CURRENT FILE:", os.path.abspath(__file__))
print("CURRENT DIR:", os.getcwd())
print("FILES HERE:", os.listdir())


from flask import Flask, render_template, request
import pandas as pd
import sqlite3
from expense_model import detect_anomalies

app = app = Flask(
    __name__,
    template_folder="templates",
    static_folder="static"
)
# --------------------------------------
# DATABASE FUNCTIONS
# --------------------------------------

def get_db_connection():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn


def create_table():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS expenses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT,
        description TEXT,
        amount REAL,
        fraud TEXT
    )
    """)

    conn.commit()
    conn.close()


def save_to_database(df):
    conn = get_db_connection()
    cursor = conn.cursor()

    for _, row in df.iterrows():
        cursor.execute("""
        INSERT INTO expenses (date, description, amount, fraud)
        VALUES (?, ?, ?, ?)
        """, (
            row["Date"],
            row["Description"],
            row["Amount"],
            row["fraud"]
        ))

    conn.commit()
    conn.close()


def fetch_fraud_transactions():
    conn = get_db_connection()
    query = "SELECT * FROM expenses WHERE fraud = 'Yes'"
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df


# --------------------------------------
# ROUTES
# --------------------------------------

@app.route("/", methods=["GET", "POST"])
def index():
    fraud_data = None

    if request.method == "POST":
        file = request.files["file"]

        if file:
            df = pd.read_csv(file)

            # Detect anomalies
            df = detect_anomalies(df)

            # Save to database
            save_to_database(df)

            # Fetch fraud records
            fraud_data = fetch_fraud_transactions()

    return render_template("index.html", fraud_data=fraud_data)


# --------------------------------------
# MAIN
# --------------------------------------

if __name__ == "__main__":
    create_table()
    app.run(debug=True)
