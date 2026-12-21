
from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from app.database import Base, engine, get_db
from app import models, schemas
from app.ml import predict_issue


# -----------------------------------------
# 1. Application Lifespan
# -----------------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        Base.metadata.create_all(bind=engine)
        print("SignalDesk database initialized successfully.")
        print("SignalDesk API started successfully.")

        yield

    finally:
        print("SignalDesk API shutting down.")


# -----------------------------------------
# 2. Initialize FastAPI Application
# -----------------------------------------

app = FastAPI(
    title="SignalDesk API",
    description="AI-powered Issue Management and Classification System",
    version="1.0.0",
    lifespan=lifespan
)


# -----------------------------------------
# 3. Configure CORS
# -----------------------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# -----------------------------------------
# 4. Root Endpoint
# -----------------------------------------

@app.get("/")
def root():
    return {
        "message": "SignalDesk API is running successfully",
        "version": "1.0.0"
    }


# -----------------------------------------
# 5. Health Check
# -----------------------------------------

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "SignalDesk"
    }


# -----------------------------------------
# 6. Create Issue with ML Classification
# -----------------------------------------

@app.post(
    "/issues",
    response_model=schemas.IssueResponse,
    status_code=201
)
def create_issue(
    issue: schemas.IssueCreate,
    db: Session = Depends(get_db)
):
    try:
        prediction = predict_issue(issue.description)

        if (
            not isinstance(prediction, dict)
            or "category" not in prediction
            or "confidence" not in prediction
        ):
            raise ValueError("Invalid ML prediction response")

        new_issue = models.Issue(
            title=issue.title,
            description=issue.description,
            category=prediction["category"],
            confidence=prediction["confidence"],
            priority="Medium",
            status="Open"
        )

        db.add(new_issue)
        db.commit()
        db.refresh(new_issue)

        return new_issue

    except SQLAlchemyError as exc:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Database error while creating issue"
        ) from exc

    except HTTPException:
        db.rollback()
        raise

    except Exception as exc:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Issue classification or creation failed"
        ) from exc


# -----------------------------------------
# 7. Retrieve All Issues with Pagination
# -----------------------------------------

@app.get(
    "/issues",
    response_model=list[schemas.IssueResponse]
)
def get_issues(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    try:
        issues = (
            db.query(models.Issue)
            .order_by(models.Issue.id.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

        return issues

    except SQLAlchemyError as exc:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve issues"
        ) from exc


# -----------------------------------------
# 8. Retrieve a Specific Issue
# -----------------------------------------

@app.get(
    "/issues/{issue_id}",
    response_model=schemas.IssueResponse
)
def get_issue(
    issue_id: int,
    db: Session = Depends(get_db)
):
    

    try:
        issue = (
            db.query(models.Issue)
            .filter(models.Issue.id == issue_id)
            .first()
        )

        if issue is None:
            raise HTTPException(
                status_code=404,
                detail="Issue not found"
            )

        return issue

    except HTTPException:
        raise

    except SQLAlchemyError as exc:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve issue"
        ) from exc


# -----------------------------------------
# 9. Update Issue Priority and Status
# -----------------------------------------

@app.patch(
    "/issues/{issue_id}",
    response_model=schemas.IssueResponse
)
def update_issue(
    issue_id: int,
    updates: schemas.IssueUpdate,
    db: Session = Depends(get_db)
):
    try:
        issue = (
            db.query(models.Issue)
            .filter(models.Issue.id == issue_id)
            .first()
        )

        if issue is None:
            raise HTTPException(
                status_code=404,
                detail="Issue not found"
            )

        update_data = updates.model_dump(exclude_unset=True)

        if not update_data:
            raise HTTPException(
                status_code=400,
                detail="No update fields provided"
            )

        allowed_fields = {"priority", "status"}

        invalid_fields = set(update_data) - allowed_fields

        if invalid_fields:
            raise HTTPException(
                status_code=400,
                detail="Only priority and status can be updated"
            )

        for key, value in update_data.items():
            setattr(issue, key, value)

        db.commit()
        db.refresh(issue)

        return issue

    except HTTPException:
        db.rollback()
        raise

    except SQLAlchemyError as exc:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Database error while updating issue"
        ) from exc


# -----------------------------------------
# 10. Application Information
# -----------------------------------------

@app.get("/api/info")
def api_info():
    return {
        "application": "SignalDesk",
        "version": "1.0.0",
        "framework": "FastAPI",
        "database": "SQLite",
        "ml_classification": "Enabled",
        "status": "Running"
    }
