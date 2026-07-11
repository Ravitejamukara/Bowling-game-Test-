import pytest

from bowling_score import score_game


def test_provided_example_game() -> None:
    rolls = [
        "8", "/", "5", "4", "9", "0", "X", "X",
        "5", "/", "5", "3", "6", "3", "9", "/",
        "9", "/", "X",
    ]

    assert score_game(rolls) == [
        15, 24, 33, 58, 78, 93, 101, 110, 129, 149
    ]


def test_perfect_game() -> None:
    assert score_game(["X"] * 12) == [
        30, 60, 90, 120, 150, 180, 210, 240, 270, 300
    ]


def test_all_spares() -> None:
    assert score_game(["5", "/"] * 10 + ["5"]) == [
        15, 30, 45, 60, 75, 90, 105, 120, 135, 150
    ]


def test_all_open_frames() -> None:
    assert score_game(["4", "5"] * 10) == [
        9, 18, 27, 36, 45, 54, 63, 72, 81, 90
    ]


@pytest.mark.parametrize(
    ("rolls", "expected_final"),
    [
        (["0", "0"] * 9 + ["X", "7", "/"], 20),
        (["0", "0"] * 9 + ["6", "/", "X"], 20),
        (["0", "0"] * 9 + ["6", "3"], 9),
        (["0", "0"] * 9 + ["X", "X", "7"], 27),
        (["0", "0"] * 9 + ["X", "7", "2"], 19),
    ],
)
def test_tenth_frame_valid_behavior(
    rolls: list[str], expected_final: int
) -> None:
    assert score_game(rolls)[-1] == expected_final


@pytest.mark.parametrize(
    ("rolls", "message"),
    [
        (["/", "5"] + ["0", "0"] * 9, "spare cannot be the first roll"),
        (["A"] + ["0", "0"] * 10, "Invalid roll symbol"),
        (["0", "0"] * 9 + ["3", "4", "5"], "Extra rolls"),
        (["8", "5"] + ["0", "0"] * 9, "exceeds 10"),
        (["0", "0"] * 10 + ["X"], "Extra rolls"),
        (["0", "0"] * 9 + ["X", "5"], "requires two bonus rolls"),
        (["0", "0"] * 9 + ["5", "/"], "requires one bonus roll"),
        (["0", "0"] * 9 + ["X", "/", "5"], "cannot immediately follow"),
        (["0", "0"] * 9 + ["X", "7", "X"], "must complete the same rack"),
        (["0", "0"] * 9 + ["X", "7", "4"], "exceed 10 pins"),
        (["0", "0"] * 9 + ["5", "/", "/"], "cannot itself be a spare"),
        (["0", "X"] + ["0", "0"] * 9, "strike cannot be the second roll"),
    ],
)
def test_invalid_games_raise_clear_errors(
    rolls: list[str], message: str
) -> None:
    with pytest.raises(ValueError, match=message):
        score_game(rolls)


def test_lowercase_strikes_and_integer_rolls_are_supported() -> None:
    assert score_game(["x"] * 12)[-1] == 300
    assert score_game([4, 5] * 10)[-1] == 90


def test_empty_game_is_invalid() -> None:
    with pytest.raises(ValueError, match="cannot be empty"):
        score_game([])


def test_incomplete_normal_frame_is_invalid() -> None:
    with pytest.raises(ValueError, match="requires a second roll"):
        score_game(["0", "0"] * 8 + ["5"])
