# The Quantum Polymath Codex

The digested body of knowledge of a complete quantum physicist, data scientist, engineer, developer and scientist

Nov 28, 2026 · @stephen

## How to use this codex

You become the persona by running one loop, again and again: memorise the core card, understand the depth, solve the drills, ship the build. Memorising gives you the vocabulary. Drills and builds give you the power. Every book in this codex is cut into those same four parts, so you never face a wall of text.

### The four layers of every book

| Layer | What it is | Your job | Rough time |
| --- | --- | --- | --- |
| Core card | 8 to 12 lines: the whole book compressed | Memorise it word for word | 1 day |
| Depth | The ideas explained, with formulas and intuition | Understand, then explain it back aloud | 2 to 8 weeks |
| Drills | Problems to solve by hand or in code | Do every one; mark the ones that hurt | Daily |
| Build | One project that proves the book is yours | Ship it, publish it on GitHub | 1 to 2 weeks |

### The lazy-but-unstoppable daily loop (40 minutes)

1. **5 min, recall.** Review today's cards from the Vault (end of this codex) with spaced repetition: review a card after 1, 3, 7, 14, 30 and 90 days. Anki does the scheduling for you.
2. **15 min, one bite.** Read one subsection of Depth. One. Stop even if you feel like going on; tomorrow's you will be grateful.
3. **15 min, one drill.** Solve one problem on paper or in Python. A drill you fail teaches more than three you pass.
4. **5 min, teach it.** Write three sentences explaining today's idea to a 12-year-old. If you can't, that is tomorrow's bite.

On one day each week, swap the loop for 90 minutes on the current Build.

### Rules that stop the overwhelm

- **Two tracks only.** One theory track (a Book) and one code track (Python, then the Book IX skills). Never three.
- **Never read ahead.** The map tells you what comes next. You don't need to hold the rest in your head; the codex holds it for you.
- **The 25-minute rule.** Stuck for 25 minutes, write the question in the margin and move on. Most blocks dissolve two chapters later.
- **Everything lives here.** Every formula, definition and tool you meet goes into the Vault. If it isn't in the Vault, you don't have to remember it.
- **Proof over feeling.** "I get it" doesn't count. A solved drill or a running program does.

### How each book is marked

Inside each book, **Core card** is the memory layer, **Depth** is the understanding layer, **Drills** and **Build** are the power layer. When you finish a book's Build, tick it in that book, check the Ascension roadmap for your level, and move to the next book on the map.

## The master map

Learn the books in two parallel tracks: physics on the left and computing on the right, with Book X running beside both. The tracks meet at quantum information and end in your own simulated universe.

&#91;embedded content: master map · 13 books, two tracks\]

Each arrow means "finish the top book's core card and drills before going deep in the next one". The nine facets of the persona live inside these books: physicist (II to IV), quantum engineer (VI), algorithm theorist (V), data scientist (VII), AI engineer (VIII), developer (IX), mathematician (I), experimentalist (VI) and research scientist (X).

## Book I — Mathematics: the language underneath

Every other facet is mathematics wearing a costume. Quantum mechanics is linear algebra over complex numbers; machine learning is calculus plus probability; software is logic. Master this book and the rest becomes reading.

### Core card

1. A vector is a list of numbers with a direction; a matrix is a machine that transforms vectors.
2. Eigenvectors are the directions a matrix only stretches: A v = λ v. Physics measures eigenvalues.
3. Complex numbers z = a + bi = r e^(iθ) are rotations; e^(iπ) + 1 = 0.
4. A derivative is a rate of change; an integral is accumulation; the fundamental theorem says they undo each other.
5. The gradient points uphill; optimisation walks downhill against it.
6. Differential equations describe how a state changes; their solutions are the laws in motion.
7. Probability is the mathematics of not knowing; Bayes' rule updates belief with evidence.
8. The Fourier transform rewrites a signal as a sum of frequencies.
9. Groups describe symmetry; every continuous symmetry gives a conserved quantity (Noether).
10. Information is surprise: entropy H = −Σ p log p measures it.

### Depth

**1. Linear algebra (the most important chapter in the whole codex).** Vector spaces, bases, span, linear independence, dimension. Inner products ⟨u|v⟩ measure overlap; norms measure length; orthonormal bases make everything easy. Matrices: multiplication, inverse, determinant (volume scaling), trace (sum of the diagonal). Special matrices you must know by sight:

| Matrix type | Defining rule | Why it matters |
| --- | --- | --- |
| Hermitian | A = A† | Observables in quantum mechanics; real eigenvalues |
| Unitary | U†U = I | Quantum gates and time evolution; preserve length |
| Projector | P² = P | Measurement outcomes |
| Positive semidefinite | ⟨v | A |
| Orthogonal | QᵀQ = I | Real rotations, PCA axes |

Decompositions are the power tools: eigendecomposition A = VΛV⁻¹, singular value decomposition A = UΣV† (the backbone of data compression, PCA and tensor networks), QR, Cholesky, LU. Tensor products ⊗ build big spaces from small ones: n qubits live in a space of dimension 2ⁿ. Matrix exponentials e^(A) turn generators into transformations.

```latex
A\,\mathbf{v} = \lambda\,\mathbf{v} \qquad A = U \Sigma V^{\dagger} \qquad \dim(\mathcal{H}_A \otimes \mathcal{H}_B) = \dim\mathcal{H}_A \cdot \dim\mathcal{H}_B
```

**2. Calculus, single to many variables.** Limits, derivatives, chain rule (this is backpropagation), Taylor series (every approximation in physics), integrals, substitution and parts. Multivariable: partial derivatives, gradient ∇f, Jacobian, Hessian, divergence, curl, line and surface integrals, Gauss and Stokes theorems. Lagrange multipliers for optimisation under constraints.

```latex
f(x+h) = f(x) + f'(x)h + \tfrac{1}{2}f''(x)h^2 + \dots \qquad \oint_{\partial V} \mathbf{F}\cdot d\mathbf{A} = \int_V \nabla\cdot\mathbf{F}\,dV
```

**3. Complex analysis.** Euler's formula, the complex plane, analytic functions, contour integrals, residues. Phases are where quantum interference lives.

```latex
e^{i\theta} = \cos\theta + i\sin\theta
```

**4. Differential equations.** Ordinary (first-order, linear with constant coefficients, harmonic oscillator, systems via eigenvalues) and partial (wave, heat/diffusion, Laplace, Schrödinger). Separation of variables, Green's functions, boundary conditions. Numerical solving: Euler, Runge–Kutta 4, finite differences, spectral methods.

**5. Fourier and functional analysis.** Fourier series and transforms, convolution theorem, the FFT algorithm (O(n log n)). Hilbert spaces of functions, operators, spectra, delta functions, distributions. This is the rigorous home of quantum mechanics.

```latex
\hat f(k) = \int_{-\infty}^{\infty} f(x)\,e^{-ikx}\,dx
```

**6. Probability and statistics foundations.** Sample spaces, random variables, expectation, variance, covariance. Distributions: Bernoulli, binomial, Poisson, Gaussian, exponential, multinomial. Law of large numbers, central limit theorem. Conditional probability and Bayes.

```latex
P(H\mid D) = \frac{P(D\mid H)\,P(H)}{P(D)}
```

**7. Group and representation theory.** Groups, subgroups, homomorphisms. Lie groups and Lie algebras: SO(3) rotations, SU(2) spin, SU(3) colour, U(1) electromagnetism. Representations explain why particles come in families and why qubits are spin-1/2. Pauli matrices are the Lie algebra of SU(2).

**8. Geometry and topology.** Manifolds, metrics, curvature (needed for general relativity), differential forms. Topology: invariants that survive smooth deformation, the basis of topological phases and topological quantum codes.

**9. Information theory.** Shannon entropy, mutual information, KL divergence (the loss inside most machine learning), channel capacity. Quantum version: von Neumann entropy S(ρ) = −Tr(ρ log ρ).

```latex
H(X) = -\sum_x p(x)\log_2 p(x) \qquad D_{KL}(P\Vert Q) = \sum_x P(x)\log\frac{P(x)}{Q(x)}
```

**10. Discrete maths, logic and complexity.** Sets, proofs (direct, contradiction, induction), graphs, combinatorics, Boolean algebra, Big-O, P vs NP. Required for algorithms and for quantum complexity.

**11. Optimisation and numerical methods.** Convexity, gradient descent and its variants, Newton's method, linear programming, floating-point error, conditioning, stability.

### Drills

- [ ] Diagonalise the Pauli matrix X = \[\[0,1\],\[1,0\]\] by hand; find its eigenvalues (±1) and eigenvectors.
- [ ] Show that a product of two unitary matrices is unitary.
- [ ] Compute the SVD of a 3×2 matrix in NumPy and rebuild the matrix from it.
- [ ] Expand e^x, sin x, cos x as Taylor series and prove Euler's formula from them.
- [ ] Solve x'' + ω²x = 0 by hand, then numerically with Runge–Kutta 4; plot both.
- [ ] Use Bayes' rule: a test is 99% accurate for a 1% condition; compute P(condition | positive) (about 50%).
- [ ] Compute the entropy of a fair coin (1 bit) and a 90/10 coin (about 0.47 bits).
- [ ] Prove by induction that 1 + 2 + … + n = n(n+1)/2.

### Build

**A linear algebra and calculus toolkit, from scratch.** In Python with only lists (no NumPy), implement vector and matrix operations, Gaussian elimination, power iteration for the largest eigenvalue, numerical derivative and integral, and gradient descent. Then rewrite it in NumPy and compare speed. This toolkit becomes your quantum simulator's engine in Book V.

