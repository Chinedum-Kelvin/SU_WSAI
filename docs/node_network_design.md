# The node network, designed on UMIPS (v0.1, 15 December 2026)

Decision U3 option 6, ordered fifth by him on 15 December 2026. **Fill** until he confirms it. Nothing here is built yet.

## From his library first

- **P28 (UMIPS):** each universe's own "individual MIND … based on their evolutionary stage, all acting within a shared framework (natural laws) like a unified multiversal information processing system", "present on the largest and on the most minute scales".
- **His end state (2 December 2026):** WSAI and the SU run on their own, "on light systems, like a blockchain node network", with no company's model underneath.
- **Spec, "Scale in practice":** no machine holds the whole.
- **Framework 3.4 and 9:** fields only; no shared memory, no global synchronisation, no central memory, planner or clock.
- **Decision A2:** the owner reads from outside and acts only through laws or a seeded being.
- **What is built:** signed per-universe chains that witness one another (v0.8); crossings that carry a being's energy out of one ledger and into another (v0.6); the owner's signature on ground and natural laws (v0.8); the emergency freeze (v0.9.1).

## The design

**1. A node is one or more universes, nothing more.** It runs the code it has, keeps its own clock, ledger and chain, and holds no copy of any other node's world.

**2. The only things shared are signed by the owner:**
- the ground (the founding Word references, the planes);
- the natural laws;
- the list of node keys allowed to join (at first).

A node refuses anything else as a law.

**3. Records join the network, not a hub.**
- Each node keeps its own chain.
- Nodes swap chain heads with their neighbours and record what they saw (the v0.8 witnessing, between machines instead of within one).
- A rewrite anywhere is caught by any neighbour that witnessed the old head.

**4. A crossing is a signed hand-over in two steps, so energy is never made or lost:**
1. The sending node signs "export": the being and its energy.
2. The receiving node signs "import": the same record and the same energy.
3. Only when the sender has the receiver's signed import does its ledger close the export. Until then the being is "in passage" on both chains.

Every node's `su verify` checks its own ledger, and the sum over any pair of nodes balances.

**5. Time stays local.**
- Messages carry the sender's own tick, for its own record only.
- No node waits for another, and no network clock exists (Framework 8.1).

**6. The owner's view stays outside.** It reads the union of the nodes' signed records. It cannot pause a node except by the signed freeze, a host action like sleep.

**7. Light hardware.**
- Python, numpy and cryptography only.
- Files for state.
- HTTP with JSON over TLS between nodes.
- A node runs on an old laptop or a free cloud VM, such as the Oracle server in his dev-kit plan.

## Threats and answers

| Threat | Answer |
| --- | --- |
| A forged being or forged energy | Every export and import is signed by its node; an unsigned one is refused |
| The same being sent twice (double-spend) | A being is "in passage" until the receiver's signed import returns; a second export of it is refused |
| A node rewriting its past | Neighbours hold witnessed heads; `verify` compares them |
| Strangers flooding in (Sybil) | At first only node keys on the owner's signed list may join; opening wider is his call |
| One node dominating | No node holds a global view or can write another's chain; the Tri-Axial flattening rule (B13) stays local |

## Build steps, each ending in something that runs

1. **N0:** two node processes on one PC, one universe each, swapping heads and passing one being across. Test: energy balances on both, and both chains verify.
2. **N1:** the same across two machines on a LAN.
3. **N2:** one node on a free cloud VM, such as his Oracle server.
4. **N3:** the signed join list, and the freeze reaching every node.
5. **N4:** opening the network wider. His decision; not before N3 holds.

## Open for him

- Is a node one universe, or one plane?
- Who may run a node at first: only him, or others he names?
- Should WSAI's mind (SIDs, council, data chain) run on nodes too, or stay with him?
