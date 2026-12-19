# Home Network Inventory
# Topology graph data.
#
# Copyright (C) Mike Petrichenko
# e-mail: btframework@gmail.com
# Project repository: https://github.com/DroneTales/HomeNetworkInventory
#
# SPDX-License-Identifier: AGPL-3.0-or-later

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse
from sqlalchemy.orm import Session

from app.core.constants import (
    TOPOLOGY_GROUP_COLORS,
    TOPOLOGY_GROUP_DEFAULT_COLOR,
)
from app.core.deps import require_edit, require_site, require_user
from app.core.exceptions import ValidationError
from app.core.templating import render
from app.crud import device as crud_device
from app.crud import topology_group as crud_topology_group
from app.crud import topology_position as crud_pos
from app.database import get_db
from app.models.site import Site
from app.models.user import User

router = APIRouter(prefix="/topology", tags=["topology"])

@router.get("", response_class=HTMLResponse)
def topology_page(
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(require_user),
    site: Site = Depends(require_site),
):
    return render(
        request,
        "topology/index.html",
        user=user,
        current_site=site,
        group_colors=[
            {"name": name, "hex": value}
            for name, value in TOPOLOGY_GROUP_COLORS.items()
        ],
        group_default_color=TOPOLOGY_GROUP_DEFAULT_COLOR,
    )


@router.get("/data")
def topology_data(
    db: Session = Depends(get_db),
    user: User = Depends(require_user),
    site: Site = Depends(require_site),
):
    devices = crud_device.list_all(db, site.id)
    devices_by_id = {d.id: d for d in devices}

    groups_payload: list[dict] = []
    device_group: dict[int, int] = {}
    for group in crud_topology_group.list_by_site(db, site.id):
        member_ids = [m.device_id for m in group.members]
        if len(member_ids) < 2:
            continue
        member_devices = [devices_by_id.get(mid) for mid in member_ids]
        if any(dev is None for dev in member_devices):
            continue
        member_locations = {dev.location_id for dev in member_devices}
        if len(member_locations) != 1:
            continue
        for dev in member_devices:
            device_group[dev.id] = group.id
        groups_payload.append({
            "id": group.id,
            "name": group.name or "",
            "color": group.color,
            "location_id": next(iter(member_locations)),
            "device_ids": [dev.id for dev in member_devices],
        })

    wifi_broadcaster: dict[int, int] = {}
    wifi_clients: dict[int, set[int]] = {}
    for d in devices:
        for w in d.wifi_networks:
            wifi_broadcaster[w.id] = d.id
            wifi_clients.setdefault(w.id, set())

    for d in devices:
        for iface in d.interfaces:
            wid = iface.connected_wifi_network_id
            if wid and wid in wifi_broadcaster:
                wifi_clients[wid].add(d.id)

    device_clients: dict[int, set[int]] = {}
    device_broadcasters: dict[int, set[int]] = {}
    for wid, broadcaster_id in wifi_broadcaster.items():
        for client_id in wifi_clients.get(wid, ()):
            if client_id == broadcaster_id:
                continue
            device_clients.setdefault(broadcaster_id, set()).add(client_id)
            device_broadcasters.setdefault(client_id, set()).add(broadcaster_id)

    nodes = []
    port_nodes = []

    for d in devices:
        ports_count = len(d.ports)
        has_wifi = len(d.wifi_networks) > 0
        is_wifi_client = any(
            iface.connected_wifi_network_id is not None
            for iface in d.interfaces
        )
        has_loop = any(
            c.target_port is not None and c.target_port.device_id == d.id
            for p in d.ports
            for c in p.connections_from
        )

        wifi_ssids = [w.ssid for w in d.wifi_networks if w.ssid]
        wifi_client_ssids = []
        for iface in d.interfaces:
            if iface.connected_wifi_network and iface.connected_wifi_network.ssid:
                ssid = iface.connected_wifi_network.ssid
                if ssid not in wifi_client_ssids:
                    wifi_client_ssids.append(ssid)

        category = "other"  # Keep for CSS compatibility
        icon = d.device_type.icon if d.device_type and d.device_type.icon else None

        # Prefer the IP flagged as primary; otherwise fall back to the
        # first non-empty address on any interface
        primary_ip = None
        for iface in d.interfaces:
            for ip in iface.ip_addresses:
                if ip.is_primary and ip.address:
                    primary_ip = ip.address
                    break
            if primary_ip:
                break
        if not primary_ip:
            for iface in d.interfaces:
                for ip in iface.ip_addresses:
                    if ip.address:
                        primary_ip = ip.address
                        break
                if primary_ip:
                    break

        macs = [iface.mac for iface in d.interfaces if iface.mac]

        nodes.append({
            "id": f"device-{d.id}",
            "device_id": d.id,
            "label": d.human_readable_name or "",
            "human_name": d.hostname or "",
            "location_id": d.location_id,
            "category": category,
            "icon": icon,
            "ip": primary_ip or "",
            "mac": macs[0] if macs else "",
            "ports_count": ports_count,
            "has_wifi": has_wifi,
            "has_loop": has_loop,
            "is_wifi_client": is_wifi_client,
            "wifi_ssids": wifi_ssids,
            "wifi_client_ssids": wifi_client_ssids,
            "wifi_clients": sorted(device_clients.get(d.id, ())),
            "wifi_broadcasters": sorted(device_broadcasters.get(d.id, ())),
            "has_services": len(d.services) > 0,
            "is_active": d.is_active,
            "group_id": device_group.get(d.id),
        })

        for p in d.ports:
            port_nodes.append({
                "id": f"port-{p.id}",
                "port_id": p.id,
                "device_id": d.id,
                "label": p.name,
                "interface_name": p.interface.name if p.interface else "",
            })

    # Edges come from outgoing connections only; a symmetric connection
    # row already covers both ports, so iterating incoming would duplicate
    edges = []
    for d in devices:
        for p in d.ports:
            for c in p.connections_from:
                if c.target_port is None:
                    continue
                edges.append({
                    "id": f"conn-{c.id}",
                    "source": f"port-{c.source_port_id}",
                    "target": f"port-{c.target_port_id}",
                    "type": c.connection_type,
                    "cable": c.cable_type or "",
                    "is_active": c.is_active,
                })

    # Only locations that actually contain devices are emitted,
    # so the graph never renders empty compound nodes
    locations = {}
    for d in devices:
        if d.location:
            locations[d.location.id] = {"id": d.location.id, "name": d.location.name}

    positions = [
        {"device_id": row.device_id, "x": row.x, "y": row.y}
        for row in crud_pos.list_by_site(db, site.id)
    ]

    return JSONResponse({
        "site": {"id": site.id, "name": site.name},
        "locations": list(locations.values()),
        "devices": nodes,
        "ports": port_nodes,
        "edges": edges,
        "positions": positions,
        "groups": groups_payload,
    })

