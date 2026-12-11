import os
import re
import sqlite3
import secrets

from decimal import Decimal, InvalidOperation
from functools import wraps
from contextlib import closing

from flask import (
    Flask, render_template, request,
    redirect, url_for, session, flash, jsonify
)

from flask_wtf.csrf import CSRFProtect

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from database import get_db, init_db


app = Flask(__name__)

app.secret_key = os.environ.get(
    "SECRET_KEY"
) or secrets.token_hex(32)

app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

csrf = CSRFProtect(app)

init_db()


def login_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))

        return function(*args, **kwargs)

    return wrapper


def parse_amount(value):
    amount = Decimal(value)

    if not amount.is_finite():
        raise ValueError("Invalid amount.")

    if amount <= 0 or amount > 1000000:
        raise ValueError("Enter an amount between Rs. 0.01 and Rs. 10,00,000.")

    if amount * 100 != int(amount * 100):
        raise ValueError("Use a maximum of two decimal places.")

    return int(amount * 100)


def find_receiver(conn, identifier):
    return conn.execute("""
        SELECT users.name,
               users.phone,
               accounts.account_id,
               upi_ids.upi_id
        FROM users
        JOIN accounts
            ON users.user_id = accounts.user_id
        JOIN upi_ids
            ON accounts.account_id = upi_ids.account_id
        WHERE users.phone = ?
           OR upi_ids.upi_id = ?
    """, (identifier, identifier.lower())).fetchone()


@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        phone = request.form.get("phone", "").strip()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")

        if not name or len(name) > 80:
            flash("Enter a valid name.", "error")
            return redirect(url_for("register"))

        if not re.fullmatch(r"[6-9][0-9]{9}", phone):
            flash("Enter a valid 10-digit mobile number.", "error")
            return redirect(url_for("register"))

        if len(password) < 8 or len(password) > 128:
            flash("Password must contain 8 to 128 characters.", "error")
            return redirect(url_for("register"))

        if password != confirm:
            flash("Passwords do not match.", "error")
            return redirect(url_for("register"))

        conn = get_db()

        try:
            cursor = conn.execute("""
                INSERT INTO users
                (name, phone, password_hash)
                VALUES (?, ?, ?)
            """, (
                name,
                phone,
                generate_password_hash(password)
            ))

            user_id = cursor.lastrowid

            bank = conn.execute("""
                SELECT bank_id FROM banks
                WHERE bank_name = ?
            """, ("PayFlow Demo Bank",)).fetchone()

            cursor = conn.execute("""
                INSERT INTO accounts
                (user_id, bank_id, balance)
                VALUES (?, ?, ?)
            """, (
                user_id,
                bank["bank_id"],
                1000000
            ))

            account_id = cursor.lastrowid
            upi_id = phone + "@payflow"

            conn.execute("""
                INSERT INTO upi_ids
                (upi_id, account_id)
                VALUES (?, ?)
            """, (upi_id, account_id))

            conn.commit()

            flash(
                "Account created successfully! Please login.",
                "success"
            )

            return redirect(url_for("login"))

        except sqlite3.IntegrityError:
            conn.rollback()
            flash("Mobile number already registered.", "error")

        finally:
            conn.close()

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        phone = request.form.get("phone", "").strip()
        password = request.form.get("password", "")

        with closing(get_db()) as conn:
            user = conn.execute("""
                SELECT * FROM users
                WHERE phone = ?
            """, (phone,)).fetchone()

        if user and check_password_hash(
            user["password_hash"], password
        ):
            session.clear()
            session["user_id"] = user["user_id"]

            flash("Login successful!", "success")
            return redirect(url_for("dashboard"))

        flash("Incorrect mobile number or password.", "error")

    return render_template("login.html")


@app.route("/")
@login_required
def dashboard():

    with closing(get_db()) as conn:

        user = conn.execute("""
            SELECT users.name,
                   users.phone,
                   accounts.account_id,
                   accounts.balance,
                   upi_ids.upi_id
            FROM users
            JOIN accounts
                ON users.user_id = accounts.user_id
            JOIN upi_ids
                ON accounts.account_id = upi_ids.account_id
            WHERE users.user_id = ?
        """, (session["user_id"],)).fetchone()

        if user is None:
            session.clear()
            return redirect(url_for("login"))

        transactions = conn.execute("""
            SELECT t.*,
                   sender.name AS sender_name,
                   receiver.name AS receiver_name
            FROM transactions t
            LEFT JOIN accounts sa
                ON t.sender_id = sa.account_id
            LEFT JOIN users sender
                ON sa.user_id = sender.user_id
            JOIN accounts ra
                ON t.receiver_id = ra.account_id
            JOIN users receiver
                ON ra.user_id = receiver.user_id
            WHERE t.sender_id = ?
               OR t.receiver_id = ?
            ORDER BY t.transaction_id DESC
        """, (
            user["account_id"],
            user["account_id"]
        )).fetchall()

    return render_template(
        "dashboard.html",
        user=user,
        balance=user["balance"] / 100,
        transactions=transactions
    )


