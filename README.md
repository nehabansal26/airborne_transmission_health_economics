# Integrating Infection Risk Modelling and Health Economics for Indoor Infection Control

This repository contains the simulation code for **VIRIS-3D-L** coupled with a health economic modelling framework, as presented in:

> **Integrating infection risk modelling and health economics for indoor infection control: Application to mask use in care homes**  
> Neha Bansal, Brendan Collins, Katerina Kaouri, Thomas E. Woolley  
> *Cardiff University, University of Liverpool, Public Health Wales, Bangor University*  
> Correspondence: Neha Bansal (`bansaln3@cardiff.ac.uk`)

---

## Overview

Public health and social measures (PHSMs) reduce airborne transmission but impose socioeconomic costs. This unified framework links:

1. **Spatially resolved airborne transmission modelling (`VIRIS-3D-L`):** Combines architectural layout (via **TopologicPy**), 3D finite-element meshing (**Gmsh**), occupant movement, and a reaction-diffusion PDE solver (**FEniCS / DOLFINx**) with local surface deposition to estimate individual-level spatiotemporal aerosol concentrations and infection risk (via an extended Wells-Riley ansatz).
2. **Health economic modelling:** Maps predicted resident infections to downstream disease severity levels (mild infection, hospitalisation, ICU admission, death), NHS healthcare costs, and Quality adjusted life year (QALY) losses to compute **Net Monetary Benefit (NMB)** and perform probabilistic sensitivity analysis (PSA).

---

## Case Study: UK Care Home

The included simulation pipeline models a single-storey UK care home ($38.7\text{ m} \times 32.9\text{ m} \times 3\text{ m}$ bounding domain; $\sim 33\text{ m} \times 40\text{ m} \times 3\text{ m}$ layout) over a **14-hour day (7:00 AM – 9:00 PM)**:

* **Layout:** 18 en-suite bedrooms (8 double, 10 single), dining room, 2 lounges, reception, staff room, storeroom, nurse office, 2 accessible washrooms, and kitchen.
* **Occupants (51 total):**
  * 26 residents (7 requiring walking assistance, 2 room-bound, 17 requiring no assistance)
  * 12 staff (5 morning care staff, 3 continuing into the evening, 2 night care staff, 2 nurses, 2 cleaning staff, 1 kitchen staff)
  * 13 visitors (1-hour visits between 10:00 AM and 4:00 PM, excluding lunchtime)
* **Interventions (Mask Use):**
  * **No mask baseline** ($\eta = 0$)
  * **Basic 3-ply masks** ($\eta \in [0.3, 0.5)$)
  * **Surgical masks** ($\eta \in [0.5, 0.8]$)
  * **N95 respirators** ($\eta \in [0.9, 1.0]$)
  * Residents wear masks intermittently ($\sim 4$ hours during activities and in corridors); staff and visitors wear masks continuously.
  * Optional **mask compliance factor** sampled from Beta distributions (`use_compliance = True/False`).

---

## Pipeline Structure

The simulation runs in six steps (the first five only need to be run once if the layout and schedules do not change):

| Step | Module | Description |
| :--- | :--- | :--- |
| 1 | `carehome_architecture.py` | Generates care home topology and 3D geometry via TopologicPy (`carehome_archi()`). |
| 2 | `mesh_generation.py` | Generates a 0.2 m tetrahedral 3D mesh via Gmsh (`create_mesh()`). |
| 3 | `schedule_creation.py` | Creates daily occupant schedules and shift assignments (`create_schedule()`). |
| 4 | `occupant_schedule.py` | Maps schedules to indoor location coordinates (`occupant_schedules()`). |
| 5 | `agent_trajectory.py` | Computes agent trajectories from the navigation graph (`agent_traj()`). |
| 6 | `virus_conc_and_inf_risk.py` | Solves the reaction-diffusion PDE and computes individual infection risks (`occupant_inf_risk(param)`). |

---

## Installation & Dependencies

Ensure you have Python 3.9+ and the following core packages installed:

