from fastapi import APIRouter,Query,Depends,HTTPException
from pydantic import EmailStr
from typing import Annotated
from dependencies import get_mail,get_session
from fastapi_mail import FastMail,MessageSchema,MessageType
from models import AsyncSession
import string
import random
from aiosmtplib import SMTPResponseException,SMTPServerDisconnected,SMTPException
from repository.user_repo import EmailCodeRepository,UserRepository
from schemas import ResponseOut
from schemas.user import RegisterIn,UserCreateSchema,LoginIn,LoginOut
from core.auth import AuthHandler


router = APIRouter(prefix="/auth", tags=["auth"])

auth_handler = AuthHandler()

@router.get("/code", response_model=ResponseOut)
async def get_email_code(
        email: Annotated[EmailStr, Query(..., description="The email to send the code to")],
        mail: FastMail = Depends(get_mail),
        session: AsyncSession = Depends(get_session),
):
    #生成4位数字验证码
    code = "".join(random.choices(string.digits, k=4))
    #创造消息对象
    message = MessageSchema(
        subject = "【知了课堂】注册验证码",
        recipients = [email],
        body = f"您的验证码是：{code}，有效期为10分钟，请勿泄露给他人。",
        subtype = MessageType.plain,
    )
    try:
        await mail.send_message(message)
    except SMTPResponseException as e:
        # QQ邮箱发送成功后关闭连接时返回非标准响应（邮件已发出），忽略该异常
        if e.code == -1 and b'\x00\x00\x00' in str(e).encode():
            print('忽略qq邮箱SMTP关闭阶段的非标准响应（邮件已成功发送）')
        else:
            raise HTTPException(status_code=500, detail=f"邮件发送失败：{e}")
    except SMTPServerDisconnected as e:
        # QQ邮箱发送完成后立即断开连接，此时邮件已发出
        print(f"邮件已发送，SMTP服务器提前断开连接：{e}")
    except SMTPException as e:
        raise HTTPException(status_code=500, detail=f"邮件发送失败：{e}")
    #将邮箱和验证码存储到数据库中
    email_code_repo = EmailCodeRepository(session=session)
    await email_code_repo.create(str(email),code)
    return ResponseOut()

@router.post("/register", response_model=ResponseOut)
async def register(
    data: RegisterIn,
    session: AsyncSession = Depends(get_session),
):
    user_repo = UserRepository(session=session)
    #1.判断是否存在
    email_exist = await user_repo.email_is_exist(email=str(data.email))
    if email_exist:
        raise HTTPException(status_code=400, detail="邮箱已存在")
    #2.校验验证码是否正确
    email_code_repo = EmailCodeRepository(session=session)
    email_code_math = await email_code_repo.check_email_code(email=str(data.email),code=str(data.code))
    if not email_code_math:
        raise HTTPException(status_code=400, detail="验证码错误")
    #3.创建用户
    try:
        await user_repo.create(UserCreateSchema(email=str(data.email), password=str(data.password),username=data.username))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"注册失败：{e}")
    return ResponseOut()

@router.post("/login", response_model=LoginOut)
async def login(
        data:LoginIn,
        session: AsyncSession = Depends(get_session),
):
    #1.创建user_repo对象
    user_repo = UserRepository(session=session)
    #2.根据邮箱查找用户
    user = await user_repo.get_by_email(str(data.email))
    if not user:
        raise HTTPException(400, detail="用户不存在！")
    if not user.check_password(data.password):
        raise HTTPException(400, detail="邮箱或密码错误！")
    #3.生成JMToken
    tokens = auth_handler.encode_login_token(user.id)
    return {
        "user":user,
        "token":tokens["access_token"]
    }






