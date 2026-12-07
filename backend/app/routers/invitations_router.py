from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload
from app.auth import get_current_user
from app.database import get_db
from app.models import Invitation, Project, TeamMember, User
from app.schemas import InvitationCreateRequest, InvitationOut

router = APIRouter(prefix="/api/invitations", tags=["Collaboration Invitations"])


def serialize_invitation(inv: Invitation) -> InvitationOut:
    return InvitationOut(
        id=inv.id,
        sender_id=inv.sender_id,
        sender_name=inv.sender.name if inv.sender else "Unknown",
        receiver_id=inv.receiver_id,
        receiver_name=inv.receiver.name if inv.receiver else "Unknown",
        project_id=inv.project_id,
        project_title=inv.project.title if inv.project else "Unknown Project",
        proposed_role=inv.proposed_role,
        message=inv.message or "",
        status=inv.status,
        created_at=inv.created_at,
    )


@router.post("", response_model=InvitationOut, status_code=status.HTTP_201_CREATED)
def send_invitation(
    payload: InvitationCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.receiver_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You cannot send a collaboration request to yourself.",
        )

    receiver = db.query(User).filter(User.id == payload.receiver_id).first()
    if not receiver:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Target student not found")

    project = db.query(Project).filter(Project.id == payload.project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")

    # Verify sender is owner or existing team member of the project
    is_member = (
        project.owner_id == current_user.id
        or db.query(TeamMember)
        .filter(TeamMember.project_id == project.id, TeamMember.user_id == current_user.id)
        .first()
        is not None
    )
    if not is_member:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only project team members can send collaboration invitations.",
        )

    already_in_team = (
        db.query(TeamMember)
        .filter(TeamMember.project_id == project.id, TeamMember.user_id == payload.receiver_id)
        .first()
    )
    if already_in_team:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This student is already a member of the selected project.",
        )

    duplicate_pending = (
        db.query(Invitation)
        .filter(
            Invitation.project_id == payload.project_id,
            Invitation.receiver_id == payload.receiver_id,
            Invitation.status == "pending",
        )
        .first()
    )
    if duplicate_pending:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A pending invitation already exists for this student on this project.",
        )

    inv = Invitation(
        sender_id=current_user.id,
        receiver_id=payload.receiver_id,
        project_id=payload.project_id,
        proposed_role=payload.proposed_role.strip() or "Collaborator",
        message=payload.message.strip(),
        status="pending",
    )
    db.add(inv)
    db.commit()

    loaded = (
        db.query(Invitation)
        .options(
            joinedload(Invitation.sender),
            joinedload(Invitation.receiver),
            joinedload(Invitation.project),
        )
        .filter(Invitation.id == inv.id)
        .first()
    )
    return serialize_invitation(loaded)


@router.get("/received", response_model=list[InvitationOut])
def get_received_invitations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    invs = (
        db.query(Invitation)
        .options(
            joinedload(Invitation.sender),
            joinedload(Invitation.receiver),
            joinedload(Invitation.project),
        )
        .filter(Invitation.receiver_id == current_user.id)
        .order_by(Invitation.created_at.desc())
        .all()
    )
    return [serialize_invitation(i) for i in invs]


@router.get("/sent", response_model=list[InvitationOut])
def get_sent_invitations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    invs = (
        db.query(Invitation)
        .options(
            joinedload(Invitation.sender),
            joinedload(Invitation.receiver),
            joinedload(Invitation.project),
        )
        .filter(Invitation.sender_id == current_user.id)
        .order_by(Invitation.created_at.desc())
        .all()
    )
    return [serialize_invitation(i) for i in invs]


@router.put("/{invitation_id}/accept", response_model=InvitationOut)
def accept_invitation(
    invitation_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    inv = (
        db.query(Invitation)
        .options(
            joinedload(Invitation.sender),
            joinedload(Invitation.receiver),
            joinedload(Invitation.project),
        )
        .filter(Invitation.id == invitation_id)
        .first()
    )
    if not inv:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Invitation not found")
    if inv.receiver_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to accept this invitation")
    if inv.status != "pending":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Invitation is already {inv.status}")

    inv.status = "accepted"
    exists = (
        db.query(TeamMember)
        .filter(TeamMember.project_id == inv.project_id, TeamMember.user_id == current_user.id)
        .first()
    )
    if not exists:
        db.add(
            TeamMember(
                project_id=inv.project_id,
                user_id=current_user.id,
                assigned_role=inv.proposed_role or "Collaborator",
            )
        )
    db.commit()
    db.refresh(inv)
    return serialize_invitation(inv)


@router.put("/{invitation_id}/reject", response_model=InvitationOut)
def reject_invitation(
    invitation_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    inv = (
        db.query(Invitation)
        .options(
            joinedload(Invitation.sender),
            joinedload(Invitation.receiver),
            joinedload(Invitation.project),
        )
        .filter(Invitation.id == invitation_id)
        .first()
    )
    if not inv:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Invitation not found")
    if inv.receiver_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to reject this invitation")
    if inv.status != "pending":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Invitation is already {inv.status}")

    inv.status = "rejected"
    db.commit()
    db.refresh(inv)
    return serialize_invitation(inv)


@router.delete("/{invitation_id}", response_model=InvitationOut)
def cancel_invitation(
    invitation_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    inv = (
        db.query(Invitation)
        .options(
            joinedload(Invitation.sender),
            joinedload(Invitation.receiver),
            joinedload(Invitation.project),
        )
        .filter(Invitation.id == invitation_id)
        .first()
    )
    if not inv:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Invitation not found")
    if inv.sender_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only the sender can cancel an invitation")
    if inv.status != "pending":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only pending invitations can be cancelled")

    inv.status = "cancelled"
    db.commit()
    db.refresh(inv)
    return serialize_invitation(inv)