* `topologicpy`
* `gmsh`
* `fenics-dolfinx` (FEniCS)
* `numpy`
* `seaborn`
* `tqdm` (for parallel execution progress bar)

---

## Usage

Run the main simulation driver script (which runs Steps 1–5 once and parallelizes Step 6 across all 51 initial infectious agents and mask efficiencies $\eta \in [0.0, 1.0]$ in increments of $0.1$):

```bash
python airborne_inf_risk_VIRIS_3D_L.py
```

Then run "infection_risk_health_economics_model.ipynb" for health economics analysis and for generating manuscript plots.
### Key Configuration Parameters

Parameters are passed via the `param` dictionary:

* **Domain & Time:** `L = 38.7`, `W = 32.9`, `H = 3`, `start_time = 7 * 3600`, `end_time = 21 * 3600`, `time_step = 60`
* **Airborne Transmission (SARS-CoV-2):**
  * Viral deactivation rate $\beta = 1.7 \times 10^{-4}\text{ s}^{-1}$
  * Surface deposition rate $\gamma$ (`sigma_`) $= 1.1 \times 10^{-4}\text{ s}^{-1}$
  * Air change rate $\lambda = 3.3 \times 10^{-5}\text{ s}^{-1}$
  * Global removal $k = \beta + \gamma + \lambda$
  * Boundary deposition ratio $r_d = 1.1 \times 10^{-4}\text{ m}^{-1}$
  * Turbulent eddy diffusivity $D = 0.0001\text{ m}^2\text{s}^{-1}$
  * Fraction of virus-laden aerosols $\mu = 0.065$
  * Gaussian source/sink width $\sigma = 0.2\text{ m}$
* **Intervention Control:** `eta` (mask efficiency), `selected_inf_resident_ls` (initial infectious occupant ID), `use_compliance` (`True`/`False`)
* **Parallelization:** Set `max_workers` manually in the main script according to available CPU cores and RAM. Existing output files in `compliance_{use_compliance}/` are automatically skipped to support resuming interrupted runs.

---

## Key Parameters Summary

### Health Economic Parameters (Table 2, Supplementary Material)

| Severity Level | Proportion of Cases | QALY Loss | NHS Cost (£) |
| :--- | :---: | :---: | :---: |
| Low severity / infected (7 days) | 1.0000 | 0.00167 | 0 |
| Hospital admission (15 days) | 0.1050 | 0.031 | 6,531 |
| ICU admission (9 days) | 0.00735 | 0.03457 | 40,687 |
| Death | 0.1075 | 1.34 | 232 |

### Mask Costs (Table 3, Supplementary Material)

| Mask Type | Efficiency ($\eta$) | Min Cost (£/mask) | Max Cost (£/mask) |
| :--- | :---: | :---: | :---: |
| Basic 3-ply | 0.3 – 0.5 | 0.36 | 0.78 |
| Surgical | 0.5 – 0.8 | 0.60 | 3.30 |
| N95 respirator | 0.9 – 1.0 | 5.10 | 14.40 |

---

## Funding & Acknowledgements

We thank **Dr Eleanor Johnson** (Head of Research, Social Care Wales, UK) for guidance on the care home layout and occupant schedules.

This work is supported by:
* Natural Environment Research Council (NERC), Biotechnology and Biological Sciences Research Council (BBSRC), and Medical Research Council (MRC) — OneZoo CDT (`NE/X016714/1`)
* Science and Technology Facilities Council (Cardiff University Impact Acceleration Account)
* NIHR HPRU EZI 3

---

## Citation

If you use this code or framework in your research, please cite:

* Bansal N, Collins B, Kaouri K, Woolley TE. *Integrating infection risk modelling and health economics for indoor infection control: Application to mask use in care homes*.
* Bansal N, Kaouri K, Woolley TE. *Extending indoor airborne infection risk modelling to 3D, with local surface deposition*. arXiv:2611.13372 (2026).
* Xue Y, Jabi W, Woolley TE, Kaouri K. *VIRIS: Simulating indoor airborne transmission combining architectural design and people movement*. Scientific Reports 14, 28220 (2024).