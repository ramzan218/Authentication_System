from datetime import datetime
from typing import Dict, List, Optional

from pydantic import BaseModel, field_validator


class StoryOptionsSchema(BaseModel):
    text: str
    node_id: Optional[int] = None


class StoryNodeBase(BaseModel):
    content: str
    is_ending: bool = False
    is_winning_ending: bool = False


class CompleteStoryNodeResponse(StoryNodeBase):
    id: int
    image_url: Optional[str] = None  # AI-generated scene image
    options: List[StoryOptionsSchema] = []

    class Config:
        from_attributes = True


class StoryBase(BaseModel):
    title: str
    session_id: Optional[str] = None

    class Config:
        from_attributes = True


class CreateStoryRequest(BaseModel):
    theme: str
    
    @field_validator('theme')
    @classmethod
    def validate_theme(cls, v: str) -> str:
        """
        Validate theme input:
        - Strip whitespace
        - Enforce length limits (max 200 chars)
        - Ensure non-empty
        """
        v = v.strip()
        if not v:
            raise ValueError('Theme cannot be empty')
        if len(v) < 3:
            raise ValueError('Theme must be at least 3 characters long')
        if len(v) > 200:
            raise ValueError('Theme must not exceed 200 characters')
        return v


class CompleteStoryResponse(StoryBase):
    id: int
    title_image_url: Optional[str] = None  # AI-generated title card
    created_at: datetime
    root_node: CompleteStoryNodeResponse
    all_nodes: Dict[int, CompleteStoryNodeResponse]

    class Config:
        from_attributes = True