# Home Network Inventory
# Connections UI.
#
# Copyright (C) Mike Petrichenko
# e-mail: btframework@gmail.com
# Project repository: https://github.com/DroneTales/HomeNetworkInventory
#
# SPDX-License-Identifier: AGPL-3.0-or-later

import re

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from sqlalchemy.orm import Session

from app.core.constants import CONNECTION_TYPE_PHYSICAL
from app.core.deps import require_admin, require_edit, require_site, require_user
from app.core.exceptions import ValidationError
from app.core.templating import render
from app.core.utils import to_int
from app.crud import connection as crud_connection
from app.crud import device as crud_device
from app.crud import wifi_network as crud_wifi
from app.database import get_db
from app.models.connection import Connection
from app.models.site import Site
from app.models.user import User

def _natural_key(name: str) -> list:
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", name)]


router = APIRouter(prefix="/connections", tags=["connections"])

@router.get("")
def list_connections(
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(require_user),
    site: Site = Depends(require_site),
):
    connections = [
        c for c in crud_connection.list_all(db, site.id)
        if c.source_port is not None and c.target_port is not None
    ]
    warning = request.session.pop("warning", None)

    connection_groups = []
    groups_by_device = {}

    def _add_entry(c, local, remote_dev, remote, direction):
        dev = local.device
        if dev.id not in groups_by_device:
            icon = (
                dev.device_type.icon
                if dev.device_type and dev.device_type.icon
                else None
            )
            group = {"device": dev, "icon": icon, "connections": []}
            groups_by_device[dev.id] = group
            connection_groups.append(group)
        groups_by_device[dev.id]["connections"].append({
            "conn": c,
            "local": local,
            "remote_dev": remote_dev,
            "remote": remote,
            "dir": direction,
        })

    for c in connections:
        if c.source_port.device_id == c.target_port.device_id:
            # Internal link (e.g. WAN <-> LAN bridge inside one device):
            # show it once, in the device's own group.
            _add_entry(c, c.source_port, c.target_port.device, c.target_port, "internal")
        else:
            _add_entry(c, c.source_port, c.target_port.device, c.target_port, "outgoing")
            _add_entry(c, c.target_port, c.source_port.device, c.source_port, "incoming")

    connection_groups.sort(
        key=lambda g: (g["device"].human_readable_name or "").lower()
    )
    for group in connection_groups:
        group["connections"].sort(key=lambda e: _natural_key(e["local"].name))

    wifi_nets = crud_wifi.list_by_site(db, site.id)
    devices = crud_device.list_for_connections(db, site.id)
    location_groups_by_key: dict = {}
    location_groups: list[dict] = []
    for d in devices:
        key = d.location.id if d.location else None
        if key not in location_groups_by_key:
            group = {"location": d.location, "devices": []}
            location_groups_by_key[key] = group
            location_groups.append(group)
        icon = d.device_type.icon if d.device_type and d.device_type.icon else None
        location_groups_by_key[key]["devices"].append({"device": d, "icon": icon})

    for g in location_groups:
        g["devices"].sort(key=lambda x: (x["device"].human_readable_name or "").lower())

    location_groups.sort(
        key=lambda g: (
            (1, "") if g["location"] is None
            else (0, g["location"].name.lower())
        )
    )

    # ---- Devices by gateway ----
    ip_owner: dict = {}
    for d in devices:
        for iface in d.interfaces:
            for ip in iface.ip_addresses:
                if ip.address:
                    ip_owner.setdefault(ip.address, d)

    gateway_groups_by_key: dict = {}
    gateway_groups: list[dict] = []
    for d in devices:
        gw_set = set()
        for iface in d.interfaces:
            for ip in iface.ip_addresses:
                gw = (ip.gateway or "").strip()
                if gw:
                    gw_set.add(gw)
        if not gw_set:
            gw_set = {None}
        icon = d.device_type.icon if d.device_type and d.device_type.icon else None
        for gw in gw_set:
            if gw not in gateway_groups_by_key:
                group = {
                    "gateway": gw,
                    "owner": ip_owner.get(gw) if gw else None,
                    "devices": [],
                }
                gateway_groups_by_key[gw] = group
                gateway_groups.append(group)
            gateway_groups_by_key[gw]["devices"].append({"device": d, "icon": icon})

    for g in gateway_groups:
        g["devices"].sort(key=lambda x: (x["device"].human_readable_name or "").lower())

    def _gateway_ip_key(value):
        parts = (value or "").split(".")
        if len(parts) != 4:
            return (999, 999, 999, 999)
        try:
            return tuple(int(p) for p in parts)
        except ValueError:
            return (999, 999, 999, 999)

    gateway_groups.sort(
        key=lambda g: (
            1 if g["gateway"] is None else 0,
            _gateway_ip_key(g["gateway"]),
        )
    )

    wireless = []
    for w in wifi_nets:
        clients = []
        seen = set()
        for iface in w.connected_interfaces:
            dev = iface.device
            if dev is None or dev.id in seen:
                continue
            seen.add(dev.id)
            clients.append({
                "device": dev,
                "interface": iface,
            })
        if clients:
            clients.sort(key=lambda c: (c["device"].human_readable_name or "").lower())
            wireless.append({
                "wifi": w,
                "device": w.device,
                "clients": clients,
            })

    return render(
        request,
        "connections/list.html",
        user=user,
        current_site=site,
        connection_groups=connection_groups,
        wireless=wireless,
        location_groups=location_groups,
        gateway_groups=gateway_groups,
        warning=warning,
    )

