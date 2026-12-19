# Home Network Inventory
# Topology (map-only) device groups CRUD.
#
# Copyright (C) Mike Petrichenko
# e-mail: btframework@gmail.com
# Project repository: https://github.com/DroneTales/HomeNetworkInventory
#
# SPDX-License-Identifier: AGPL-3.0-or-later

from sqlalchemy import func
from sqlalchemy.orm import Session, selectinload

from app.core.constants import (
    TOPOLOGY_GROUP_COLOR_VALUES,
    TOPOLOGY_GROUP_DEFAULT_COLOR,
)
from app.core.exceptions import ValidationError
from app.core.validation import require_found
from app.models.device import Device
from app.models.topology_group import TopologyGroup, TopologyGroupMember

MAX_NAME_LENGTH = 100

def list_by_site(db: Session, site_id: int) -> list[TopologyGroup]:
    return (
        db.query(TopologyGroup)
        .options(selectinload(TopologyGroup.members))
        .filter(TopologyGroup.site_id == site_id)
        .order_by(TopologyGroup.id)
        .all()
    )

def get_by_id(db: Session, group_id: int, site_id: int | None = None) -> TopologyGroup | None:
    group = db.get(TopologyGroup, group_id)
    if group is None:
        return None
    if site_id is not None and group.site_id != site_id:
        return None
    return group

def _normalize_name(name: str | None) -> str | None:
    name = (name or "").strip()
    if len(name) > MAX_NAME_LENGTH:
        raise ValidationError(
            f"Group name must be at most {MAX_NAME_LENGTH} characters", field="name"
        )
    return name or None

def _normalize_color(color: str | None) -> str:
    color = (color or TOPOLOGY_GROUP_DEFAULT_COLOR).strip().lower()
    if color not in TOPOLOGY_GROUP_COLOR_VALUES:
        raise ValidationError("Unknown group color", field="color")
    return color

def _validate_device_ids(
    db: Session,
    site_id: int,
    device_ids,
    exclude_group_id: int | None = None,
) -> list[int]:
    try:
        ids = sorted({int(x) for x in (device_ids or [])})
    except (TypeError, ValueError):
        raise ValidationError("Invalid device list", field="device_ids") from None

    if len(ids) < 2:
        raise ValidationError("Select at least two devices", field="device_ids")

    devices = (
        db.query(Device)
        .filter(Device.site_id == site_id, Device.id.in_(ids))
        .all()
    )
    if len(devices) != len(ids):
        raise ValidationError("Some devices were not found in this home", field="device_ids")

    if len({d.location_id for d in devices}) > 1:
        raise ValidationError(
            "Grouped devices must belong to the same location", field="device_ids"
        )

    taken = db.query(TopologyGroupMember).filter(TopologyGroupMember.device_id.in_(ids))
    if exclude_group_id is not None:
        taken = taken.filter(TopologyGroupMember.group_id != exclude_group_id)
    if taken.first() is not None:
        raise ValidationError(
            "Some devices already belong to another group", field="device_ids"
        )
    return ids

def create(
    db: Session,
    site_id: int,
    device_ids,
    name: str | None = None,
    color: str | None = None,
) -> TopologyGroup:
    name = _normalize_name(name)
    color = _normalize_color(color)
    ids = _validate_device_ids(db, site_id, device_ids)

    group = TopologyGroup(site_id=site_id, name=name, color=color)
    db.add(group)
    db.flush()
    for device_id in ids:
        db.add(TopologyGroupMember(group_id=group.id, device_id=device_id))
    db.flush()
    return group

def update(
    db: Session,
    group_id: int,
    name: str | None = None,
    color: str | None = None,
) -> TopologyGroup:
    group = require_found(get_by_id(db, group_id), "Group")
    group.name = _normalize_name(name)
    group.color = _normalize_color(color)
    db.flush()
    return group

def delete(db: Session, group_id: int) -> None:
    group = get_by_id(db, group_id)
    if group is None:
        return
    db.delete(group)
    db.flush()

def remove_device(db: Session, device_id: int) -> None:
    """Remove a device from its map group (dissolve the group if it drops below two)."""
    memberships = (
        db.query(TopologyGroupMember)
        .filter(TopologyGroupMember.device_id == device_id)
        .all()
    )
    if not memberships:
        return

    affected = {m.group_id for m in memberships}
    for membership in memberships:
        db.delete(membership)
    db.flush()

    for group_id in affected:
        remaining = (
            db.query(func.count(TopologyGroupMember.device_id))
            .filter(TopologyGroupMember.group_id == group_id)
            .scalar()
            or 0
        )
        if remaining < 2:
            group = db.get(TopologyGroup, group_id)
            if group is not None:
                db.delete(group)
    db.flush()

def describe(db: Session, group: TopologyGroup) -> dict:
    rows = (
        db.query(TopologyGroupMember.device_id)
        .filter(TopologyGroupMember.group_id == group.id)
        .order_by(TopologyGroupMember.device_id)
        .all()
    )
    device_ids = [row[0] for row in rows]
    location_id = None
    if device_ids:
        first = db.get(Device, device_ids[0])
        if first is not None:
            location_id = first.location_id
    return {
        "id": group.id,
        "name": group.name or "",
        "color": group.color,
        "location_id": location_id,
        "device_ids": device_ids,
    }
