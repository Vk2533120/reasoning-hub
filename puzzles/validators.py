from itertools import permutations


# Each checker gets: pos (name -> seat index), params (from the clue), n (seat count)
def _next_to(pos, p, n):
    return abs(pos[p["a"]] - pos[p["b"]]) == 1


def _not_next_to(pos, p, n):
    return abs(pos[p["a"]] - pos[p["b"]]) != 1


def _left_of(pos, p, n):
    return pos[p["a"]] < pos[p["b"]]


def _immediately_left_of(pos, p, n):
    return pos[p["a"]] + 1 == pos[p["b"]]


def _between(pos, p, n):
    low, high = sorted((pos[p["b"]], pos[p["c"]]))
    return low < pos[p["a"]] < high


def _at_position(pos, p, n):
    return pos[p["a"]] == p["index"]


def _at_end(pos, p, n):
    return pos[p["a"]] in (0, n - 1)


def _not_at_end(pos, p, n):
    return pos[p["a"]] not in (0, n - 1)


# Maps the clue_type stored in the database to its checker function
CLUE_CHECKERS = {
    "next_to": _next_to,
    "not_next_to": _not_next_to,
    "left_of": _left_of,
    "immediately_left_of": _immediately_left_of,
    "between": _between,
    "at_position": _at_position,
    "at_end": _at_end,
    "not_at_end": _not_at_end,
}


def clue_holds(clue_type, params, arrangement):
    """Return True if one clue is satisfied by the arrangement."""
    pos = {name: i for i, name in enumerate(arrangement)}
    return CLUE_CHECKERS[clue_type](pos, params, len(arrangement))


def validate_arrangement(puzzle, arrangement):
    """Check an arrangement against all clues; return (is_correct, failed_clue_ids)."""
    # reject anything that is not exactly the puzzle's people, each used once
    if sorted(arrangement) != sorted(puzzle.people):
        return False, []

    failed = [
        clue.id
        for clue in puzzle.clues.all()
        if not clue_holds(clue.clue_type, clue.params, arrangement)
    ]
    return len(failed) == 0, failed


def count_solutions(people, clues):
    """Count valid arrangements; clues is a list of (clue_type, params). Used to verify puzzles."""
    return sum(
        1
        for arrangement in permutations(people)
        if all(clue_holds(t, p, arrangement) for t, p in clues)
    )