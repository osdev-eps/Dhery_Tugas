import os
import secrets

import pymysql
from flask import Flask, abort, flash, g, redirect, render_template, request, session, url_for

from stream_xor import decrypt, encrypt

FIELDS = {"nim": ("NIM", 24), "nama": ("Nama", 100), "prodi": ("Program studi", 100)}


def create_app():
    app = Flask(__name__)
    app.secret_key = os.environ.get("FLASK_SECRET_KEY") or secrets.token_hex(32)
    app.config["MAX_CONTENT_LENGTH"] = 16_384
    key = bytes.fromhex(os.environ.get("STREAM_XOR_KEY", ""))
    if len(key) != 32:
        raise RuntimeError("Isi STREAM_XOR_KEY dengan 64 digit heksadesimal.")

    def db():
        if "db" not in g:
            g.db = pymysql.connect(
                host=os.environ.get("DB_HOST", "127.0.0.1"),
                port=int(os.environ.get("DB_PORT", "3306")),
                user=os.environ.get("DB_USER", "root"),
                password=os.environ.get("DB_PASSWORD", ""),
                database=os.environ.get("DB_NAME", "crud_stream_xor"),
                charset="utf8mb4",
                cursorclass=pymysql.cursors.DictCursor,
            )
        return g.db

    @app.teardown_appcontext
    def close_db(error):
        connection = g.pop("db", None)
        if connection is not None:
            connection.close()

    @app.context_processor
    def form_options():
        return {"fields": FIELDS, "csrf": session.setdefault("csrf", secrets.token_hex(32))}

    @app.before_request
    def check_csrf():
        if request.method == "POST":
            token = session.get("csrf")
            supplied = request.form.get("csrf", "").encode("utf-8")
            if not token or not secrets.compare_digest(token.encode("ascii"), supplied):
                abort(400)

    def fetch_record(record_id):
        with db().cursor() as cursor:
            cursor.execute("SELECT id, payload FROM mahasiswa WHERE id = %s", (record_id,))
            row = cursor.fetchone()
        if row is None:
            abort(404)
        return row

    @app.get("/")
    def index():
        with db().cursor() as cursor:
            cursor.execute("SELECT id, payload FROM mahasiswa ORDER BY id DESC")
            rows = cursor.fetchall()
        records = []
        for row in rows:
            try:
                data = decrypt(row["payload"], key)
            except ValueError:
                data = None
            records.append({**row, "data": data})
        return render_template("index.html", records=records)

    @app.route("/tambah", methods=["GET", "POST"])
    @app.route("/ubah/<int:record_id>", methods=["GET", "POST"])
    def edit(record_id=None):
        row = fetch_record(record_id) if record_id is not None else None
        if request.method == "GET":
            try:
                data = decrypt(row["payload"], key) if row else {}
            except ValueError:
                abort(409, "Data terenkripsi gagal diverifikasi.")
            return render_template("edit.html", data=data, editing=row is not None)

        data = {field: request.form.get(field, "").strip() for field in FIELDS}
        errors = [
            f"{label} wajib diisi dan maksimal {limit} karakter."
            for field, (label, limit) in FIELDS.items()
            if not 1 <= len(data[field]) <= limit
        ]
        if errors:
            return render_template("edit.html", data=data, editing=row is not None, errors=errors), 422

        payload = encrypt(data, key)
        with db().cursor() as cursor:
            if row is None:
                cursor.execute("INSERT INTO mahasiswa (payload) VALUES (%s)", (payload,))
            else:
                if cursor.execute(
                    "UPDATE mahasiswa SET payload = %s WHERE id = %s AND payload = %s",
                    (payload, record_id, row["payload"]),
                ) != 1:
                    abort(409, "Data sudah berubah. Muat ulang halaman.")
        db().commit()
        flash("Data berhasil ditambahkan." if row is None else "Data berhasil diubah.")
        return redirect(url_for("index"), code=303)

    @app.post("/hapus/<int:record_id>")
    def delete(record_id):
        with db().cursor() as cursor:
            if cursor.execute("DELETE FROM mahasiswa WHERE id = %s", (record_id,)) != 1:
                abort(404)
        db().commit()
        flash("Data berhasil dihapus.")
        return redirect(url_for("index"), code=303)

    @app.errorhandler(pymysql.MySQLError)
    def database_error(error):
        app.logger.error("Operasi MySQL gagal (%s)", error.args[0] if error.args else "unknown")
        return render_template("base.html", db_error=True), 503

    return app
