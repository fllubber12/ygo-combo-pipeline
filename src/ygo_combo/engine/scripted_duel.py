"""
Scripted duels: put cards anywhere for both players and play a fixed line.

The enumerator explores every line from an opening hand. This module does the
opposite job: it sets up one exact situation (cards in hand, on the field, in
the Graveyard, for either player) and plays one exact sequence of choices, so a
test can check that a card does what its text says.

    duel = ScriptedDuel(lib, p0={"hand": [TERRAFORMING], "deck": [FIELD_SPELL]})
    duel.activate(TERRAFORMING)
    duel.select(FIELD_SPELL)
    duel.settle()
    assert FIELD_SPELL in duel.codes(0, "hand")

Every method that answers a prompt first lets the engine run until the prompt
it is waiting for arrives. On the way it declines chain prompts it was not asked
to answer and picks the first free zone and Attack Position; any other prompt
raises UnexpectedPrompt with a description of what the engine asked.

Message layouts were read from ygopro-core's playerop.cpp, processor.cpp and
operations.cpp (the version listed in docs/guides/UPDATING_ENGINE.md).
"""

import io
import logging
import struct
from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple, Union

from ..enumeration.parsers import (
    parse_idle, parse_select_card, parse_select_chain, parse_select_option,
    parse_select_place, parse_select_tribute, parse_select_unselect_card,
)
from .bindings import (
    ffi,
    LOCATION_DECK, LOCATION_HAND, LOCATION_MZONE, LOCATION_SZONE, LOCATION_GRAVE,
    LOCATION_REMOVED, LOCATION_EXTRA,
    POS_FACEUP_ATTACK, POS_FACEDOWN_DEFENSE,
    MSG_RETRY, MSG_SELECT_BATTLECMD, MSG_IDLE, MSG_SELECT_EFFECTYN, MSG_SELECT_YESNO,
    MSG_SELECT_OPTION, MSG_SELECT_CARD, MSG_SELECT_CHAIN, MSG_SELECT_PLACE,
    MSG_SELECT_POSITION, MSG_SELECT_TRIBUTE, MSG_SELECT_COUNTER, MSG_SELECT_SUM,
    MSG_SELECT_DISFIELD, MSG_SORT_CARD, MSG_SORT_CHAIN, MSG_SELECT_UNSELECT_CARD,
    MSG_NEW_TURN, MSG_NEW_PHASE, MSG_MOVE, MSG_SET, MSG_SUMMONING, MSG_SPSUMMONING,
    MSG_CHAINING, MSG_CHAIN_SOLVED, MSG_CHAIN_NEGATED, MSG_CHAIN_DISABLED, MSG_DRAW,
    MSG_ANNOUNCE_RACE, MSG_ANNOUNCE_ATTRIB, MSG_ANNOUNCE_CARD, MSG_ANNOUNCE_NUMBER,
    MSG_WIN,
    QUERY_CODE, QUERY_POSITION, QUERY_ALIAS, QUERY_TYPE, QUERY_ATTACK, QUERY_STATUS, QUERY_END,
    DUEL_MODE_MR5,
)
from .interface import (
    get_card_name, preload_utility_scripts, set_lib,
    py_card_reader, py_card_reader_done, py_script_reader, py_log_handler,
)

logger = logging.getLogger(__name__)

STATUS_DISABLED = 0x1    # the card's effects are negated (constant.lua)

TYPE_TOON = 0x400000

PHASE_NAMES = {
    0x01: "DRAW", 0x02: "STANDBY", 0x04: "MAIN1", 0x08: "BATTLE_START", 0x10: "BATTLE_STEP",
    0x20: "DAMAGE", 0x40: "DAMAGE_CAL", 0x80: "BATTLE", 0x100: "MAIN2", 0x200: "END",
}

ZONES = {
    "deck": LOCATION_DECK, "hand": LOCATION_HAND, "monsters": LOCATION_MZONE,
    "spells": LOCATION_SZONE, "graveyard": LOCATION_GRAVE, "banished": LOCATION_REMOVED,
    "extra": LOCATION_EXTRA,
}
LOCATION_NAMES = {
    LOCATION_DECK: "deck", LOCATION_HAND: "hand", LOCATION_MZONE: "monsters",
    LOCATION_SZONE: "spells", LOCATION_GRAVE: "graveyard", LOCATION_REMOVED: "banished",
    LOCATION_EXTRA: "extra",
}

