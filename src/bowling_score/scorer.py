"""Ten-pin bowling scoring and validation."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Sequence, TypeAlias

RollInput: TypeAlias = str | int


@dataclass(frozen=True, slots=True)
class Frame:
    """A parsed bowling frame containing its resolved pin values."""

    rolls: tuple[int, ...]
    strike: bool = False
    spare: bool = False


def score_game(rolls: Iterable[RollInput]) -> list[int]:
    """Return cumulative scores for all ten frames of a complete game.

    Args:
        rolls: Flat sequence of bowling rolls. Accepted values are X/x, /, and 0-9.

    Raises:
        ValueError: If the roll sequence does not describe exactly one valid complete game.
        TypeError: If ``rolls`` is not iterable.

    Returns:
        A list containing the cumulative score after each frame.
    """
    try:
        normalized = tuple(_normalize_roll(roll) for roll in rolls)
    except TypeError as exc:
        raise TypeError("rolls must be an iterable of roll values") from exc

    if not normalized:
        raise ValueError("A bowling game cannot be empty")

    frames = _parse_frames(normalized)
    return _calculate_cumulative_scores(frames)


def _normalize_roll(roll: RollInput) -> str:
    if isinstance(roll, bool):
        raise ValueError(f"Invalid roll value: {roll!r}")

    if isinstance(roll, int):
        if 0 <= roll <= 9:
            return str(roll)
        raise ValueError(f"Invalid pin count: {roll!r}; expected an integer from 0 to 9")

    if not isinstance(roll, str):
        raise ValueError(
            f"Invalid roll type: {type(roll).__name__}; expected str or int"
        )

    token = roll.strip()
    if token in {"x", "X"}:
        return "X"
    if token == "/":
        return "/"
    if len(token) == 1 and token.isdigit() and 0 <= int(token) <= 9:
        return token

    raise ValueError(
        f"Invalid roll symbol: {roll!r}; expected X, x, /, or a digit from 0 to 9"
    )


def _parse_frames(tokens: Sequence[str]) -> list[Frame]:
    frames: list[Frame] = []
    index = 0

    for frame_number in range(1, 10):
        if index >= len(tokens):
            raise ValueError(f"Game is incomplete: frame {frame_number} is missing")

        first = tokens[index]

        if first == "/":
            raise ValueError(
                f"Invalid frame {frame_number}: spare cannot be the first roll"
            )

        if first == "X":
            frames.append(Frame((10,), strike=True))
            index += 1
            continue

        first_pins = int(first)
        if index + 1 >= len(tokens):
            raise ValueError(
                f"Game is incomplete: frame {frame_number} requires a second roll"
            )

        second = tokens[index + 1]

        if second == "X":
            raise ValueError(
                f"Invalid frame {frame_number}: strike cannot be the second roll"
            )

        if second == "/":
            frames.append(Frame((first_pins, 10 - first_pins), spare=True))
        else:
            second_pins = int(second)
            if first_pins + second_pins > 10:
                raise ValueError(
                    f"Invalid frame {frame_number}: pin count "
                    f"{first_pins + second_pins} exceeds 10 without a spare"
                )
            frames.append(Frame((first_pins, second_pins)))

        index += 2

    tenth, index = _parse_tenth_frame(tokens, index)
    frames.append(tenth)

    if index != len(tokens):
        extras = list(tokens[index:])
        raise ValueError(
            f"Extra rolls after game completion: {extras}"
        )

    return frames


def _parse_tenth_frame(tokens: Sequence[str], index: int) -> tuple[Frame, int]:
    frame_number = 10

    if index >= len(tokens):
        raise ValueError("Game is incomplete: frame 10 is missing")

    first = tokens[index]

    if first == "/":
        raise ValueError("Invalid frame 10: spare cannot be the first roll")

    if first == "X":
        return _parse_tenth_after_strike(tokens, index)

    first_pins = int(first)
    if index + 1 >= len(tokens):
        raise ValueError("Game is incomplete: frame 10 requires a second roll")

    second = tokens[index + 1]

    if second == "X":
        raise ValueError("Invalid frame 10: strike cannot be the second roll")

    if second == "/":
        if index + 2 >= len(tokens):
            raise ValueError(
                "Game is incomplete: a tenth-frame spare requires one bonus roll"
            )

        bonus = tokens[index + 2]
        if bonus == "/":
            raise ValueError(
                "Invalid frame 10: bonus roll after a spare cannot itself be a spare"
            )

        bonus_pins = 10 if bonus == "X" else int(bonus)
        return Frame((first_pins, 10 - first_pins, bonus_pins), spare=True), index + 3

    second_pins = int(second)
    if first_pins + second_pins > 10:
        raise ValueError(
            f"Invalid frame 10: pin count {first_pins + second_pins} "
            "exceeds 10 without a spare"
        )

    return Frame((first_pins, second_pins)), index + 2


def _parse_tenth_after_strike(
    tokens: Sequence[str], index: int
) -> tuple[Frame, int]:
    if index + 2 >= len(tokens):
        raise ValueError(
            "Game is incomplete: a tenth-frame strike requires two bonus rolls"
        )

    second = tokens[index + 1]
    third = tokens[index + 2]

    if second == "/":
        raise ValueError(
            "Invalid frame 10: spare cannot immediately follow a strike"
        )

    second_pins = 10 if second == "X" else int(second)

    if second == "X":
        if third == "/":
            raise ValueError(
                "Invalid frame 10: spare cannot follow a bonus strike"
            )
        third_pins = 10 if third == "X" else int(third)
        return Frame((10, second_pins, third_pins), strike=True), index + 3

    if third == "X":
        raise ValueError(
            "Invalid frame 10: after a non-strike bonus roll, "
            "the next roll must complete the same rack"
        )

    if third == "/":
        third_pins = 10 - second_pins
    else:
        third_pins = int(third)
        if second_pins + third_pins > 10:
            raise ValueError(
                "Invalid frame 10: the two bonus rolls after a strike "
                "exceed 10 pins without a spare"
            )

    return Frame((10, second_pins, third_pins), strike=True), index + 3


def _calculate_cumulative_scores(frames: Sequence[Frame]) -> list[int]:
    roll_values = [pins for frame in frames for pins in frame.rolls]

    frame_start_indexes: list[int] = []
    cursor = 0
    for frame in frames:
        frame_start_indexes.append(cursor)
        cursor += len(frame.rolls)

    cumulative_scores: list[int] = []
    running_total = 0

    for frame_index, frame in enumerate(frames):
        if frame_index == 9:
            frame_score = sum(frame.rolls)
        else:
            start = frame_start_indexes[frame_index]
            if frame.strike:
                frame_score = 10 + roll_values[start + 1] + roll_values[start + 2]
            elif frame.spare:
                frame_score = 10 + roll_values[start + 2]
            else:
                frame_score = sum(frame.rolls)

        running_total += frame_score
        cumulative_scores.append(running_total)

    return cumulative_scores
