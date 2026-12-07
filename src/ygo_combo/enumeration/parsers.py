"""
Message parsers for combo enumeration.

Parse binary messages from ygopro-core engine into Python dictionaries.
"""
import io
import struct
from typing import Union, Dict, Any, Tuple, BinaryIO


# =============================================================================
# BINARY READERS
# =============================================================================

def read_u8(buf: BinaryIO) -> int:
    value: int = struct.unpack("<B", buf.read(1))[0]
    return value


def read_u16(buf: BinaryIO) -> int:
    value: int = struct.unpack("<H", buf.read(2))[0]
    return value


def read_u32(buf: BinaryIO) -> int:
    value: int = struct.unpack("<I", buf.read(4))[0]
    return value


def read_i32(buf: BinaryIO) -> int:
    value: int = struct.unpack("<i", buf.read(4))[0]
    return value


def read_u64(buf: BinaryIO) -> int:
    value: int = struct.unpack("<Q", buf.read(8))[0]
    return value


# =============================================================================
# MESSAGE PARSERS
# =============================================================================

def parse_idle(data: Union[bytes, BinaryIO]) -> Dict[str, Any]:
    """Parse MSG_IDLE to extract all legal actions."""
    buf = io.BytesIO(data) if isinstance(data, bytes) else data

    player = read_u8(buf)

    def read_cardlist(extra=False, seq_u8=False):
        """Read a card list from IDLE message.

        Args:
            extra: If True, reads desc (u64) and mode (u8) for activatable cards
            seq_u8: If True, reads sequence as u8 (for repos), else u32
        """
        cards = []
        count = read_u32(buf)
        for _ in range(count):
            code = read_u32(buf)
            con = read_u8(buf)
            loc = read_u8(buf)
            seq = read_u8(buf) if seq_u8 else read_u32(buf)
            if extra:
                desc = read_u64(buf)
                mode = read_u8(buf)
                cards.append({"code": code, "con": con, "loc": loc, "seq": seq, "desc": desc, "mode": mode})
            else:
                cards.append({"code": code, "con": con, "loc": loc, "seq": seq})
        return cards

    return {
        "player": player,
        "summonable": read_cardlist(),
        "spsummon": read_cardlist(),
        "repos": read_cardlist(seq_u8=True),
        "mset": read_cardlist(),
        "sset": read_cardlist(),
        "activatable": read_cardlist(extra=True),
        "to_bp": read_u8(buf),
        "to_ep": read_u8(buf),
        "can_shuffle": read_u8(buf),
    }


def parse_select_card(data: Union[bytes, BinaryIO]) -> Dict[str, Any]:
    """Parse MSG_SELECT_CARD to extract selection options."""
    buf = io.BytesIO(data) if isinstance(data, bytes) else data

    player = read_u8(buf)
    cancelable = read_u8(buf)
    min_select = read_u32(buf)
    max_select = read_u32(buf)
    count = read_u32(buf)

    cards = []
    for _ in range(count):
        code = read_u32(buf)
        con = read_u8(buf)
        loc = read_u8(buf)
        seq = read_u32(buf)
        pos = read_u32(buf)
        cards.append({"code": code, "con": con, "loc": loc, "seq": seq})

    return {
        "player": player,
        "cancelable": cancelable,
        "min": min_select,
        "max": max_select,
        "cards": cards,
    }


def parse_select_chain(data: Union[bytes, BinaryIO]) -> Dict[str, Any]:
    """Parse MSG_SELECT_CHAIN (layout from ygopro-core playerop.cpp).

    Returns:
        player: who is asked.
        spe_count: CHAIN_PROMPT_TRIGGERS (0x7f) when the engine asks which trigger
            effect to activate; otherwise a count of timing-hinted effects.
        forced: non-zero when one of the effects must be chosen.
        chains: the effects that can be chosen, in response-index order.
    """
    buf = io.BytesIO(data) if isinstance(data, bytes) else data

    player = read_u8(buf)
    spe_count = read_u8(buf)
    forced = read_u8(buf)
    buf.read(8)  # hint timings of both players
    count = read_u32(buf)

    chains = []
    for _ in range(count):
        code = read_u32(buf)
        con = read_u8(buf)
        loc = read_u8(buf)
        seq = read_u32(buf)
        pos = read_u32(buf)
        desc = read_u64(buf)
        read_u8(buf)  # client mode
        chains.append({"code": code, "con": con, "loc": loc, "seq": seq, "pos": pos, "desc": desc})

    return {
        "player": player,
        "count": count,
        "spe_count": spe_count,
        "forced": forced,
        "chains": chains,
    }