SELECTION_MESSAGES = {
    MSG_SELECT_BATTLECMD, MSG_IDLE, MSG_SELECT_EFFECTYN, MSG_SELECT_YESNO, MSG_SELECT_OPTION,
    MSG_SELECT_CARD, MSG_SELECT_CHAIN, MSG_SELECT_PLACE, MSG_SELECT_POSITION,
    MSG_SELECT_TRIBUTE, MSG_SORT_CHAIN, MSG_SELECT_COUNTER, MSG_SELECT_SUM,
    MSG_SELECT_DISFIELD, MSG_SORT_CARD, MSG_SELECT_UNSELECT_CARD,
    MSG_ANNOUNCE_RACE, MSG_ANNOUNCE_ATTRIB, MSG_ANNOUNCE_CARD, MSG_ANNOUNCE_NUMBER,
}
PROMPT_NAMES = {
    MSG_SELECT_BATTLECMD: "BATTLE", MSG_IDLE: "IDLE", MSG_SELECT_EFFECTYN: "EFFECT_YES_NO",
    MSG_SELECT_YESNO: "YES_NO", MSG_SELECT_OPTION: "OPTION", MSG_SELECT_CARD: "SELECT_CARD",
    MSG_SELECT_CHAIN: "CHAIN", MSG_SELECT_PLACE: "PLACE", MSG_SELECT_POSITION: "POSITION",
    MSG_SELECT_TRIBUTE: "TRIBUTE", MSG_SORT_CHAIN: "SORT_CHAIN", MSG_SELECT_COUNTER: "COUNTER",
    MSG_SELECT_SUM: "SUM", MSG_SELECT_DISFIELD: "DISFIELD", MSG_SORT_CARD: "SORT_CARD",
    MSG_SELECT_UNSELECT_CARD: "SELECT_UNSELECT", MSG_ANNOUNCE_RACE: "ANNOUNCE_RACE",
    MSG_ANNOUNCE_ATTRIB: "ANNOUNCE_ATTRIBUTE", MSG_ANNOUNCE_CARD: "ANNOUNCE_CARD",
    MSG_ANNOUNCE_NUMBER: "ANNOUNCE_NUMBER",
}

CardSpec = Union[int, Tuple[int, int]]


class UnexpectedPrompt(AssertionError):
    """The engine asked for something the script did not expect."""


@dataclass
class Prompt:
    """A question from the engine that needs an answer."""
    msg_type: int
    player: int
    data: Dict[str, Any] = field(default_factory=dict)

    @property
    def name(self) -> str:
        return PROMPT_NAMES.get(self.msg_type, f"MSG_{self.msg_type}")

    def describe(self) -> str:
        """One line saying what was asked and what was offered."""
        parts = [f"{self.name} for player {self.player}"]
        for key in ("activatable", "summonable", "spsummon", "sset", "mset", "attackable",
                    "cards", "select_cards", "chains"):
            entries = self.data.get(key)
            if entries:
                names = ", ".join(get_card_name(e["code"]) for e in entries)
                parts.append(f"{key}=[{names}]")
        if "code" in self.data:
            parts.append(f"card={get_card_name(self.data['code'])}")
        if "desc" in self.data:
            parts.append(f"desc={self.data['desc']}")
        if "options" in self.data:
            parts.append(f"options={[o['desc'] for o in self.data['options']]}")
        return " ".join(parts)


def _read_loc_info(buf: io.BytesIO) -> Dict[str, int]:
    con, loc, seq, pos = struct.unpack("<BBII", buf.read(10))
    return {"con": con, "loc": loc, "seq": seq, "pos": pos}


def _parse_effect_list(buf: io.BytesIO, seq_format: str = "<I") -> List[Dict[str, int]]:
    entries = []
    (count,) = struct.unpack("<I", buf.read(4))
    for _ in range(count):
        code, con, loc = struct.unpack("<IBB", buf.read(6))
        (seq,) = struct.unpack(seq_format, buf.read(struct.calcsize(seq_format)))
        desc, mode = struct.unpack("<QB", buf.read(9))
        entries.append({"code": code, "con": con, "loc": loc, "seq": seq, "desc": desc})
    return entries


