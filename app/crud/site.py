# Home Network Inventory
# Sites (homes) CRUD and user assignment.
#
# Copyright (C) Mike Petrichenko
# e-mail: btframework@gmail.com
# Project repository: https://github.com/DroneTales/HomeNetworkInventory
#
# SPDX-License-Identifier: AGPL-3.0-or-later

from sqlalchemy.orm import Session

from app.core.exceptions import ValidationError
from app.core.validation import require_found
from app.models.device import Device
from app.models.site import Site
from app.models.user import User
from app.models.user_site import UserSite


def list_all(db: Session, include_inactive: bool = False) -> list[Site]:
    query = db.query(Site)
    if not include_inactive:
        query = query.filter(Site.is_active == True)  # noqa: E712
    return query.order_by(Site.name).all()

def get_by_id(db: Session, site_id: int) -> Site | None:
    return db.get(Site, site_id)

def get_by_name(db: Session, name: str) -> Site | None:
    return db.query(Site).filter(Site.name == name).first()

def create(
    db: Session,
    name: str,
    address: str | None = None,
    photo: bytes | None = None,
    photo_mime: str | None = None,
    is_active: bool = True,
) -> Site:
    name = (name or "").strip()
    if not name:
        raise ValidationError("Name is required", field="name")
    if len(name) > 100:
        raise ValidationError("Name must be at most 100 characters", field="name")

    if get_by_name(db, name) is not None:
        raise ValidationError(f"Home '{name}' already exists", field="name")

    site = Site(
        name=name,
        address=(address or "").strip() or None,
        photo=photo,
        photo_mime=photo_mime,
        is_active=is_active,
    )
    db.add(site)
    db.flush()
    return site

def update(
    db: Session,
    site_id: int,
    name: str,
    address: str | None = None,
    photo: bytes | None = None,
    photo_mime: str | None = None,
    is_active: bool = True,
) -> Site:
    site = require_found(get_by_id(db, site_id), "Home")

    name = (name or "").strip()
    if not name:
        raise ValidationError("Name is required", field="name")
    if len(name) > 100:
        raise ValidationError("Name must be at most 100 characters", field="name")

    existing = get_by_name(db, name)
    if existing is not None and existing.id != site_id:
        raise ValidationError(f"Home '{name}' already exists", field="name")

    site.name = name
    site.address = (address or "").strip() or None
    site.is_active = is_active
    if photo is not None:
        site.photo = photo
        site.photo_mime = photo_mime
    db.flush()
    return site

def clear_photo(db: Session, site_id: int) -> Site:
    site = require_found(get_by_id(db, site_id), "Home")
    site.photo = None
    site.photo_mime = None
    db.flush()
    return site

def is_empty(db: Session, site_id: int) -> bool:
    """A home can be deleted when it has no devices.

    Reference data (locations, networks, IP ranges), the map layout and user
    assignments are removed together with the home by the foreign key cascade.
    """
    return db.query(Device).filter(Device.site_id == site_id).count() == 0

def delete(db: Session, site_id: int) -> None:
    site = get_by_id(db, site_id)
    if site is None:
        return

    if not is_empty(db, site_id):
        raise ValidationError(
            "Cannot delete: home contains devices. "
            "Remove or move its devices first.",
            field="id",
        )

    db.delete(site)
    db.flush()


def is_user_assigned(db: Session, user_id: int, site_id: int) -> bool:
    return (
        db.query(UserSite)
        .filter(UserSite.user_id == user_id, UserSite.site_id == site_id)
        .first()
        is not None
    )

def assign_user(db: Session, user_id: int, site_id: int) -> None:
    require_found(db.get(User, user_id), "User", field="user_id")
    require_found(db.get(Site, site_id), "Home", field="site_id")

    if is_user_assigned(db, user_id, site_id):
        return

    db.add(UserSite(user_id=user_id, site_id=site_id))
    db.flush()

def unassign_user(db: Session, user_id: int, site_id: int) -> None:
    link = (
        db.query(UserSite)
        .filter(UserSite.user_id == user_id, UserSite.site_id == site_id)
        .first()
    )
    if link is None:
        return
    db.delete(link)
    db.flush()