def parse_select_place(data: Union[bytes, BinaryIO]) -> Dict[str, Any]:
    """Parse MSG_SELECT_PLACE."""
    buf = io.BytesIO(data) if isinstance(data, bytes) else data

    player = read_u8(buf)
    count = read_u8(buf)
    flag = read_u32(buf)

    return {
        "player": player,
        "count": count,
        "flag": flag,
    }


def parse_select_unselect_card(data: Union[bytes, BinaryIO]) -> Dict[str, Any]:
    """Parse MSG_SELECT_UNSELECT_CARD."""
    buf = io.BytesIO(data) if isinstance(data, bytes) else data

    player = read_u8(buf)
    finishable = read_u8(buf)
    cancelable = read_u8(buf)
    min_cards = read_u32(buf)
    max_cards = read_u32(buf)
    select_count = read_u32(buf)

    select_cards = []
    for _ in range(select_count):
        code = read_u32(buf)
        con = read_u8(buf)
        loc = read_u8(buf)
        seq = read_u32(buf)
        pos = read_u32(buf)
        select_cards.append({"code": code, "con": con, "loc": loc, "seq": seq, "pos": pos})

    unselect_count = read_u32(buf)
    unselect_cards = []
    for _ in range(unselect_count):
        code = read_u32(buf)
        con = read_u8(buf)
        loc = read_u8(buf)
        seq = read_u32(buf)
        pos = read_u32(buf)
        unselect_cards.append({"code": code, "con": con, "loc": loc, "seq": seq, "pos": pos})

    return {
        "player": player,
        "finishable": finishable,
        "cancelable": cancelable,
        "min": min_cards,
        "max": max_cards,
        "select_cards": select_cards,
        "unselect_cards": unselect_cards,
    }


def parse_select_option(data: Union[bytes, BinaryIO]) -> Dict[str, Any]:
    """Parse MSG_SELECT_OPTION to extract available options.

    Format:
    - player (1 byte)
    - count (1 byte)
    - options[] (count * 8 bytes each - u64 desc for each option)
    """
    buf = io.BytesIO(data) if isinstance(data, bytes) else data

    player = read_u8(buf)
    count = read_u8(buf)

    options = []
    for i in range(count):
        desc = read_u64(buf)
        options.append({"index": i, "desc": desc})

    return {
        "player": player,
        "count": count,
        "options": options,
    }


def parse_select_tribute(data: Union[bytes, BinaryIO]) -> Dict[str, Any]:
    """Parse MSG_SELECT_TRIBUTE message.

    Format:
    - player: 1 byte
    - cancelable: 1 byte
    - min: 1 byte
    - max: 1 byte
    - count: 1 byte
    - cards[count]: each card is 11 bytes
        - code: 4 bytes
        - controller: 1 byte
        - location: 1 byte
        - sequence: 1 byte
        - release_param: 4 bytes (tribute value, usually 1)
    """
    buf = io.BytesIO(data) if isinstance(data, bytes) else data

    player = read_u8(buf)
    cancelable = read_u8(buf)
    min_tributes = read_u8(buf)
    max_tributes = read_u8(buf)
    count = read_u8(buf)

    cards = []
    for i in range(count):
        code = read_u32(buf)
        controller = read_u8(buf)
        location = read_u8(buf)
        sequence = read_u8(buf)
        release_param = read_u32(buf)
        cards.append({
            'index': i,
            'code': code,
            'controller': controller,
            'location': location,
            'sequence': sequence,
            'release_param': release_param,
        })

    return {
        'player': player,
        'cancelable': bool(cancelable),
        'min': min_tributes,
        'max': max_tributes,
        'count': count,
        'cards': cards,
    }


