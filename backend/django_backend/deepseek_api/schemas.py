from ninja import Schema
from typing import Optional, List

# 登录输入/输出
class LoginIn(Schema):
    username: str
    password: str

class LoginOut(Schema):
    api_key: str
    expiry: int

# 对话输入/输出
class ChatIn(Schema):
    session_id: Optional[str] = None
    user_input: str

class ChatOut(Schema):
    reply: str
    timestamp: str

# 历史记录输出
class HistoryOut(Schema):
    history: str

# 错误响应
class ErrorResponse(Schema):
    error: str
