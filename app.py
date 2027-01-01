import os, sqlite3, time
from functools import wraps
from flask import Flask, render_template, request, jsonify, session, g
from werkzeug.security import generate_password_hash, check_password_hash

BASE=os.path.dirname(os.path.abspath(__file__))
DB_PATH=os.path.join(BASE,"game.db")
app=Flask(__name__)
app.secret_key=os.environ.get("SECRET_KEY","dev-only-change-this-secret-before-deploy")
app.config.update(SESSION_COOKIE_HTTPONLY=True,SESSION_COOKIE_SAMESITE="Lax")

def db():
    if "db" not in g:
        g.db=sqlite3.connect(DB_PATH); g.db.row_factory=sqlite3.Row
    return g.db
@app.teardown_appcontext
def close_db(_):
    c=g.pop("db",None)
    if c: c.close()
def init_db():
    with sqlite3.connect(DB_PATH) as c:
        c.execute("""CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY AUTOINCREMENT,username TEXT UNIQUE NOT NULL,password_hash TEXT NOT NULL,coins INTEGER NOT NULL DEFAULT 500,level INTEGER NOT NULL DEFAULT 1,reputation INTEGER NOT NULL DEFAULT 0,served INTEGER NOT NULL DEFAULT 0,vip_until INTEGER NOT NULL DEFAULT 0,created_at INTEGER NOT NULL)""")
        c.execute("""CREATE TABLE IF NOT EXISTS inventory(user_id INTEGER NOT NULL,item_id TEXT NOT NULL,quantity INTEGER NOT NULL DEFAULT 0,PRIMARY KEY(user_id,item_id))""")
def user():
    uid=session.get("uid")
    return db().execute("SELECT * FROM users WHERE id=?",(uid,)).fetchone() if uid else None
def login_required(fn):
    @wraps(fn)
    def w(*a,**k):
        if not user(): return jsonify(ok=False,error="Bạn cần đăng nhập."),401
        return fn(*a,**k)
    return w
def state():
    u=user()
    if not u:return jsonify(ok=False,error="Chưa đăng nhập."),401
    return jsonify(ok=True,user={"username":u["username"],"coins":u["coins"],"level":u["level"],"reputation":u["reputation"],"served":u["served"],"vip":u["vip_until"]>int(time.time()),"vip_until":u["vip_until"]})
@app.route("/")
def home():return render_template("index.html")
@app.post("/api/register")
def register():
    d=request.get_json(silent=True) or {}; n=str(d.get("username","")).strip(); p=str(d.get("password",""))
    if not 3<=len(n)<=18 or not n.replace("_","").isalnum():return jsonify(ok=False,error="Tên tài khoản cần 3–18 ký tự, chỉ gồm chữ, số hoặc dấu _."),400
    if len(p)<8:return jsonify(ok=False,error="Mật khẩu cần ít nhất 8 ký tự."),400
    try:
        cur=db().execute("INSERT INTO users(username,password_hash,created_at) VALUES(?,?,?)",(n,generate_password_hash(p),int(time.time())))
        db().commit();session["uid"]=cur.lastrowid;return state()
    except sqlite3.IntegrityError:return jsonify(ok=False,error="Tên tài khoản đã tồn tại."),409
@app.post("/api/login")
def login():
    d=request.get_json(silent=True) or {};u=db().execute("SELECT * FROM users WHERE username=?",(str(d.get("username","")).strip(),)).fetchone()
    if not u or not check_password_hash(u["password_hash"],str(d.get("password",""))):return jsonify(ok=False,error="Tên tài khoản hoặc mật khẩu chưa đúng."),401
    session["uid"]=u["id"];return state()
@app.post("/api/logout")
def logout():
    session.clear()
    return jsonify(ok=True)
@app.get("/api/me")
def me():return jsonify(ok=True,logged_in=False) if not user() else state()
@app.post("/api/serve")
@login_required
def serve():
    d=request.get_json(silent=True) or {};reward=max(10,min(120,int(d.get("reward",30))));u=user()
    db().execute("UPDATE users SET coins=coins+?,reputation=reputation+1,served=served+1 WHERE id=?",(reward,u["id"]));db().commit();return state()
@app.post("/api/upgrade")
@login_required
def upgrade():
    u=user();cost=250*u["level"]
    if u["coins"]<cost:return jsonify(ok=False,error=f"Cần {cost} xu để nâng cấp."),400
    db().execute("UPDATE users SET coins=coins-?,level=level+1 WHERE id=?",(cost,u["id"]));db().commit();return state()
@app.post("/api/buy")
@login_required
def buy():
    d=request.get_json(silent=True) or {};catalog={"sign":("Bảng hiệu neon",120),"table":("Bàn ghế mới",180),"plant":("Chậu cây",90),"cart":("Xe đẩy đồ ăn",450)}
    item=d.get("item")
    if item not in catalog:return jsonify(ok=False,error="Vật phẩm không hợp lệ."),400
    _,cost=catalog[item];u=user()
    if u["coins"]<cost:return jsonify(ok=False,error="Bạn chưa đủ xu."),400
    db().execute("UPDATE users SET coins=coins-? WHERE id=?",(cost,u["id"]))
    db().execute("INSERT INTO inventory(user_id,item_id,quantity) VALUES(?,?,1) ON CONFLICT(user_id,item_id) DO UPDATE SET quantity=quantity+1",(u["id"],item));db().commit()
    return jsonify(ok=True,message="Mua thành công!")
@app.post("/api/vip/demo")
@login_required
def vip_demo():
    u=user();expiry=max(int(time.time()),u["vip_until"])+7*86400
    db().execute("UPDATE users SET vip_until=? WHERE id=?",(expiry,u["id"]));db().commit()
    return jsonify(ok=True,message="Đã bật VIP thử nghiệm 7 ngày. Không thu tiền.")
@app.get("/health")
def health():return jsonify(ok=True,service="Tiem An Vat Pho Dem")
init_db()
if __name__=="__main__":app.run(host="0.0.0.0",port=int(os.environ.get("PORT",5000)),debug=False)
