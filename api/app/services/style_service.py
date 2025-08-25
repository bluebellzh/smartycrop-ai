"""
Style Service - Business logic for style generation
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func
from sqlalchemy.orm import selectinload
from app.models.database import (
    Style,
    StyleTemplate,
    AIModel,
    StyleJob,
    StyleAnalytics,
    JobStatus,
    User,
    PointsTransaction,
)
from app.services.user_style_storage import UserStyleStorageService
from datetime import datetime, date
import uuid
from typing import List, Optional
import logging

logger = logging.getLogger(__name__)


class StyleService:
    @staticmethod
    async def get_active_styles(db: AsyncSession) -> List[Style]:
        """Get all active styles with templates"""
        result = await db.execute(
            select(Style)
            .where(Style.is_active == True)
            .order_by(Style.display_order, Style.name)
            .options(selectinload(Style.templates))
        )
        return result.scalars().all()

    @staticmethod
    async def get_style_by_code(code: str, db: AsyncSession) -> Optional[Style]:
        """Get style by code"""
        result = await db.execute(
            select(Style).where(Style.code == code, Style.is_active == True)
        )
        return result.scalar_one_or_none()

    @staticmethod
    async def get_template_by_code(
        style_id: uuid.UUID, template_code: str, db: AsyncSession
    ) -> Optional[StyleTemplate]:
        """Get template by code within a style"""
        result = await db.execute(
            select(StyleTemplate).where(
                and_(
                    StyleTemplate.style_id == style_id,
                    StyleTemplate.code == template_code,
                    StyleTemplate.is_active == True,
                )
            )
        )
        return result.scalar_one_or_none()

    @staticmethod
    async def get_active_models(db: AsyncSession) -> List[AIModel]:
        """Get all active AI models"""
        result = await db.execute(select(AIModel).where(AIModel.is_active == True))
        return result.scalars().all()

    @staticmethod
    async def get_model_by_code(code: str, db: AsyncSession) -> Optional[AIModel]:
        """Get AI model by code"""
        result = await db.execute(
            select(AIModel).where(AIModel.code == code, AIModel.is_active == True)
        )
        return result.scalar_one_or_none()

    @staticmethod
    async def create_style_job(
        user_id: uuid.UUID,
        style_id: uuid.UUID,
        template_id: Optional[uuid.UUID],
        model_id: uuid.UUID,
        custom_prompt: str,
        model_parameters: dict,
        image_data: bytes,
        filename: str,
        db: AsyncSession,
    ) -> StyleJob:
        """Create a new style generation job"""

        # Get style for cost
        style = await db.get(Style, style_id)

        # Generate job ID
        job_id = uuid.uuid4()

        # Store original image in S3
        original_key = await UserStyleStorageService.upload_original_image(
            user_id=str(user_id),
            job_id=str(job_id),
            image_data=image_data,
            filename=filename,
        )

        # Build final prompt (use custom prompt if provided, otherwise use template default)
        final_prompt = custom_prompt
        if not final_prompt and template_id:
            template = await db.get(StyleTemplate, template_id)
            if template and template.default_prompt:
                final_prompt = template.default_prompt

        # Create job record with background removal enabled by default
        job = StyleJob(
            id=job_id,
            user_id=user_id,
            status=JobStatus.PENDING,
            style_id=style_id,
            template_id=template_id,
            model_id=model_id,
            custom_prompt=custom_prompt,
            final_prompt=final_prompt,
            model_parameters=model_parameters,
            original_filename=filename,
            original_file_key=original_key,
            points_charged=style.generation_cost,
            remove_background=True,  # Always remove background
            processing_steps=[
                {"name": "prepare", "status": "pending", "progress": 0},
                {"name": "style", "status": "pending", "progress": 0},
                {"name": "finalize", "status": "pending", "progress": 0},
            ],
            current_step="prepare",
        )

        db.add(job)

        # Deduct points
        user = await db.get(User, user_id)
        if user.points_balance < style.generation_cost:
            raise ValueError(
                f"Insufficient points. Need {style.generation_cost}, have {user.points_balance}"
            )

        user.points_balance -= style.generation_cost

        # Create points transaction record
        transaction = PointsTransaction(
            user_id=user_id,
            type="usage",
            amount=-style.generation_cost,
            balance_after=user.points_balance,
            description=f"Style generation - {style.name}",
            reference_type="style_job",
            reference_id=str(job_id),
        )
        db.add(transaction)

        # Track analytics
        await StyleService.track_generation(
            user_id=user_id,
            style_id=style_id,
            template_id=template_id,
            model_id=model_id,
            points=style.generation_cost,
            db=db,
        )

        await db.commit()
        await db.refresh(job)
        return job

    @staticmethod
    async def get_job(
        job_id: str, user_id: str, db: AsyncSession
    ) -> Optional[StyleJob]:
        """Get a style job by ID and user"""
        result = await db.execute(
            select(StyleJob)
            .where(
                and_(
                    StyleJob.id == uuid.UUID(job_id),
                    StyleJob.user_id == uuid.UUID(user_id),
                )
            )
            .options(
                selectinload(StyleJob.style),
                selectinload(StyleJob.template),
                selectinload(StyleJob.model),
            )
        )
        return result.scalar_one_or_none()

    @staticmethod
    async def get_user_jobs(
        user_id: str, db: AsyncSession, limit: int = 20, offset: int = 0
    ) -> List[StyleJob]:
        """Get user's style generation history"""
        result = await db.execute(
            select(StyleJob)
            .where(StyleJob.user_id == uuid.UUID(user_id))
            .order_by(StyleJob.created_at.desc())
            .limit(limit)
            .offset(offset)
            .options(
                selectinload(StyleJob.style),
                selectinload(StyleJob.template),
                selectinload(StyleJob.model),
            )
        )
        return result.scalars().all()

    @staticmethod
    async def count_user_jobs(user_id: str, db: AsyncSession) -> int:
        """Count total jobs for a user"""
        result = await db.execute(
            select(func.count(StyleJob.id)).where(
                StyleJob.user_id == uuid.UUID(user_id)
            )
        )
        return result.scalar() or 0

    @staticmethod
    async def process_hd_download(
        job_id: str, user_id: str, hd_cost: int, db: AsyncSession
    ):
        """Process HD download and deduct points"""
        job = await StyleService.get_job(job_id, user_id, db)
        if not job:
            raise ValueError("Job not found")

        if job.hd_downloaded:
            return  # Already downloaded

        # Deduct points
        user = await db.get(User, uuid.UUID(user_id))
        if user.points_balance < hd_cost:
            raise ValueError(
                f"Insufficient points. Need {hd_cost}, have {user.points_balance}"
            )

        user.points_balance -= hd_cost
        job.hd_downloaded = True
        job.hd_download_points = hd_cost

        # Create points transaction record
        transaction = PointsTransaction(
            user_id=uuid.UUID(user_id),
            type="usage",
            amount=-hd_cost,
            balance_after=user.points_balance,
            description="HD download - Style generation",
            reference_type="style_job",
            reference_id=str(job.id),
        )
        db.add(transaction)

        # Update analytics
        await StyleService.track_hd_download(
            user_id=uuid.UUID(user_id),
            style_id=job.style_id,
            template_id=job.template_id,
            model_id=job.model_id,
            points=hd_cost,
            db=db,
        )

        await db.commit()

    @staticmethod
    async def track_generation(
        user_id: uuid.UUID,
        style_id: uuid.UUID,
        template_id: Optional[uuid.UUID],
        model_id: uuid.UUID,
        points: int,
        db: AsyncSession,
    ):
        """Track style generation in analytics"""

        today = date.today()
        hour = datetime.utcnow().hour

        # Find or create analytics record
        result = await db.execute(
            select(StyleAnalytics).where(
                and_(
                    StyleAnalytics.user_id == user_id,
                    StyleAnalytics.style_id == style_id,
                    StyleAnalytics.template_id == template_id,
                    StyleAnalytics.model_id == model_id,
                    StyleAnalytics.date == today,
                    StyleAnalytics.hour == hour,
                )
            )
        )
        analytics = result.scalar_one_or_none()

        if not analytics:
            analytics = StyleAnalytics(
                user_id=user_id,
                style_id=style_id,
                template_id=template_id,
                model_id=model_id,
                date=today,
                hour=hour,
                generation_count=0,
                hd_download_count=0,
                total_points_spent=0,
            )
            db.add(analytics)

        analytics.generation_count += 1
        analytics.total_points_spent += points

        # Update template usage count
        if template_id:
            template = await db.get(StyleTemplate, template_id)
            if template:
                template.usage_count += 1

    @staticmethod
    async def track_hd_download(
        user_id: uuid.UUID,
        style_id: uuid.UUID,
        template_id: Optional[uuid.UUID],
        model_id: uuid.UUID,
        points: int,
        db: AsyncSession,
    ):
        """Track HD download in analytics"""

        today = date.today()
        hour = datetime.utcnow().hour

        # Find or create analytics record
        result = await db.execute(
            select(StyleAnalytics).where(
                and_(
                    StyleAnalytics.user_id == user_id,
                    StyleAnalytics.style_id == style_id,
                    StyleAnalytics.template_id == template_id,
                    StyleAnalytics.model_id == model_id,
                    StyleAnalytics.date == today,
                    StyleAnalytics.hour == hour,
                )
            )
        )
        analytics = result.scalar_one_or_none()

        if analytics:
            analytics.hd_download_count += 1
            analytics.total_points_spent += points