@app.route("/verify-receiver", methods=["POST"])
@login_required
def verify_receiver():

    identifier = request.form.get(
        "identifier", ""
    ).strip()

    with closing(get_db()) as conn:
        receiver = find_receiver(conn, identifier)

    if receiver is None:
        return jsonify({
            "found": False,
            "message": "Receiver not registered."
        }), 404

    return jsonify({
        "found": True,
        "name": receiver["name"],
        "upi_id": receiver["upi_id"]
    })


@app.route("/payment", methods=["POST"])
@login_required
def payment():

    identifier = request.form.get(
        "identifier", ""
    ).strip()

    password = request.form.get("password", "")

    try:
        amount = parse_amount(
            request.form.get("amount", "")
        )

    except (InvalidOperation, ValueError):
        flash("Enter a valid payment amount.", "error")
        return redirect(url_for("dashboard"))

    conn = get_db()

    try:
        conn.execute("BEGIN IMMEDIATE")

        sender = conn.execute("""
            SELECT users.password_hash,
                   accounts.account_id,
                   accounts.balance
            FROM users
            JOIN accounts
                ON users.user_id = accounts.user_id
            WHERE users.user_id = ?
        """, (session["user_id"],)).fetchone()

        if not sender:
            raise ValueError("Account not found.")

        if not check_password_hash(
            sender["password_hash"], password
        ):
            raise ValueError("Incorrect payment password.")

        receiver = find_receiver(conn, identifier)

        if receiver is None:
            raise ValueError("Receiver not registered.")

        if sender["account_id"] == receiver["account_id"]:
            raise ValueError("Cannot send money to yourself.")

        if sender["balance"] < amount:
            raise ValueError("Insufficient balance.")

        conn.execute("""
            UPDATE accounts
            SET balance = balance - ?
            WHERE account_id = ?
        """, (amount, sender["account_id"]))

        conn.execute("""
            UPDATE accounts
            SET balance = balance + ?
            WHERE account_id = ?
        """, (amount, receiver["account_id"]))

        cursor = conn.execute("""
            INSERT INTO transactions
            (
                sender_id,
                receiver_id,
                amount,
                transaction_type,
                status
            )
            VALUES (?, ?, ?, 'Transfer', 'Success')
        """, (
            sender["account_id"],
            receiver["account_id"],
            amount
        ))

        transaction_id = cursor.lastrowid

        conn.commit()

        flash(
            f"Payment of Rs. {amount / 100:.2f} "
            f"to {receiver['name']} successful! "
            f"Transaction ID: {transaction_id}",
            "success"
        )

    except ValueError as error:
        conn.rollback()
        flash(str(error), "error")

    except sqlite3.Error:
        conn.rollback()
        flash("Payment failed. Please try again.", "error")

    finally:
        conn.close()

    return redirect(url_for("dashboard"))


@app.route("/add-money", methods=["POST"])
@login_required
def add_money():

    password = request.form.get("password", "")

    try:
        amount = parse_amount(
            request.form.get("amount", "")
        )

    except (InvalidOperation, ValueError):
        flash("Enter a valid amount.", "error")
        return redirect(url_for("dashboard"))

    conn = get_db()

    try:
        conn.execute("BEGIN IMMEDIATE")

        user = conn.execute("""
            SELECT accounts.account_id,
                   users.password_hash
            FROM accounts
            JOIN users
                ON accounts.user_id = users.user_id
            WHERE users.user_id = ?
        """, (session["user_id"],)).fetchone()

        if not user or not check_password_hash(
            user["password_hash"], password
        ):
            raise ValueError("Incorrect password.")

        conn.execute("""
            UPDATE accounts
            SET balance = balance + ?
            WHERE account_id = ?
        """, (amount, user["account_id"]))

        conn.execute("""
            INSERT INTO transactions
            (
                receiver_id,
                amount,
                transaction_type,
                status
            )
            VALUES (?, ?, 'Top Up', 'Success')
        """, (user["account_id"], amount))

        conn.commit()
        flash("Demo money added successfully!", "success")

    except ValueError as error:
        conn.rollback()
        flash(str(error), "error")

    except sqlite3.Error:
        conn.rollback()
        flash("Unable to add money.", "error")

    finally:
        conn.close()

    return redirect(url_for("dashboard"))


@app.route("/logout", methods=["POST"])
@login_required
def logout():
    session.clear()
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=False)