def find_valid_tribute_combinations(cards: list, min_req: int, max_req: int) -> list:
    """Find all valid combinations of cards to tribute.

    Most tribute summons need count (1 for Level 5-6, 2 for Level 7+).
    Some cards have release_param > 1 (count as 2 tributes).

    Returns list of card index lists.
    """
    from itertools import combinations

    valid_combos = []

    # Try all combination sizes from 1 to total cards
    for size in range(1, len(cards) + 1):
        for combo in combinations(range(len(cards)), size):
            # Calculate total tribute value
            total_value = sum(
                max(1, cards[i].get('release_param', 1) & 0xFF)
                for i in combo
            )

            if min_req <= total_value <= max_req:
                valid_combos.append(list(combo))

    return valid_combos


# =============================================================================
# SELECT_SUM PARSING
# =============================================================================

def _parse_sum_card(data: bytes, offset: int, index: int) -> Tuple[dict, int]:
    """Parse one 18-byte card entry of MSG_SELECT_SUM.

    Layout (ygopro-core duel_message::write(loc_info) plus the card's sum_param):
    - code: u32 (card passcode)
    - controller: u8
    - location: u8
    - sequence: u32
    - position: u32
    - sum_param: u32. The low 16 bits are the card's value for the sum; the high
      16 bits are a second value it may count as instead (0 if it has only one).

    Returns:
        Tuple of (card_dict, new_offset)
    """
    code, controller, location, sequence, position, sum_param = struct.unpack_from(
        '<IBBIII', data, offset
    )
    value = sum_param & 0xFFFF
    card = {
        'index': index,
        'code': code,
        'controller': controller,
        'location': location,
        'sequence': sequence,
        'position': position,
        'sum_param': sum_param,
        'value': value,
        'level': value,
        'level2': sum_param >> 16,
    }
    return card, offset + 18


def parse_select_sum(data: Union[bytes, BinaryIO]) -> Dict[str, Any]:
    """Parse MSG_SELECT_SUM: select cards whose values reach a target.

    Layout written by field::process(Processors::SelectSum) in ygopro-core's
    playerop.cpp (edo9300 fork):
    - player: u8
    - select_mode: u8 (0 = sum must equal the target, 1 = sum must reach it)
    - target_sum: u32
    - min: u32 (fewest cards to select; 0 in mode 1)
    - max: u32 (most cards to select; 0 in mode 1)
    - must_count: u32, followed by that many 18-byte cards that are always included
    - can_count: u32, followed by that many 18-byte cards to choose from

    The engine always supplies each card's value, so no card data lookup is needed.

    Returns dict with parsed data for _handle_select_sum. If the message cannot
    be parsed the dict has empty card lists and a '_parse_error' entry.
    """
    raw_data = data if isinstance(data, bytes) else data.read()

    try:
        player, select_mode, target_sum, select_min, select_max, must_count = struct.unpack_from(
            '<BBIIII', raw_data, 0
        )
        offset = 18

        must_select = []
        for i in range(must_count):
            card, offset = _parse_sum_card(raw_data, offset, i)
            must_select.append(card)

        can_count = struct.unpack_from('<I', raw_data, offset)[0]
        offset += 4

        can_select = []
        for i in range(can_count):
            card, offset = _parse_sum_card(raw_data, offset, i)
            can_select.append(card)

        return {
            'player': player,
            'select_mode': select_mode,
            'target_sum': target_sum,
            'min': select_min,
            'max': select_max,
            'must_count': must_count,
            'must_select': must_select,
            'can_count': can_count,
            'can_select': can_select,
            '_raw_hex': raw_data.hex(),
            '_raw_len': len(raw_data),
        }

    except struct.error as e:
        return {
            'player': raw_data[0] if len(raw_data) > 0 else 0,
            'select_mode': 0,
            'target_sum': 0,
            'min': 0,
            'max': 0,
            'must_count': 0,
            'must_select': [],
            'can_count': 0,
            'can_select': [],
            '_parse_error': str(e),
            '_raw_hex': raw_data.hex() if raw_data else '',
        }
