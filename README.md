![RetroVault banner](docs/banner.svg)

# RetroVault

A shelf-first retro game archive. This public edition is a read-only showcase of the RetroVault overview, with separate shelves for your library and discoveries, title search, and individual edition cards.

![Overview with fictional titles and original cover art](docs/overview.png)

[Browse a screenshot of the library](docs/library.png)

## Run locally

Requires Python 3.10 or later. No packages, accounts or database setup required.

```sh
python demo.py
```

Open <http://127.0.0.1:8765>. Try **My Library**, search for `moth`, then open the matching card. **Discover** shows fictional titles outside the demo library.

```sh
python -B -m unittest -v
```

## Data and privacy

The demo binds to loopback and serves fictional titles, platforms, and original geometric art. It does not read an existing catalog, device inventory, or save files. It has no telemetry or remote assets. Production configuration, SaveSync, ROMs, BIOS files, and third-party artwork are not included. This is a local showcase, not a deployment guide.