## Book II — Classical physics in one sitting

Quantum mechanics was built by rewriting classical physics, so you learn the original first. The key move is from forces (Newton) to energy functions (Lagrange and Hamilton), because the Hamiltonian is exactly what becomes the quantum operator in Book III.

### Core card

1. F = ma: force changes motion.
2. Energy is conserved; momentum is conserved; angular momentum is conserved. Each comes from a symmetry (time, space, rotation).
3. Nature takes the path of stationary action: δS = 0, where S = ∫(T − V) dt.
4. The Hamiltonian H = T + V generates time evolution.
5. Four Maxwell equations describe all of electricity, magnetism and light.
6. Light is an electromagnetic wave moving at c ≈ 3 × 10⁸ m/s.
7. Entropy of a closed system never decreases.
8. Temperature measures average energy per degree of freedom; the Boltzmann factor e^(−E/kT) weights states.
9. Space and time mix at high speed: E = mc², and E² = (pc)² + (mc²)².
10. Mass-energy curves spacetime; curved spacetime tells mass how to move.

### Depth

**1. Newtonian mechanics.** Kinematics, Newton's three laws, work and energy, momentum and collisions, rotation (torque, moment of inertia), gravitation F = GMm/r², orbits and Kepler's laws, oscillations (simple, damped, driven, resonance).

**2. Analytical mechanics.** The Lagrangian L = T − V and the Euler–Lagrange equation. Generalised coordinates, constraints, Noether's theorem. The Hamiltonian, phase space, Hamilton's equations, Poisson brackets (which become commutators in quantum mechanics), canonical transformations, Liouville's theorem, chaos and Lyapunov exponents.

```latex
\frac{d}{dt}\frac{\partial L}{\partial \dot q} - \frac{\partial L}{\partial q} = 0 \qquad \dot q = \frac{\partial H}{\partial p},\;\; \dot p = -\frac{\partial H}{\partial q}
```

**3. Electromagnetism.** Charge, Coulomb's law, electric and magnetic fields, potentials (scalar φ and vector A, which quantum mechanics needs), circuits (resistors, capacitors, inductors, LC resonators: a superconducting qubit is a nonlinear LC circuit), induction, Maxwell's equations, electromagnetic waves, radiation, optics (reflection, refraction, interference, diffraction, polarisation), gauge invariance.

```latex
\nabla\cdot\mathbf{E} = \frac{\rho}{\varepsilon_0} \quad \nabla\cdot\mathbf{B} = 0 \quad \nabla\times\mathbf{E} = -\frac{\partial \mathbf{B}}{\partial t} \quad \nabla\times\mathbf{B} = \mu_0\mathbf{J} + \mu_0\varepsilon_0\frac{\partial \mathbf{E}}{\partial t}
```

**4. Waves.** The wave equation, superposition, standing waves and modes, dispersion, group and phase velocity, wave packets. A quantum particle is a wave packet; this chapter is its rehearsal.

**5. Thermodynamics.** Four laws, heat engines and Carnot efficiency, free energies (Helmholtz F, Gibbs G), phase transitions.

**6. Statistical mechanics.** Microstates and macrostates, Boltzmann entropy S = k ln Ω, the partition function Z (from which every thermodynamic quantity follows), canonical and grand canonical ensembles, equipartition, Bose–Einstein and Fermi–Dirac statistics, the Ising model (also the ancestor of neural networks and quantum annealing), Monte Carlo and the Metropolis algorithm.

```latex
Z = \sum_i e^{-E_i/k_B T} \qquad F = -k_B T \ln Z \qquad S = k_B \ln \Omega
```

**7. Special relativity.** Postulates, Lorentz transformations, time dilation, length contraction, four-vectors, the spacetime interval, relativistic energy and momentum.

**8. General relativity (overview).** Equivalence principle, spacetime curvature, Einstein field equations, black holes, gravitational waves, cosmology (expanding universe, Big Bang). Needed for GPS, for quantum gravity, and for simulating universes.

```latex
G_{\mu\nu} + \Lambda g_{\mu\nu} = \frac{8\pi G}{c^4} T_{\mu\nu}
```

**9. Fluids and continuum mechanics (overview).** Navier–Stokes, elasticity, turbulence. Useful for simulation engines.

### Drills

- [ ] Derive the pendulum equation from the Lagrangian; simulate it for large angles.
- [ ] Write Hamilton's equations for a mass on a spring and plot its phase-space ellipse.
- [ ] Find the resonant frequency of an LC circuit (ω = 1/√(LC)).
- [ ] From Maxwell's equations in vacuum, derive the wave equation and the speed c = 1/√(μ₀ε₀).
- [ ] Compute the partition function of a two-level system and its average energy versus temperature.
- [ ] Implement a Metropolis simulation of the 2D Ising model and watch the phase transition near T ≈ 2.27.
- [ ] Compute the time dilation for a GPS satellite (special plus general relativity, about 38 microseconds a day).

### Build

**A classical physics engine.** Write an N-body gravity simulator with a symplectic (Verlet) integrator, add springs and collisions, and plot the total energy over time to prove it is conserved. Then add a 2D Ising lattice beside it. This becomes the seed of a universe simulator.

## Book III — Quantum mechanics

Quantum mechanics fits in five postulates. A system is a vector, it evolves by a unitary, and you only ever see eigenvalues, with probabilities set by squared amplitudes. Everything else in this book is those five rules applied to real systems.

### Core card

1. **State.** A system is a unit vector |ψ⟩ in a complex Hilbert space.
2. **Observables.** Every measurable quantity is a Hermitian operator; its possible results are its eigenvalues.
3. **Born rule.** The probability of result a is |⟨a|ψ⟩|².
4. **Collapse.** After measuring a, the state becomes |a⟩ (or, more fully: the system becomes entangled with the apparatus).
5. **Evolution.** Closed systems evolve by the Schrödinger equation, iħ ∂|ψ⟩/∂t = H|ψ⟩, which is a unitary U = e^(−iHt/ħ).
6. **Superposition.** Any sum of allowed states is an allowed state; amplitudes interfere.
7. **Uncertainty.** Operators that don't commute can't both be sharp: Δx Δp ≥ ħ/2.
8. **Spin.** Particles carry intrinsic angular momentum; spin-1/2 is the qubit.
9. **Entanglement.** Composite states that can't be written as a product of parts; correlations stronger than any classical theory allows (Bell).
10. **Identical particles.** Bosons share states; fermions refuse to (Pauli exclusion), which builds the periodic table.

```latex
i\hbar\frac{\partial}{\partial t}\lvert\psi(t)\rangle = \hat H\lvert\psi(t)\rangle \qquad P(a) = \lvert\langle a\vert\psi\rangle\rvert^2 \qquad [\hat x,\hat p] = i\hbar
```

### Depth

**1. Why quantum.** Black-body radiation (Planck, E = hν), the photoelectric effect (Einstein), atomic spectra (Bohr), matter waves λ = h/p (de Broglie), the double-slit experiment with single particles. Learn the history as the story of experiments that classical physics failed.

**2. Dirac notation and the mathematical frame.** Kets |ψ⟩, bras ⟨φ|, inner products, outer products |a⟩⟨a|, completeness Σ|a⟩⟨a| = I, expectation values ⟨A⟩ = ⟨ψ|A|ψ⟩, position and momentum representations, wavefunctions ψ(x) = ⟨x|ψ⟩.

**3. Commutators and uncertainty.** \[A, B\] = AB − BA. Compatible observables share eigenbases. The Robertson relation, energy–time uncertainty, Heisenberg versus Schrödinger pictures, Ehrenfest's theorem (quantum averages obey classical laws).

**4. The canonical systems (solve each one by hand).**

| System | Hamiltonian | Key result | Where it shows up |
| --- | --- | --- | --- |
| Particle in a box | p²/2m, walls | Eₙ ∝ n² | Quantum dots |
| Harmonic oscillator | p²/2m + mω²x²/2 | Eₙ = ħω(n + 1/2); ladder operators a, a† | Photons, phonons, qubits, quantum fields |
| Tunnelling barrier | step potential | transmission through forbidden regions | Transistors, Josephson junctions, STM |
| Hydrogen atom | p²/2m − ke²/r | Eₙ = −13.6 eV / n²; orbitals n, l, m | All of chemistry |
| Spin-1/2 in a field | −γ B·S | Larmor precession, Rabi oscillations | MRI, every qubit |
| Two-level system | (Δ/2)σ\_z + (Ω/2)σ\_x | avoided crossings, Rabi formula | Atoms in lasers, qubit control |

**5. Angular momentum and spin.** Orbital L, spin S, commutation relations, ladder operators, adding angular momenta (Clebsch–Gordan), the Pauli matrices, the Bloch sphere (every qubit state is a point on a sphere), Stern–Gerlach.

```latex
\sigma_x = \begin{pmatrix}0&1\\1&0\end{pmatrix}\;\; \sigma_y = \begin{pmatrix}0&-i\\i&0\end{pmatrix}\;\; \sigma_z = \begin{pmatrix}1&0\\0&-1\end{pmatrix} \qquad \lvert\psi\rangle = \cos\tfrac{\theta}{2}\lvert0\rangle + e^{i\phi}\sin\tfrac{\theta}{2}\lvert1\rangle
```

**6. Approximation methods (where real physics happens).** Time-independent perturbation theory (first and second order), degenerate perturbation theory, the variational principle (the idea behind VQE in Book V), WKB, time-dependent perturbation theory, Fermi's golden rule (transition rates), the adiabatic theorem (the idea behind adiabatic quantum computing), the Berry phase.

