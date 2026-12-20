"""One local checkpoint. Only persistent world state belongs in this file."""
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile


def _file(path):
    if path is not None:
        return Path(path)
    root = os.getenv("LOCALAPPDATA") or os.getenv("XDG_DATA_HOME") or Path.home() / ".local/share"
    return Path(root) / "Briarbell" / "checkpoint.json"


def exists(path=None):
    try:
        return _file(path).is_file()
    except (OSError, RuntimeError):
        return False


def _snapshot(q):
    t, p, f = q.travel, q.patrol, q.frost
    return {
        "version": 2,
        "village": {
            "position": list(q.pos), "cat": list(q.cat), "focus": q.focus,
            "items": sorted(q.items), "done": sorted(q.done),
        },
        "travel": {
            "place": t.place, "position": list(t.pos), "collected": sorted(t.collected),
            "coins": t.coins, "bag": t.bag, "fed": t.fed,
        },
        "patrol": {
            "level": p.level, "solved": p.solved,
            "victories": [sorted(level) for level in p.victories],
        },
        "regions": [
            {"position":list(r.pos), "lit":sorted(r.lit),
             "treasures":sorted(r.treasures), "met":r.met, "tracked":r.tracked}
            for r in q.realms.values()
        ],
        "frostfall": {
            "position": list(f.pos), "lit": sorted(f.lit), "treasures": sorted(f.treasures),
            "met": f.met, "visited": f.visited,
        },
    }


def save(q, path=None):
    """Replace the previous checkpoint only after a complete write."""
    tmp = None
    try:
        dest = _file(path)
        data = json.dumps(_snapshot(q), allow_nan=False, indent=2)
        dest.parent.mkdir(parents=True, exist_ok=True)
        with NamedTemporaryFile("w", dir=dest.parent, encoding="utf-8", delete=False) as file:
            tmp = Path(file.name)
            file.write(data)
            file.flush()
            os.fsync(file.fileno())
        os.replace(tmp, dest)
    except (OSError, RuntimeError, ValueError, TypeError):
        if tmp is not None:
            try:
                tmp.unlink(missing_ok=True)
            except OSError:
                pass
        return "Could not save. Check available space and folder permissions."
    return None


def _check(condition):
    if not condition:
        raise ValueError("Invalid checkpoint")


def _integer(n, low, high):
    _check(type(n) is int and low <= n <= high)
    return n


def _flag(value):
    _check(type(value) is bool)
    return value


def _ids(values, maximum):
    _check(isinstance(values, list))
    return {_integer(i, 0, maximum) for i in values}


def _position(point, xmin, xmax, ymin, ymax):
    _check(isinstance(point, list) and len(point) == 2)
    x, y = point
    _check(type(x) in (int, float) and type(y) in (int, float))
    _check(xmin <= x <= xmax and ymin <= y <= ymax)
    return x, y


def _restore(q, data):
    from frostfall import traversable
    from travel import WEST, EAST, STOCK, GOODS, room, wild

    village, travel = data["village"], data["travel"]
    patrol, frost = data["patrol"], data["frostfall"]
    t, p, f = q.travel, q.patrol, q.frost
    q.pos.update(_position(village["position"], 34, 1126, 153, 226))
    q.cat.update(_position(village["cat"], 34, 1126, 153, 226))
    q.focus = _integer(village["focus"], 0, 3)
    q.items = {_position(pt, 34, 1126, 153, 226) for pt in village["items"]}
    q.done = _ids(village["done"], 3)
    _check(not any(q.missing(i) for i in q.done))

    t.place = travel["place"]
    _check(t.place in (None, WEST, EAST) or t.place in STOCK)
    t.pos.update(_position(travel["position"], 0, 480, 0, 270))
    if t.place:
        t.background = room(t.place) if t.place in STOCK else wild(t.place)
    for place, pt in travel["collected"]:
        _check(place in (WEST, EAST) and tuple(pt) in t.caches)
        t.collected.add((place, tuple(pt)))
    t.coins = _integer(travel["coins"], 0, 999999)
    t.fed = _flag(travel["fed"])
    _check(isinstance(travel["bag"], dict))
    for name, qty in travel["bag"].items():
        t.bag[name] = _integer(qty, 1, 9999 if GOODS[name][2] else 1)

    from realms import unlocked, tile
    legacy = data["version"]==1
    p.level = (2 if _flag(patrol["second"]) else 1) if legacy else _integer(patrol["level"],1,8)
    p.solved = _integer(patrol["solved"], 0, 3)
    entries = patrol["victories"]
    _check(isinstance(entries,list) and len(entries)==(2 if legacy else 8))
    for index,entry in enumerate(entries):
        p.victories[index] = _ids(entry,3)
    _check(p.level <= unlocked(q))
    if not legacy:
        states = data["regions"]
        _check(isinstance(states,list) and len(states)==6)
        for (level,r),state in zip(q.realms.items(),states):
            wins = p.victories[level-1]
            _check(level<=unlocked(q) or not wins)
            r.lit = _ids(state["lit"],2)
            r.met = _flag(state["met"])
            if state.get("tracked") is not None:
                r.tracked = _integer(state["tracked"],0,2)
            r.treasures = _ids(state["treasures"],len(r.chests)-1)
            r.pos.update(_position(state["position"],80,1600,120,840))
            _check(r.lit<=wins and (3 not in wins or len(r.lit)==3))
            _check(r.walkable(tile(r.pos)))
            _check(tile(r.pos)[0]<14 or len(r.lit)==3)
        if p.level>=3:
            p.realm_foes = q.region.foes
    f.pos.update(_position(frost["position"], 30, 1570, 150, 585))
    f.lit = _ids(frost["lit"], 2)
    f.treasures = _ids(frost["treasures"], 2)
    f.met = _flag(frost["met"])
    f.visited = _flag(frost["visited"])
    _check(traversable(*f.pos, len(f.lit) == 3))
    _check(f.pos.x < 1150 or len(f.lit)==3)
    _check(not p.second or len(q.done) == 4)
    _check(f.lit <= p.victories[1] and (3 not in p.victories[1] or len(f.lit) == 3))
    q.timer = 0


def load(factory, path=None):
    """Build fresh game objects so a bad file cannot alter the current adventure."""
    try:
        with _file(path).open(encoding="utf-8") as file:
            data = json.loads(file.read(65537))
        if data["version"] not in (1,2):
            return None, "This checkpoint uses a different game version."
        q = factory()
        _restore(q, data)
        return q, None
    except FileNotFoundError:
        return None, "No checkpoint yet. Press F5 to save."
    except (OSError, RuntimeError):
        return None, "Could not read your checkpoint."
    except (ValueError, KeyError, TypeError, OverflowError):
        return None, "This checkpoint is damaged. Your current game is unchanged."

