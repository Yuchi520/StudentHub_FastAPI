from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from sqlalchemy import create_engine, Column, String, Integer
from sqlalchemy.orm import declarative_base, sessionmaker, Session
import uuid

# 1. 設定 SQLite 真實資料庫（會在專案資料夾自動產生 studenthub.db）
SQLALCHEMY_DATABASE_URL = "sqlite:///./studenthub.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# 2. 定義資料庫表格 (Table)
class UserDB(Base):
    __tablename__ = "users"
    sid = Column(Integer, primary_key=True, index=True, autoincrement=True)
    _id = Column(String, unique=True, default=lambda: str(uuid.uuid4())[:24])
    userName = Column(String, index=True)
    name = Column(String)
    department = Column(String)
    grade = Column(String)
    class_name = Column("class", String)  # 資料庫欄位名稱為 class
    Email = Column(String)

    def to_dict(self):
        return {
            "_id": self._id,
            "userName": self.userName,
            "sid": str(self.sid),
            "name": self.name,
            "department": self.department,
            "grade": self.grade,
            "class": self.class_name,
            "Email": self.Email
        }

# 自動建立資料表
Base.metadata.create_all(bind=engine)

# 若資料表是空的，自動塞入 2 筆初始測試資料
def init_db():
    db = SessionLocal()
    try:
        if db.query(UserDB).count() == 0:
            db.add_all([
                UserDB(
                    userName="tkuee0787",
                    name="張佳慧",
                    department="電機工程系",
                    grade="四年級",
                    class_name="A",
                    Email="tkuee0787@tkuim.com"
                ),
                UserDB(
                    userName="tkubm9553",
                    name="蔡文杰",
                    department="企業管理系",
                    grade="二年級",
                    class_name="A",
                    Email="tkubm9553@tkuim.com"
                ),
            ])
            db.commit()
    finally:
        db.close()

init_db()

# 取得資料庫連線的依賴函式
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

app = FastAPI(
    title="StudentHub API Server Demo (SQLite)",
    description="Python FastAPI + SQLite 真實資料庫版 CRUD 功能展示",
    version="2.0.0"
)

# 允許前端跨網域呼叫 (CORS)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic 驗證模型
class UserCreate(BaseModel):
    model_config = ConfigDict(populate_by_name=True)
    userName: str
    name: str
    department: str
    grade: str
    class_name: str = Field(..., alias="class")
    Email: str

class UserUpdate(BaseModel):
    model_config = ConfigDict(populate_by_name=True)
    userName: Optional[str] = None
    name: Optional[str] = None
    department: Optional[str] = None
    grade: Optional[str] = None
    class_name: Optional[str] = Field(None, alias="class")
    Email: Optional[str] = None

# 0. 健康檢查
@app.get("/", tags=["System"])
def root(db: Session = Depends(get_db)):
    total = db.query(UserDB).count()
    return {
        "status": "ok",
        "database": "SQLite (studenthub.db)",
        "message": "StudentHub FastAPI Server 運作中！",
        "docs_url": "http://127.0.0.1:8877/docs",
        "total_users": total
    }

# 1. 查詢全部 (Read All)
@app.get("/api/v1/user/findAll", tags=["User"])
def find_all(db: Session = Depends(get_db)):
    users = db.query(UserDB).all()
    return {
        "code": 200,
        "message": "find success",
        "body": [u.to_dict() for u in users]
    }

# 2. 單筆查詢 (Read One)
@app.get("/api/v1/user/{sid}", tags=["User"])
def find_by_sid(sid: int, db: Session = Depends(get_db)):
    user = db.query(UserDB).filter(UserDB.sid == sid).first()
    if not user:
        raise HTTPException(status_code=404, detail="找不到該筆學生資料")
    return {"code": 200, "message": "find success", "body": user.to_dict()}

# 3. 新增單筆 (Create)
@app.post("/api/v1/user/insertOne", tags=["User"])
def insert_one(user: UserCreate, db: Session = Depends(get_db)):
    new_user = UserDB(
        userName=user.userName,
        name=user.name,
        department=user.department,
        grade=user.grade,
        class_name=user.class_name,
        Email=user.Email
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {
        "code": 200,
        "message": "insert success",
        "body": new_user.to_dict()
    }

# 4. 修改單筆 (Update)
@app.patch("/api/v1/user/{sid}", tags=["User"])
def update_user(sid: int, user: UserUpdate, db: Session = Depends(get_db)):
    db_user = db.query(UserDB).filter(UserDB.sid == sid).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="找不到該筆學生資料")
    update_data = user.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_user, key, value)
    db.commit()
    db.refresh(db_user)
    return {"code": 200, "message": "update success", "body": db_user.to_dict()}

# 5. 刪除單筆 (Delete)
@app.delete("/api/v1/user/{sid}", tags=["User"])
def delete_user(sid: int, db: Session = Depends(get_db)):
    db_user = db.query(UserDB).filter(UserDB.sid == sid).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="找不到該筆學生資料")
    deleted_data = db_user.to_dict()
    db.delete(db_user)
    db.commit()
    return {"code": 200, "message": "delete success", "body": deleted_data}