@router.get("/new", response_class=HTMLResponse)
def new_connection_form(
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(require_edit),
    site: Site = Depends(require_site),
):
    devices_payload = _devices_with_ports(db, site.id)
    return render(
        request,
        "connections/form.html",
        user=user,
        current_site=site,
        devices_payload=devices_payload,
        form_action="/connections/new",
        is_edit=False,
        form_data={},
    )

@router.post("/new")
async def new_connection_submit(
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(require_edit),
    site: Site = Depends(require_site),
):
    form = await request.form()

    source_port_id = to_int(form.get("source_port_id"))
    target_port_id = to_int(form.get("target_port_id"))
    connection_type = (form.get("connection_type") or CONNECTION_TYPE_PHYSICAL).strip().lower()
    cable_type = (form.get("cable_type") or "").strip() or None
    description = (form.get("description") or "").strip() or None
    is_active = form.get("is_active") == "on"

    try:
        crud_connection.create(
            db,
            site_id=site.id,
            source_port_id=source_port_id,
            target_port_id=target_port_id,
            connection_type=connection_type,
            cable_type=cable_type,
            description=description,
            is_active=is_active,
        )
        db.commit()

    except ValidationError as e:
        db.rollback()
        devices_payload = _devices_with_ports(db, site.id)
        return render(
            request,
            "connections/form.html",
            user=user,
            current_site=site,
            devices_payload=devices_payload,
            form_action="/connections/new",
            is_edit=False,
            error=e.message,
            form_data={
                "source_port_id": source_port_id or "",
                "target_port_id": target_port_id or "",
                "connection_type": connection_type,
                "cable_type": cable_type or "",
                "description": description or "",
                "is_active": is_active,
            },
        )

    return RedirectResponse("/connections", status_code=303)

@router.get("/{connection_id}/edit", response_class=HTMLResponse)
def edit_connection_form(
    connection_id: int,
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(require_edit),
    site: Site = Depends(require_site),
):
    connection = crud_connection.get_by_id(db, connection_id, site_id=site.id)
    if connection is None:
        raise HTTPException(status_code=404, detail="Connection not found")

    devices_payload = _devices_with_ports(db, site.id, exclude_connection_id=connection_id)
    return render(
        request,
        "connections/form.html",
        user=user,
        current_site=site,
        devices_payload=devices_payload,
        form_action=f"/connections/{connection_id}/edit",
        is_edit=True,
        form_data={
            "source_port_id": connection.source_port_id,
            "target_port_id": connection.target_port_id,
            "connection_type": connection.connection_type,
            "cable_type": connection.cable_type or "",
            "description": connection.description or "",
            "is_active": connection.is_active,
        },
    )

