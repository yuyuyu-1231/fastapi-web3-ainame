from settings import DB_URI

from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import MetaData

engine = create_async_engine(
    DB_URI,
    echo=True,
    pool_size=10,
    max_overflow=20,
    pool_timeout=10,
    pool_recycle=3600,
    pool_pre_ping=True,
)

AsyncSessionFactory = sessionmaker(
    bind = engine,
    class_=AsyncSession,
    autoflush = True,
    expire_on_commit=False,
)

#定义命名约定的Base类
class Base(DeclarativeBase):
    metadata = MetaData(naming_convention={
        #ix:index，索引
        "ix": 'ix %(column_0_label)s',
        #pk:primary key，主键
        "pk": 'pk %(table_name)s',
        #fk:foreign key，外键
        "fk": 'fk %(table_name)s_%(column_0_name)s_%(referred_table_name)s',
        #uq:unique，唯一
        "uq": 'uq %(table_name)s_%(column_0_name)s',
        #ck:check，检查
        "ck": 'ck %(table_name)s_%(constraint_name)s',
    })

from . import user