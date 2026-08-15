from pydantic import BaseModel
from typing import List


class TimelineEvent(BaseModel):
    year: int
    title: str
    description: str


class HistoricalResult(BaseModel):
    topic: str
    title: str
    facts: str
    narrative: str
    visual_prompt: str
    tags: List[str]
