from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload
from sqlalchemy.exc import IntegrityError

from app.database.connection import get_db
from app.database.models import Queue, RoutingRule, User
from app.schemas.routing import (
    RoutingRuleCreate,
    RoutingRuleUpdate,
    RoutingRuleStatus,
    RoutingRuleResponse,
    RoutingRulePartialUpdate,
    RoutingRuleBase
)
from app.services.auth_service import get_admin_user


router = APIRouter(
    prefix="/api/routing-rules",
    tags=["Routing Rules"]
)


@router.get("/", response_model=list[RoutingRuleResponse])
def get_routing_rules(
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user)
):
    return (
        db.query(RoutingRule)
        .options(joinedload(RoutingRule.queue))
        .order_by(RoutingRule.rule_order)
        .all()
    )


@router.post(
    "/",
    response_model=RoutingRuleResponse,
    status_code=status.HTTP_201_CREATED
)
def create_routing_rule(
    data: RoutingRuleCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user)
):
    queue = db.query(Queue).filter(
        Queue.id == data.queue_id
    ).first()

    if not queue:
        raise HTTPException(
            status_code=404,
            detail="Queue not found"
        )

    rule = RoutingRule(**data.model_dump())

    db.add(rule)

    try:
        db.commit()
        db.refresh(rule)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="A rule with this priority already exists"
        )

    return rule


@router.put(
    "/{rule_id}",
    response_model=RoutingRuleResponse
)
def update_routing_rule(
    rule_id: int,
    data: RoutingRuleUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user)
):
    rule = db.query(RoutingRule).filter(
        RoutingRule.id == rule_id
    ).first()

    if not rule:
        raise HTTPException(
            status_code=404,
            detail="Routing rule not found"
        )

    queue = db.query(Queue).filter(
        Queue.id == data.queue_id
    ).first()

    if not queue:
        raise HTTPException(
            status_code=404,
            detail="Queue not found"
        )

    for field, value in data.model_dump().items():
        setattr(rule, field, value)

    try:
        db.commit()
        db.refresh(rule)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="A rule with this priority already exists"
        )

    return rule


@router.patch(
    "/{rule_id}/status",
    response_model=RoutingRuleResponse
)
def update_rule_status(
    rule_id: int,
    data: RoutingRuleStatus,
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user)
):
    rule = db.query(RoutingRule).filter(
        RoutingRule.id == rule_id
    ).first()

    if not rule:
        raise HTTPException(
            status_code=404,
            detail="Routing rule not found"
        )

    rule.is_active = data.is_active

    db.commit()
    db.refresh(rule)

    return rule


@router.delete("/{rule_id}")
def delete_routing_rule(
    rule_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user)
):
    rule = db.query(RoutingRule).filter(
        RoutingRule.id == rule_id
    ).first()

    if not rule:
        raise HTTPException(
            status_code=404,
            detail="Routing rule not found"
        )

    db.delete(rule)
    db.commit()

    return {
        "message": "Routing rule deleted successfully"
    }



@router.patch(
    "/{rule_id}",
    response_model=RoutingRuleResponse
)
def partially_update_routing_rule(
    rule_id: int,
    data: RoutingRulePartialUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user)
):
    # Find the existing rule.
    rule = db.query(RoutingRule).filter(
        RoutingRule.id == rule_id
    ).first()

    if not rule:
        raise HTTPException(
            status_code=404,
            detail="Routing rule not found"
        )

    # Get only the fields provided by the admin.
    updates = data.model_dump(exclude_unset=True)
           
    for field, value in updates.items():
        if value is None:
            raise HTTPException(
                status_code=400,
                detail=f"{field} cannot be null"
            )
    # Merge existing values with the provided updates.
    merged_data = {
        "name": rule.name,
        "rule_order": rule.rule_order,
        "condition_type": rule.condition_type,
        "conditions": rule.conditions,
        "queue_id": rule.queue_id,
        "set_urgency": rule.set_urgency
    }

    merged_data.update(updates)

    # Validate the complete updated rule.
    try:
        validated_data = RoutingRuleBase(**merged_data)

    except Exception as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc)
        )

    # Check whether the requested queue exists.
    queue = db.query(Queue).filter(
        Queue.id == validated_data.queue_id
    ).first()

    if not queue:
        raise HTTPException(
            status_code=404,
            detail="Queue not found"
        )

    # Apply validated changes.
    for field, value in validated_data.model_dump().items():
        setattr(rule, field, value)

    try:
        db.commit()
        db.refresh(rule)

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="A rule with this priority already exists"
        )

    return rule