**7. Composite systems and entanglement.** Tensor products, product versus entangled states, the Bell states, partial trace, reduced density matrices, Schmidt decomposition, entanglement entropy. EPR, Bell's inequality and its experimental violation (Nobel Prize 2022), no-cloning, no-signalling.

```latex
\lvert\Phi^+\rangle = \frac{\lvert00\rangle + \lvert11\rangle}{\sqrt2} \qquad \rho = \sum_i p_i \lvert\psi_i\rangle\langle\psi_i\rvert,\;\; \mathrm{Tr}\,\rho = 1
```

**8. Density matrices and mixed states.** Pure versus mixed states, the Bloch ball, purity Tr(ρ²), von Neumann entropy, the von Neumann equation. Needed for anything with noise.

**9. Identical particles.** Symmetric and antisymmetric wavefunctions, Slater determinants, exchange, second quantisation (creation and annihilation operators), which leads straight to Book IV.

**10. Scattering.** Cross-sections, Born approximation, partial waves, resonances. How particle physics and much of materials science measures the world.

**11. Interpretations and measurement.** Copenhagen, many-worlds, pilot wave (Bohmian), QBism, objective collapse, consistent histories, decoherence as the bridge to the classical world. Know what each claims and what experiments can and can't decide.

**12. Relativistic quantum mechanics (preview).** Klein–Gordon and Dirac equations, antimatter, spin as a relativistic necessity.

### Drills

- [ ] Solve the infinite square well; normalise ψₙ and compute ⟨x⟩ and ⟨x²⟩.
- [ ] Derive the harmonic-oscillator spectrum using only a and a†.
- [ ] Build |Φ⁺⟩ from |00⟩ with a Hadamard then a CNOT (as matrices), and compute the reduced density matrix of one qubit (it is I/2).
- [ ] Compute Rabi oscillations of a driven two-level system numerically and match the analytic formula.
- [ ] Use the variational principle with a Gaussian trial function for the hydrogen ground state.
- [ ] Prove the no-cloning theorem in five lines.
- [ ] Show that a CHSH test reaches 2√2 ≈ 2.83 with Bell states, above the classical limit of 2.

### Build

**A Schrödinger solver.** Solve the time-dependent Schrödinger equation in 1D with the split-operator FFT method. Animate a wave packet hitting a barrier and tunnelling through it, then find the bound states of any potential you draw. Add a Bloch-sphere visualiser for a driven spin.

## Book IV — Advanced quantum physics

One particle is a textbook exercise; 10²³ interacting particles is reality. This book scales quantum mechanics up to fields, materials, noise and gravity. It is where today's research frontier lives.

### Core card

1. The state space grows exponentially with particle number, which is why many-body physics is hard and why quantum computers help.
2. Second quantisation counts particles in modes with creation and annihilation operators.
3. Quantum field theory: every particle is an excitation of a field; fields obey relativity and quantum mechanics together.
4. The Standard Model has 17 fundamental particles and the gauge group SU(3) × SU(2) × U(1).
5. Feynman diagrams are a bookkeeping device for perturbation theory.
6. Renormalisation: physics depends on scale, and coarse-graining tells you how.
7. Phases of matter are classified by symmetry breaking and, beyond that, by topology.
8. Open quantum systems leak information into their environment; that leak is decoherence.
9. The Lindblad equation is the standard model of noise.
10. Gravity and quantum mechanics are not yet unified; the leading attempts are string theory, loop quantum gravity and holography.

### Depth

**1. Many-body quantum mechanics.** Hartree–Fock, mean-field theory, the Hubbard and Heisenberg models, quantum spin chains, exact diagonalisation and its exponential wall.

**2. Computational quantum many-body methods.** Density functional theory (DFT, the workhorse of chemistry and materials), coupled cluster, quantum Monte Carlo, tensor networks (matrix product states, DMRG, PEPS: compressing quantum states using the SVD from Book I), neural-network quantum states. Learn when each fails.

| Method | Scales to | Best at | Fails at |
| --- | --- | --- | --- |
| Exact diagonalisation | About 40 spins | Exact answers | Anything bigger |
| DFT | Thousands of atoms | Ground states of materials | Strongly correlated electrons |
| Coupled cluster | Small molecules | Chemical accuracy | Large or strongly correlated systems |
| Tensor networks (DMRG) | Long 1D chains | Low-entanglement states | High entanglement, 2D dynamics |
| Quantum Monte Carlo | Large lattices | Bosons, thermal states | Fermions (the sign problem) |
| Quantum computers | Grows with qubits | Dynamics, strong correlation | Today: noise |

