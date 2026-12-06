# Home Network Inventory
# Devices UI: form payload collectors.
#
# Copyright (C) Mike Petrichenko
# e-mail: btframework@gmail.com
# Project repository: https://github.com/DroneTales/HomeNetworkInventory
#
# SPDX-License-Identifier: AGPL-3.0-or-later

import json
from app.core.constants import DHCP_POOL_TYPE_DYNAMIC, IFACE_TYPE_ETHERNET, IP_TYPE_STATIC, PF_PROTOCOL_TCP
from app.core.utils import to_int

def _parse_mac_filter_data(raw: str) -> list[dict]:
    raw = (raw or "").strip()
    if not raw:
        return []
    try:
        data = json.loads(raw)
    except (ValueError, TypeError):
        return []
    if not isinstance(data, list):
        return []
    result = []
    for item in data:
        if not isinstance(item, dict):
            continue
        device_id = to_int(item.get("device"))
        if device_id is None:
            continue
        result.append({
            "id": to_int(item.get("id")),
            "device": device_id,
            "active": bool(item.get("active", True)),
        })
    return result

def _collect_interfaces(form) -> list[dict]:
    ids = form.getlist("interface_id")
    names = form.getlist("interface_name")
    types = form.getlist("interface_type")
    macs = form.getlist("interface_mac")
    bands = form.getlist("interface_band")
    addresses = form.getlist("interface_address")
    masks = form.getlist("interface_mask")
    address_types = form.getlist("interface_address_type")
    gateways = form.getlist("interface_gateway")
    dns_list = form.getlist("interface_dns")
    wifi_links = form.getlist("interface_connected_wifi")
    network_ids = form.getlist("interface_network_id")

    result = []
    for i, name in enumerate(names):
        name = (name or "").strip()
        if not name:
            continue

        item_id = to_int(ids[i] if i < len(ids) else None)
        iface_type = (types[i] if i < len(types) else IFACE_TYPE_ETHERNET).strip().lower()
        mac = (macs[i] if i < len(macs) else "").strip() or None
        band = (bands[i] if i < len(bands) else "").strip() or None

        address = (addresses[i] if i < len(addresses) else "").strip() or None
        mask = (masks[i] if i < len(masks) else "").strip() or None
        address_type = (address_types[i] if i < len(address_types) else IP_TYPE_STATIC).strip().lower()
        gateway = (gateways[i] if i < len(gateways) else "").strip() or None
        dns = (dns_list[i] if i < len(dns_list) else "").strip() or None
        connected_wifi = (wifi_links[i] if i < len(wifi_links) else "").strip() or None
        network_id = to_int(network_ids[i] if i < len(network_ids) else None)

        result.append({
            "id": item_id,
            "name": name,
            "type": iface_type,
            "mac": mac,
            "band": band,
            "address": address,
            "mask": mask,
            "address_type": address_type,
            "gateway": gateway,
            "dns": dns,
            "connected_wifi_network_id": connected_wifi,
            "network_id": network_id,
        })

    return result

def _collect_ports(form) -> list[dict]:
    ids = form.getlist("port_id")
    names = form.getlist("port_name")
    interface_ids = form.getlist("port_interface_id")
    descriptions = form.getlist("port_description")

    result = []
    for i, name in enumerate(names):
        name = (name or "").strip()
        if not name:
            continue

        item_id = to_int(ids[i] if i < len(ids) else None)
        interface_id = (interface_ids[i] if i < len(interface_ids) else "").strip() or None
        description = (descriptions[i] if i < len(descriptions) else "").strip() or None

        result.append({
            "id": item_id,
            "name": name,
            "interface_id": interface_id,
            "description": description,
        })

    return result

def _iter_rows(form, marker: str):
    """Split the submitted form into rows, using `marker` as the row anchor.

    A browser omits an unchecked checkbox from the payload entirely, so rows
    cannot be matched by their position in a per-field list: one unchecked box
    shifts every index that follows. Each row starts with an always-submitted
    hidden field (`marker`) and the payload keeps the DOM order, so grouping by
    that field stays correct no matter which boxes are checked.
    """
    row = None
    for key, value in form.multi_items():
        if key == marker:
            if row is not None:
                yield row
            row = {}
        if row is not None:
            row.setdefault(key, []).append(value)
    if row is not None:
        yield row


def _field(row, name: str, default: str = "") -> str:
    values = row.get(name)
    return values[0] if values else default


def _checkbox(row, name: str) -> bool:
    return name in row


def _collect_wifi_networks(form) -> list[dict]:
    result = []
    for row in _iter_rows(form, "wifi_id"):
        ssid = _field(row, "wifi_ssid").strip()
        if not ssid:
            continue

        result.append({
            "id": to_int(_field(row, "wifi_id") or None),
            "ssid": ssid,
            "interface_id": _field(row, "wifi_interface_id").strip() or None,
            "encryption": _field(row, "wifi_encryption").strip() or None,
            "password": _field(row, "wifi_password").strip() or None,
            "is_guest": _checkbox(row, "wifi_is_guest"),
            "mac_filter": to_int(_field(row, "wifi_mac_filter", "0")) or 0,
            "mac_filters": _parse_mac_filter_data(_field(row, "wifi_mac_filter_data")),
        })

    return result

