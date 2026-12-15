# Screenshots

Drop screenshot files into this folder with the exact names below. They are
referenced from the top-level `README.md` and from this file.

Recommended format: PNG, aspect ratio ~16:9, width ~1600 px. Keep file size
under ~500 KB each; use an image optimiser if needed.

## Refresh needed (0.1.8 UI)

Screenshots taken before 2026-11-26 show the pre-0.1.8 interface and must be
re-captured. Refreshed on 2026-12-15: `02-devices-list.png`,
`03-device-view.png`, `04-device-edit.png`, `05-connections.png`,
`06-connections-new.png`, `07-topology.png`, `21-users-list.png`,
`22-user-homes.png`, `23-profile.png`, `24-help.png`,
`30-mobile-devices.png`, `31-mobile-choose-home.png`, `32-dark-theme.png`.
All refreshed as of 2026-12-15. `01-login.png` is intentionally kept in Russian
(left as captured). `11-home-form.png` and `20-reference.png` can stay.

## Required for README

| File | What to capture |
|---|---|
| `02-devices-list.png` | Devices list (desktop), several devices, column "IP Addresses" showing multiple IPs with type icons (globe = external, thumbtack = static, lock = reserved, bolt = dhcp) |
| `03-device-view.png` | A device page with all colour-coded blocks visible |
| `05-connections.png` | Connections list with Edit and Delete buttons |
| `07-topology.png` | Network topology graph with compound nodes (Site → Locations → devices), side panel, legend |

## Core screens

| File | What to capture |
|---|---|
| `01-login.png` | The sign-in form |
| `02-devices-list.png` | The devices list page, desktop layout (see above) |
| `03-device-view.png` | A device page with all colour-coded blocks |
| `04-device-edit.png` | The device edit form (top part is enough) |
| `05-connections.png` | The connections list (see above) |
| `06-connections-new.png` | The "Add connection" form with device/port pickers |
| `07-topology.png` | The topology graph (see above) |

## New features

| File | What to capture |
|---|---|
| `08-port-forwarding.png` | The **Port forwarding** block of a device page (a modem with several rules): protocol, target device, internal ports, NAT loopback, and the Active column |
| `09-incoming-forwards.png` | The device page of a host that is the target of another device's rule, with the **incoming forwards** block visible |
| `13-backup-restore.png` | The "Choose a home" page with the Export / Import buttons (optionally with the import dialog open) |
| `14-wifi-mac-filter.png` | A Wi-Fi network row in the device form with the guest checkbox and the MAC filter mode (whitelist) with its device list |
| `25-icon-picker.png` | The icon picker modal in Reference → Device types, with the icon grid and search field |

## Homes

| File | What to capture |
|---|---|
| `10-choose-home.png` | The "Choose a home" page with two or more home cards (one with a photo, one without) |
| `11-home-form.png` | The "Add home" / "Edit home" form (name, address, photo, active) |
| `12-switch-home.png` | Optional: the header with the home badge and the "Switch home" button |

## Reference, users, profile, help

| File | What to capture |
|---|---|
| `20-reference.png` | The Reference index page with the six cards |
| `21-users-list.png` | The Users list page |
| `22-user-homes.png` | The user edit page showing the "Homes" block with assigned homes and the assign dropdown |
| `23-profile.png` | The Profile page with Preferences and Change password |
| `24-help.png` | The Help page with the table of contents |

## Optional extras

| File | What to capture |
|---|---|
| `30-mobile-devices.png` | The devices list on a phone (card layout) with the new IP row (multiple IPs + icons) |
| `31-mobile-choose-home.png` | The "Choose a home" page on a phone |
| `32-dark-theme.png` | Any page in dark theme (devices list recommended) |
| `33-footer.png` | Optional: close-up of the site footer (brand + social icons + copyright) |

## Tips

- Use a browser window of 1600×900 or similar.
- Make sure no real sensitive information is visible (real passwords, real
  external IPs, real Wi-Fi passwords, real home addresses). Blur or replace
  with demo data.
- For the "Choose a home" screenshot, create two demo homes — one with a
  generic placeholder photo, one without a photo — so both states are shown.
- For mobile screenshots, a physical device or DevTools device emulation
  works fine.
- Show at least one device with multiple IPs (a modem or router with an
  external + a local address) so the new IP column is fully demonstrated.
