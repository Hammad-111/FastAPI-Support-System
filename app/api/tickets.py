from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api.websocket import broadcast
from app.celery_app.tasks import log_reply, send_email
from app.core.deps import get_agent, get_current_user
from app.core.rate_limit import limiter
from app.db.database import get_db
from app.models.reply import Reply
from app.models.ticket import Ticket
from app.models.user import User
from app.schemas.ticket import (
    ReplyCreate,
    ReplyOut,
    TicketCreate,
    TicketOut,
    TicketShort,
    TicketStatusUpdate,
)

router = APIRouter()

VALID_STATUS = ("open", "in_progress", "closed")


async def find_ticket(db: AsyncSession, ticket_id: int) -> Ticket:
    result = await db.execute(select(Ticket).where(Ticket.id == ticket_id))
    ticket = result.scalar_one_or_none()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket


@router.post("", response_model=TicketShort, status_code=201)
@limiter.limit("20/minute")
async def create_ticket(
    request: Request,
    data: TicketCreate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    ticket = Ticket(title=data.title, description=data.description, user_id=user.id)
    db.add(ticket)
    await db.commit()
    await db.refresh(ticket)
    return ticket


@router.get("", response_model=list[TicketShort])
async def list_tickets(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    query = select(Ticket).order_by(Ticket.created_at.desc())
    if user.role != "agent":
        query = query.where(Ticket.user_id == user.id)

    result = await db.execute(query)
    return result.scalars().all()


@router.get("/{ticket_id}", response_model=TicketOut)
async def get_ticket(
    ticket_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Ticket).options(selectinload(Ticket.replies)).where(Ticket.id == ticket_id)
    )
    ticket = result.scalar_one_or_none()

    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    if user.role != "agent" and ticket.user_id != user.id:
        raise HTTPException(status_code=403, detail="Not your ticket")

    return ticket


@router.post("/{ticket_id}/replies", response_model=ReplyOut)
async def add_reply(
    ticket_id: int,
    data: ReplyCreate,
    agent: User = Depends(get_agent),
    db: AsyncSession = Depends(get_db),
):
    ticket = await find_ticket(db, ticket_id)

    reply = Reply(message=data.message, ticket_id=ticket_id, user_id=agent.id)
    db.add(reply)
    await db.commit()
    await db.refresh(reply)

    await broadcast(ticket_id, "new_reply", {
        "id": reply.id,
        "message": reply.message,
        "user_id": reply.user_id,
        "created_at": reply.created_at.isoformat(),
    })

    log_reply.delay(reply.id, ticket_id, agent.email, data.message)
    send_email.delay(ticket.user_id, ticket.title, data.message)

    return reply


@router.patch("/{ticket_id}/status", response_model=TicketShort)
async def update_status(
    ticket_id: int,
    data: TicketStatusUpdate,
    agent: User = Depends(get_agent),
    db: AsyncSession = Depends(get_db),
):
    if data.status not in VALID_STATUS:
        raise HTTPException(status_code=400, detail="Invalid status")

    ticket = await find_ticket(db, ticket_id)
    ticket.status = data.status
    await db.commit()
    await db.refresh(ticket)

    await broadcast(ticket_id, "status_changed", {
        "ticket_id": ticket_id,
        "status": ticket.status,
    })

    return ticket
