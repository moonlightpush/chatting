"""
数据库连接配置
- 创建异步数据库引擎和会话工厂
- 类比前端：相当于创建一个全局的 axios 实例，所有请求都通过它发
"""

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
# AsyncSession = 异步数据库会话（一次"对话"，可以包含多次查询）
# async_sessionmaker = 会话工厂（每次需要操作数据库时创建一个新会话）
# create_async_engine = 创建数据库连接引擎（管理连接池，类似前端的 axios.create）

from app.config import settings

# 创建数据库引擎（连接池）
# echo=False 表示不打印 SQL 语句到控制台（调试时可以改 True）
engine = create_async_engine(settings.database_url, echo=False)

# 创建会话工厂
# expire_on_commit=False：提交后对象属性不过期，避免每次访问属性都要重新查询
async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def get_db() -> AsyncSession:
    """
    获取数据库会话的依赖函数
    - FastAPI 的 Depends() 会调用这个函数
    - async with 确保用完后自动关闭会话（类似前端的 try/finally）
    - yield 把会话"借"给路由函数用，用完自动归还
    """
    async with async_session() as session:
        yield session
