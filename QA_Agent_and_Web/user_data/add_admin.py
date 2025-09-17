import sqlite3

def init_db():
    conn = sqlite3.connect("user_data/users.db")
    cursor = conn.cursor()

    # 如果表不存在则创建
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        is_admin INTEGER DEFAULT 0
    )
    """)
    conn.commit()
    conn.close()

def add_admin(username, password):
    conn = sqlite3.connect("user_data/users.db")
    cursor = conn.cursor()

    try:
        cursor.execute("INSERT INTO users (username, password, is_admin) VALUES (?, ?, ?)",
                       (username, password, 1))
        conn.commit()
        print(f"管理员 {username} 添加成功")
    except sqlite3.IntegrityError:
        print(f"用户名 {username} 已存在")
    finally:
        conn.close()


def add_user(username, password):
    conn = sqlite3.connect("user_data/users.db")
    cursor = conn.cursor()

    try:
        cursor.execute("INSERT INTO users (username, password, is_admin) VALUES (?, ?, ?)",
                       (username, password, 0))
        conn.commit()
        print(f"用户 {username} 添加成功")
    except sqlite3.IntegrityError:
        print(f"用户名 {username} 已存在")
    finally:
        conn.close()
        
if __name__ == "__main__":
    init_db()  # 先保证表存在
    add_admin("Alan", "219223")
    add_user("user", "219223")
