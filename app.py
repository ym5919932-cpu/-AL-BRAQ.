# -*- coding: utf-8 -*-
import hmac
import secrets
import time
import sqlite3
from datetime import datetime
from functools import wraps

import requests
from flask import (Flask, abort, flash, g, redirect, render_template, request,
                   session, url_for)

import config

app = Flask(__name__)
app.secret_key = config.SECRET_KEY
app.config.update(SESSION_COOKIE_SAMESITE="Lax", MAX_CONTENT_LENGTH=64 * 1024)
FAILS = {}


@app.before_request
def csrf_check():
    if request.method == "POST":
        token = session.get("csrf")
        if not token or not hmac.compare_digest(token.encode(), request.form.get("csrf", "").encode()):
            abort(400)


# ---------- قاعدة البيانات ----------
def db():
    if "db" not in g:
        g.db = sqlite3.connect(config.DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(_):
    con = g.pop("db", None)
    if con:
        con.close()


def init_db():
    con = sqlite3.connect(config.DB_PATH)
    con.executescript("""
    CREATE TABLE IF NOT EXISTS applications(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT, discord TEXT, age TEXT, about TEXT,
        status TEXT DEFAULT 'قيد المراجعة',
        decided_by TEXT, created TEXT);
    CREATE TABLE IF NOT EXISTS achievements(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT, details TEXT, day TEXT);
    """)
    con.commit()
    con.close()


def now():
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def notify(title, fields=(), color=0xFFD23F):
    """إشعار مرتب في ديسكورد، بدون السماح بأي منشن."""
    if not config.DISCORD_WEBHOOK:
        return
    embed = {"title": f"⚡ {title}", "color": color, "footer": {"text": f"دولة برق • {now()}"},
             "fields": [{"name": n, "value": str(v)[:1000] or "-"} for n, v in fields]}
    try:
        requests.post(config.DISCORD_WEBHOOK, timeout=5,
                      json={"embeds": [embed], "allowed_mentions": {"parse": []}})
    except requests.RequestException:
        app.logger.warning("تعذر إرسال إشعار ديسكورد")


# ---------- الحماية ----------
def staff_required(f):
    @wraps(f)
    def wrapper(*a, **k):
        if not session.get("staff"):
            return redirect(url_for("login"))
        return f(*a, **k)
    return wrapper


@app.context_processor
def inject():
    session.setdefault("csrf", secrets.token_hex(16))
    return dict(csrf=session["csrf"], site=config.SITE_NAME, staff_list=config.STAFF,
                me=config.STAFF.get(session.get("staff")),
                year=datetime.now().year,
                discord_invite=config.DISCORD_INVITE, howto_video=config.HOWTO_VIDEO)


# ---------- صفحات عامة ----------
@app.route("/")
def home():
    con = db()
    count = lambda q: con.execute(q).fetchone()[0]
    stats = {"طلب تقديم": count("SELECT COUNT(*) FROM applications"),
             "مواطن مقبول": count("SELECT COUNT(*) FROM applications WHERE status='مقبول'"),
             "إنجاز": count("SELECT COUNT(*) FROM achievements")}
    return render_template("home.html", stats=stats, items=achievements_list()[:3])


def achievements_list():
    return db().execute("SELECT * FROM achievements ORDER BY day DESC, id DESC").fetchall()


@app.route("/achievements")
def achievements():
    return render_template("achievements.html", items=achievements_list())


@app.route("/achievements/add", methods=["POST"])
@staff_required
def add_achievement():
    title = request.form.get("title", "").strip()[:100]
    if title:
        details = request.form.get("details", "").strip()[:600]
        db().execute("INSERT INTO achievements(title,details,day) VALUES(?,?,?)", (title, details, now()[:10]))
        db().commit()
        notify("إنجاز جديد لدولة برق", [(title, details)])
        flash("تم نشر الإنجاز")
    return redirect(url_for("admin"))


@app.route("/achievements/delete/<int:aid>", methods=["POST"])
@staff_required
def delete_achievement(aid):
    db().execute("DELETE FROM achievements WHERE id=?", (aid,))
    db().commit()
    return redirect(url_for("admin"))


@app.route("/apply", methods=["GET", "POST"])
def apply():
    if request.method == "POST":
        f = request.form
        cur = db().execute(
            "INSERT INTO applications(name,discord,age,about,created) VALUES(?,?,?,?,?)",
            (f["name"].strip(), f["discord"].strip(), f["age"], f["about"].strip(), now()))
        db().commit()
        notify(f"طلب تقديم جديد #{cur.lastrowid}", [
            ("الاسم", f["name"]), ("ديسكورد", f["discord"]), ("العمر", f["age"]), ("النبذة", f["about"])])
        return redirect(url_for("done", rid=cur.lastrowid))
    return render_template("apply.html")


@app.route("/howto")
def howto():
    return render_template("howto.html")


@app.route("/done/<int:rid>")
def done(rid):
    return render_template("done.html", rid=rid, invite=config.DISCORD_INVITE)


@app.route("/status", methods=["GET", "POST"])
def status():
    result = None
    if request.method == "POST":
        rid = request.form.get("id", "").strip()
        user = request.form.get("discord", "").strip()
        if rid.isdecimal() and len(rid) < 10:
            result = db().execute("SELECT * FROM applications WHERE id=? AND lower(discord)=lower(?)",
                                  (rid, user)).fetchone()
        if not result:
            flash("ما لقينا طلب بهذا الرقم واليوزر ❌")
    return render_template("status.html", result=result, invite=config.DISCORD_INVITE)


# ---------- الإدارة ----------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = request.form.get("user", "")
        pw = request.form.get("password", "")
        ip = request.remote_addr
        recent = [t for t in FAILS.get((ip, user), []) if time.time() - t < 300]
        if len(recent) >= 5:
            flash("محاولات كثيرة، انتظر 5 دقائق")
            return render_template("login.html")
        s = config.STAFF.get(user)
        if s and hmac.compare_digest(s["password"].encode(), pw.encode()):
            session["staff"] = user
            return redirect(url_for("admin"))
        FAILS[(ip, user)] = recent + [time.time()]
        flash("بيانات الدخول غلط ❌")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))


