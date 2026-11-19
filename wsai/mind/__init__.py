"""wsai.mind: the mind of the Whole Self (SIDs, C, the council, the SID Generator).

Pure Python on purpose: it is a rule system with an exact energy ledger, and every
decision must be traceable to a rule. Learning lives in wsai.learn and reaches the
mind only as suggestions that still pass C.
"""

from .constraint import Invariant, standard
from .council import Council
from .ledger import Ledger
from .measure import Mu, Regime, measure
from .mind import (Ceased, Committed, Crossing, CycleReport, Deferred, Mind, Outcome, OwnerAction, Settings,
                   boot)
from .proposal import OWNER, PRIMARY, AddSid, Condense, Link, Name, Proposal, Retire, SetStatus
from .sid import SeedError, Sid, SourceRef, Status, Tier, parse_corpus

__all__ = [
    "Invariant", "standard", "Council", "Ledger", "Mu", "Regime", "measure", "Ceased", "Committed",
    "Crossing", "CycleReport", "Deferred", "Mind", "Outcome", "OwnerAction", "Settings", "boot", "OWNER",
    "PRIMARY", "AddSid", "Condense", "Link", "Name", "Proposal", "Retire", "SetStatus", "SeedError", "Sid",
    "SourceRef", "Status", "Tier", "parse_corpus",
]
