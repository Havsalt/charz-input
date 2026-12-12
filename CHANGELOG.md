## v0.2.1 (2026-12-12)

## v0.2.0 (2026-12-12)

### BREAKING CHANGE

- changing dependency might collide with the original pygame package, if both are used in the same project

### Fix

- **lockfile**: update to reflect dependency upgrades
- **typing,docs**: fix typing generics relations, and add docstring examples
- **deps**: switch from pygame to pygame-ce

## v0.1.6 (2026-10-25)

### Fix

- **is_action_pressed**: allow unbound action triggers

## v0.1.5 (2026-08-11)

## v0.1.4 (2026-08-11)

## v0.1.3 (2026-08-11)

## v0.1.2 (2026-08-11)

## v0.1.0 (2026-08-11)

### Feat

- **commitizen**: add custom commitizen as dev dependency
- **project**: add ci, docs, testing, tox, type checking, formatting, changelog, pre-commit, public export

### Fix

- **deps**: sync lockfile
- add index.md
- **docs**: fix inverted bool and type union
- **docs**: fix site dir output in workflow
- **project**: fix config for ty and ignore correct paths
- **project**: specify ty to run in src only
- fix lock versions after dev
- **meta**: remove unnecessary classifier

### Refactor

- **prep**: prepare for actual release
- **ty**: remove unnecessary ignore

### Perf

- **test**: make dedicated dependency-group for testing
