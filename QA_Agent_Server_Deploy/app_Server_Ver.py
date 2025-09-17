
import os
from flask import Flask, render_template_string, request, redirect, url_for, session, render_template, jsonify
from sqlalchemy import create_engine, Column, Integer, String, Boolean, text
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy.exc import IntegrityError
from contextlib import contextmanager
import socket
import subprocess
import threading
import time
from werkzeug.serving import make_server
import signal


app = Flask(__name__)
app.secret_key = "my_secret_key"

# ----------------------------------------- 管理数据库 · 开始 -----------------------------------------

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:ncbSXULjdVHgYtvjFdUUOtBtJaBLEERe@interchange.proxy.rlwy.net:41719/railway"
)
# 修复连接字符串格式
if DATABASE_URL and DATABASE_URL.startswith('postgres://'):
    DATABASE_URL = DATABASE_URL.replace('postgres://', 'postgresql://', 1)

# 创建数据库引擎
engine = create_engine(DATABASE_URL, echo=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# 定义 User 模型
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    password = Column(String(100), nullable=False)
    is_admin = Column(Boolean, default=False)

    def __repr__(self):
        return f"<User(id={self.id}, username={self.username}, is_admin={self.is_admin})>"

# 初始化数据库表
def init_db():
    Base.metadata.create_all(bind=engine)
    print("✅ 数据库表创建成功！")

# 数据库会话管理
@contextmanager
def get_db():
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()

def test_connection():
    try:
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1"))
            print("✅ 数据库连接成功:", result.scalar())
    except Exception as e:
        print("❌ 数据库连接失败:", e)

test_connection()
# ----------------------------------------- 管理数据库 · 结束 -----------------------------------------


# ----------------------------------------- 加入推理模型 · 开始 -----------------------------------------
from QA_Agent import answer_query
# ----------------------------------------- 加入推理模型 · 结束 -----------------------------------------



# ----------------------------------------- 设置页面路由 · 开始 -----------------------------------------
@app.route("/qa_page")
def qa_page():
    return render_template("QA_Agent.html")

@app.route("/qa", methods=["POST"])
def qa():
    data = request.get_json()
    question = data.get("question", "")
    ans, prov = answer_query(question, filter_metadata={"year": {"$eq": 2023}})
    return jsonify({
        "question": question,
        "answer": ans,
        "provenance": prov
    })

@app.route("/")
def home():
    return render_template("Home_Page.html")

@app.route("/users")
def list_users():
    with open("templates/UserList_Page.html", "r", encoding="utf-8") as f:
        content = f.read()
        
    if "username" not in session or not session.get("is_admin", False):
        return render_template("no_permission.html")

    with get_db() as db:
        all_users = db.query(User).all()
        all_users_data = [
            {"username": u.username, "is_admin": u.is_admin, "password": u.password} 
            for u in all_users
        ] 
    return render_template_string(content, all_users=all_users_data)


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        with get_db() as db:
            user = db.query(User).filter(
                User.username == username,
                User.password == password
            ).first()
            
            if user:
                # 立即读取属性，避免 DetachedInstanceError
                session["username"] = user.username
                session["is_admin"] = user.is_admin
                return redirect(url_for("home"))
        
        # 用户不存在或密码错误
        return render_template("Wrong_Password.html")

    return render_template("Login_Page.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    with open("templates/Register_Page.html", "r", encoding="utf-8") as f:
        content = f.read()
        
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        try:
            with get_db() as db:
                new_user = User(username=username, password=password, is_admin=False)
                db.add(new_user)
            return redirect(url_for("login"))
        except IntegrityError:
            db.rollback()
            return "用户名已存在！<a href='/register'>重试</a>"
    
    return render_template_string(content)

@app.route("/delete_account", methods=["POST"])
def delete_account():
    if "username" not in session:
        return redirect(url_for("login"))

    username = session["username"]

    with get_db() as db:
        user = db.query(User).filter(User.username == username).first()
        if user:
            db.delete(user)
            db.commit()

    # 删除 session
    session.pop("username", None)
    return "账号已删除！ <a href='/register'>重新注册</a>"

@app.route("/logout")
def logout():
    session.pop("username", None)
    session.pop("is_admin", None)
    return redirect(url_for("home"))
# ----------------------------------------- 设置页面路由 · 结束 -----------------------------------------


# ----------------------------------------- 启动服务器 · 开始 -----------------------------------------
def start_flask_server(port,stop_event):
    server = make_server("0.0.0.0", port, app)
    server_thread = threading.Thread(target=server.serve_forever)
    server_thread.start()
    print(f"Flask running on port {port}...")

    try:
        while not stop_event.is_set():
            time.sleep(0.1)  # 等待停止事件
    finally:
        print("Shutting down Flask...")
        server.shutdown()
        server_thread.join()
        print("Flask terminated.")

def find_free_port(start=8000, end=9000):
    # port = 8000
    for port in range(start, end):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind(('127.0.0.1', port))
                print(f"✅ Found free port: {port}")
                return port
            except OSError:
                # Port is already in use, try the next one
                pass
    return None

if __name__ == "__main__":
    port = find_free_port()
    stop_event = threading.Event()
    # 启动 Flask
    flask_thread = threading.Thread(target=start_flask_server, args=(port,stop_event))
    flask_thread.start()
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n用户中断，停止所有服务...")
        stop_event.set()
        flask_thread.join()
# ----------------------------------------- 启动服务器 · 结束 -----------------------------------------