def _collect_dhcp_pools(form) -> list[dict]:
    ids = form.getlist("dhcp_id")
    names = form.getlist("dhcp_name")
    types = form.getlist("dhcp_type")
    starts = form.getlist("dhcp_start_ip")
    ends = form.getlist("dhcp_end_ip")
    gateways = form.getlist("dhcp_gateway")
    dns_list = form.getlist("dhcp_dns")
    descriptions = form.getlist("dhcp_description")

    result = []
    for i, start in enumerate(starts):
        start = (start or "").strip()
        end = (ends[i] if i < len(ends) else "").strip()
        if not start and not end:
            continue

        item_id = to_int(ids[i] if i < len(ids) else None)
        result.append({
            "id": item_id,
            "name": (names[i] if i < len(names) else "").strip() or None,
            "type": (types[i] if i < len(types) else DHCP_POOL_TYPE_DYNAMIC).strip().lower(),
            "start_ip": start,
            "end_ip": end,
            "gateway": (gateways[i] if i < len(gateways) else "").strip() or None,
            "dns": (dns_list[i] if i < len(dns_list) else "").strip() or None,
            "description": (descriptions[i] if i < len(descriptions) else "").strip() or None,
        })

    return result

def _collect_credentials(form) -> list[dict]:
    ids = form.getlist("credential_id")
    type_ids = form.getlist("credential_type_id")
    usernames = form.getlist("credential_username")
    passwords = form.getlist("credential_password")
    descriptions = form.getlist("credential_description")

    result = []
    max_len = max(len(usernames), len(passwords), len(type_ids), len(ids))

    for i in range(max_len):
        item_id = to_int(ids[i] if i < len(ids) else None)
        type_id = to_int(type_ids[i] if i < len(type_ids) else None)
        username = (usernames[i] if i < len(usernames) else "").strip() or None
        password = (passwords[i] if i < len(passwords) else "").strip() or None
        description = (descriptions[i] if i < len(descriptions) else "").strip() or None

        if type_id is None and username is None and password is None:
            continue

        result.append({
            "id": item_id,
            "type_id": type_id,
            "username": username,
            "password": password,
            "description": description,
        })

    return result

def _collect_services(form) -> list[dict]:
    ids = form.getlist("service_id")
    names = form.getlist("service_name")
    protocols = form.getlist("service_protocol")
    urls = form.getlist("service_url")
    usernames = form.getlist("service_username")
    passwords = form.getlist("service_password")
    descriptions = form.getlist("service_description")

    result = []
    for i, name in enumerate(names):
        name = (name or "").strip()
        if not name:
            continue

        item_id = to_int(ids[i] if i < len(ids) else None)
        protocol = (protocols[i] if i < len(protocols) else "").strip() or None
        url = (urls[i] if i < len(urls) else "").strip() or None
        username = (usernames[i] if i < len(usernames) else "").strip() or None
        password = (passwords[i] if i < len(passwords) else "").strip() or None
        description = (descriptions[i] if i < len(descriptions) else "").strip() or None

        result.append({
            "id": item_id,
            "name": name,
            "protocol": protocol,
            "url": url,
            "username": username,
            "password": password,
            "description": description,
        })

    return result

def _collect_port_forwards(form) -> list[dict]:
    result = []
    for row in _iter_rows(form, "pf_id"):
        ext_start = _field(row, "pf_external_start").strip()
        ext_end = _field(row, "pf_external_end").strip()
        if not ext_start and not ext_end:
            continue

        target_type = _field(row, "pf_target_type", "device").strip().lower() or "device"
        internal_device_id = to_int(_field(row, "pf_internal_device_id") or None)
        internal_ip_manual = _field(row, "pf_internal_ip_manual").strip() or None

        if target_type == "ip":
            internal_device_id = None
        else:
            internal_ip_manual = None

        result.append({
            "id": to_int(_field(row, "pf_id") or None),
            "external_port_start": ext_start,
            "external_port_end": ext_end,
            "protocol": _field(row, "pf_protocol", PF_PROTOCOL_TCP).strip().lower() or PF_PROTOCOL_TCP,
            "internal_device_id": internal_device_id,
            "internal_ip_manual": internal_ip_manual,
            "internal_port_start": _field(row, "pf_internal_start").strip(),
            "internal_port_end": _field(row, "pf_internal_end").strip(),
            "description": _field(row, "pf_description").strip() or None,
            "nat_loopback": _field(row, "pf_nat_loopback", "None").strip() or "None",
            "is_active": _checkbox(row, "pf_is_active"),
        })
    return result