@router.post("/{connection_id}/edit")
async def edit_connection_submit(
    connection_id: int,
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(require_edit),
    site: Site = Depends(require_site),
):
    form = await request.form()

    source_port_id = to_int(form.get("source_port_id"))
    target_port_id = to_int(form.get("target_port_id"))
    connection_type = (form.get("connection_type") or CONNECTION_TYPE_PHYSICAL).strip().lower()
    cable_type = (form.get("cable_type") or "").strip() or None
    description = (form.get("description") or "").strip() or None
    is_active = form.get("is_active") == "on"

    try:
        crud_connection.update(
            db,
            connection_id=connection_id,
            site_id=site.id,
            source_port_id=source_port_id,
            target_port_id=target_port_id,
            connection_type=connection_type,
            cable_type=cable_type,
            description=description,
            is_active=is_active,
        )
        db.commit()

    except ValidationError as e:
        db.rollback()
        devices_payload = _devices_with_ports(db, site.id, exclude_connection_id=connection_id)
        return render(
            request,
            "connections/form.html",
            user=user,
            current_site=site,
            devices_payload=devices_payload,
            form_action=f"/connections/{connection_id}/edit",
            is_edit=True,
            error=e.message,
            form_data={
                "source_port_id": source_port_id or "",
                "target_port_id": target_port_id or "",
                "connection_type": connection_type,
                "cable_type": cable_type or "",
                "description": description or "",
                "is_active": is_active,
            },
        )

    return RedirectResponse("/connections", status_code=303)

@router.post("/{connection_id}/delete")
def delete_connection(
    connection_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_admin),
    site: Site = Depends(require_site),
):
    connection = crud_connection.get_by_id(db, connection_id, site_id=site.id)
    if connection is None:
        raise HTTPException(status_code=404, detail="Connection not found")

    crud_connection.delete(db, connection_id)
    db.commit()
    return RedirectResponse("/connections", status_code=303)

@router.post("/move-device")
async def move_device(
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(require_edit),
    site: Site = Depends(require_site),
):
    payload = await request.json()
    device_id = to_int(payload.get("device_id"))
    raw_location_id = payload.get("location_id")
    location_id = None if raw_location_id in (None, "", 0) else to_int(raw_location_id)

    try:
        crud_device.move_to_location(db, device_id=device_id, site_id=site.id, location_id=location_id)
        db.commit()
    except ValidationError as e:
        db.rollback()
        return JSONResponse({"ok": False, "error": e.message}, status_code=400)

    return JSONResponse({"ok": True})

def _devices_with_ports(
    db: Session,
    site_id: int,
    exclude_connection_id: int | None = None,
) -> list[dict]:
    occupied_query = db.query(
        Connection.source_port_id,
        Connection.target_port_id,
        Connection.connection_type,
    )
    if exclude_connection_id is not None:
        occupied_query = occupied_query.filter(Connection.id != exclude_connection_id)
    devices = crud_device.list_all(db, site_id)
    valid_port_ids = {p.id for d in devices for p in d.ports}

    occupied: dict[int, set[str]] = {}
    for src, tgt, ctype in occupied_query.all():
        if src not in valid_port_ids or tgt not in valid_port_ids:
            continue
        occupied.setdefault(src, set()).add(ctype)
        occupied.setdefault(tgt, set()).add(ctype)

    payload = []
    for d in devices:
        ports = []
        for p in d.ports:
            ports.append({
                "id": p.id,
                "name": p.name,
                "interface_name": p.interface.name if p.interface else "",
                "occupied_types": sorted(occupied.get(p.id, set())),
            })
        if ports:
            payload.append({
                "id": d.id,
                "hostname": d.hostname,
                "name": d.human_readable_name,
                "ports": ports,
            })
    return payload
