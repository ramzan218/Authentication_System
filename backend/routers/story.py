import logging
import uuid
from datetime import datetime
from typing import Optional

import bleach
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from core.deps import get_current_user, get_rate_limit_key
from core.story_generator import StoryGenerator
from db.database import get_db, SessionLocal
from models.job import StoryJob
from models.story import Story, StoryNode
from models.user import User
from schemas.story import CompleteStoryResponse, CompleteStoryNodeResponse, CreateStoryRequest

logger = logging.getLogger("backend.story")

router = APIRouter(prefix="/stories", tags=["stories"])

# Rate limiter setup
try:
    from slowapi import Limiter
    limiter = Limiter(key_func=get_rate_limit_key)
except ImportError:
    limiter = None


def sanitize_input(text: str) -> str:
    """Sanitize user input to prevent XSS attacks"""
    return bleach.clean(text, strip=True)


@router.post("/create")
def create_story(
    payload: CreateStoryRequest,
    background_tasks: BackgroundTasks,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Create a new story generation job.
    This endpoint is protected by JWT authentication and rate limiting.
    """
    # NOTE: Rate limiting temporarily disabled due to implementation issue
    # TODO: Fix slowapi integration - needs to be used as decorator
    # if limiter:
    #     try:
    #         limiter.limit("10/minute")(request)
    #     except Exception as e:
    #         from models.audit import AuditLog
    #         client_ip = request.client.host if request.client else "unknown"
    #         logger.warning(f"Rate limit exceeded for user {current_user.email} from {client_ip}: {e}")
    #         
    #         # Log rate limit violation
    #         audit = AuditLog(
    #             event_type="rate_limit_exceeded",
    #             user_email=current_user.email,
    #             ip_address=client_ip,
    #             details=f"Story creation rate limit exceeded"
    #         )
    #         db.add(audit)
    #         db.commit()
    #         
    #         raise HTTPException(status_code=429, detail="Too many requests. Please wait before creating another story.")
    
    
    # Sanitize theme input
    theme = sanitize_input(payload.theme)
    
    if not theme:
        raise HTTPException(status_code=400, detail="Theme is required")
    
    # Generate unique job ID
    job_id = str(uuid.uuid4())
    session_id = str(uuid.uuid4())
    
    # Create job record with owner tracking
    job = StoryJob(
        job_id=job_id,
        session_id=session_id,
        theme=theme,
        status="pending",
        owner_email=current_user.email
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    
    # Schedule generation in background
    try:
        background_tasks.add_task(generate_story_task, job_id, theme, session_id)
        logger.info(f"Story generation job {job_id} created for user {current_user.email}")
    except Exception as e:
        logger.error(f"Failed to schedule story generation: {e}")
        raise HTTPException(status_code=500, detail="Failed to schedule generation")
    
    return {"job_id": job_id, "status": job.status}


def generate_story_task(job_id: str, theme: str, session_id: str):
    """
    Background task to generate a story.
    Handles all errors and updates job status accordingly.
    """
    db = SessionLocal()
    
    try:
        job = db.query(StoryJob).filter(StoryJob.job_id == job_id).first()
        
        if not job:
            logger.error(f"Job {job_id} not found")
            return
        
        try:
            job.status = "processing"
            db.commit()
            logger.info(f"Processing job {job_id} with theme: {theme}")
            
            # Generate the story
            story = StoryGenerator.generate_story(db, session_id, theme)
            
            job.story_id = story.id
            job.status = "completed"
            job.completed_at = datetime.utcnow()
            db.commit()
            logger.info(f"Job {job_id} completed successfully")
            
        except Exception as e:
            job.status = "failed"
            job.completed_at = datetime.utcnow()
            job.error = "Story generation failed"  # Don't expose internal error details
            db.commit()
            logger.exception(f"Story generation failed for job {job_id}: {e}")
            
    except Exception as e:
        logger.exception(f"Fatal error in generate_story_task for job {job_id}: {e}")
    finally:
        db.close()


@router.get("/{story_id}/complete", response_model=CompleteStoryResponse)
def get_complete_story(
    story_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get complete story with all nodes.
    Protected by JWT authentication.
    """
    story = db.query(Story).filter(Story.id == story_id).first()
    if not story:
        raise HTTPException(status_code=404, detail="Story not found")
    
    # Optional: Add ownership check if you want users to only access their own stories
    # This would require adding owner_email to Story model
    
    try:
        complete_story = build_complete_story_tree(db, story)
        logger.info(f"User {current_user.email} retrieved story {story_id}")
        return complete_story
    except Exception as e:
        logger.exception(f"Failed to build story tree for story {story_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to load story")


def build_complete_story_tree(db: Session, story: Story) -> CompleteStoryResponse:
    """
    Build a complete story response with all nodes.
    """
    nodes = db.query(StoryNode).filter(StoryNode.story_id == story.id).all()
    
    if not nodes:
        raise HTTPException(status_code=500, detail="Story has no nodes")
    
    node_dict = {}
    for node in nodes:
        node_response = CompleteStoryNodeResponse(
            id=node.id,
            content=node.content,
            is_ending=node.is_ending,
            is_winning_ending=node.is_winning_ending,
            options=node.options or []
        )
        node_dict[node.id] = node_response
    
    root_node = next((node for node in nodes if node.is_root), None)
    if not root_node:
        raise HTTPException(status_code=500, detail="Story root node not found")
    
    return CompleteStoryResponse(
        id=story.id,
        title=story.title,
        session_id=story.session_id,
        created_at=story.created_at,
        root_node=node_dict[root_node.id],
        all_nodes=node_dict
    )