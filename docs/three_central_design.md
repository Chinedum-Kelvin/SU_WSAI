# Three-central design: one-page specification (from N145, N146, N147)

The source is your Set 2 notebook, pages N145 to N147 ("THE BRAIN/INTELLIGENCE SYSTEMS: AN IDEA OF A DECENTRALIZED CENTRAL SYSTEM"). Each rule below quotes the page it comes from. Lines marked **Reading** are interpretations made to turn the page into code; change them if they are not what you meant. The code is in `centrals/`, outside the kernel, as the freeze notice requires.

## Parts

| Part | Your words | In code |
| --- | --- | --- |
| Specialised centres | "12 centres cater for each of the 12 steps, viewing their particular steps as a whole" (N145) | `Centre`. The number of centres is configurable; the default is 12. Each starts identical and is assigned one step. |
| 1° central | "views the 12 centres as a whole … takes the output of each step … and 'presents' it as its output"; "born just like the specialized centres, but with higher order functions e.g Administration, Audit, Awareness" (N145, N147) | `Primary`. It presents (refines the last step's output), administers (assigns steps), audits (finds the weakest centre), and keeps awareness (short-term memory). |
| 2° central | "a second central consisting of all the specialized centres, but working as multiple centres centrals as one"; "acts as a mother to the specialized centres"; "an already existing framework (skeleton) which is fleshed … by the specialized centres, with respect to their contributions, capacity, complexity" (N146, N147) | `Secondary`. It holds the vote and nurtures centres. Each centre's weight is contribution × capacity × complexity. |
| 3° central | "powers, fuels, supplies matter/substance to the 1° and 2° centrals"; "an independent entity"; "not an artificial intelligence … an algorithm nicely hardcoded"; "the distribution is highly dependent on the cohesion between the 1° and 2° centrals (seen in the records)" (N147) | `Tertiary`. It is a fixed formula with no learning. It splits the energy budget between 1° and 2° by their demand, and scales the total by cohesion. |

## Rules

1. **Each centre keeps a record of its method and improves on itself (N145).** Every step writes a `Record` (step, error, method). A centre learns from its own error only when the 3° central has given it energy.
2. **Business secrets are shared with every centre (N145).** Each record is broadcast. Receivers store it in "the dead space" (`hibernated`) and recall it only "when it is called upon".
3. **The central keeps everything (N145).** The 1° central keeps a catalogue of every record (long-term) and a conscious memory of recent records (short-term, capacity set in `Config`). **Reading:** N145 says the two have "similar capacity"; here the short-term size is a setting, defaulting to the number of centres.
4. **Not every problem needs the central (N146).** A task marked `needs_central = false` ends at the last specialised step. Its records still go to every centre and to the central.
5. **Restructuring (N146).** Only the 1° central can start a restructuring. It must disclose "every information it has on that particular issue … and all that it used to come to its conclusion". The 2° central (the specialised centres only) then votes. A strict majority is needed. The 1° central has no vote, no veto, and does not see individual ballots.
6. **Full disclosure is checked.** A proposal whose disclosure leaves out any catalogue record about the centres or step it affects is refused before the vote.
7. **"The 1° central has no influence on the 2° central" (N146).** `Primary` holds no reference to `Secondary`. Only `Realm` applies an accepted proposal, and only after a passing vote.
8. **The mother role (N146).** When a centre takes a new step, the 2° central seeds its method from its own hibernated records for that step, or failing that from the weighted framework of its peers.
9. **Supply by cohesion (N147).** Cohesion is read from the records: how little the 1° central had to change the 2° central's output, averaged over time. **Reading:** this is the measurable sense of "cohesion between the 1° and 2° centrals" that the code could find. The energy given out each episode is budget × cohesion, split between 1° and 2° by demand. The rest is held back.

## Joining the kernel

`CentralsAgency` implements the kernel's `Agency` trait. Each kernel tick it runs one task episode and emits bounded deltas: the Informational field moves toward the realm's cohesion, and the Energetic field is drawn down by the energy used. So the kernel's condensation predicate (coherence, residue, energy) now reads a real intelligence system. Identity (μ) condenses only when the three centrals cohere. No kernel interface was changed to do this.

## What this demonstrates and what it does not

The task is a toy: a chain of steps, each a hidden linear rule that its centre must learn. It shows the governance rules working: specialisation, sharing, the central's presentation, the vote, supply by cohesion. It does not show that this architecture beats other designs on real problems. That would be the next test (Draft 2, failure condition 11: "implemented in the kernel, with the vote rule tested", judged by an engineer who did not write it).
