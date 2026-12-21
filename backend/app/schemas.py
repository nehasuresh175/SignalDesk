
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


# Request schema: Creating a new issue
class IssueCreate(BaseModel):
    title: str = Field(
        min_length=3,
        max_length=200
    )

    description: str = Field(
        min_length=5
    )


# Request schema: Updating an issue
class IssueUpdate(BaseModel):
    priority: Optional[str] = Field(
        default=None,
        pattern="^(Low|Medium|High|Critical)$"
    )

    status: Optional[str] = Field(
        default=None,
        pattern="^(Open|In Progress|Resolved)$"
    )


# Response schema: Returning issue information
class IssueResponse(BaseModel):
    id: int
    title: str
    description: str
    category: Optional[str] = None
    confidence: Optional[float] = None
    priority: str
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
