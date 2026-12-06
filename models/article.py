from pydantic import BaseModel
from typing import Optional


class Article(BaseModel):

    title: str

    source: str

    url: str

    published_date: Optional[str] = None

    author: Optional[str] = None

    description: Optional[str] = None

    content: Optional[str] = None