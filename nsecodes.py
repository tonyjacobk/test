from flask import Blueprint, render_template, request, redirect, url_for,flash
import psycopg2
from stockutils import db

nse_bp = Blueprint("nse", __name__)

cursor=db.cursor


@nse_bp.route("/")
def index():
    try:
        cursor.execute("SELECT * FROM codes")
        codes = cursor.fetchall()
        print(codes)
        return render_template("codeindex.html", codes=codes)
    finally:
      pass

@nse_bp.route("/add", methods=["GET", "POST"])
def add():
    if request.method == "POST":
        company = request.form["company"]
        code = request.form["code"]
        try:
            cursor.execute(
                "INSERT INTO codes (company, code) VALUES (%s, %s)",
                (company, code),
            )
            db.conns.commit()
        except Exception as e:
            db.conns.rollback()
            flash(f"Database error: {str(e)}", "error")
        finally:
         return redirect(url_for("nse.index"))
    return render_template("add.html")


@nse_bp.route("/edit/<code>", methods=["GET", "POST"])
def edit(code):
        if request.method == "POST":
            company = request.form["company"]
            new_code = request.form["code"]
            try:
             cursor.execute(
                "UPDATE codes SET company = %s, code = %s WHERE code = %s",
                (company, new_code, code),
            )
             db.conns.commit()
            except Exception as e:
              db.conns.rollback()
              flash(f"Database error: {str(e)}", "error")
            finally:
              return redirect(url_for("nse.index"))

        cursor.execute("SELECT * FROM codes WHERE code = %s", (code,))
        company = cursor.fetchone()
        return render_template("edit.html", company=company)

@nse_bp.route("/delete/<code>")
def delete(code):
    try:
        cursor.execute("DELETE FROM codes WHERE code = %s", (code,))
        db.conns.commit()
    except psycopg2.Error:
        db.conns.rollback()
        raise
    finally:
        pass
    return redirect(url_for("nse.index"))
