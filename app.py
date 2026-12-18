import os, re, zipfile, shutil
from pathlib import Path
from flask import Flask, request, render_template, redirect, url_for, session, flash, abort
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = os.environ.get("ROLEX_SECRET", "change-this-secret-before-deploy")
ADMIN_PASSWORD = os.environ.get("ROLEX_ADMIN_PASSWORD", "change-this-password")
BASE = Path(__file__).resolve().parent
SITES = BASE / "hosted_sites"
SITES.mkdir(exist_ok=True)
app.config["MAX_CONTENT_LENGTH"] = 100 * 1024 * 1024

def slugify(value):
    value = re.sub(r"[^a-zA-Z0-9_-]+", "-", value.strip()).strip("-_").lower()
    return value[:48] or "rolex-site"

def safe_extract(zf, destination):
    root = destination.resolve()
    for info in zf.infolist():
        target = (destination / info.filename).resolve()
        if target != root and root not in target.parents:
            raise ValueError("ZIP ke andar unsafe path mila.")
        if info.is_dir():
            target.mkdir(parents=True, exist_ok=True)
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            with zf.open(info) as src, open(target, "wb") as dst:
                shutil.copyfileobj(src, dst)

@app.route("/", methods=["GET", "POST"])
def login():
    if session.get("admin"):
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        if request.form.get("password", "") == ADMIN_PASSWORD:
            session["admin"] = True
            return redirect(url_for("dashboard"))
        flash("Password galat hai.")
    return render_template("login.html")

@app.get("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/panel", methods=["GET", "POST"])
def dashboard():
    if not session.get("admin"):
        return redirect(url_for("login"))
    if request.method == "POST":
        uploaded = request.files.get("file")
        custom_name = request.form.get("site_name", "")
        if not uploaded or not uploaded.filename:
            flash("Pehle ZIP ya HTML file select karo.")
            return redirect(url_for("dashboard"))
        original = secure_filename(uploaded.filename)
        if not (original.lower().endswith(".zip") or original.lower().endswith((".html", ".htm"))):
            flash("Sirf .zip, .html ya .htm upload kar sakte ho.")
            return redirect(url_for("dashboard"))
        slug = slugify(custom_name or Path(original).stem)
        destination = SITES / slug
        if destination.exists():
            flash("Ye ROLEX link name pehle se hai. Dusra naam try karo.")
            return redirect(url_for("dashboard"))
        destination.mkdir(parents=True)
        try:
            if original.lower().endswith(".zip"):
                temp = destination / "upload.zip"
                uploaded.save(temp)
                with zipfile.ZipFile(temp) as zf:
                    safe_extract(zf, destination)
                temp.unlink(missing_ok=True)
                # If ZIP contains one top-level folder, use its contents as the site root.
                children = list(destination.iterdir())
                if len(children) == 1 and children[0].is_dir():
                    inner = children[0]
                    for item in inner.iterdir():
                        shutil.move(str(item), str(destination / item.name))
                    inner.rmdir()
            else:
                uploaded.save(destination / "index.html")
            if not (destination / "index.html").is_file():
                candidates = list(destination.rglob("index.html"))
                if candidates:
                    source = candidates[0]
                    if source.parent != destination:
                        for item in source.parent.iterdir():
                            shutil.move(str(item), str(destination / item.name))
            if not (destination / "index.html").is_file():
                raise ValueError("ZIP ke andar index.html nahi mila.")
        except Exception as exc:
            shutil.rmtree(destination, ignore_errors=True)
            flash(f"Upload fail: {exc}")
            return redirect(url_for("dashboard"))
        flash(f"Website ready: {request.url_root.rstrip('/')}/site/{slug}/")
        return redirect(url_for("dashboard"))
    sites = sorted(p.name for p in SITES.iterdir() if p.is_dir())
    return render_template("dashboard.html", sites=sites, root=request.url_root.rstrip("/"))

@app.get("/site/<slug>/")
@app.get("/site/<slug>/<path:filename>")
def serve_site(slug, filename="index.html"):
    slug = slugify(slug)
    root = (SITES / slug).resolve()
    target = (root / filename).resolve()
    if root not in target.parents and target != root:
        abort(404)
    if not target.is_file():
        abort(404)
    from flask import send_file
    return send_file(target)

@app.get("/health")
def health():
    return {"status": "ok", "project": "ROLEX HOST"}

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")))