def parse_battle_cmd(data: bytes) -> Dict[str, Any]:
    """Parse MSG_SELECT_BATTLECMD."""
    buf = io.BytesIO(data)
    player = buf.read(1)[0]
    activatable = _parse_effect_list(buf)
    attackable = []
    (count,) = struct.unpack("<I", buf.read(4))
    for _ in range(count):
        code, con, loc, seq, direct = struct.unpack("<IBBBB", buf.read(8))
        attackable.append({"code": code, "con": con, "loc": loc, "seq": seq, "direct": direct})
    to_m2, to_ep = buf.read(2)
    return {"player": player, "activatable": activatable, "attackable": attackable,
            "to_m2": to_m2, "to_ep": to_ep}


class ScriptedDuel:
    """One duel with a chosen starting position, played by explicit choices.

    Args:
        lib: CFFI library handle.
        p0: Starting cards of the turn player. Keys: hand, deck, extra, monsters,
            spells, field, graveyard, banished. Values are lists of passcodes; a
            monster or spell may be given as (passcode, position). "field" is a
            single passcode placed face-up in the Field Zone.
        p1: Starting cards of the opponent, same shape.
        flags: Duel rule flags (default Master Rule 5).
        filler: Passcode used to fill a deck that is given as empty.
    """

    MAX_STEPS = 2000

    def __init__(self, lib, p0: Optional[Dict[str, Any]] = None,
                 p1: Optional[Dict[str, Any]] = None, flags: int = DUEL_MODE_MR5,
                 filler: Optional[int] = None):
        from .duel_factory import HOLACTIE

        self.lib = lib
        self.events: List[Tuple[str, Dict[str, Any]]] = []
        self.log: List[str] = []
        self._pending: Optional[Prompt] = None
        self._queue: List[Tuple[int, bytes]] = []
        self._zone_requests: List[Tuple[int, int]] = []
        self.ended = False
        set_lib(lib)

        options = ffi.new("OCG_DuelOptions*")
        options.seed[0], options.seed[1], options.seed[2], options.seed[3] = 12345, 67890, 11111, 22222
        options.flags = flags
        options.team1.startingLP = 8000
        options.team1.startingDrawCount = 0
        options.team1.drawCountPerTurn = 0
        options.team2.startingLP = 8000
        options.team2.startingDrawCount = 0
        options.team2.drawCountPerTurn = 1
        options.cardReader = py_card_reader
        options.scriptReader = py_script_reader
        options.logHandler = py_log_handler
        options.cardReaderDone = py_card_reader_done

        duel_ptr = ffi.new("OCG_Duel*")
        result = lib.OCG_CreateDuel(duel_ptr, options)
        if result != 0:
            raise RuntimeError(f"Failed to create duel: {result}")
        self.duel = duel_ptr[0]
        preload_utility_scripts(lib, self.duel)

        filler_code = HOLACTIE if filler is None else filler
        for player, cards in ((0, dict(p0 or {})), (1, dict(p1 or {}))):
            if not cards.get("deck"):
                cards["deck"] = [filler_code] * 10
            self._place_all(player, cards)
        lib.OCG_StartDuel(self.duel)

    # ------------------------------------------------------------------ setup

    def _new_card(self, player: int, code: int, loc: int, seq: int, pos: int) -> None:
        info = ffi.new("OCG_NewCardInfo*")
        info.team = player
        info.duelist = 0
        info.code = code
        info.con = player
        info.loc = loc
        info.seq = seq
        info.pos = pos
        self.lib.OCG_DuelNewCard(self.duel, info)

    def _place_all(self, player: int, cards: Dict[str, Any]) -> None:
        defaults = {
            "hand": (LOCATION_HAND, POS_FACEUP_ATTACK), "deck": (LOCATION_DECK, POS_FACEDOWN_DEFENSE),
            "extra": (LOCATION_EXTRA, POS_FACEDOWN_DEFENSE), "monsters": (LOCATION_MZONE, POS_FACEUP_ATTACK),
            "spells": (LOCATION_SZONE, POS_FACEUP_ATTACK), "graveyard": (LOCATION_GRAVE, POS_FACEUP_ATTACK),
            "banished": (LOCATION_REMOVED, POS_FACEUP_ATTACK),
        }
        unknown = set(cards) - set(defaults) - {"field"}
        if unknown:
            raise ValueError(f"Unknown zones in setup: {sorted(unknown)}")
        for zone, (loc, default_pos) in defaults.items():
            for seq, spec in enumerate(cards.get(zone, [])):
                code, pos = spec if isinstance(spec, tuple) else (spec, default_pos)
                self._new_card(player, code, loc, seq, pos)
        if cards.get("field"):
            self._new_card(player, cards["field"], LOCATION_SZONE, 5, POS_FACEUP_ATTACK)

    def close(self) -> None:
        """Destroy the duel."""
        if self.duel is not None:
            self.lib.OCG_DestroyDuel(self.duel)
            self.duel = None

    def __enter__(self) -> "ScriptedDuel":
        return self

    def __exit__(self, *exc) -> None:
        self.close()

    # ------------------------------------------------------------ message pump

    def _fetch(self) -> None:
        status = self.lib.OCG_DuelProcess(self.duel)
        length = ffi.new("uint32_t*")
        buf = self.lib.OCG_DuelGetMessage(self.duel, length)
        data = bytes(ffi.buffer(buf, length[0])) if length[0] else b""
        offset = 0
        while offset + 4 <= len(data):
            (size,) = struct.unpack_from("<I", data, offset)
            offset += 4
            if size == 0:
                break
            self._queue.append((data[offset], data[offset + 1:offset + size]))
            offset += size
        if status == 0:
            self.ended = True

    def _record_event(self, msg_type: int, body: bytes) -> None:
        buf = io.BytesIO(body)
        if msg_type == MSG_MOVE:
            (code,) = struct.unpack("<I", buf.read(4))
            src, dst = _read_loc_info(buf), _read_loc_info(buf)
            event = {"code": code, "from": src, "to": dst}
            self.log.append(
                f"MOVE {get_card_name(code)}: p{src['con']} {LOCATION_NAMES.get(src['loc'], src['loc'])}"
                f" -> p{dst['con']} {LOCATION_NAMES.get(dst['loc'], dst['loc'])}")
            self.events.append(("MOVE", event))
        elif msg_type == MSG_CHAINING:
            (code,) = struct.unpack("<I", buf.read(4))
            info = _read_loc_info(buf)
            con, loc = buf.read(2)
            buf.read(4)
            desc, chain_size = struct.unpack("<QI", buf.read(12))
            self.log.append(f"CHAIN {chain_size}: {get_card_name(code)} (p{con})")
            self.events.append(("CHAINING", {"code": code, "player": con, "link": chain_size, "desc": desc}))
        elif msg_type in (MSG_CHAIN_NEGATED, MSG_CHAIN_DISABLED, MSG_CHAIN_SOLVED):
            name = {MSG_CHAIN_NEGATED: "CHAIN_NEGATED", MSG_CHAIN_DISABLED: "CHAIN_DISABLED",
                    MSG_CHAIN_SOLVED: "CHAIN_SOLVED"}[msg_type]
            link = body[0] if body else 0
            if msg_type != MSG_CHAIN_SOLVED:
                self.log.append(f"{name} link {link}")
            self.events.append((name, {"link": link}))
        elif msg_type in (MSG_SUMMONING, MSG_SPSUMMONING, MSG_SET):
            (code,) = struct.unpack("<I", buf.read(4))
            info = _read_loc_info(buf)
            name = {MSG_SUMMONING: "SUMMON", MSG_SPSUMMONING: "SPSUMMON", MSG_SET: "SET"}[msg_type]
            self.log.append(f"{name} {get_card_name(code) if code else '(face-down)'} (p{info['con']})")
            self.events.append((name, {"code": code, **info}))
        elif msg_type == MSG_NEW_TURN:
            self.log.append(f"TURN of p{body[0]}")
            self.events.append(("NEW_TURN", {"player": body[0]}))
        elif msg_type == MSG_NEW_PHASE:
            (phase,) = struct.unpack("<H", buf.read(2))
            self.log.append(f"PHASE {PHASE_NAMES.get(phase, phase)}")
            self.events.append(("NEW_PHASE", {"phase": phase}))
        elif msg_type == MSG_DRAW:
            self.events.append(("DRAW", {"player": body[0]}))
        elif msg_type == MSG_WIN:
            self.log.append(f"WIN p{body[0]}")
            self.events.append(("WIN", {"player": body[0]}))
            self.ended = True

    def _parse_prompt(self, msg_type: int, body: bytes) -> Prompt:
        player = body[0]
        if msg_type == MSG_IDLE:
            data = parse_idle(body)
        elif msg_type == MSG_SELECT_BATTLECMD:
            data = parse_battle_cmd(body)
        elif msg_type == MSG_SELECT_CHAIN:
            data = parse_select_chain(body)
        elif msg_type == MSG_SELECT_CARD:
            data = parse_select_card(body)
        elif msg_type == MSG_SELECT_UNSELECT_CARD:
            data = parse_select_unselect_card(body)
        elif msg_type == MSG_SELECT_TRIBUTE:
            data = parse_select_tribute(body)
        elif msg_type == MSG_SELECT_OPTION:
            data = parse_select_option(body)
        elif msg_type in (MSG_SELECT_PLACE, MSG_SELECT_DISFIELD):
            data = parse_select_place(body)
        elif msg_type == MSG_SELECT_EFFECTYN:
            (code,) = struct.unpack_from("<I", body, 1)
            (desc,) = struct.unpack_from("<Q", body, 15)
            data = {"code": code, "desc": desc}
        elif msg_type == MSG_SELECT_YESNO:
            (desc,) = struct.unpack_from("<Q", body, 1)
            data = {"desc": desc}
        elif msg_type == MSG_SELECT_POSITION:
            code, positions = struct.unpack_from("<IB", body, 1)
            data = {"code": code, "positions": positions}
        elif msg_type in (MSG_SORT_CARD, MSG_SORT_CHAIN):
            (count,) = struct.unpack_from("<I", body, 1)
            cards = [{"code": struct.unpack_from("<I", body, 5 + 13 * i)[0]} for i in range(count)]
            data = {"cards": cards}
        else:
            data = {"raw": body}
        return Prompt(msg_type, player, data)

    def next_prompt(self) -> Optional[Prompt]:
        """Run the engine to its next question. Returns None when the duel has ended."""
        if self._pending is not None:
            return self._pending
        for _ in range(self.MAX_STEPS):
            while self._queue:
                msg_type, body = self._queue.pop(0)
                if msg_type == MSG_RETRY:
                    raise UnexpectedPrompt("The engine rejected the last response (MSG_RETRY)\n" + self.tail())
                if msg_type in SELECTION_MESSAGES:
                    self._pending = self._parse_prompt(msg_type, body)
                    return self._pending
                self._record_event(msg_type, body)
            if self.ended:
                return None
            self._fetch()
        raise UnexpectedPrompt("The engine did not ask anything after many steps\n" + self.tail())

    def respond(self, response: bytes) -> None:
        """Answer the pending prompt with raw bytes."""
        if self._pending is None:
            raise UnexpectedPrompt("No prompt is waiting for a response")
        self._pending = None
        self.lib.OCG_DuelSetResponse(self.duel, response, len(response))

    def tail(self, lines: int = 25) -> str:
        """The last lines of the event log, for error messages."""
        return "Recent events:\n  " + "\n  ".join(self.log[-lines:])

    # --------------------------------------------------------- automatic answers

    def _auto(self, prompt: Prompt) -> bool:
        """Answer prompts that need no decision. Returns True if it answered."""
        if prompt.msg_type == MSG_SELECT_PLACE:
            if self._zone_requests:
                loc, seq = self._zone_requests.pop(0)
                self.respond(struct.pack("<BBB", prompt.player, loc, seq))
            else:
                self.respond(self._first_free_zone(prompt))
            return True
        if prompt.msg_type == MSG_SELECT_POSITION:
            positions = prompt.data["positions"]
            choice = POS_FACEUP_ATTACK if positions & POS_FACEUP_ATTACK else positions & -positions
            self.respond(struct.pack("<I", choice))
            return True
        if prompt.msg_type in (MSG_SORT_CARD, MSG_SORT_CHAIN):
            self.respond(struct.pack("<b", -1))  # keep the engine's order
            return True
        return False

    @staticmethod
    def _first_free_zone(prompt: Prompt) -> bytes:
        """Pick the first selectable zone. A set bit in the flag means "not selectable"."""
        flag = prompt.data["flag"]
        for owner, shift in ((prompt.player, 0), (1 - prompt.player, 16)):
            for seq in range(7):
                if not flag & (1 << (shift + seq)):
                    return struct.pack("<BBB", owner, LOCATION_MZONE, seq)
            for seq in range(8):
                if not flag & (1 << (shift + 8 + seq)):
                    return struct.pack("<BBB", owner, LOCATION_SZONE, seq)
        raise UnexpectedPrompt(f"No selectable zone in flag 0x{flag:08x}")

    def _decline_chain(self, prompt: Prompt) -> None:
        if prompt.data["forced"]:
            self.log.append(f"(forced chain: {get_card_name(prompt.data['chains'][0]['code'])})")
            self.respond(struct.pack("<i", 0))
        else:
            self.respond(struct.pack("<i", -1))

    def _wait_for(self, wanted: Iterable[int], what: str, chain_player: Optional[int] = None,
                  chain_code: Optional[int] = None) -> Prompt:
        """Advance to a prompt of one of the wanted types.

        Chain prompts are declined unless a chain prompt is what is wanted, in which
        case the ones that do not offer chain_code to chain_player are declined.
        """
        wanted = set(wanted)
        for _ in range(self.MAX_STEPS):
            prompt = self.next_prompt()
            if prompt is None:
                raise UnexpectedPrompt(f"The duel ended while waiting to {what}\n" + self.tail())
            if prompt.msg_type == MSG_SELECT_CHAIN:
                offered = (MSG_SELECT_CHAIN in wanted and prompt.player == chain_player
                           and any(c["code"] == chain_code for c in prompt.data["chains"]))
                if offered:
                    return prompt
                self._decline_chain(prompt)
                continue
            if prompt.msg_type in wanted:
                return prompt
            if self._auto(prompt):
                continue
            raise UnexpectedPrompt(f"Wanted to {what}, but the engine asked: {prompt.describe()}\n" + self.tail())
        raise UnexpectedPrompt(f"Never reached a prompt to {what}\n" + self.tail())

    # ------------------------------------------------------------- idle actions

    def idle(self, player: Optional[int] = None) -> Prompt:
        """Advance to the next Main Phase or Battle Phase command prompt."""
        prompt = self._wait_for({MSG_IDLE, MSG_SELECT_BATTLECMD}, "reach an open game state")
        if player is not None and prompt.player != player:
            raise UnexpectedPrompt(f"Expected player {player} to act, got {prompt.describe()}")
        return prompt

    def can_activate(self, code: int, loc: Optional[int] = None) -> bool:
        """Whether the open game state offers an activation of this card."""
        return bool(self._matches(self.idle().data.get("activatable", []), code, loc))

    @staticmethod
    def _matches(entries: Sequence[Dict[str, int]], code: int, loc: Optional[int] = None,
                 desc: Optional[int] = None) -> List[int]:
        return [i for i, e in enumerate(entries)
                if e["code"] == code and (loc is None or e["loc"] == loc)
                and (desc is None or e.get("desc") == desc)]

    def _idle_command(self, key: str, command: int, code: int, loc: Optional[int],
                      desc: Optional[int], nth: int, verb: str) -> None:
        prompt = self.idle()
        matches = self._matches(prompt.data.get(key, []), code, loc, desc)
        if len(matches) <= nth:
            raise UnexpectedPrompt(
                f"Cannot {verb} {get_card_name(code)}: {prompt.describe()}\n" + self.tail())
        self.log.append(f"> p{prompt.player} {verb} {get_card_name(code)}")
        self.respond(struct.pack("<I", (matches[nth] << 16) | command))

    def activate(self, code: int, loc: Optional[int] = None, desc: Optional[int] = None,
                 nth: int = 0) -> None:
        """Activate a card or effect from an open game state.

        Args:
            code: Passcode of the card.
            loc: LOCATION_* the card must be in, if it matters.
            desc: The effect's description id, to tell a card's effects apart.
            nth: Which of the matching entries to use.
        """
        prompt = self.idle()
        command = 5 if prompt.msg_type == MSG_IDLE else 0
        self._idle_command("activatable", command, code, loc, desc, nth, "activate")

    def summon(self, code: int) -> None:
        """Normal Summon a monster."""
        self._idle_command("summonable", 0, code, None, None, 0, "Normal Summon")

    def special_summon(self, code: int) -> None:
        """Special Summon by a card's own procedure (Link, Xyz, Synchro, inherent)."""
        self._idle_command("spsummon", 1, code, None, None, 0, "Special Summon")

    def set_monster(self, code: int) -> None:
        """Set a monster."""
        self._idle_command("mset", 3, code, None, None, 0, "Set")

    def set_spell(self, code: int) -> None:
        """Set a Spell or Trap."""
        self._idle_command("sset", 4, code, None, None, 0, "Set")

    def end_turn(self) -> None:
        """Go to the End Phase from the Main Phase or the Battle Phase."""
        prompt = self.idle()
        self.log.append(f"> p{prompt.player} ends the turn")
        if prompt.msg_type == MSG_IDLE:
            self.respond(struct.pack("<I", 7))
        else:
            self.respond(struct.pack("<I", 3))

    def pass_turn(self) -> None:
        """End the turn and decline everything until the other player's turn has begun."""
        self.idle()
        turns = len(self.happened("NEW_TURN"))
        self.end_turn()
        for _ in range(self.MAX_STEPS):
            prompt = self.next_prompt()
            if prompt is None or len(self.happened("NEW_TURN")) > turns:
                return
            if prompt.msg_type == MSG_SELECT_CHAIN:
                self._decline_chain(prompt)
            elif not self._auto(prompt):
                raise UnexpectedPrompt(f"While passing the turn the engine asked: {prompt.describe()}\n"
                                       + self.tail())

    # --------------------------------------------------------------- selections

    def chain(self, code: int, player: int = 0, nth: int = 0) -> None:
        """Chain a card or effect when the engine offers it to this player."""
        prompt = self._wait_for({MSG_SELECT_CHAIN}, f"chain {get_card_name(code)}",
                                chain_player=player, chain_code=code)
        matches = self._matches(prompt.data["chains"], code)
        self.log.append(f"> p{player} chains {get_card_name(code)}")
        self.respond(struct.pack("<i", matches[nth]))

    def chain_offers(self, player: int = 0) -> List[int]:
        """Passcodes the next chain prompt offers to this player (the prompt stays pending)."""
        for _ in range(self.MAX_STEPS):
            prompt = self.next_prompt()
            if prompt is None:
                return []
            if prompt.msg_type == MSG_SELECT_CHAIN:
                if prompt.player == player:
                    return [c["code"] for c in prompt.data["chains"]]
                self._decline_chain(prompt)
            elif not self._auto(prompt):
                return []
        return []

    def decline(self) -> None:
        """Decline the pending chain prompt."""
        prompt = self.next_prompt()
        if prompt is None or prompt.msg_type != MSG_SELECT_CHAIN:
            raise UnexpectedPrompt("No chain prompt to decline")
        self._decline_chain(prompt)

    def yes_no(self, answer: bool) -> Prompt:
        """Answer the next yes/no question."""
        prompt = self._wait_for({MSG_SELECT_EFFECTYN, MSG_SELECT_YESNO}, "answer yes/no")
        self.log.append(f"> p{prompt.player} answers {'yes' if answer else 'no'} ({prompt.describe()})")
        self.respond(struct.pack("<I", 1 if answer else 0))
        return prompt

    def yes(self) -> Prompt:
        """Answer yes to the next yes/no question."""
        return self.yes_no(True)

    def no(self) -> Prompt:
        """Answer no to the next yes/no question."""
        return self.yes_no(False)

    def option(self, index: int) -> Prompt:
        """Choose one of the options the engine lists."""
        prompt = self._wait_for({MSG_SELECT_OPTION}, "choose an option")
        if index >= len(prompt.data["options"]):
            raise UnexpectedPrompt(f"Option {index} not offered: {prompt.describe()}")
        self.log.append(f"> p{prompt.player} option {index} of {[o['desc'] for o in prompt.data['options']]}")
        self.respond(struct.pack("<I", index))
        return prompt

    def select_offers(self) -> List[int]:
        """Passcodes offered by the next card-selection prompt (the prompt stays pending)."""
        prompt = self._wait_for({MSG_SELECT_CARD, MSG_SELECT_UNSELECT_CARD, MSG_SELECT_TRIBUTE},
                                "see a card selection")
        key = "select_cards" if prompt.msg_type == MSG_SELECT_UNSELECT_CARD else "cards"
        return [c["code"] for c in prompt.data[key]]

    def select(self, *codes: int) -> None:
        """Select these cards at the next card-selection prompt."""
        prompt = self._wait_for({MSG_SELECT_CARD, MSG_SELECT_UNSELECT_CARD, MSG_SELECT_TRIBUTE},
                                f"select {[get_card_name(c) for c in codes]}")
        names = ", ".join(get_card_name(c) for c in codes)
        if prompt.msg_type == MSG_SELECT_UNSELECT_CARD:
            remaining = list(codes)
            while remaining:
                prompt = self._wait_for({MSG_SELECT_UNSELECT_CARD}, f"select {names}")
                index = self._index_of(prompt, prompt.data["select_cards"], remaining.pop(0), [])
                self.respond(struct.pack("<ii", 1, index))
            follow_up = self.next_prompt()
            if (follow_up is not None and follow_up.msg_type == MSG_SELECT_UNSELECT_CARD
                    and follow_up.data["finishable"]):
                self.respond(struct.pack("<i", -1))
        else:
            used: List[int] = []
            for code in codes:
                used.append(self._index_of(prompt, prompt.data["cards"], code, used))
            self.respond(struct.pack("<iI", 0, len(used)) + b"".join(struct.pack("<I", i) for i in used))
        self.log.append(f"> p{prompt.player} selects {names}")

    def _index_of(self, prompt: Prompt, cards: Sequence[Dict[str, int]], code: int,
                  used: Sequence[int]) -> int:
        for index, card in enumerate(cards):
            if card["code"] == code and index not in used:
                return index
        raise UnexpectedPrompt(
            f"{get_card_name(code)} is not offered: {prompt.describe()}\n" + self.tail())

    def announce(self, code: int) -> None:
        """Declare a card name."""
        self._wait_for({MSG_ANNOUNCE_CARD}, f"declare {get_card_name(code)}")
        self.log.append(f"> declares {get_card_name(code)}")
        self.respond(struct.pack("<I", code))

    def place_next(self, seq: int, loc: int = LOCATION_MZONE) -> None:
        """Use this zone of the choosing player's field at the next zone prompt.

        Monster Zones 0-4 are the Main Monster Zones, 5 and 6 the Extra Monster Zones.
        """
        self._zone_requests.append((loc, seq))

    def settle(self) -> Optional[Prompt]:
        """Let everything resolve and stop at the next open game state."""
        if self.next_prompt() is None:
            return None
        return self.idle()

    # ------------------------------------------------------------------ queries

    def cards(self, player: int, zone: str) -> List[Dict[str, int]]:
        """Cards in a zone: code, name (current passcode), type (current), position, attack, status."""
        query = ffi.new("OCG_QueryInfo*")
        query.flags = (QUERY_CODE | QUERY_POSITION | QUERY_ALIAS | QUERY_TYPE | QUERY_ATTACK
                       | QUERY_STATUS)
        query.con = player
        query.loc = ZONES[zone]
        query.seq = 0
        query.overlay_seq = 0
        length = ffi.new("uint32_t*")
        buf = self.lib.OCG_DuelQueryLocation(self.duel, length, query)
        data = bytes(ffi.buffer(buf, length[0])) if length[0] else b""
        names = {QUERY_CODE: "code", QUERY_POSITION: "position", QUERY_ALIAS: "name",
                 QUERY_TYPE: "type", QUERY_ATTACK: "attack", QUERY_STATUS: "status"}
        cards: List[Dict[str, int]] = []
        offset = 4
        current: Dict[str, int] = {}
        slot = 0
        while offset + 2 <= len(data):
            (size,) = struct.unpack_from("<H", data, offset)
            offset += 2
            if size == 0:
                slot += 1
                continue
            (flag,) = struct.unpack_from("<I", data, offset)
            if flag == QUERY_END:
                if current:
                    current["seq"] = slot
                    cards.append(current)
                current = {}
                slot += 1
            elif flag in names:
                current[names[flag]] = struct.unpack_from("<i" if flag == QUERY_ATTACK else "<I",
                                                          data, offset + 4)[0]
            offset += size
        return cards

    def codes(self, player: int, zone: str) -> List[int]:
        """Sorted passcodes of the cards in a zone."""
        return sorted(card["code"] for card in self.cards(player, zone))

    def card(self, player: int, zone: str, code: int) -> Dict[str, int]:
        """The first card with this passcode in a zone."""
        for card in self.cards(player, zone):
            if card["code"] == code:
                return card
        raise AssertionError(
            f"{get_card_name(code)} is not in player {player}'s {zone}: "
            f"{[get_card_name(c) for c in self.codes(player, zone)]}\n" + self.tail())

    def happened(self, kind: str, **match: Any) -> List[Dict[str, Any]]:
        """Events of one kind whose fields equal the given values."""
        return [e for k, e in self.events if k == kind and all(e.get(f) == v for f, v in match.items())]

    def moved(self, code: int, src: str, dst: str) -> bool:
        """Whether a card with this passcode moved from one zone to another."""
        return any(e["code"] == code and e["from"]["loc"] == ZONES[src] and e["to"]["loc"] == ZONES[dst]
                   for k, e in self.events if k == "MOVE")


__all__ = [
    "ScriptedDuel", "Prompt", "UnexpectedPrompt", "DUEL_MODE_MR5", "TYPE_TOON", "STATUS_DISABLED",
    "parse_battle_cmd",
]
