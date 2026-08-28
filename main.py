from fastapi import FastAPI
from fastapi import Depends
from fastapi import HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi_mail import FastMail,MessageSchema,MessageType
from fastapi_mail.errors import ConnectionErrors
from dependencies import get_mail
from routers.auth_router import router as auth_router
from routers.name_router import router as name_router

app = FastAPI()

# 允许跨域（H5 浏览器端预览时需要）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(name_router)


@app.get("/")
async def root():
    return {"message": "Hello World"}


@app.get("/hello/{name}")
async def say_hello(name: str):
    return {"message": f"Hello {name}"}

@app.get("/mail/test")
async def mail_test(
        email:str,
        mail:FastMail = Depends(get_mail),
):
    message = MessageSchema(
        subject="测试邮件",
        recipients=[email],
        body="这是一封测试邮件",
        subtype=MessageType.plain,
    )
    try:
        await mail.send_message(message)
    except ConnectionErrors as e:
        raise HTTPException(status_code=500, detail=f"邮件发送失败：{e}")
    return {"message": "邮件发送成功"}

