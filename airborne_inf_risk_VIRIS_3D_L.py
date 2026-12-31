import os
import pickle
import itertools
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np
from tqdm import tqdm

from carehome_architecture import *
from mesh_generation import *
from schedule_creation import *
from occupant_schedule import *
from agent_trajectory import *
from virus_conc_and_inf_risk import *


def run_single_simulation(base_param, init_inf, eta):
    # Copy the dict so each process has its own isolated parameters
    p = base_param.copy()
    eta_rounded = np.round(eta, 1)
    p['eta'] = eta
    p['selected_inf_resident_ls'] = [init_inf]
    p['file_ext'] = f"{init_inf}_{eta_rounded}"

    occupant_inf_risk(p)
    return p['file_ext']


if __name__ == '__main__':
    # --- Manual Configuration ---
    max_workers = 10  # Set this manually to the number of parallel processes you want
    # ----------------------------

    ## run only once if there are no changes in the care home layout and occupant schedules
    # Step 1: Topology generation
    carehome_archi()

    # Step 2: Mesh generation
    create_mesh()

    # Step 3: Schedule creation
    create_schedule()

    # Step 4: Occupant schedules with location coordinates
    occupant_schedules()

    # Step 5: Occupant trajectory generation
    agent_traj()

    ## run for change in initial infectious source and mask efficiency
    ## parameters that do not change
    param = {
        'L': 38.7,
        'W': 32.9,
        'H': 3,
        'start_time': 7 * 3600,
        'end_time': 21 * 3600,
        'time_step': 60,
        'beta': 1.7e-4,
        'sigma_': 1.1e-4,
        'lambda_': 3.3e-5,
        'r_d': 1.1e-4,
        'D': 0.0001,
        'rm_ht': 3,
        'gdim': 3,
        'mu': 0.065,
        'sigma': 0.2,
        'use_compliance': False,
    }

    # Add derived parameter to the dict
    param['k'] = param['beta'] + param['sigma_'] + param['lambda_']
    param['folder_name'] = f"compliance_{param['use_compliance']}"

    # Create output folder once before spawning workers
    os.makedirs(param['folder_name'], exist_ok=True)

    INF_AGENTS = [
        'AR0', 'AR1', 'AR2', 'AR3', 'AR4', 'AR5', 'AR6', 'CS1', 'CS2',
        'ENS1', 'KS1', 'MNS1', 'MS0', 'MS1', 'MS2', 'MS3', 'MS4', 'NAR0',
        'NAR1', 'NAR10', 'NAR11', 'NAR12', 'NAR13', 'NAR14', 'NAR15',
        'NAR16', 'NAR2', 'NAR3', 'NAR4', 'NAR5', 'NAR6', 'NAR7', 'NAR8',
        'NAR9', 'NS0', 'NS1', 'RBR0', 'RBR1', 'VAR0', 'VAR1', 'VAR3',
        'VAR4', 'VNAR1', 'VNAR10', 'VNAR11', 'VNAR13', 'VNAR3', 'VNAR4',
        'VNAR7', 'VNAR9', 'VRBR1'
    ]

    # ETAS = np.arange(0, 1.1, 0.1)
    ETAS = [0,0.5]

    # Filter out simulations whose output files already exist
    all_tasks = list(itertools.product(INF_AGENTS, ETAS))
    tasks = []
    for init_inf, eta in all_tasks:
        file_ext = f"{init_inf}_{np.round(eta, 1)}"
        # Adjust the filename pattern/extension (.pkl, .csv, etc.) to match what occupant_inf_risk() saves
        expected_output = os.path.join(param['folder_name'], f"{file_ext}.pkl")
        if not os.path.exists(expected_output):
            tasks.append((init_inf, eta))

    print(
        f"Skipping {len(all_tasks) - len(tasks)} completed runs. "
        f"Running {len(tasks)} simulations across {max_workers} workers..."
    )

    if tasks:
        with ProcessPoolExecutor(max_workers=max_workers) as executor:
            futures = {
                executor.submit(run_single_simulation, param, init_inf, eta): f"{init_inf}_{np.round(eta, 1)}"
                for init_inf, eta in tasks
            }

            with tqdm(total=len(futures), desc="Simulations", unit="run") as pbar:
                for future in as_completed(futures):
                    file_ext = futures[future]
                    try:
                        future.result()
                    except Exception as e:
                        tqdm.write(f"Simulation failed ({file_ext}): {e}")
                    finally:
                        pbar.update(1)