@router.post("/positions")
async def save_positions(
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(require_edit),
    site: Site = Depends(require_site),
):
    payload = await request.json()
    positions = payload.get("positions") or []
    updated = crud_pos.upsert_many(db, site.id, positions)
    db.commit()
    return JSONResponse({"ok": True, "updated": updated})


@router.delete("/positions")
def reset_positions(
    db: Session = Depends(get_db),
    user: User = Depends(require_edit),
    site: Site = Depends(require_site),
):
    deleted = crud_pos.clear_site(db, site.id)
    db.commit()
    return JSONResponse({"ok": True, "deleted": deleted})

@router.post("/groups")
async def create_group(
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(require_edit),
    site: Site = Depends(require_site),
):
    try:
        payload = await request.json()
    except Exception:
        return JSONResponse({"ok": False, "error": "Invalid request"}, status_code=400)
    if not isinstance(payload, dict):
        return JSONResponse({"ok": False, "error": "Invalid request"}, status_code=400)

    try:
        group = crud_topology_group.create(
            db,
            site_id=site.id,
            device_ids=payload.get("device_ids") or [],
            name=payload.get("name"),
            color=payload.get("color"),
        )
        db.commit()
    except ValidationError as e:
        db.rollback()
        return JSONResponse({"ok": False, "error": e.message}, status_code=400)
    return JSONResponse({"ok": True, "group": crud_topology_group.describe(db, group)})


@router.post("/groups/{group_id}")
async def update_group(
    group_id: int,
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(require_edit),
    site: Site = Depends(require_site),
):
    group = crud_topology_group.get_by_id(db, group_id, site_id=site.id)
    if group is None:
        raise HTTPException(status_code=404, detail="Group not found")

    try:
        payload = await request.json()
    except Exception:
        return JSONResponse({"ok": False, "error": "Invalid request"}, status_code=400)
    if not isinstance(payload, dict):
        return JSONResponse({"ok": False, "error": "Invalid request"}, status_code=400)

    try:
        group = crud_topology_group.update(
            db,
            group_id=group_id,
            name=payload.get("name"),
            color=payload.get("color"),
        )
        db.commit()
    except ValidationError as e:
        db.rollback()
        return JSONResponse({"ok": False, "error": e.message}, status_code=400)
    return JSONResponse({"ok": True, "group": crud_topology_group.describe(db, group)})


@router.delete("/groups/{group_id}")
def delete_group(
    group_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_edit),
    site: Site = Depends(require_site),
):
    group = crud_topology_group.get_by_id(db, group_id, site_id=site.id)
    if group is None:
        raise HTTPException(status_code=404, detail="Group not found")
    crud_topology_group.delete(db, group_id)
    db.commit()
    return JSONResponse({"ok": True})
