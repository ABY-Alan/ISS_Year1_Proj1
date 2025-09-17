from flask import Flask, render_template_string, request, redirect, url_for, session, render_template
import sqlite3
import socket
import subprocess
import threading

from flask import jsonify
from QA_Agent import answer_query

app = Flask(__name__)
app.secret_key = "my_secret_key"

conn = sqlite3.connect("user_data/users.db")
cursor = conn.cursor()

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
        "provenance": prov  # 直接返回对象
    })


@app.route("/")
def home():
    return render_template("Home_Page.html")


@app.route("/users")
def list_users():
    with open("templates/UserList_Page.html", "r", encoding="utf-8") as f:
        content = f.read()
        
    if "username" not in session or session.get("is_admin") != 1:
        return render_template_string("no_permission.html")

    conn = sqlite3.connect("user_data/users.db")
    cursor = conn.cursor()
    cursor.execute("SELECT username, is_admin, password FROM users")
    all_users = cursor.fetchall()
    conn.close()
    
    return render_template_string(content, all_users=all_users)

@app.route("/login", methods=["GET", "POST"])
def login():
    with open("templates/Login_Page.html", "r", encoding="utf-8") as f:
        content = f.read()
        
    with open("templates/Wrong_Password.html", "r", encoding="utf-8") as f:
        content_wp = f.read()   

    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("user_data/users.db")
        cursor = conn.cursor()
        cursor.execute("SELECT username, is_admin FROM users WHERE username=? AND password=?", (username, password))
        user = cursor.fetchone()
        conn.close()

        if user:
            session["username"] = user[0]
            session["is_admin"] = user[1]   # 保存管理员标记
            return redirect(url_for("home"))
        else:
            # return "用户名或密码错误！<a href='/login'>重试</a>"
            return render_template_string(content_wp)
    return render_template_string(content)


@app.route("/register", methods=["GET", "POST"])
def register():
    with open("templates/Register_Page.html", "r", encoding="utf-8") as f:
        content = f.read()
        
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("user_data/users.db")
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
            conn.commit()
        except sqlite3.IntegrityError:
            return "用户名已存在！<a href='/register'>重试</a>"
        finally:
            conn.close()

        return redirect(url_for("login"))
    
    return render_template_string(content)

@app.route("/delete_account", methods=["POST"])
def delete_account():
    if "username" not in session:
        return redirect(url_for("login"))

    username = session["username"]

    # 从数据库删除该用户
    conn = sqlite3.connect("user_data/users.db")
    cursor = conn.cursor()
    cursor.execute("DELETE FROM users WHERE username=?", (username,))
    conn.commit()
    conn.close()

    # 删除 session
    session.pop("username", None)

    return "账号已删除！ <a href='/register'>重新注册</a>"

@app.route("/logout")
def logout():
    session.pop("username", None)
    return redirect(url_for("home"))


import time
from werkzeug.serving import make_server
import socket
import signal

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


# ---------- 查找可用端口 ----------
def find_free_port(start=8000, end=9000):
    port = 8000
    # for port in range(start, end):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        if s.connect_ex(('127.0.0.1', port)) != 0:  # 0 表示端口被占用
            return port
    return None

# ---------- 在新终端打开 Cpolar ----------
def open_cpolar_terminal(port, stop_event):
    process = subprocess.Popen(["cpolar", "http", str(port), "--log-level", "debug"])
    try:
        stop_event.wait()
    finally:
        if process.poll() is None:
            print("Terminating Cpolar...")
            process.send_signal(signal.SIGINT)
            process.wait()
            print("Cpolar terminated.")

if __name__ == "__main__":
    port = find_free_port()
    stop_event = threading.Event()

    # 启动 Flask
    flask_thread = threading.Thread(target=start_flask_server, args=(port,stop_event))
    flask_thread.start()

    # 启动 Cpolar
    cpolar_thread = threading.Thread(target=open_cpolar_terminal, args=(port,stop_event))
    cpolar_thread.start() 
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n用户中断，停止所有服务...")
        stop_event.set()
        flask_thread.join()
        cpolar_thread.join()
    

        