# MLB Showdown V2 Documentation

Welcome to the MLB Showdown V2 documentation! All project documentation is organized here for easy navigation and maintenance.

## Documentation Structure

```
docs/
├── README.md                  # This file
├── changelog.md               # Project changelog
├── project-status.md          # Current implementation status
├── project-summary.md         # High-level project overview
├── mvp-complete.md           # MVP achievements
│
├── features/                  # Feature-specific documentation
│   ├── live-gameplay/        # Live gameplay feature
│   │   ├── planning.md
│   │   ├── progress.md
│   │   ├── status.md
│   │   ├── summary.md
│   │   ├── backend-completion.md
│   │   └── completion.md
│   │
│   ├── team-building/        # Team building feature
│   │   └── completion.md
│   │
│   ├── card-image-generation/    # Card rendering feature
│   │   └── completion.md
│   │
│   ├── advanced-gameplay/        # Advanced game mechanics
│   │   └── completion.md
│   │
│   ├── testing-infrastructure/   # Testing setup
│   │   └── completion.md
│   │
│   ├── websocket-improvements/   # WebSocket fixes
│   │   ├── status.md
│   │   ├── diagnostic.md
│   │   └── troubleshooting.md
│   │
│   └── ui-fixes/                 # UI improvements
│       ├── cors-fix.md
│       ├── ui-update-fix.md
│       └── rerender-fix.md
│
├── guides/                    # How-to guides and architecture
│   ├── getting-started.md    # Setup instructions
│   ├── quick-start-gameplay.md   # Quick start guide
│   ├── backend-architecture.md   # Backend guide
│   ├── frontend-architecture.md  # Frontend guide
│   ├── game-engine.md           # Game mechanics
│   ├── api-reference.md         # API documentation
│   └── testing.md               # Testing guide
│
└── backlog/                   # Future work and bug tracking
    └── (empty - ready for future items)
```

## Quick Navigation

### Getting Started
- New to the project? Start with [Getting Started Guide](guides/getting-started.md)
- Want to play quickly? See [Quick Start Gameplay](guides/quick-start-gameplay.md)

### Understanding the System
- **Backend**: [Backend Architecture](guides/backend-architecture.md)
- **Frontend**: [Frontend Architecture](guides/frontend-architecture.md)
- **Game Logic**: [Game Engine Guide](guides/game-engine.md)
- **API**: [API Reference](guides/api-reference.md)
- **Testing**: [Testing Guide](guides/testing.md)

### Project Status
- Current state: [Project Status](project-status.md)
- What's been done: [Changelog](changelog.md)
- High-level overview: [Project Summary](project-summary.md)

### Features
Browse `features/` folders to see detailed documentation for each implemented feature.

## Documentation Conventions

### Feature Documentation

When a new feature is started, create a folder in `docs/features/<feature-name>/` with:

- `planning.md` - Initial planning and requirements
- `progress.md` - Ongoing development updates
- `status.md` - Current implementation status
- `summary.md` - High-level feature summary
- `completion.md` - Final completion documentation

**Example:**
```
docs/features/multiplayer-lobbies/
├── planning.md      # "We want to build lobby system with..."
├── progress.md      # "Day 1: Added lobby model. Day 2: ..."
├── status.md        # "Current: 60% complete, testing needed"
├── summary.md       # "Multiplayer lobbies allow players to..."
└── completion.md    # "Feature complete! Includes X, Y, Z..."
```

### Guide Documentation

Guides in `docs/guides/` are **living documents** that are updated as the project evolves:

- Add new sections when new features are added
- Update existing sections when architecture changes
- Keep guides current with the codebase

### Backlog Documentation

Items in `docs/backlog/` capture future work:

- `feature-<name>.md` - Proposed features
- `bug-<description>.md` - Known bugs for future fixing
- `enhancement-<name>.md` - Improvement ideas

**Example:**
```
docs/backlog/
├── feature-mobile-app.md
├── feature-tournaments.md
├── bug-websocket-reconnection.md
└── enhancement-card-animations.md
```

## Changelog Maintenance

**IMPORTANT**: Update `changelog.md` whenever a feature is completed!

The changelog tracks:
- What was added
- What was changed
- What was fixed
- Technical details (files, lines of code, tests)

## Cursor Rules

The `.cursorrules` file at the project root defines documentation standards for AI assistance. It ensures:
- All docs go in `docs/` folder
- Features are properly organized
- Guides are kept up to date
- Changelog is maintained
- Backlog captures future work

## Contributing

When adding documentation:

1. **Follow the structure** - Use appropriate folders
2. **Use clear names** - Descriptive, kebab-case filenames
3. **Update guides** - Keep architecture docs current
4. **Update changelog** - Document completed features
5. **Link properly** - Use relative paths for internal links

## File Naming

- **Features**: `docs/features/<feature-name>/<document>.md`
- **Guides**: `docs/guides/<guide-name>.md`
- **Backlog**: `docs/backlog/<type>-<name>.md`

Use **kebab-case** (lowercase with hyphens) for all folder and file names.

## Markdown Style

- Use ATX-style headers (`#`, `##`, `###`)
- Include a title (H1) at the top of every document
- Use code blocks with language specifiers
- Link to other docs with relative paths
- Include examples where helpful

## Support

- Questions about documentation? Check existing docs first
- Can't find something? It might be in a feature folder
- Documentation outdated? Please update it!
- Want to add docs? Follow the conventions above

## Latest Updates

Check [changelog.md](changelog.md) for the most recent changes to the project and documentation.

---

**Last Updated**: October 13, 2025  
**Documentation Version**: 1.0

