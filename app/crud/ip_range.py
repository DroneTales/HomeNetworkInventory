# Home Network Inventory
# Site IP ranges (informational reference) CRUD.
#
# Copyright (C) Mike Petrichenko
# e-mail: btframework@gmail.com
# Project repository: https://github.com/DroneTales/HomeNetworkInventory
#
# SPDX-License-Identifier: AGPL-3.0-or-later

from ipaddress import IPv4Address

from sqlalchemy.orm import Session

from app.core.exceptions import ValidationError
from app.core.validation import require_found, validate_ipv4
from app.models.ip_range import IpRange


def _sort_key(item: IpRange) -> tuple[int, str]:
    try:
        return (int(IPv4Address(item.start_ip)), item.name.lower())
    except ValueError:
        return (0xFFFFFFFF, item.name.lower())

def list_all(db: Session, site_id: int) -> list[IpRange]:
    items = (
        db.query(IpRange)
        .filter(IpRange.site_id == site_id)
        .all()
    )
    items.sort(key=_sort_key)
    return items

def get_by_id(db: Session, range_id: int, site_id: int | None = None) -> IpRange | None:
    item = db.get(IpRange, range_id)
    if item is None:
        return None
    if site_id is not None and item.site_id != site_id:
        return None
    return item

def get_by_name(db: Session, name: str, site_id: int) -> IpRange | None:
    return (
        db.query(IpRange)
        .filter(IpRange.name == name, IpRange.site_id == site_id)
        .first()
    )

def _validate(
    db: Session,
    site_id: int,
    name: str,
    start_ip: str,
    end_ip: str,
    exclude_id: int | None = None,
) -> tuple[str, str, str]:
    name = (name or "").strip()
    if not name:
        raise ValidationError("Name is required", field="name")

    existing = get_by_name(db, name, site_id)
    if existing is not None and existing.id != exclude_id:
        raise ValidationError(
            f"IP range '{name}' already exists in this home",
            field="name",
        )

    start_ip = validate_ipv4(start_ip, field="start_ip")
    end_ip = validate_ipv4(end_ip, field="end_ip")

    start = IPv4Address(start_ip)
    end = IPv4Address(end_ip)
    if start > end:
        raise ValidationError(
            f"Start IP {start_ip} must be less than or equal to end IP {end_ip}",
            field="start_ip",
        )

    query = db.query(IpRange).filter(IpRange.site_id == site_id)
    if exclude_id is not None:
        query = query.filter(IpRange.id != exclude_id)
    for other in query.all():
        try:
            other_start = IPv4Address(other.start_ip)
            other_end = IPv4Address(other.end_ip)
        except ValueError:
            continue
        if start <= other_end and other_start <= end:
            raise ValidationError(
                f"IP range {start_ip}-{end_ip} overlaps with '{other.name}' "
                f"({other.start_ip}-{other.end_ip})",
                field="start_ip",
            )

    return name, start_ip, end_ip

def create(
    db: Session,
    site_id: int,
    name: str,
    start_ip: str,
    end_ip: str,
) -> IpRange:
    name, start_ip, end_ip = _validate(db, site_id, name, start_ip, end_ip)
    item = IpRange(site_id=site_id, name=name, start_ip=start_ip, end_ip=end_ip)
    db.add(item)
    db.flush()
    return item

def update(
    db: Session,
    range_id: int,
    name: str,
    start_ip: str,
    end_ip: str,
) -> IpRange:
    item = require_found(get_by_id(db, range_id), "IP range")
    name, start_ip, end_ip = _validate(
        db, item.site_id, name, start_ip, end_ip, exclude_id=range_id
    )
    item.name = name
    item.start_ip = start_ip
    item.end_ip = end_ip
    db.flush()
    return item

def delete(db: Session, range_id: int) -> None:
    item = get_by_id(db, range_id)
    if item is None:
        return
    db.delete(item)
    db.flush()
