# EVE Ship Randomizer

A cross-platform GUI application for randomly selecting matched pairs of EVE Online ships for dueling simulations. Features real ship data from EVE's Static Data Export (SDE) with authoritative faction, role, and class information.

![Punisher Icon](assets/icon.png)

## Features

- **Random Ship Pairs**: Select two ships in the same class for balanced duels
- **Smart Filtering**: Filter by ship class, race/faction, and role (Combat, Logistics, Tackle, etc.)
- **Real EVE Data**:
  - Ship bonuses and traits from EVE Static Data Export (SDE)
  - 286 publishable ships with accurate attributes
  - 17 factions and 8 roles from authoritative sources
  - Real drone data (bandwidth, capacity) from ESI
- **High-DPI Ship Images**: 256×256 ship renders cached locally
- **Cross-Platform**: Runs on Windows and Linux via tkinter
- **CLI Database Updates**: Headless mode for automated SDE imports (`python main.py --update-db`)
- **Persistent Settings**: Save your filter preferences as JSON

## System Requirements

- **Python**: 3.10+
- **OS**: Windows or Linux
- **RAM**: ~200MB
- **Disk**: ~500MB (for SDE cache and ship images)

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/eve-ship-randomizer.git
cd eve-ship-randomizer
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

Or manually:
```bash
pip install Pillow>=10.0.0 requests>=2.28.0 PyYAML>=6.0
```

### 3. Initialize Database

On first run, the application will prompt you to download and cache the EVE Static Data Export:

```bash
python main.py
```

Or do it headless:
```bash
python main.py --update-db
```

This will:
- Download EVE SDE (~150MB) from CCP's S3 bucket
- Import 286 publishable ships into SQLite
- Fetch drone/slot data from EVE ESI API
- Cache ship images locally

## Usage

### GUI Mode

```bash
python main.py
```

**Controls:**
- **Select Ship Classes**: Check/uncheck classes in the left panel
- **Filter by Faction/Role**: Use the right panel dropdowns
- **Randomize Both**: Click button to pick two matched ships
- **Re-roll One**: Click player buttons to keep one ship and pick a new opponent
- **Reset**: Clear selections to start fresh

**Menu:**
- **File** → Reset / Exit
- **Database** → Update Database / Clear Cache / Settings
- **Help** → About

### CLI Mode (Headless)

Update the database without launching the GUI:

```bash
python main.py --update-db
```

### Settings

Customize via the Settings dialog (Database → Settings):
- **Default Ship Classes**: Pre-select classes to randomize from
- **Default Races**: Pre-select factions
- **Default Roles**: Pre-select combat roles
- **Image Cache**: Toggle local caching (saves bandwidth)
- **Image Size**: 128, 256, or 512 pixels
- **Image Server**: ESI (primary) or evepc.163.com (fallback)

Settings are saved to `settings.json`.

## Data Sources

| Component | Source | Update Frequency |
|-----------|--------|------------------|
| Ship names, bonuses, traits | EVE SDE (YAML) | ~Monthly with patches |
| Slots, drones, attributes | EVE ESI API | Real-time |
| Faction, role, class | Ships.csv (included) | Manual updates |
| Ship renders | ESI images.evetech.net | Updated with patches |

### Ships Included

- **286 publishable ships** across 35 classes
- **17 factions**: Amarr, Caldari, Gallente, Minmatar, Triglavian, pirate factions, and more
- **8 roles**: Combat, EWAR, Logistics, Tackle, Exploration, Mining, Rookie, Transport
- Excludes: Luxury yachts, non-combat vessels, unreleased ships

## Project Structure

```
eve-ship-randomizer/
├── main.py                    # Entry point
├── requirements.txt           # Python dependencies
├── README.md                  # This file
├── .gitignore                # Git ignore rules
├── settings.json             # User settings (generated)
├── assets/
│   ├── icon.ico             # Window icon
│   ├── icon.png             # Icon backup
│   └── default.png          # Fallback ship image
├── database/
│   ├── Ships.csv            # Authoritative faction/role data
│   ├── ships.db             # SQLite database (generated)
│   └── sde_types.yaml       # Cached SDE (generated, ~150MB)
├── images/                   # Cached ship renders (generated)
│   ├── 596.png              # Example: Rifter
│   ├── 597.png              # Example: Punisher
│   └── ...
└── src/
    ├── constants.py         # EVE data mappings
    ├── database.py          # SQLite management
    ├── sde.py               # SDE download & cache
    ├── esi_client.py        # EVE ESI API client
    ├── updater.py           # Database population
    ├── randomizer.py        # Ship pair selection
    ├── settings.py          # JSON persistence
    └── ui/
        ├── main_window.py   # Root window
        ├── filter_panel.py  # Filter selection
        ├── ship_card.py     # Ship display
        ├── update_dialog.py # Database update progress
        └── settings_dialog.py # Settings editor
```

## Configuration

### Environment Variables

None required. All configuration is via `settings.json` or the GUI.

### Excluded Ships

Luxury yachts (novelty items) are automatically excluded:
- Opux Luxury Yacht
- Victorieux Luxury Yacht

Edit `src/constants.py` → `EXCLUDED_SHIP_NAMES` to modify.

## API Rate Limiting

The ESI client enforces a 50ms delay between requests to respect CCP's rate limits. A full database import (~286 ships) takes ~15 seconds.

## Troubleshooting

### Database Won't Update
- Check internet connection (needs access to CCP's S3 bucket)
- If ESI is down, the app will still work with cached ship attributes
- Manual cache clear: Database → Clear Cache

### Ship Images Not Loading
- Images fallback to a default placeholder if ESI is unreachable
- Toggle image caching on/off in Settings
- Or use the alternate image server (evepc.163.com)

### Icon Not Showing (Linux)
- tkinter may have limited icon support on some WMs
- The app will continue to work normally without an icon

## Contributing

Contributions welcome! Areas of interest:
- Additional ship data validation
- UI/UX improvements
- Performance optimizations
- Linux testing and compatibility

## License

MIT License - See LICENSE file (if included)

## Acknowledgments

- **CCP Games** for EVE Online and the Static Data Export
- **EVE Community** for Ships.csv faction/role data
- **ESI API** for real-time ship attribute data

## Related Projects

- [EVE Online SDE](https://www.fuzzwork.co.uk/dump/) - Static Data Export download mirror
- [EVE Swagger Interface (ESI)](https://esi.evetech.net) - Official EVE API
- [EVE Ships Database](https://everef.net) - Community ship reference

---

**Feedback?** Open an issue or submit a pull request!