@app.route("/admin")
@staff_required
def admin():
    apps_ = db().execute("SELECT * FROM applications ORDER BY id DESC").fetchall()
    stats = {
        "apps": len(apps_),
        "pending": sum(1 for a in apps_ if a["status"] == "قيد المراجعة"),
        "accepted": sum(1 for a in apps_ if a["status"] == "مقبول"),
    }
    return render_template("admin.html", items=achievements_list(), apps_=apps_, stats=stats)


@app.route("/decide/<kind>/<int:rid>", methods=["POST"])
@staff_required
def decide(kind, rid):
    if kind != "applications":
        return redirect(url_for("admin"))
    st = request.form["status"]
    if st not in ("مقبول", "مرفوض"):
        abort(400)
    who = config.STAFF[session["staff"]]["name"]
    db().execute(f"UPDATE {kind} SET status=?, decided_by=? WHERE id=?", (st, who, rid))
    db().commit()
    notify(f"الطلب #{rid}: {st}", [("بواسطة", who)], 0x2ECC71 if st == "مقبول" else 0xE74C3C)
    return redirect(url_for("admin"))


@app.route("/delete/<kind>/<int:rid>", methods=["POST"])
@staff_required
def delete(kind, rid):
    if kind == "applications" and session["staff"] == "abu_barq":
        db().execute(f"DELETE FROM {kind} WHERE id=?", (rid,))
        db().commit()
    else:
        flash("الحذف للحاكم فقط")
    return redirect(url_for("admin"))


init_db()

if __name__ == "__main__":
   app.run(host="0.0.0.0", port=5000, debug=False)
