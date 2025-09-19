import typing as t
from datetime import datetime

from pydantic import BaseModel, Field


class TaskInfo(BaseModel):
    keyword: str
    need_tweet_number: int

class History(BaseModel):
    pk: t.Optional[int] = Field(default=None, alias="id")
    url: str
    keyword: str
    created_on: datetime = Field(default_factory=datetime.now)


class Thread(BaseModel):
    pk: t.Optional[int] = Field(default=None, alias="id")
    url: str
    content: str
    keyword: str
    user_name: str
    user_home: str
    has_video: bool
    has_image: bool
    created_on: datetime = Field(default_factory=datetime.now)


class Comment(BaseModel):
    pk: t.Optional[int] = Field(default=None, alias="id")
    content: str
    keyword: str
    user_name: str
    user_home: str
    has_video: bool
    has_image: bool
    created_on: datetime = Field(default_factory=datetime.now)
    thread_id: int = Field(default=0)
    parent_comment_id: t.Optional[int] = Field(default=None)
    comment_level: int = Field(default=1)
