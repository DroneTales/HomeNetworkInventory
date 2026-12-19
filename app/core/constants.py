# Home Network Inventory
# Shared string constants (roles, types, protocols).
#
# Copyright (C) Mike Petrichenko
# e-mail: btframework@gmail.com
# Project repository: https://github.com/DroneTales/HomeNetworkInventory
#
# SPDX-License-Identifier: AGPL-3.0-or-later

ROLE_ADMIN = "admin"
ROLE_USER = "user"
VALID_ROLES = {ROLE_ADMIN, ROLE_USER}

PF_PROTOCOL_TCP = "tcp"
PF_PROTOCOL_UDP = "udp"
PF_PROTOCOL_BOTH = "both"
VALID_PF_PROTOCOLS = {PF_PROTOCOL_TCP, PF_PROTOCOL_UDP, PF_PROTOCOL_BOTH}

MIN_PASSWORD_LENGTH = 8

NAT_LOOPBACK_NONE = "None"
NAT_LOOPBACK_OFF = "Off"
NAT_LOOPBACK_ON = "On"
VALID_NAT_LOOPBACK = {NAT_LOOPBACK_NONE, NAT_LOOPBACK_OFF, NAT_LOOPBACK_ON}

IFACE_TYPE_ETHERNET = "ethernet"
IFACE_TYPE_WIFI = "wifi"
IFACE_TYPE_WIFI_AP = "wifi_ap"
IFACE_TYPE_WAN = "wan"
IFACE_TYPE_VIRTUAL = "virtual"
IFACE_TYPE_PORT = "port"
IFACE_TYPE_VOIP = "voip"
IFACE_TYPE_TR069 = "tr069"
VALID_IFACE_TYPES = {
    IFACE_TYPE_ETHERNET,
    IFACE_TYPE_WIFI,
    IFACE_TYPE_WIFI_AP,
    IFACE_TYPE_WAN,
    IFACE_TYPE_VIRTUAL,
    IFACE_TYPE_PORT,
    IFACE_TYPE_VOIP,
    IFACE_TYPE_TR069,
}

# Display order of interface types in the devices list and on the device page.
IFACE_TYPE_ORDER = {
    IFACE_TYPE_ETHERNET: 0,
    IFACE_TYPE_WIFI_AP: 1,
    IFACE_TYPE_WIFI: 2,
    IFACE_TYPE_VOIP: 3,
    IFACE_TYPE_TR069: 4,
    IFACE_TYPE_PORT: 5,
    IFACE_TYPE_VIRTUAL: 6,
    IFACE_TYPE_WAN: 7,
}

def iface_type_rank(iface_type: str | None) -> int:
    return IFACE_TYPE_ORDER.get(iface_type or "", len(IFACE_TYPE_ORDER))

VALID_BANDS = {"2.4", "5", "6"}

MAC_FILTER_DISABLED = 0
MAC_FILTER_WHITELIST = 1
MAC_FILTER_BLACKLIST = 2
VALID_MAC_FILTER_MODES = {MAC_FILTER_DISABLED, MAC_FILTER_WHITELIST, MAC_FILTER_BLACKLIST}

IP_TYPE_STATIC = "static"
IP_TYPE_DHCP = "dhcp"
IP_TYPE_EXTERNAL = "external"
IP_TYPE_RESERVED = "reserved"
VALID_IP_ADDRESS_TYPES = {
    IP_TYPE_STATIC,
    IP_TYPE_DHCP,
    IP_TYPE_EXTERNAL,
    IP_TYPE_RESERVED,
}
MAC_REQUIRED_IP_TYPES = {IP_TYPE_DHCP, IP_TYPE_RESERVED}

DHCP_POOL_TYPE_DYNAMIC = "dynamic"
DHCP_POOL_TYPE_FIXED = "fixed"
VALID_DHCP_POOL_TYPES = {DHCP_POOL_TYPE_DYNAMIC, DHCP_POOL_TYPE_FIXED}

CONNECTION_TYPE_PHYSICAL = "physical"
CONNECTION_TYPE_LOGICAL = "logical"
VALID_CONNECTION_TYPES = {CONNECTION_TYPE_PHYSICAL, CONNECTION_TYPE_LOGICAL}

VALID_SERVICE_PROTOCOLS = {
    "dhcp",
    "dns",
    "ftp",
    "http",
    "https",
    "imap",
    "mqtt",
    "nfs",
    "ntp",
    "other",
    "pop3",
    "rdp",
    "rtp",
    "rtsp",
    "sftp",
    "smb",
    "smtp",
    "ssh",
    "telnet",
    "vnc",
}

# Colours offered for visual device groups on the Network Map.
TOPOLOGY_GROUP_COLORS = {
    "blue": "#3b82f6",
    "green": "#22c55e",
    "amber": "#f59e0b",
    "red": "#ef4444",
    "violet": "#a855f7",
    "cyan": "#06b6d4",
    "pink": "#ec4899",
    "lime": "#84cc16",
}
TOPOLOGY_GROUP_COLOR_VALUES = set(TOPOLOGY_GROUP_COLORS.values())
TOPOLOGY_GROUP_DEFAULT_COLOR = TOPOLOGY_GROUP_COLORS["blue"]
