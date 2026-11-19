"""The emergence world: a substrate where self-learning lifeforms can arise.

Outside the kernel, as the freeze notice requires. Pure Python + numpy.

    world.py     space, resources, seasons, signals, and the one energy law (ledger)
    brain.py     batched brains: policy, value, world model; learning in life
    life.py      entities: genome, senses, actions, metabolism, birth, death, history
    measure.py   what emergence is measured by
    experiment.py the pre-registered experiment (docs/prereg_emergence.md)

See docs/emergence_design.md.
"""

from .life import Conditions, LifeConfig, Simulation

__all__ = ["Conditions", "LifeConfig", "Simulation"]
