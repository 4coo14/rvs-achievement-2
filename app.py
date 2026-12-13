import psycopg
from flask import Flask, render_template, request

app = Flask(__name__)
MAX_NUMBER = 100


@app.get("/")
def index():
    return render_template("index.html", max_number=MAX_NUMBER)


@app.post("/increment")
def increment():
    data = request.get_json(silent=True)
    number = data.get("number") if isinstance(data, dict) else None

    if type(number) is not int or not 0 <= number <= MAX_NUMBER:
        return {"detail": f"Введите целое число от 0 до {MAX_NUMBER}"}, 422

    with psycopg.connect(connect_timeout=5) as conn:
        conn.execute("LOCK TABLE processed_numbers IN SHARE ROW EXCLUSIVE MODE")
        rows = conn.execute(
            "SELECT n FROM processed_numbers WHERE n IN (%s, %s)",
            (number, number + 1),
        ).fetchall()

        if (number,) in rows:
            error = "Число уже поступало"
        elif (number + 1,) in rows:
            error = "Уже обработано число на единицу больше"
        else:
            conn.execute("INSERT INTO processed_numbers (n) VALUES (%s)", (number,))
            return {"result": number + 1}

    app.logger.warning("n=%s: %s", number, error)
    return {"detail": error}, 409