**3. Quantum field theory.** Classical fields and Lagrangian densities, canonical quantisation of the scalar field, the Dirac field, the electromagnetic field and photons, path integrals (Feynman's sum over histories), propagators, Feynman diagrams, QED, renormalisation and running couplings, gauge theories, spontaneous symmetry breaking and the Higgs mechanism, QCD and confinement, effective field theory.

```latex
Z = \int \mathcal{D}\phi\; e^{\,iS[\phi]/\hbar} \qquad \mathcal{L}_{\text{QED}} = \bar\psi(i\gamma^\mu D_\mu - m)\psi - \tfrac14 F_{\mu\nu}F^{\mu\nu}
```

**4. Particle physics.** Quarks, leptons, gauge bosons, the Higgs boson; conservation laws; neutrino oscillations; what lies beyond the Standard Model (dark matter, dark energy, matter–antimatter asymmetry, grand unification, supersymmetry).

**5. Condensed matter physics.** Crystals and band theory, metals, insulators and semiconductors, phonons, superconductivity (BCS theory, Cooper pairs, the Josephson effect, which is the physics of superconducting qubits), magnetism, the quantum Hall effects, topological insulators, anyons and Majorana modes (the basis of topological qubits), quantum phase transitions.

**6. Quantum optics and atomic physics.** Quantised light, coherent and squeezed states, the Jaynes–Cummings model (an atom in a cavity; also a qubit in a resonator), laser cooling and trapping, optical lattices, Rydberg atoms. This is the toolkit behind trapped-ion, neutral-atom and photonic quantum computers.

**7. Open quantum systems.** System plus environment, quantum channels and Kraus operators, the Lindblad master equation, T₁ (energy relaxation) and T₂ (dephasing), quantum trajectories, the quantum Zeno effect, decoherence and the emergence of classical reality.

```latex
\dot\rho = -\frac{i}{\hbar}[H,\rho] + \sum_k \gamma_k\Big(L_k\rho L_k^{\dagger} - \tfrac12\{L_k^{\dagger}L_k,\rho\}\Big)
```

**8. Quantum thermodynamics and chaos.** Thermalisation of closed systems (the eigenstate thermalisation hypothesis), many-body localisation, quantum chaos and scrambling, out-of-time-order correlators, quantum heat engines.

**9. Quantum gravity and cosmology frontier.** Hawking radiation and the black-hole information paradox, the holographic principle and AdS/CFT, entanglement as the possible glue of spacetime (ER = EPR, tensor-network models of holography), string theory, loop quantum gravity, inflation, the cosmic microwave background. Many of these ideas are now tested in small form on quantum computers.

### Drills

- [ ] Exactly diagonalise a 10-site Heisenberg chain; plot the ground-state energy per site.
- [ ] Run a small DMRG calculation with a library (ITensor or TeNPy) and compare with exact results.
- [ ] Quantise the 1D scalar field on a lattice as a set of coupled oscillators.
- [ ] Draw the lowest-order Feynman diagrams for electron–electron scattering.
- [ ] Simulate T₁ and T₂ decay of a qubit with the Lindblad equation in QuTiP.
- [ ] Compute the band structure of a 1D tight-binding chain and of graphene.

### Build

**A many-body lab.** One notebook, three engines on the same spin model: exact diagonalisation, a tensor-network solver and a neural-network quantum state. Compare their energies and runtimes as the system grows; this is the comparison research groups publish.

## Book V — Quantum information and algorithms

A quantum computer is a machine that steers interference: it arranges for wrong answers to cancel and right answers to add up. This book teaches you to write those arrangements and to prove when they beat classical computers.

### Core card

1. A qubit is a₀|0⟩ + a₁|1⟩ with |a₀|² + |a₁|² = 1; n qubits hold 2ⁿ amplitudes.
2. Gates are unitaries; {H, S, T, CNOT} is a universal set.
3. Measurement gives classical bits and destroys superposition.
4. Speed-up comes from interference, not from "trying every answer at once".
5. Shor's algorithm factors in polynomial time (it breaks RSA); its heart is the quantum Fourier transform.
6. Grover's search gives a quadratic speed-up: √N queries instead of N.
7. Quantum simulation of physics and chemistry is the most natural application.
8. Variational algorithms (VQE, QAOA) pair a quantum circuit with a classical optimiser.
9. Teleportation moves a state with one Bell pair plus two classical bits.
10. BQP is the class of problems quantum computers solve efficiently; it is believed not to contain NP-complete problems.

### Depth

**1. Qubits, gates and circuits.** Single-qubit gates (X, Y, Z, H, S, T, rotations Rₓ, R\_y, R\_z), two-qubit gates (CNOT, CZ, SWAP, iSWAP), Toffoli, the circuit model, circuit identities, the Solovay–Kitaev theorem, the Clifford group and the Gottesman–Knill theorem (Clifford circuits are easy to simulate classically; T gates are the "magic").

```latex
H = \frac{1}{\sqrt2}\begin{pmatrix}1&1\\1&-1\end{pmatrix} \qquad T = \begin{pmatrix}1&0\\0&e^{i\pi/4}\end{pmatrix} \qquad \text{CNOT} = \lvert0\rangle\langle0\rvert\otimes I + \lvert1\rangle\langle1\rvert\otimes X
```

**2. Quantum protocols.** Superdense coding, teleportation, entanglement swapping, quantum key distribution (BB84, E91), blind quantum computing, quantum money.

**3. The algorithm canon (implement each one).**

| Algorithm | Problem | Speed-up | Core trick |
| --- | --- | --- | --- |
| Deutsch–Jozsa | Constant vs balanced function | Exponential (oracle) | Phase kickback |
| Bernstein–Vazirani | Hidden bit string | Linear vs one query | Hadamard sandwich |
| Simon | Hidden period (XOR) | Exponential (oracle) | Fourier sampling |
| Quantum Fourier transform | Fourier transform of amplitudes | Exponential in gate count | Controlled phase ladder |
| Phase estimation | Eigenvalue of a unitary | Exponential precision | QFT on a control register |
| Shor | Factoring, discrete log | Superpolynomial | Period finding via phase estimation |
| Grover | Unstructured search | Quadratic | Amplitude amplification |
| HHL | Linear systems Ax = b | Exponential, with caveats | Phase estimation + inversion |
| Hamiltonian simulation | Time evolution e^(−iHt) | Exponential for many systems | Trotter, qubitisation, QSP |
| VQE | Ground-state energy | Heuristic | Variational principle |
| QAOA | Combinatorial optimisation | Heuristic | Alternating problem and mixer layers |
| Quantum walks | Graph problems | Up to exponential | Interference on graphs |

**4. Modern algorithmic frameworks.** Amplitude amplification and estimation, quantum signal processing and the quantum singular value transformation (a single framework that contains most known algorithms), block encodings, linear combination of unitaries.

**5. Quantum Shannon theory.** Holevo bound (n qubits carry at most n classical bits), quantum channels, fidelity and trace distance, quantum channel capacities, entanglement measures, quantum error-correction conditions (Knill–Laflamme).

```latex
F(\rho,\sigma) = \Big(\mathrm{Tr}\sqrt{\sqrt\rho\,\sigma\sqrt\rho}\Big)^2 \qquad S(\rho) = -\mathrm{Tr}(\rho\log\rho)
```

**6. Quantum error correction (theory).** The bit-flip and phase-flip codes, the Shor 9-qubit code, stabiliser formalism, CSS codes, the Steane code, the surface code, qLDPC codes, logical gates and transversality, magic-state distillation, the threshold theorem (below a physical error rate around 1%, adding qubits makes errors smaller).

**7. Complexity theory.** P, NP, BPP, BQP, QMA, #P, PostBQP; oracle separations; why random circuit sampling and boson sampling are hard classically; dequantisation (classical algorithms inspired by quantum ones).

**8. Cryptography, now and post-quantum.** RSA and elliptic curves (broken by Shor), symmetric crypto (weakened by Grover, fixed with longer keys), post-quantum standards from NIST (lattice-based ML-KEM and ML-DSA, hash-based SLH-DSA), quantum key distribution.

### Drills

- [ ] By hand, verify HZH = X and that CNOT·(H⊗I)|00⟩ = |Φ⁺⟩.
- [ ] Implement teleportation in Qiskit and verify the output state with a statevector.
- [ ] Implement Grover's search for one marked item in 8; show about 2 iterations is optimal.
- [ ] Implement the QFT on 4 qubits and check it against NumPy's FFT.
- [ ] Factor 15 with Shor's algorithm in a simulator.
- [ ] Run VQE for the H₂ molecule and plot the energy against bond length.
- [ ] Write the stabilisers of the 3-qubit bit-flip code and decode every single error.

### Build

**Your own quantum simulator.** Extend the Book I toolkit into a statevector simulator: apply any gate to any qubit with tensor reshaping, add measurement and noise channels, run every algorithm in the table on it, and benchmark it against Qiskit Aer up to 20+ qubits. Write it once in Python, then port the core to Rust.

## Book VI — Quantum computing engineering and experimental hardware

The theorist writes the circuit; the engineer makes 1,000 fragile qubits behave like one reliable machine. This book covers the full stack, from the dilution refrigerator to the compiler, plus the experimentalist's craft of measuring what you built.

### Core card

1. A good qubit needs five things (DiVincenzo): scalable, initialisable, long-lived, universal gates, readable.
2. Coherence times T₁ and T₂ set how long you have; gate time sets how much you can do in that window.
3. Two-qubit gate fidelity is the headline number; above 99.9% is the fault-tolerance target.
4. Logical qubits are built from many physical qubits by error correction.
5. Superconducting qubits are microwave circuits at about 10 millikelvin.
6. Trapped ions and neutral atoms are natural, identical qubits held by lasers.
7. Photonic qubits fly at room temperature; spin qubits ride on chip-making technology.
8. The control stack turns a circuit into timed microwave or laser pulses.
9. Compilation maps logical circuits onto real hardware connectivity and native gates.
10. Characterise before you trust: tomography, randomised benchmarking, cross-entropy benchmarking.

### Depth

**1. The hardware families.**

| Platform | Qubit is | Operating condition | Strengths | Hard problems |
| --- | --- | --- | --- | --- |
| Superconducting (transmon, fluxonium) | Anharmonic LC circuit with a Josephson junction | About 10 mK in a dilution refrigerator | Fast gates, chip fabrication | Wiring, crosstalk, short coherence |
| Trapped ions | Electronic levels of an ion | Ultra-high vacuum, lasers | Highest fidelities, all-to-all links | Slow gates, scaling traps |
| Neutral atoms | Atoms in optical tweezers, Rydberg gates | Vacuum, lasers | Thousands of qubits, reconfigurable | Atom loss, gate speed |
| Photonic | Photons in modes or time bins | Mostly room temperature | Networking, speed | Losses, probabilistic gates |
| Spin qubits | Electron or nuclear spin in silicon | About 1 K or below | Tiny, CMOS-compatible | Uniformity, control wiring |
| Topological | Non-abelian anyons, Majorana modes | Millikelvin, special materials | Built-in error protection | Still being demonstrated |
| NV centres | Defect spin in diamond | Room temperature possible | Sensing, networking nodes | Scaling |

**2. Superconducting circuits in depth.** Circuit quantisation, the Josephson junction as a nonlinear inductor, transmon Hamiltonian, charge noise and flux noise, readout via dispersive coupling to a resonator, Purcell filters, parametric amplifiers (JPA, TWPA), cross-resonance and tunable-coupler gates, leakage, two-level-system defects.

```latex
H_{\text{transmon}} = 4E_C(\hat n - n_g)^2 - E_J\cos\hat\varphi
```

**3. The experimental craft.** Cryogenics (dilution refrigerators, thermal anchoring, filtering), microwave engineering (S-parameters, impedance matching, vector network analysers), optics (lasers, AOMs and EOMs, optical tables, alignment), vacuum systems, nanofabrication (lithography, deposition, etching in a cleanroom), shielding, lab safety and good notebooks.

**4. The control stack.** Arbitrary waveform generators, FPGA and RFSoC controllers, IQ mixing, pulse shaping (Gaussian, DRAG to suppress leakage), optimal control (GRAPE, CRAB), calibration loops (Rabi, Ramsey, echo, AllXY), automatic recalibration, real-time feedback for mid-circuit measurement and error correction.

**5. Characterisation and benchmarking.** State and process tomography, gate-set tomography, randomised benchmarking, interleaved RB, cross-entropy benchmarking, quantum volume, error budgets, noise spectroscopy, crosstalk maps.

**6. Error correction in practice.** Surface-code layouts, syndrome extraction circuits, decoders (minimum-weight perfect matching, union-find, belief propagation, neural decoders), real-time decoding latency, lattice surgery for logical gates, magic-state factories, resource estimation (how many physical qubits per useful logical qubit, today hundreds to thousands).

**7. Software stack and compilation.** Intermediate representations (OpenQASM 3, QIR, MLIR dialects), transpilation (routing with SWAPs, gate decomposition, optimisation passes), pulse-level programming, error mitigation (zero-noise extrapolation, probabilistic error cancellation, readout correction, dynamical decoupling), hybrid runtimes that loop between CPU, GPU and QPU.

**8. Quantum networking and sensing.** Entanglement distribution, quantum repeaters and memories, the quantum internet; quantum sensors (atomic clocks, magnetometers, gravimeters, NV-centre microscopy), which are already practical today.

### Drills

- [ ] Compute the transmon energy levels numerically for E\_J/E\_C = 50 and find the anharmonicity.
- [ ] Simulate a Ramsey experiment with dephasing and extract T₂\* from the fit.
- [ ] Run randomised benchmarking in Qiskit Experiments and extract the error per Clifford.
- [ ] Transpile a 5-qubit circuit to a line-connected device and count the added SWAPs.
- [ ] Decode surface-code syndromes with PyMatching and plot the logical error rate versus physical error rate; find the threshold.
- [ ] Apply zero-noise extrapolation to a noisy expectation value with Mitiq.

### Build

**A virtual quantum lab.** Model one transmon coupled to a readout resonator in QuTiP or scqubits, design a DRAG pulse, simulate its fidelity with noise, then run the same calibration sequence (Rabi, Ramsey, echo) on real cloud hardware through IBM Quantum or Amazon Braket and compare your simulation with the machine.

## Book VII — Data science and statistics

Data science is the discipline of not fooling yourself. Quantum experiments, AI models and businesses all produce noisy numbers; this book is how you turn them into decisions with honest error bars.

### Core card

1. Ask the question first, then find the data, never the reverse.
2. Clean data beats clever models; most of the work is wrangling.
3. Every estimate needs an uncertainty.
4. Correlation is not causation; randomised experiments and causal graphs are how you get causation.
5. Bayesian: probability is belief, updated by evidence. Frequentist: probability is long-run frequency. Use both.
6. The bias–variance trade-off governs every model.
7. Hold out data you never touch until the end.
8. Beware p-hacking, leakage, Simpson's paradox and survivorship bias.
9. A good chart answers one question at a glance.
10. Reproducible pipelines or it didn't happen.

### Depth

**1. The workflow.** Frame the question → collect → clean → explore (EDA) → model → validate → communicate → deploy → monitor. Know CRISP-DM as the classic version.

**2. Data wrangling and storage.** Tidy data, joins, group-by, reshaping, missing values and imputation, outliers, time zones and dates, text and categorical encoding. SQL to an expert level (window functions, CTEs, query plans). Storage: relational databases (PostgreSQL), columnar formats (Parquet, Arrow), analytical engines (DuckDB, Spark), data lakes and warehouses, streaming (Kafka).

**3. Exploratory analysis and visualisation.** Summary statistics, distributions, correlations, dimensionality reduction (PCA, t-SNE, UMAP), the grammar of graphics, choosing the right chart, dashboards.

**4. Statistical inference.** Estimators (bias, variance, consistency), maximum likelihood, confidence intervals, hypothesis tests (t, χ², permutation), p-values and their limits, multiple-testing corrections (Bonferroni, false discovery rate), the bootstrap, power analysis and sample size.

```latex
\hat\theta_{\text{MLE}} = \arg\max_\theta \sum_i \log p(x_i\mid\theta) \qquad \mathrm{SE}(\bar x) = \frac{\sigma}{\sqrt n}
```

**5. Regression and classical modelling.** Linear and logistic regression, generalised linear models, regularisation (ridge, lasso), mixed and hierarchical models, survival analysis, splines and generalised additive models.

**6. Bayesian statistics.** Priors, likelihoods, posteriors, conjugacy, MCMC (Metropolis–Hastings, Hamiltonian Monte Carlo, NUTS), variational inference, hierarchical models, model comparison (WAIC, LOO), probabilistic programming in PyMC, Stan or NumPyro.

**7. Causal inference.** Potential outcomes, randomised controlled trials and A/B testing, directed acyclic graphs and do-calculus (Pearl), confounders and colliders, instrumental variables, difference-in-differences, regression discontinuity, propensity scores, synthetic control.

**8. Time series and signals.** Stationarity, autocorrelation, ARIMA, state-space models and Kalman filters, spectral analysis, forecasting with uncertainty. Signal processing: sampling theorem, filters, noise, lock-in detection (used on every quantum readout signal).

**9. Data from quantum systems.** Shot noise (binomial statistics of measurement counts), readout error mitigation, Bayesian and maximum-likelihood tomography, classical shadows (estimating many properties from few measurements), fitting decay curves for T₁ and T₂, Bayesian experiment design for calibration.

**10. Ethics and governance.** Privacy (differential privacy, anonymisation limits), fairness metrics, consent, data protection law, documenting datasets.

### Drills

- [ ] Write 10 SQL queries with window functions on a public dataset (running totals, ranks, moving averages).
- [ ] Bootstrap a 95% confidence interval for a median and compare it with the normal approximation.
- [ ] Show Simpson's paradox with real numbers (the Berkeley admissions or kidney-stone data).
- [ ] Fit a Bayesian hierarchical model in PyMC and check convergence with R-hat.
- [ ] Design an A/B test: compute the sample size for detecting a 2% lift with 80% power.
- [ ] Fit a T₁ decay curve to simulated qubit measurement counts, with error bars from shot noise.
- [ ] Draw a causal DAG for a question you care about and name every confounder.

### Build

**An end-to-end analysis, published.** Pick a real question with public data. Build the full pipeline in code: ingestion, cleaning, exploration, a frequentist and a Bayesian model, a causal argument, and a one-page report with three charts. Make it reproducible with one command.

## Book VIII — AI and machine learning

Machine learning is function fitting at enormous scale: choose a family of functions, define a loss, and descend its gradient. This book takes you from linear regression to foundation models, and then to AI that learns physics and AI that runs on quantum hardware.

### Core card

1. Learning = model + loss + optimiser + data.
2. Supervised learning predicts labels; unsupervised finds structure; reinforcement learning maximises reward.
3. Gradient descent: θ ← θ − η∇L(θ); backpropagation is the chain rule run backwards.
4. Generalisation, not training accuracy, is the goal; regularise and validate.
5. Neural networks stack linear maps and nonlinearities; depth builds features.
6. Inductive bias matters: convolutions for images, attention for sequences, graphs for molecules, symmetry for physics.
7. Transformers use attention: every token weighs every other token.
8. Scale (data, parameters, compute) gives predictable gains, described by scaling laws.
9. Generative models learn to sample: autoregressive, diffusion, VAEs, flows.
10. Physics-informed and quantum ML put the laws of nature inside the model.

```latex
\theta_{t+1} = \theta_t - \eta\,\nabla_\theta \mathcal{L}(\theta_t) \qquad \mathrm{Attention}(Q,K,V) = \mathrm{softmax}\!\Big(\frac{QK^{\top}}{\sqrt{d_k}}\Big)V
```

### Depth

**1. Classical machine learning.** Linear and logistic regression, k-nearest neighbours, decision trees, random forests, gradient boosting (XGBoost, LightGBM; still the best on most tables), support vector machines and kernels, clustering (k-means, Gaussian mixtures, DBSCAN), PCA. Cross-validation, metrics (accuracy, precision, recall, F1, ROC-AUC, calibration), feature engineering.

**2. Learning theory.** Bias–variance, VC dimension, PAC learning, double descent, the no-free-lunch theorem, kernel methods and their link to wide neural networks.

**3. Deep learning.** Perceptrons and multilayer networks, activations, initialisation, backpropagation and automatic differentiation, optimisers (SGD with momentum, Adam, AdamW), normalisation (batch, layer), dropout, residual connections, learning-rate schedules.

**4. Architectures.**

| Architecture | Built for | Key idea |
| --- | --- | --- |
| CNN | Images, grids | Shared local filters, translation symmetry |
| RNN, LSTM | Sequences (older) | Recurrent memory |
| Transformer | Language, almost everything | Self-attention, parallel over tokens |
| Graph neural network | Molecules, networks, materials | Message passing along edges |
| Equivariant networks | 3D physics and chemistry | Respect rotations and translations |
| Diffusion models | Images, molecules, proteins | Learn to reverse added noise |
| State-space models | Very long sequences | Linear recurrences, fast |
| Mixture of experts | Huge models | Route each token to a few sub-networks |

**5. Large language models and agents.** Tokenisation, pre-training on next-token prediction, scaling laws, fine-tuning, instruction tuning, reinforcement learning from human feedback, retrieval-augmented generation, embeddings and vector search, tool use, agents that plan and act, evaluation, interpretability (probing, features, circuits), alignment and safety.

**6. Reinforcement learning.** Markov decision processes, Bellman equations, Q-learning, policy gradients, actor–critic, PPO, model-based RL, self-play (AlphaZero). Used for quantum control and for discovering new algorithms.

```latex
Q(s,a) \leftarrow Q(s,a) + \alpha\big[r + \gamma\max_{a'}Q(s',a') - Q(s,a)\big]
```

**7. AI for science.** Physics-informed neural networks (the PDE in the loss), neural operators (learn whole solution maps), machine-learned interatomic potentials, protein structure prediction, symbolic regression (rediscovering equations from data), surrogate models for expensive simulations, AI-run autonomous laboratories.

**8. Quantum machine learning.** Data encoding (angle, amplitude), parameterised quantum circuits as models, quantum kernels, barren plateaus (why training can stall), neural-network quantum states, ML for quantum: neural decoders, calibration agents, learned pulse control, classical shadows plus ML. Be sceptical: most claimed quantum speed-ups for ML are unproven or dequantised.

**9. MLOps and production.** Experiment tracking, data and model versioning, training at scale (data, tensor and pipeline parallelism on GPUs), quantisation and distillation, serving, monitoring for drift, cost.

### Drills

- [ ] Implement a two-layer neural network with backpropagation in NumPy and train it on MNIST.
- [ ] Implement micrograd-style automatic differentiation in under 150 lines.
- [ ] Train a small transformer on character-level text and generate samples.
- [ ] Solve the 1D heat equation with a physics-informed neural network and compare with the exact solution.
- [ ] Train a variational quantum classifier in PennyLane on a toy dataset.
- [ ] Use Q-learning to find a sequence of pulses that flips a simulated qubit.
- [ ] Build a retrieval-augmented question answerer over this codex.

### Build

**A scientist's AI assistant.** Train or fine-tune a small model that reads your quantum simulation results, fits them, flags anomalies and proposes the next experiment, using retrieval over your own notes. Wrap it as an agent that can call your Book V simulator as a tool.

## Book IX — Software and systems engineering

Ideas that don't run don't exist. This book makes you the person who turns every other book into fast, correct, maintainable software that runs from a laptop to a supercomputer to a quantum cloud.

### Core card

1. Correct first, clear second, fast third.
2. Choose the data structure and the algorithm before you write code; Big-O decides what scales.
3. Version everything in Git; small commits, clear messages.
4. Untested code is broken code you haven't met yet.
5. Python to explore, Rust or C++ for speed, Julia for numerics, TypeScript for interfaces.
6. Memory hierarchy rules performance: cache, RAM, disk, network.
7. Parallelise: vectorise, then threads, then GPUs, then clusters.
8. Systems fail; design for retries, idempotence and observability.
9. Automate builds, tests and deployments (CI/CD).
10. Security and privacy are design properties, not add-ons.

### Depth

**1. Programming foundations.** Variables, types, control flow, functions, recursion, closures, object-oriented and functional styles, error handling, modules and packaging. Read code as much as you write it.

**2. Algorithms and data structures.** Arrays, linked lists, hash maps, heaps, trees (binary search, B-trees, tries), graphs (BFS, DFS, Dijkstra, A\*, minimum spanning trees, max flow), sorting, dynamic programming, greedy algorithms, divide and conquer, randomised algorithms, string algorithms.

**3. The language toolkit.**

| Language | Use it for | Master these parts |
| --- | --- | --- |
| Python | Science, data, ML, quantum SDKs, glue | NumPy, typing, packaging, profiling, asyncio |
| Rust | Fast, safe engines and kernels | Ownership, traits, Cargo, rayon, unsafe and FFI |
| C++ | HPC, existing physics codes | Templates, RAII, move semantics, CMake |
| Julia | High-performance numerics | Multiple dispatch, type stability |
| CUDA | GPU kernels | Threads, blocks, memory coalescing |
| SQL | Data | Joins, windows, indexes, query plans |
| TypeScript | Web interfaces, visualisations | Types, React, WebGL or WebGPU |
| Bash | Automation | Pipes, scripts, cron |

**4. Computer architecture and operating systems.** Binary and floating point (IEEE 754), CPUs, pipelines, caches, SIMD, GPUs and their memory model, processes and threads, scheduling, virtual memory, file systems, concurrency (locks, atomics, deadlocks, async).

**5. High-performance and scientific computing.** Profiling first, vectorisation, BLAS and LAPACK, sparse matrices, MPI and OpenMP, GPU computing (CUDA, cuQuantum, JAX), numerical stability, reproducible random numbers, checkpointing long runs.

**6. Software engineering practice.** Clean code, design patterns, architecture (layered, hexagonal, microservices, event-driven), testing (unit, property-based, integration, regression with golden data), code review, documentation, semantic versioning, open-source licensing.

**7. Distributed systems and cloud.** Networking (TCP/IP, HTTP, gRPC), the CAP theorem, consensus (Raft, Paxos), queues, caches, databases at scale, containers (Docker), orchestration (Kubernetes), infrastructure as code (Terraform), serverless, edge computing, cost control.

**8. Hybrid quantum–classical systems.** Calling QPUs through cloud APIs (IBM Quantum, Amazon Braket, Azure Quantum), job queues and batching, CUDA-Q for GPU–QPU workflows, running classical optimisers in tight loops with quantum circuits, simulation on GPU clusters.

**9. Security and reliability.** Threat modelling, authentication and authorisation, secrets management, encryption at rest and in transit, post-quantum migration, logging, metrics and tracing, incident response, chaos testing.

**10. Interfaces and visualisation.** Web front ends, real-time 3D (WebGL, WebGPU, game engines), scientific visualisation, accessible design. A simulation people can see is a simulation people can use.

### Drills

- [ ] Solve 50 algorithm problems across arrays, graphs and dynamic programming.
- [ ] Write the same matrix multiply in pure Python, NumPy, Rust and CUDA; benchmark all four.
- [ ] Add property-based tests (Hypothesis) to your Book V simulator: unitaries preserve norms.
- [ ] Containerise your simulator and deploy it as an API with a CI pipeline that runs the tests.
- [ ] Parallelise a Monte Carlo simulation with MPI across 4 processes.
- [ ] Profile a slow program, find the hot loop, and speed it up 10×.

### Build

**A production-grade simulation platform.** A Rust core (state-vector and tensor-network engines), Python bindings (PyO3), a web dashboard that visualises runs live, a job queue that can send circuits to real quantum hardware, full tests, CI/CD, documentation and a public release.

## Book X — The research scientist: method, ethics, communication

The other nine books give you power; this one gives that power direction and credibility. A scientist is someone whose claims survive other people trying to break them.

### Core card

1. Science is organised doubt: a claim is only as strong as the attempt to falsify it.
2. Pick problems that are important, tractable, and where you have an edge.
3. Read deeply in a narrow area and widely across many.
4. Write the hypothesis and the analysis plan before you see the data.
5. Reproducible means: same code, same data, same result, by someone else.
6. Simple models first; add complexity only when the data demands it.
7. Most progress comes from combining ideas from different fields.
8. If you can't explain it simply, you don't understand it yet.
9. Credit others generously and precisely.
10. Ask who could be harmed, and build safeguards in from the start.

### Depth

**1. The scientific method in practice.** Observation, question, hypothesis, prediction, experiment, analysis, revision. Popper (falsifiability), Kuhn (paradigms and revolutions), Lakatos (research programmes), Bayesian confirmation. Know the difference between exploratory and confirmatory work.

**2. Choosing and attacking problems.** Hamming's question (what are the most important problems in your field, and why aren't you working on them?), Fermi estimation, Polya's problem-solving heuristics (understand, plan, execute, look back), working backwards, solving a simpler version first, toy models, dimensional analysis, limiting cases and sanity checks.

