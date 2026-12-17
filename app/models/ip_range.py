# Home Network Inventory
# Informational IP range reference model.
#
# Copyright (C) Mike Petrichenko
# e-mail: btframework@gmail.com
# Project repository: https://github.com/DroneTales/HomeNetworkInventory
#
# SPDX-License-Identifier: AGPL-3.0-or-later

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class IpRange(Base):
    __tablename__ = "ip_ranges"

    id: Mapped[int] = mapped_column(primary_key=True)
    site_id: Mapped[int] = mapped_column(
        ForeignKey("sites.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    start_ip: Mapped[str] = mapped_column(String(45), nullable=False)
    end_ip: Mapped[str] = mapped_column(String(45), nullable=False)

    site: Mapped["Site"] = relationship(back_populates="ip_ranges")
