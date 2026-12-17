# Home Network Inventory
# Reference CRUD UI: IP ranges (informational notepad).
#
# Copyright (C) Mike Petrichenko
# e-mail: btframework@gmail.com
# Project repository: https://github.com/DroneTales/HomeNetworkInventory
#
# SPDX-License-Identifier: AGPL-3.0-or-later

from fastapi import Depends, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session

from app.core.deps import require_edit, require_site
from app.core.exceptions import ValidationError
from app.core.templating import render
from app.core.utils import redirect_with_error
from app.crud import ip_range as crud_ip_range
from app.database import get_db
from app.models.site import Site
from app.models.user import User
from app.routers.reference_ui.base import router, _ref_form

@router.get("/ip-ranges", response_class=HTMLResponse)
def ip_ranges_list(
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(require_edit),
    site: Site = Depends(require_site),
):
    items = crud_ip_range.list_all(db, site.id)
    rows = [{"id": x.id, "cells": [x.name, x.start_ip, x.end_ip]} for x in items]
    return render(
        request,
        "reference/list.html",
        user=user,
        current_site=site,
        title_key="reference.title.ip_ranges",
        add_url="/reference/ip-ranges/new",
        edit_url_prefix="/reference/ip-ranges/",
        delete_url_prefix="/reference/ip-ranges/",
        column_keys=["devices.list.name", "devices.form.field.start_ip", "devices.form.field.end_ip"],
        rows=rows,
    )

@router.get("/ip-ranges/new", response_class=HTMLResponse)
def ip_ranges_new_form(
    request: Request,
    user: User = Depends(require_edit),
    site: Site = Depends(require_site),
):
    return _ref_form(
        request,
        user,
        site,
        "reference/ip_range_form.html",
        "/reference/ip-ranges/new",
        False,
        {},
    )

@router.post("/ip-ranges/new")
async def ip_ranges_new_submit(
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(require_edit),
    site: Site = Depends(require_site),
):
    form = await request.form()
    name = (form.get("name") or "").strip()
    start_ip = (form.get("start_ip") or "").strip()
    end_ip = (form.get("end_ip") or "").strip()

    try:
        crud_ip_range.create(db, site_id=site.id, name=name, start_ip=start_ip, end_ip=end_ip)
        db.commit()
    except ValidationError as e:
        db.rollback()
        return _ref_form(
            request,
            user,
            site,
            "reference/ip_range_form.html",
            "/reference/ip-ranges/new",
            False,
            {"name": name, "start_ip": start_ip, "end_ip": end_ip},
            error=e.message,
        )
    return RedirectResponse("/reference/ip-ranges", status_code=303)

@router.get("/ip-ranges/{item_id}/edit", response_class=HTMLResponse)
def ip_ranges_edit_form(
    item_id: int,
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(require_edit),
    site: Site = Depends(require_site),
):
    item = crud_ip_range.get_by_id(db, item_id, site_id=site.id)
    if item is None:
        raise HTTPException(status_code=404, detail="Not found")
    return _ref_form(
        request,
        user,
        site,
        "reference/ip_range_form.html",
        f"/reference/ip-ranges/{item_id}/edit",
        True,
        {"name": item.name, "start_ip": item.start_ip, "end_ip": item.end_ip},
    )

@router.post("/ip-ranges/{item_id}/edit")
async def ip_ranges_edit_submit(
    item_id: int,
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(require_edit),
    site: Site = Depends(require_site),
):
    item = crud_ip_range.get_by_id(db, item_id, site_id=site.id)
    if item is None:
        raise HTTPException(status_code=404, detail="Not found")

    form = await request.form()
    name = (form.get("name") or "").strip()
    start_ip = (form.get("start_ip") or "").strip()
    end_ip = (form.get("end_ip") or "").strip()

    try:
        crud_ip_range.update(db, range_id=item_id, name=name, start_ip=start_ip, end_ip=end_ip)
        db.commit()
    except ValidationError as e:
        db.rollback()
        return _ref_form(
            request,
            user,
            site,
            "reference/ip_range_form.html",
            f"/reference/ip-ranges/{item_id}/edit",
            True,
            {"name": name, "start_ip": start_ip, "end_ip": end_ip},
            error=e.message,
        )
    return RedirectResponse("/reference/ip-ranges", status_code=303)

@router.post("/ip-ranges/{item_id}/delete")
def ip_ranges_delete(
    item_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_edit),
    site: Site = Depends(require_site),
):
    item = crud_ip_range.get_by_id(db, item_id, site_id=site.id)
    if item is None:
        raise HTTPException(status_code=404, detail="Not found")

    try:
        crud_ip_range.delete(db, item_id)
        db.commit()
    except ValidationError as e:
        db.rollback()
        return redirect_with_error("/reference/ip-ranges", e.message)
    return RedirectResponse("/reference/ip-ranges", status_code=303)