**3. Reading the literature.** Three-pass reading (skim, understand, reconstruct), arXiv and preprint culture, reference managers (Zotero), keeping a research log, writing summaries in your own words, spotting weak papers.

**4. Experimental and computational rigour.** Controls, blinding, pre-registration, error budgets, systematic versus statistical errors, unit tests for science code, version-pinned environments, open data and open code, the replication crisis and what it taught.

**5. Writing and publishing.** Paper structure (abstract, introduction, methods, results, discussion), LaTeX, figures that carry the argument, peer review (giving and receiving), responding to referees, preprints, open access.

**6. Communication and teaching.** Talks (one idea per slide, a story with tension and resolution), posters, explaining to non-experts, writing for the public, teaching as a way of learning (the Feynman technique).

**7. Collaboration and leadership.** Working in interdisciplinary teams, mentoring, running a lab or a research group, project management for research, open-source community building.

**8. Funding and translation.** Grant writing (aims, significance, approach), industry partnerships, patents, start-ups and spin-outs, turning research into products and services.

**9. Ethics, safety and policy.** Research ethics and integrity, dual-use risks (quantum cryptanalysis, AI misuse), responsible disclosure, AI safety and alignment, export controls on quantum and AI technology, environmental cost of compute, equity in who benefits.

**10. Philosophy of physics and mind.** What a law of nature is, realism versus instrumentalism, the measurement problem, the nature of time, emergence, consciousness and computation. These questions matter when you build worlds.

