"""Offline solver for the educational Roulette Simulator crackme.

No process attachment, clock manipulation, binary modification or automated input.
Enter the challenge's displayed balances manually, then manually enter the plan.
"""
import argparse

MASK = 0xFFFF
INT_MAX = (1 << 31) - 1
INT_MOD = 1 << 32
OBSERVED = (
    "LWLWWLWLLWLLWLLWLWWLLLWLWLLLWLWWLLWLLWLLLLWLLWWLLLW"
    "LLLLLWLLWLLWLLLLLLWLLLWWLLWLLLL"
)


def rand(seed):
    """Reproduce Java's 16-bit Xorshift transition."""
    seed ^= (seed << 7) & MASK
    seed ^= seed >> 9  # Nonnegative 16-bit state: same as Java >>> 9.
    seed ^= (seed << 8) & MASK
    return seed


def win(state):
    return state % 37 < 18


def narrow(candidates, won):
    """Keep pairs (initial seed, current state) consistent with one round."""
    matches = []
    for initial, state in candidates:
        state = rand(state)
        if win(state) == won:
            matches.append((initial, state))
    return matches


def plan(state, money, round_number):
    """Compute suggested manual bets and balances without operating the app."""
    while money > 0:
        round_number += 1
        state = rand(state)
        won = win(state)
        bet = money if won else 1
        money += bet if won else -bet
        if money > INT_MAX:
            money -= INT_MOD
        yield round_number, state, "W" if won else "L", bet, money


def print_plan(state, money, round_number):
    print("Round    State  Result         Bet       Balance")
    for r, state, outcome, bet, money in plan(state, money, round_number):
        print(f"{r:5d} {state:8d} {outcome:>7s} {bet:11d} {money:13d}")
    print("Manual input only. Stop if the displayed balance differs.")


def demo():
    """Verify the observed seed and the final recorded balance checkpoint."""
    candidates = [(s, s) for s in range(65536)]
    money = 100
    for r, outcome in enumerate(OBSERVED, 1):
        candidates = narrow(candidates, outcome == "W")
        money += 1 if outcome == "W" else -1
        if r in (1, 2, 3, 4, 10, 16, len(OBSERVED)):
            print(f"Round {r:2d}: {len(candidates):5d} candidates")
    assert len(OBSERVED) == 82
    assert candidates == [(63100, 39215)] and money == 72
    print(f"Initial seed: {candidates[0][0]} | Round 82 state: {candidates[0][1]}")
    # Advance through the accepted rounds to the observed checkpoint after
    # round 129. Bet size does not affect the PRNG; rejected entries do not
    # consume a round. The student's intermediate bet sizes differed from
    # the original suggested plan, hence the recorded actual balance here.
    state = candidates[0][1]
    for _ in range(129 - 82):
        state = rand(state)
    checkpoint = 18_584_124
    rows = list(plan(state, checkpoint, 129))
    assert rows[-1][0] == 145
    assert rows[-1][-1] == -1_916_199_616
    print("\nRecorded checkpoint: round 129, balance 18584124")
    print_plan(state, checkpoint, 129)
    print("Verified final balance: -1916199616")


def interactive():
    candidates = [(s, s) for s in range(65536)]
    money = 100
    r = 0
    print("Start a fresh Java simulator. Do not restart during observations.")
    while len(candidates) > 1 and money > 0:
        print(f"\nJava round {r + 1}: manually enter 1.")
        try:
            new = int(input("Enter the resulting Java balance here: "))
        except EOFError:
            return
        except ValueError:
            print("Please supply a valid observed integer balance.")
            continue
        if abs(new - money) != 1:
            print("Expected a change of exactly 1; check your observation.")
            continue
        candidates = narrow(candidates, new > money)
        money = new
        r += 1
        print(f"Remaining candidates: {len(candidates)}")
        if not candidates:
            print("No matching state. Check the recorded sequence and start over.")
            return
    if len(candidates) != 1 or money <= 0:
        print("Cannot continue from this session.")
        return
    initial, state = candidates[0]
    print(f"Initial seed: {initial}; current state: {state}; round: {r}")
    print_plan(state, money, r)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--demo", action="store_true", help="Verify the documented run")
    args = parser.parse_args()
    demo() if args.demo else interactive()
