import os
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, flash, redirect, render_template, request, url_for
import mysql.connector
from mysql.connector import Error

# Load environment in priority order: .env, then .env.example as fallback.
BASE_DIR = Path(__file__).resolve().parent
ENV_PATH = BASE_DIR / ".env"
ENV_EXAMPLE_PATH = BASE_DIR / ".env.example"

if ENV_PATH.exists():
    load_dotenv(dotenv_path=ENV_PATH)
elif ENV_EXAMPLE_PATH.exists():
    load_dotenv(dotenv_path=ENV_EXAMPLE_PATH)
else:
    load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "dev-secret-change-me")

VALID_STATUSES = ["pending", "process", "resolved"]


def get_db_connection():
    """Create a new MySQL connection for each request/action."""
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_DATABASE", "healthapp_db"),
        connection_timeout=int(os.getenv("DB_CONNECT_TIMEOUT", "10")),
    )


@app.route("/", methods=["GET"])
def index():
    reports = []
    error_message = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT id, reporter_name, location, report_type, description, image_url, status, created_at
            FROM reports
            ORDER BY created_at DESC
            """
        )
        reports = cursor.fetchall()
    except Error as err:
        error_message = f"Gagal mengambil data laporan: {err}"
    finally:
        if "cursor" in locals() and cursor:
            cursor.close()
        if "connection" in locals() and connection.is_connected():
            connection.close()

    return render_template(
        "index.html",
        reports=reports,
        error_message=error_message,
        valid_statuses=VALID_STATUSES,
    )


@app.route("/submit", methods=["POST"])
def submit_report():
    reporter_name = request.form.get("reporter_name", "").strip()
    location = request.form.get("location", "").strip()
    report_type = request.form.get("report_type", "").strip()
    description = request.form.get("description", "").strip()
    image_url = request.form.get("image_url", "").strip()

    if not reporter_name or not location or not report_type:
        flash("Nama pelapor, lokasi, dan jenis laporan wajib diisi.", "error")
        return redirect(url_for("index"))

    try:
        connection = get_db_connection() //comment
        cursor = connection.cursor()
        cursor.execute(
            """
            INSERT INTO reports (reporter_name, location, report_type, description, image_url)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (reporter_name, location, report_type, description or None, image_url or None),
        )
        connection.commit()
        flash("Laporan berhasil dikirim.", "success")
    except Error as err:
        flash(f"Gagal menyimpan laporan: {err}", "error")
    finally:
        if "cursor" in locals() and cursor:
            cursor.close()
        if "connection" in locals() and connection.is_connected():
            connection.close()

    return redirect(url_for("index"))


@app.route("/update-status/<int:report_id>", methods=["POST"])
def update_status(report_id: int):
    new_status = request.form.get("status", "").strip()

    if new_status not in VALID_STATUSES:
        flash("Status tidak valid.", "error")
        return redirect(url_for("index"))

    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute(
            "UPDATE reports SET status = %s WHERE id = %s",
            (new_status, report_id),
        )
        connection.commit()

        if cursor.rowcount == 0:
            flash("Laporan tidak ditemukan.", "error")
        else:
            flash("Status laporan berhasil diperbarui.", "success")
    except Error as err:
        flash(f"Gagal memperbarui status: {err}", "error")
    finally:
        if "cursor" in locals() and cursor:
            cursor.close()
        if "connection" in locals() and connection.is_connected():
            connection.close()

    return redirect(url_for("index"))


@app.template_filter("format_datetime")
def format_datetime(value):
    if value is None:
        return "-"

    if isinstance(value, datetime):
        return value.strftime("%d-%m-%Y %H:%M")

    return str(value)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=True)