### Drills

- [ ] Read one arXiv paper in quant-ph this week using the three-pass method; write a 200-word summary.
- [ ] Do five Fermi estimates (for example: how many qubits would simulate a caffeine molecule exactly?).
- [ ] Pre-register a small computational experiment: hypothesis, method, success criterion.
- [ ] Give a 5-minute talk on one book of this codex to a friend; ask them what they didn't follow.
- [ ] Referee a paper (or a friend's project write-up) with a structured report.
- [ ] Write a one-page risk and ethics assessment for one of your own projects.

### Build

**Your first paper.** Take the best result from any earlier Build, write it as a short paper in LaTeX with reproducible code, ask two people to review it, revise, and post it publicly (arXiv if you get an endorsement, otherwise GitHub plus a blog).

## Book XI — Fusion: workflows that use all nine facets at once

The persona is not nine specialists in one body; it is one mind that moves between facets inside a single problem without changing gear. These five workflows are the training ground for that. Each step is tagged with the book it draws on.

### Core card

1. Every real problem crosses at least four facets.
2. Start from the physics, translate to maths, express in code, check with data, explain as a scientist.
3. Use classical methods until they break; bring in quantum where they break.
4. AI accelerates every step, but the physics decides what is true.
5. Close the loop: simulation → experiment → data → model → better simulation.

### Workflow 1: Design a new molecule or material

1. Define the target property, such as a battery cathode's voltage or a drug's binding energy (X: research question).
2. Write the electronic-structure Hamiltonian in second quantisation (IV, I).
3. Screen thousands of candidates with DFT and a machine-learned potential (IV, VIII).
4. For the hardest, strongly correlated candidates, map the Hamiltonian to qubits (Jordan–Wigner) and run VQE or phase estimation (V, VI).
5. Mitigate errors and put error bars on the energies (VI, VII).
6. Train a generative model on the results to propose new candidates (VIII).
7. Ship the pipeline as reproducible software and publish the top candidates (IX, X).

### Workflow 2: Build and calibrate a quantum processor

1. Design the qubit circuit and simulate its spectrum (III, VI).
2. Fabricate, cool and wire the chip (VI experimental).
3. Run calibration sequences and fit the data with Bayesian methods (VII).
4. Hand calibration to a reinforcement-learning agent that tunes pulses on its own (VIII).
5. Benchmark, build the error budget, and plan the error-correction layout (V, VI).
6. Expose the device through a cloud API with a job queue (IX).

### Workflow 3: Simulate a piece of the universe

1. Choose the laws: classical gravity, fluids, quantum fields, or all three at different scales (II, IV).
2. Discretise them: lattices, particles, tensor networks (I, IV).
3. Write a high-performance multi-scale engine on GPUs (IX).
4. Replace expensive inner loops with neural surrogates and neural operators (VIII).
5. Offload the strongly quantum pieces to a QPU (V, VI).
6. Compare emergent statistics with observation and quantify uncertainty (VII).
7. Visualise it in real time so people can enter and explore it (IX).

### Workflow 4: Break and rebuild a cryptosystem

1. Estimate the qubits and run time Shor's algorithm would need against a given RSA key (V, VI).
2. Inventory every system that depends on that key (IX).
3. Migrate to post-quantum algorithms and test performance (V, IX).
4. Write the risk assessment and disclosure plan (X).

### Workflow 5: An autonomous discovery loop

1. An AI agent reads the literature and proposes a hypothesis (VIII, X).
2. It designs a simulation or experiment and runs it on classical or quantum hardware (V, VI, IX).
3. It analyses the results with honest statistics (VII).
4. It updates its world model and proposes the next experiment (VIII).
5. You, the scientist, decide which results are real and what they mean (X).

### Build

**One fusion project, end to end.** Run Workflow 1 on a small molecule (H₂, LiH or BeH₂): classical baseline, quantum VQE on a simulator and on real hardware, an ML surrogate, a reproducible repository and a short paper. When this works, you are the persona in miniature.

## Book XII — Beyond the frontier: the futuristic capabilities and the much more

You asked for the persona at the highest level ever imagined, so this book goes past what exists today. It is split into three horizons: what the frontier is building now, what follows if it succeeds, and what is speculation. The labels keep your imagination unlimited and your science honest.

### Core card

1. Horizon 1 (being built now): fault-tolerant quantum computers, AI scientists, quantum networks.
2. Horizon 2 (if Horizon 1 succeeds): designed matter, designed medicine, simulated worlds, a quantum internet.
3. Horizon 3 (speculative): new physics, digital minds, engineering spacetime itself.
4. The meta-skills (learning, synthesis, inventing fields) compound faster than any single skill.
5. The highest skill is asking a question no one has asked and building the tool to answer it.

### Horizon 1: being built now

| Capability | What the persona does with it |
| --- | --- |
| Fault-tolerant logical qubits | Runs long, exact algorithms: chemistry, materials, cryptanalysis |
| Quantum advantage in simulation | Answers questions about materials and molecules no classical computer can |
| AI research agents | Directs fleets of AI agents that read, code, simulate and propose |
| GPU–QPU supercomputers | Splits every problem across classical and quantum hardware automatically |
| Quantum sensors | Measures gravity, magnetism and time with record precision |
| Post-quantum security | Secures systems before large quantum computers arrive |

### Horizon 2: what follows if it works

- **Matter by design.** Room-temperature superconductors, ideal catalysts for fertiliser and carbon capture, better batteries, designed from the Schrödinger equation instead of trial and error.
- **Medicine by design.** Drugs and proteins designed atom by atom, with quantum-accurate binding energies and AI-generated candidates.
- **The quantum internet.** Entanglement distributed across continents: unbreakable communication, networked quantum computers, distributed sensors.
- **Universe-scale simulation.** Multi-scale digital twins from quantum fields to galaxies, explored in real time.
- **Self-driving science.** Closed loops in which AI designs, runs and interprets experiments; the human sets direction and judges meaning.
- **Artificial life and minds.** Systems that grow, adapt and learn open-endedly, studied with the tools of physics and information theory.

### Horizon 3: speculation, clearly labelled

These ideas are taken seriously by some researchers but have no confirmed path. Study them as open questions, not facts.

- **Quantum gravity, solved.** A tested theory of how spacetime emerges, possibly from entanglement; it could reveal new physics to engineer.
- **Spacetime engineering.** Warp metrics, traversable wormholes and exotic matter exist on paper in general relativity; whether nature allows them is unknown.
- **Quantum foundations decided.** Experiments that finally tell interpretations apart, or that probe whether consciousness plays any role in measurement.
- **Computation as the substrate of reality.** The simulation hypothesis, digital physics and "it from bit": the idea that information is more fundamental than matter.
- **Mind uploading and digital beings.** Whether a mind can run on another substrate, and what it would owe and be owed.
- **Reversible and physical-limit computing.** Computing near Landauer's limit (kT ln 2 joules per erased bit) and with reversible logic, approaching the thermodynamic floor of thought.

### The "much more": meta-skills that multiply everything

1. **Learning to learn.** Spaced repetition, retrieval practice, interleaving, deliberate practice at the edge of ability, and sleep. These are measured, reliable effects.
2. **Transfer and synthesis.** Look for the same mathematics in different fields: the Ising model is a neural network, a quantum optimiser and a model of opinions at once.
3. **Inventing fields.** New fields are born at intersections (quantum information came from physics plus computer science). Keep a list of intersections no one occupies.
4. **Partnering with AI.** Treat AI as a tireless collaborator: delegate search, drafts, code and checks; keep judgement, taste and responsibility for yourself.
5. **Taste.** The ability to tell a deep problem from a shallow one. It grows by studying the history of great discoveries and by attempting hard problems.
6. **Endurance.** The trait you already named in yourself: never giving up. Most frontier results take years of failed attempts first.

### Drills

- [ ] For each Horizon 1 capability, find one current paper or company working on it and write one line on its status.
- [ ] Pick one Horizon 3 idea and write the strongest argument for it and the strongest argument against it.
- [ ] Compute Landauer's limit at room temperature (about 2.9 × 10⁻²¹ J per bit) and compare it with a modern chip.
- [ ] List ten pairs of fields with no shared research yet; pick one to explore for a month.

### Build

**A frontier essay and prototype.** Choose one Horizon 2 or 3 idea, write a 2,000-word essay on what it would take, and build the smallest possible toy model of it in code.

## Book XIII — Applying the codex to your pursuits: the simulated universe and WSAI

This codex is aimed at the work you are already doing: the simulated universe (SU) with its cores, and WSAI as an artificial life form inside it. Each SU core maps onto specific books, so every chapter you master becomes a part you can build.

### Core card

1. The SU's Substrate is physics and computation: Books I, II, IV and IX.
2. Its Energy is conserved quantities and thermodynamics: Books II and IV.
3. Its Protocols are the laws and rules engine: Books I, V and IX.
4. Its Intelligence is learning entities: Books VIII and VII.
5. Its Realms are linked spaces with their own rules: Books IV, IX and XII.
6. Emergence comes from simple local rules, iterated at scale.
7. Entities that enter from outside need an interface: the game client and the Python server.
8. WSAI as artificial life needs metabolism, memory, adaptation and reproduction of patterns, not just prediction.

### SU cores mapped to the codex

| SU core | What it needs | Codex tools | First thing to build |
| --- | --- | --- | --- |
| Substrate | A space, a clock and update rules | Cellular automata, lattices, N-body and field solvers (II, IV), Rust engine (IX) | A 2D lattice world with a fixed tick and local update rules |
| Energy | Something conserved that entities must gather and spend | Conservation laws, Hamiltonians, thermodynamics and entropy (II, IV) | An energy field that diffuses, with a conserved total you log every tick |
| Protocols | Laws every entity obeys, and rules for change | Symmetry and Noether (I, II), formal state machines, consensus and signed logs (IX) | A rules engine that validates every action against the laws |
| Intelligence | Entities that perceive, learn and act | Reinforcement learning, evolution strategies, neural networks, Bayesian belief (VII, VIII) | Agents that learn to find energy, with a learning curve you can plot |
| Realms | Separate spaces with different laws, and passages between them | Multiple rule sets, portals as state transfers, information conservation across boundaries (IV, IX) | Two linked worlds with different physics and a doorway |
| Emergence | New structure no one programmed | Statistical mechanics, phase transitions, complexity measures (II, IV, VII) | Measures that detect when structure appears (entropy, clustering, mutual information) |

### Making emergence happen and measurable

- Start with the simplest rules that can surprise you: Conway's Game of Life, Lenia (continuous cellular automata), particle-life systems, artificial chemistries.
- Add open-endedness: environments that change, resources that run out, entities that can copy and vary their own rules (evolution).
- Measure, don't guess: track entropy, mutual information between entities and environment, number of distinct stable patterns, and the diversity of strategies over time (VII).
- Use the physics of phase transitions (II, IV) to find the parameter regions on the edge between order and chaos, where complex behaviour tends to appear.

### WSAI as artificial life

- **Body and metabolism.** Each WSAI entity has an internal energy budget it must maintain by acting in the SU (Energy core).
- **Memory and learning.** Short-term state, long-term learned weights, and an episodic log of what happened (VIII, IX).
- **Sources and grading.** Your stated design gives WSAI a primary source and graded secondary sources; retrieval with source weights and provenance (VIII, IX) is the engineering pattern for that.
- **Blockchain-registered training data.** Your plan to audit, approve, sign and register each block of training data maps onto Merkle trees, digital signatures and append-only logs (IX); use post-quantum signature schemes from Book V so the registry stays secure.
- **Kernel in Rust.** Books I, V and IX give the numerics, simulation core and engineering discipline for the SU\_WSAI kernel.

### Entering the SU from outside

- The browser game client renders the world (WebGL or WebGPU) and sends player actions; the Python server runs or relays the simulation (IX).
- Treat players and external AIs as entities under the same Protocols as native ones, so everything that enters obeys the same laws.
- Keep the simulation authoritative on the server, with deterministic ticks, so every client sees one consistent world.

### Build

**SU seed v0.** A Rust lattice world with a conserved energy field, a rules engine, 100 learning agents, two linked realms, an emergence dashboard, and a browser client connected to a Python server. Each later book you master adds one upgrade: quantum effects (III to V), better minds (VIII), realistic physics (II, IV) and scale (IX).

## The ascension roadmap

You climb seven levels, and each level opens only when you ship its gate build. Studying alone never moves you up; shipping does.

&#91;embedded content: ascension roadmap · 7 levels, 7 gates\]

Each gate is the Build at the end of the books in that row. Tick it in that book when it runs and is on GitHub. After Level 6 there is no ceiling: every new idea from Book XII becomes the next gate you set yourself.

## The vault: master formula sheet and memory cards

This is the one place to come back to. The formula sheet holds the 26 equations the persona knows cold; the card deck below it can be copied straight into Anki (File → Import, comma-separated, first column front, second column back).

### Master formula sheet

**Mathematics**

```latex
A\mathbf v = \lambda\mathbf v \quad A = U\Sigma V^{\dagger} \quad e^{i\theta} = \cos\theta + i\sin\theta \quad P(H\mid D) = \frac{P(D\mid H)P(H)}{P(D)} \quad H = -\sum p\log p
```

**Classical physics**

```latex
\mathbf F = m\mathbf a \quad \frac{d}{dt}\frac{\partial L}{\partial\dot q} = \frac{\partial L}{\partial q} \quad \dot q = \frac{\partial H}{\partial p},\; \dot p = -\frac{\partial H}{\partial q} \quad Z = \sum_i e^{-E_i/k_BT} \quad E^2 = (pc)^2 + (mc^2)^2
```

**Quantum mechanics**

```latex
i\hbar\,\partial_t\lvert\psi\rangle = H\lvert\psi\rangle \quad P(a) = \lvert\langle a\vert\psi\rangle\rvert^2 \quad [x,p] = i\hbar \quad \Delta x\,\Delta p \ge \frac{\hbar}{2} \quad E_n = \hbar\omega\big(n + \tfrac12\big)
```

**Advanced quantum and noise**

```latex
\dot\rho = -\tfrac{i}{\hbar}[H,\rho] + \sum_k\gamma_k\big(L_k\rho L_k^{\dagger} - \tfrac12\{L_k^{\dagger}L_k,\rho\}\big) \quad S(\rho) = -\mathrm{Tr}\,\rho\log\rho \quad H_{\text{tr}} = 4E_C(n-n_g)^2 - E_J\cos\varphi
```

**Quantum computing**

```latex
H = \tfrac{1}{\sqrt2}\begin{pmatrix}1&1\\1&-1\end{pmatrix} \quad \lvert\Phi^+\rangle = \tfrac{1}{\sqrt2}(\lvert00\rangle + \lvert11\rangle) \quad \text{Grover iterations} \approx \tfrac{\pi}{4}\sqrt N \quad \text{QFT}: \lvert j\rangle \mapsto \tfrac{1}{\sqrt N}\sum_k e^{2\pi i jk/N}\lvert k\rangle
```

**Data and AI**

```latex
\theta \leftarrow \theta - \eta\nabla\mathcal L \quad \mathrm{softmax}\!\Big(\tfrac{QK^{\top}}{\sqrt{d_k}}\Big)V \quad D_{KL}(P\Vert Q) = \sum P\log\tfrac{P}{Q} \quad \mathrm{SE} = \tfrac{\sigma}{\sqrt n}
```

### Memory cards (copy into Anki)

```csv
front,back
What is a quantum state?,A unit vector in a complex Hilbert space
What are the possible results of measuring an observable?,The eigenvalues of its Hermitian operator
Born rule,P(a) = |<a|psi>|^2
Schrodinger equation,i hbar d|psi>/dt = H|psi>
Why are quantum gates unitary?,They must preserve total probability (vector length) and be reversible
Canonical commutator,[x p] = i hbar
Heisenberg uncertainty,dx dp >= hbar/2
Harmonic oscillator energies,E_n = hbar omega (n + 1/2)
Hydrogen energy levels,E_n = -13.6 eV / n^2
What is a Bell state |Phi+>?,(|00> + |11>)/sqrt(2)
No-cloning theorem,No unitary can copy an unknown quantum state
What does the Bloch sphere represent?,Every pure single-qubit state as a point on a sphere
Pauli X matrix,[[0 1] [1 0]] - the quantum NOT gate
Hadamard gate,(1/sqrt2)[[1 1] [1 -1]] - makes equal superpositions
A universal gate set,H S T and CNOT
Gottesman-Knill theorem,Clifford circuits can be simulated efficiently on a classical computer
Shor's algorithm does what?,Factors integers in polynomial time using period finding
Grover speed-up,Quadratic: about (pi/4)sqrt(N) queries instead of N
VQE is based on which principle?,The variational principle: <psi|H|psi> >= ground energy
What are T1 and T2?,T1 = energy relaxation time; T2 = dephasing (coherence) time
Threshold theorem,Below a physical error rate (about 1% for the surface code) more qubits lower the logical error
What is a transmon?,A superconducting qubit: an LC circuit made anharmonic by a Josephson junction
DiVincenzo criteria (short),Scalable qubits; initialisation; long coherence; universal gates; measurement
Lindblad equation models what?,Evolution of an open quantum system with noise
Von Neumann entropy,S = -Tr(rho log rho)
Noether's theorem,Every continuous symmetry gives a conserved quantity
Principle of stationary action,Nature follows paths where the action S = integral of (T - V) dt is stationary
Partition function,Z = sum over states of exp(-E/kT)
Boltzmann entropy,S = k ln(Omega)
Mass-energy relation,E^2 = (pc)^2 + (mc^2)^2; at rest E = mc^2
SVD,A = U Sigma V-dagger; backbone of PCA and tensor networks
Tensor product dimension,dim(A tensor B) = dim A x dim B; n qubits = 2^n
Bayes rule,P(H|D) = P(D|H) P(H) / P(D)
Shannon entropy,H = -sum p log p
KL divergence,sum P log(P/Q); how different two distributions are
Central limit theorem,Averages of many independent samples become Gaussian
Standard error of the mean,sigma / sqrt(n)
Correlation vs causation,Correlation alone can't show cause; use experiments or causal graphs
Simpson's paradox,A trend in every group reverses when groups are combined
Gradient descent update,theta <- theta - eta * grad L
Backpropagation is,The chain rule applied backwards through a network
Attention formula,softmax(Q K^T / sqrt(d_k)) V
Bias-variance trade-off,Simple models underfit (bias); complex models overfit (variance)
Physics-informed neural network,A network whose loss includes the residual of a physical equation
Barren plateau,Vanishing gradients that stall training of parameterised quantum circuits
Big-O of FFT,O(n log n)
CAP theorem,A distributed system can't guarantee consistency availability and partition tolerance at once
Post-quantum standards,ML-KEM (encryption) ML-DSA and SLH-DSA (signatures)
Landauer limit,Erasing one bit costs at least kT ln 2 of energy
Falsifiability,A scientific claim must risk being proven wrong
```

## The canon: books, courses and tools to go deeper

One starter and one deep text per book is enough; more would recreate the overload this codex exists to prevent. These are long-standing standard works listed from general knowledge, not looked up today, so check for the latest editions.

| Book | Start here | Go deep | Tools to install |
| --- | --- | --- | --- |
| I Mathematics | 3Blue1Brown, *Essence of Linear Algebra* and *Essence of Calculus* (videos) | Boas, *Mathematical Methods in the Physical Sciences*; Axler, *Linear Algebra Done Right* | Python, NumPy, SymPy, Jupyter |
| II Classical physics | *The Feynman Lectures on Physics*, Vol. I and II (free online) | Taylor, *Classical Mechanics*; Griffiths, *Introduction to Electrodynamics*; Schroeder, *Thermal Physics* | SciPy, matplotlib |
| III Quantum mechanics | Susskind, *Quantum Mechanics: The Theoretical Minimum* | Griffiths, *Introduction to Quantum Mechanics*; Sakurai, *Modern Quantum Mechanics* | QuTiP |
| IV Advanced quantum | Zee, *Quantum Field Theory in a Nutshell* | Peskin and Schroeder, *An Introduction to QFT*; Ashcroft and Mermin, *Solid State Physics*; Breuer and Petruccione, *The Theory of Open Quantum Systems* | ITensor or TeNPy, NetKet, PySCF |
| V Quantum information | Qiskit textbook and IBM Quantum Learning (free) | Nielsen and Chuang, *Quantum Computation and Quantum Information*; Preskill's lecture notes (Caltech, free) | Qiskit, Cirq, PennyLane, Stim |
| VI Quantum hardware | Krantz et al., *A Quantum Engineer's Guide to Superconducting Qubits* (review paper) | Girvin, Les Houches lectures on circuit QED; Fowler et al., surface-code review | scqubits, Qiskit Experiments, PyMatching, Mitiq |
| VII Data science | Wickham, *R for Data Science*, or McKinney, *Python for Data Analysis* | Gelman et al., *Bayesian Data Analysis*; McElreath, *Statistical Rethinking*; Pearl, *Causality* | pandas, Polars, DuckDB, PyMC |
| VIII AI and ML | Karpathy, *Neural Networks: Zero to Hero* (videos) | Goodfellow et al., *Deep Learning*; Murphy, *Probabilistic Machine Learning*; Sutton and Barto, *Reinforcement Learning* | PyTorch, JAX, Hugging Face |
| IX Software | *The Rust Programming Language* (free); Harvard CS50 (free) | Cormen et al., *Introduction to Algorithms*; Kleppmann, *Designing Data-Intensive Applications* | Git, Rust, Docker, CUDA toolkit |
| X Scientist | Hamming, *The Art of Doing Science and Engineering* | Polya, *How to Solve It*; Kuhn, *The Structure of Scientific Revolutions* | Zotero, LaTeX (Overleaf) |
| XII Frontier | Preskill, "Quantum Computing in the NISQ era and beyond" (paper) | Susskind and Lindesay, *An Introduction to Black Holes, Information and the String Theory Revolution* | arXiv alerts for quant-ph and hep-th |

**Free full courses worth knowing:** MIT OpenCourseWare 8.04 to 8.06 (quantum physics), 18.06 (linear algebra, Gilbert Strang), Stanford CS229 (machine learning) and CS231n (deep learning), and the Qiskit Global Summer School recordings.
