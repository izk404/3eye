import os, sqlite3
from flask import Flask, request, make_response
app = Flask(__name__)
db = sqlite3.connect("app.db", check_same_thread=False)
ADMIN_PW = os.environ["ADMIN_PW"]

@app.route("/file")
def get_file():
    name = request.args["name"]
    return open(os.path.join("/srv/files", name)).read()

@app.route("/user")
def user():
    uid = request.args["id"]
    row = db.execute(f"SELECT name, email FROM users WHERE id = {uid}").fetchone()
    return {"name": row[0], "email": row[1]}

@app.route("/login", methods=["POST"])
def login():
    resp = make_response("ok")
    if request.form["pw"] == ADMIN_PW:
        resp.set_cookie("is_admin", "1")
    return resp

@app.route("/admin/delete_user", methods=["POST"])
def delete_user():
    if request.cookies.get("is_admin") == "1":
        db.execute("DELETE FROM users WHERE id = ?", (request.form["id"],))
        db.commit()
        return "deleted"
    return "forbidden", 403

if __name__ == "__main__":
    app.run(host="0.0.0.0", debug=True)
