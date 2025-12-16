import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from core.deps import get_current_user
from db.database import get_db
from models.job import StoryJob
from models.user import User
from schemas.job import StoryJobResponse

logger = logging.getLogger("backend.job")

router = APIRouter(
    prefix="/jobs",
    tags=["jobs"]
)


@router.get("/{job_id}", response_model=StoryJobResponse)
def get_job_status(
    job_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get job status by job ID.
    Users can only access their own jobs.
    Protected by JWT authentication.
    """
    job = db.query(StoryJob).filter(StoryJob.job_id == job_id).first()
    
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    # Authorization check - users can only access their own jobs
    if job.owner_email != current_user.email:
        logger.warning(f"User {current_user.email} attempted to access job {job_id} owned by {job.owner_email}")
        raise HTTPException(status_code=403, detail="Access forbidden")
    
    logger.info(f"User {current_user.email} accessed job {job_id}")
    return job
