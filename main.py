from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
import uuid

app = FastAPI(
    title="StudentHub API Server Demo",
    description="第三週進度：Python FastAPI 伺服器架構與完整 CRUD 功能展示",
    version="1.0.0"
)

# 允許前端跨網域呼叫 (CORS)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 定義新增資料的驗證模型（使用 alias 讓傳入的 JSON 可直接寫 "class"）
class UserCreate(BaseModel):
    model_config = ConfigDict(populate_by_name=True)
    userName: str
    name: str
    department: str
    grade: str
    class_name: str = Field(..., alias="class")
    Email: str

# 定義修改資料的驗證模型（全部選填，有傳的欄位才會更新）
class UserUpdate(BaseModel):
    model_config = ConfigDict(populate_by_name=True)
    userName: Optional[str] = None
    name: Optional[str] = None
    department: Optional[str] = None
    grade: Optional[str] = None
    class_name: Optional[str] = Field(None, alias="class")
    Email: Optional[str] = None

# 模擬資料庫的初始資料
fake_db = [
    {
        "_id": str(uuid.uuid4())[:24],
        "userName": "tkuee0787",
        "sid": "1",
        "name": "張佳慧",
        "department": "電機工程系",
        "grade": "四年級",
        "class": "A",
        "Email": "tkuee0787@tkuim.com"
    },
    {
        "_id": str(uuid.uuid4())[:24],
        "userName": "tkubm9553",
        "sid": "2",
        "name": "蔡文杰",
        "department": "企業管理系",
        "grade": "二年級",
        "class": "A",
        "Email": "tkubm9553@tkuim.com"
    }
]

# 0. 健康檢查（首頁）
@app.get("/", tags=["System"])
def root():
    return {
        "status": "ok",
        "message": "StudentHub FastAPI Server 運作中！",
        "docs_url": "http://127.0.0.1:8877/docs",
        "total_users": len(fake_db)
    }

# 1. 查詢全部學生資料 (Read All)
@app.get("/api/v1/user/findAll", tags=["User"])
def find_all():
    return {
        "code": 200,
        "message": "find success",
        "body": fake_db
    }

# 2. 依學號 sid 查詢單筆資料 (Read One)
@app.get("/api/v1/user/{sid}", tags=["User"])
def find_by_sid(sid: str):
    for item in fake_db:
        if item["sid"] == sid:
            return {"code": 200, "message": "find success", "body": item}
    raise HTTPException(status_code=404, detail="找不到該筆學生資料")

# 3. 新增單筆學生資料 (Create)
@app.post("/api/v1/user/insertOne", tags=["User"])
def insert_one(user: UserCreate):
    new_sid = str(len(fake_db) + 1)
    new_record = {
        "_id": str(uuid.uuid4())[:24],
        "userName": user.userName,
        "sid": new_sid,
        "name": user.name,
        "department": user.department,
        "grade": user.grade,
        "class": user.class_name,
        "Email": user.Email
    }
    fake_db.append(new_record)
    return {
        "code": 200,
        "message": "insert success",
        "body": new_record
    }

# 4. 依學號 sid 修改單筆資料 (Update)
@app.patch("/api/v1/user/{sid}", tags=["User"])
def update_user(sid: str, user: UserUpdate):
    for item in fake_db:
        if item["sid"] == sid:
            update_data = user.model_dump(exclude_unset=True, by_alias=True)
            item.update(update_data)
            return {"code": 200, "message": "update success", "body": item}
    raise HTTPException(status_code=404, detail="找不到該筆學生資料")

# 5. 依學號 sid 刪除單筆資料 (Delete)
@app.delete("/api/v1/user/{sid}", tags=["User"])
def delete_user(sid: str):
    for i, item in enumerate(fake_db):
        if item["sid"] == sid:
            deleted = fake_db.pop(i)
            return {"code": 200, "message": "delete success", "body": deleted}
    raise HTTPException(status_code=404, detail="找不到該筆學生資料")