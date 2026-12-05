# Wave Modes, Coaxial Birkeland Currents, and Z-Pinch Collapse in a Three-Dimensional Continuum Lattice (Paper 5)

<!-- research-program-navigation -->
**Research program:** [Roadmap](https://github.com/Bel-Rick-Research/Research-Roadmap) | [Physics](https://github.com/Bel-Rick-Research/Physics) | Continuum physics series (provisional name), Paper 5  
**Previous:** [Paper 4](https://github.com/Bel-Rick-Research/unified-aetheric-spectroscopy) | **Next:** Not yet specified
<!-- /research-program-navigation -->

## Research Overview & Verification Suite

This repository module contains the complete manuscript, mathematical derivations, verification test suite, numerical solvers, benchmark tables, and build pipeline for Paper 5 of the continuum electrodynamics research program.

It extends the 3D dielectric lattice mechanics established in Paper 4 (*Unified Aetheric Spectroscopy*) from micro-scale atomic standing waves into macro-scale circuit electrodynamics, astrophysical plasma filaments, coaxial Birkeland currents, and catastrophic Z-pinch stellar formation.

---

## Quick Verification & Reproduction

To verify all numerical benchmarks, unit tests, and SHA-256 file manifests in a single pass:

```bash
cd research/wave-modes-coaxial-birkeland-zpinch
python3 scripts/run_all.py
sha256sum --check MANIFEST.sha256
```

### Dependencies
- **Python:** 3.10+ (NumPy, SciPy)
- **PDF Compilation:** `markdown-it-py`, Brave browser Flatpak (`com.brave.Browser`), network connection for KaTeX CDN.
- **Pre-compiled PDF:** `paper/WAVE-MODES-COAXIAL-BIRKELAND-ZPINCH.pdf` is pre-compiled and can be inspected directly without dependencies.

---

## Directory Structure

```
research/wave-modes-coaxial-birkeland-zpinch/
├── README.md                                    # This document
├── TICKETS.md                                   # Active boundary ledger (TICKET-01 to TICKET-05)
├── MANIFEST.sha256                              # Cryptographic SHA-256 hash manifest of all artifacts
├── paper/
│   ├── WAVE-MODES-COAXIAL-BIRKELAND-ZPINCH.md  # Complete publication manuscript with KaTeX math
│   ├── WAVE-MODES-COAXIAL-BIRKELAND-ZPINCH.pdf # 13-page publication-grade PDF
│   └── generate_pdf.py                          # CommonMark + KaTeX + Brave headless compilation script
├── scripts/
│   ├── wave_modes_solver.py                     # Solves the 6 fundamental continuum wave and strain modes
│   ├── poynting_riverbanks_solver.py            # Computes external Poynting flux vs internal drift velocity
│   ├── birkeland_coaxial_solver.py              # Taylor state force-free Bessel solver & 21-order cosmic ladder
│   ├── zpinch_collapse_solver.py                # Dynamic Z-pinch Bennett/Poynting collapse threshold solver
│   ├── test_wave_modes.py                       # Unit tests + AST anti-smuggling guard
│   ├── test_poynting_riverbanks.py              # Unit tests + AST anti-smuggling guard
│   ├── test_birkeland_coaxial.py                # Unit tests + AST anti-smuggling guard
│   ├── test_zpinch_collapse.py                  # Unit tests + AST anti-smuggling guard
│   ├── generate_manifest.py                     # Generates and validates SHA-256 manifest
│   └── run_all.py                               # Master test and solver runner
└── results/
    ├── wave_modes_benchmark.csv                 # Modes 1-6 constitutive relations, speeds, and impedances
    ├── poynting_riverbanks_benchmark.csv        # Circuit power flow, tilt angles, and drift velocity ratios
    ├── birkeland_coaxial_benchmark.csv          # Coaxial Bessel zeros and astrophysical current hierarchy
    └── zpinch_collapse_benchmark.csv            # Static balance and dynamic runaway collapse curves
```

---

## Core Continuum Mechanics & Derivation Pillars

1. **Six Fundamental Continuum Lattice Modes:**
   - **Mode 1 (Static Volumetric Strain):** $\nabla \cdot \mathbf{E} = -\rho_{\text{strain}} / \varepsilon_A$, localized compression ($-$) to rarefaction ($+$) pressure gradient.
   - **Mode 2 (Dynamic Longitudinal Compression):** $-\nabla \cdot \mathbf{A} = \frac{1}{c_A^2}\partial_t \phi$, unattenuated push–pull wave along propagation axis ($\mathbf{k} \parallel \delta\mathbf{A}$).
   - **Mode 3 (Steady Bulk Pressure Flow / Gravity):** $-\nabla P_{\text{grav}} = \rho_A \mathbf{g}$, hydrostatic medium gradient entraining all localized standing waves with invariant impedance $Z_A \equiv Z_0 \approx 376.73\ \Omega$.
   - **Mode 4 (Static Lattice Torsion):** $\mathbf{B} = \nabla \times \mathbf{A}$, solenoidal constraint $\nabla \cdot \mathbf{B} = 0$, rotational vortex loops.
   - **Mode 5 (Dynamic Transverse Shear Wave):** $\nabla \times \mathbf{B} = \mu_A \mathbf{J}_{\text{flow}} + \mu_A \varepsilon_A \partial_t \mathbf{E}$, transverse electromagnetic radiation propagating at $c_A = 1/\sqrt{\mu_A \varepsilon_A}$.
   - **Mode 6 (Dynamic Helical Twist):** $\nabla \times \mathbf{B} = \alpha \mathbf{B}$, force-free Taylor state current columns and cosmic Birkeland filaments.

2. **The "Riverbank" Principle (Poynting Flow Outside Wires):**
   - Electric power does not travel inside metal conductors as moving electron kinetic energy. Conduction electrons drift at sluggish velocities ($v_d \sim 10^{-4}\text{ m/s}$) due to tiny surface potential tilts ($\theta_{\text{tilt}} < 10^{-6}\text{ rad}$).
   - $100\%$ of useful energy is transported externally through the dielectric medium surrounding the wire via Poynting flux:
     $$\mathbf{S} = \frac{1}{\mu_A}(\mathbf{E} \times \mathbf{B})$$
   - The metallic wire acts merely as a dissipative boundary guide ("riverbank") that steers the wave energy in the surrounding space.

3. **Force-Free Bessel Equilibrium (Taylor State):**
   - In unbounded space, current filaments self-confine through minimum-energy Taylor relaxation: $\nabla \times \mathbf{B} = \alpha \mathbf{B}$.
   - Exact solutions in cylindrical coordinates:
     $$B_z(r) = B_0 J_0(\alpha r), \quad B_\theta(r) = B_0 J_1(\alpha r)$$
   - At the first Bessel zero ($\alpha r_1 \approx 2.40483$), the axial field $B_z$ and axial current $J_z$ reverse sign, generating a counter-rotating coaxial return sheath that confines the central discharge without solid physical boundaries.
   - Scale-invariant across 21 orders of magnitude from laboratory sparks ($10^{-3}\text{ m}$) to galactic filaments ($10^{18}\text{ m}$).

4. **Dynamic Z-Pinch Runaway Collapse:**
   - When axial potential surges, the Poynting vector tilts radially inward:
     $$\mathbf{S}_r = \frac{1}{\mu_A}(\mathbf{E}_z \times \mathbf{B}_\theta) = -S_r \hat{\mathbf{r}}$$
   - Magnetic pinch pressure ($P_{\text{pinch}} = \frac{B_\theta^2}{2\mu_A} \propto \frac{1}{r^2}$) outpaces thermal/hydrodynamic outward restoration ($P_{\text{kinetic}} \propto \frac{1}{r^{4/3}\text{ to }1/r^{5/3}}$).
   - This creates catastrophic non-linear compression along the filament axis, producing dense plasmoid nodes ("beads on a string") that form stars, Herbig-Haro objects, and galactic cores without requiring hypothetical "dark matter" halos.

---

## Epistemic Integrity & Anti-Smuggling Rules

In accordance with repository operating laws:
- **Zero Smuggled Quantum Constants:** Planck's constant ($h$, $\hbar$), QM wavefunctions, and empirical decimal curve-fits are barred.
- **AST Automated Verification:** All numerical scripts must pass AST parsing guards preventing forbidden symbols and imports.
- **Boundary Ledger (`TICKETS.md`):** Open theoretical questions (dielectric breakdown thresholds, non-linear Bessel saturation, radiation back-reaction) are formally documented as boundary limits.
