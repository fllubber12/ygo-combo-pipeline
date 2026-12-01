# Updating the Engine, Card Scripts and Card Database

The pipeline depends on three things that are not in this repository and must be
updated **together**:

| Piece | Source | Where the pipeline looks |
|-------|--------|--------------------------|
| Engine library | [edo9300/ygopro-core](https://github.com/edo9300/ygopro-core) | `src/ygo_combo/build/libygo.dylib` |
| Card scripts | [ProjectIgnis/CardScripts](https://github.com/ProjectIgnis/CardScripts) | `YGOPRO_SCRIPTS_PATH` |
| Card database | [ProjectIgnis/BabelCDB](https://github.com/ProjectIgnis/BabelCDB) | `cards.cdb` in the project root |

Card scripts call engine functions, so scripts newer than the engine fail at
runtime. The symptom is `[OCG ERROR]` lines in the log (for example
`Passed invalid CHAININFO flag`) and changed combo counts. A card needs all three:
a row in `cards.cdb`, a Lua script, and an engine new enough to run that script.

## Installed versions

| Piece | Version | Date |
|-------|---------|------|
| ygopro-core | `e7f3e9b` (OCG API 11.0, bundled Lua 5.4) | 2026-11-21 |
| CardScripts | `270da5be` | 2026-11-29 |
| BabelCDB | `3869948`, 15,128 cards after merging | 2026-11-29 |

Update this table whenever you update the stack.

## 1. Rebuild the engine

Needs `premake5` and a C++17 compiler.

```bash
git clone --recurse-submodules https://github.com/edo9300/ygopro-core.git
cd ygopro-core                      # or: git pull && git submodule update --init
premake5 gmake2
make -C build ocgcoreshared config=release -j8
cp bin/release/libocgcore.dylib /path/to/ygo-combo-pipeline/src/ygo_combo/build/libygo.dylib
```

If linking fails on macOS with `tapi error: malformed file ... unknown architecture`,
the linker is older than the default SDK. Build against an SDK it understands:

```bash
ls /Library/Developer/CommandLineTools/SDKs/
export SDKROOT=/Library/Developer/CommandLineTools/SDKs/MacOSX26.5.sdk   # pick an older one
rm -rf bin obj && make -C build ocgcoreshared config=release -j8
```

The CFFI declarations in `src/ygo_combo/engine/bindings.py` target OCG API 11.0. If
`ocgapi.h`, `ocgapi_types.h` or `ocgapi_constants.h` changed upstream, update the
bindings to match before running anything.

## 2. Update the card scripts

```bash
git -C "$YGOPRO_SCRIPTS_PATH" pull        # ProjectIgnis/CardScripts, master branch
```

Scripts are looked up in `official/`, then `pre-release/`, then the top level.

## 3. Rebuild the card database

```bash
git clone --depth 1 https://github.com/ProjectIgnis/BabelCDB.git /path/to/BabelCDB
python scripts/build_cards_db.py /path/to/BabelCDB
```

This merges `cards.cdb`, `release-*.cdb` and `prerelease-*.cdb` into the project's
`cards.cdb` and keeps the previous file as `cards.cdb.bak`. Pass `--no-prerelease`
to leave out announced cards that still use temporary passcodes.

## 4. Verify

```bash
python scripts/validate_verified_cards.py       # locked card data still matches the database
python scripts/validate_library_integrity.py
python -m pytest tests/unit tests/integration   # fast
python -m pytest tests/regression               # slow: known combo counts
```

Then run one hand and check the log for engine errors:

```bash
python scripts/run_pipeline.py --hand "60764609,10000040,10000040,10000040,10000040" \
    --max-depth 25 --max-paths 400 2>&1 | grep -c "OCG ERROR"    # expect 0
```

If a validator fails after a database update, a card was changed upstream (errata).
Do not edit `config/verified_cards.json` by hand; follow [Adding Cards](ADDING_CARDS.md).
