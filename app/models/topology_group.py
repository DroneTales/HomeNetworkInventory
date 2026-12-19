# Home Network Inventory
# Network Map (topology) visual device groups.
#
# Copyright (C) Mike Petrichenko
# e-mail: btframework@gmail.com
# Project repository: https://github.com/DroneTales/HomeNetworkInventory
#
# SPDX-License-Identifier: AGPL-3.0-or-later

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class TopologyGroup(Base):
    __tablename__ = "topology_groups"

    id: Mapped[int] = mapped_column(primary_key=True)
    site_id: Mapped[int] = mapped_column(
        ForeignKey("sites.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name: Mapped[str | None] = mapped_column(String(100))
    color: Mapped[str] = mapped_column(String(9), nullable=False, default="#3b82f6")
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, server_default=func.now()
    )

    site: Mapped["Site"] = relationship(back_populates="topology_groups")
    members: Mapped[list["TopologyGroupMember"]] = relationship(
        back_populates="group", cascade="all, delete-orphan"
    )


class TopologyGroupMember(Base):
    __tablename__ = "topology_group_members"
    __table_args__ = (
        UniqueConstraint("device_id", name="uq_topology_group_member_device"),
    )

    group_id: Mapped[int] = mapped_column(
        ForeignKey("topology_groups.id", ondelete="CASCADE"), primary_key=True
    )
    device_id: Mapped[int] = mapped_column(
        ForeignKey("devices.id", ondelete="CASCADE"), primary_key=True
    )

    group: Mapped["TopologyGroup"] = relationship(back_populates="members")
