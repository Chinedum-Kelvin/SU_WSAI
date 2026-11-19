"""The energy ledger: global invariance. Port of ledger.rs.

A fixed total of energy units. Work draws from the pool; every unit spent returns
to the pool as heat. Erasing information costs a fixed amount (erasure is never
free). The total is checked after every operation and can never change.
"""

from __future__ import annotations


class Insufficient(Exception):
    def __init__(self, wanted: int, available: int):
        super().__init__(f"wanted {wanted}, available {available}")
        self.wanted, self.available = wanted, available


class GlobalInvarianceBroken(AssertionError):
    pass


class Ledger:
    def __init__(self, total: int, erase_cost: int):
        self._total, self._pool = total, total
        self._held: list[list] = []  # [account, amount], in the order accounts opened
        self.heat_returned = 0
        self.erase_cost = erase_cost

    def pool(self) -> int:
        return self._pool

    def total(self) -> int:
        return self._total

    def draw(self, account: str, amount: int) -> None:
        if amount > self._pool:
            raise Insufficient(amount, self._pool)
        self._pool -= amount
        for h in self._held:
            if h[0] == account:
                h[1] += amount
                break
        else:
            self._held.append([account, amount])
        self.check()

    def release(self, account: str) -> int:
        """Finish a piece of work: everything it held returns to the pool as heat."""
        back = sum(v for a, v in self._held if a == account)
        self._held = [h for h in self._held if h[0] != account]
        self._pool += back
        self.heat_returned += back
        self.check()
        return back

    def release_amount(self, account: str, amount: int) -> int:
        back = 0
        for h in self._held:
            if h[0] == account:
                back = min(amount, h[1])
                h[1] -= back
                break
        self._held = [h for h in self._held if h[1] > 0]
        self._pool += back
        self.heat_returned += back
        self.check()
        return back

    def held_by(self, account: str) -> int:
        return sum(v for a, v in self._held if a == account)

    def spend(self, account: str, amount: int) -> None:
        self.draw(account, amount)
        self.release(account)

    def check(self) -> None:
        """The invariant: pool + held == total, always."""
        if self._pool + sum(v for _, v in self._held) != self._total:
            raise GlobalInvarianceBroken("global invariance broken: energy total changed")
