import os
from flask import Flask
from sqlalchemy import create_engine, Column, Integer, String, Boolean
from sqlalchemy.orm import declarative_base, sessionmaker
from contextlib import contextmanager

app = Flask(__name__)
app.secret_key = "my_secret_key"

# ----------------------------------------- 管理数据库 · 开始 -----------------------------------------

# 优先从环境变量读取 DATABASE_URL
# 本地开发：自己在 .env 文件里设置为 Railway 提供的 **External URL**
# Railway 部署：系统会自动注入 internal URL
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:ncbSXULjdVHgYtvjFdUUOtBtJaBLEERe@interchange.proxy.rlwy.net:41719/railway"
)

# 修复 URL 前缀格式
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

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
            result = conn.execute("SELECT 1")
            print("✅ 数据库连接成功:", result.scalar())
    except Exception as e:
        print("❌ 数据库连接失败:", e)

print("📌 当前数据库 URL:", DATABASE_URL)
test_connection()
init_db()

