# # Step 5: Virus concentration and infection risk

# %%
from scipy.integrate import cumulative_trapezoid
from dolfinx.fem.petsc import assemble_vector, assemble_matrix
from dolfinx import geometry,fem
import dolfinx.io.gmsh as gmshio
from petsc4py import PETSc
from mpi4py import MPI
import adios4dolfinx
from tqdm import tqdm
import numpy as np
import pandas as pd
import pickle
import ufl
nan = np.nan


# %%
def gaussian_scale(x, agent_loc, sigma, gdim=3):
    diff = x - np.array(agent_loc).reshape(3, 1)  
    squared_dist = np.sum(diff**2, axis=0)       
    return np.exp(-0.5 * squared_dist / sigma**2) / ((2 * np.pi * sigma**2) ** (gdim/2))

def get_scale(agent_loc, V, domain,sigma,gdim=3):
    u_n0 = fem.Function(V)
    u_n0.interpolate(lambda x: gaussian_scale(x,agent_loc,sigma,gdim))
    dx = ufl.dx(domain=domain)
    inital_condt_form = u_n0*dx
    integral = domain.comm.allreduce(fem.assemble_scalar(fem.form(inital_condt_form)), op=MPI.SUM)
    scale_est = 1/integral
    return scale_est

def source_condition(x,agents,sigma, idx=0,dt = 6,gdim=3):
    gauss_val = 0
    tot_inf_agents = 0
    for agent_index, agent in enumerate(agents):
        if agent.infectious == True and not np.isnan(agent.trajectory[idx][0]):
            
            ## change for eta for each time step
            S0 = agent.mu*(1-agent.eta[idx])*agent.event_list[idx].activity.Rt*dt
            
            diff = x - np.array(agent.trajectory[idx]).reshape(3, 1)  
            squared_dist = np.sum(diff**2, axis=0)       
            gauss_val += agent.scale[idx]*S0*np.exp(-0.5 * squared_dist / sigma**2) / ((2 * np.pi * sigma**2) ** (gdim/2))
            tot_inf_agents+=1
        else:
            gauss_val += np.zeros(x.shape[1],)
    return gauss_val

def sink_condition(x,agents,sigma, idx=0,gdim=3):
    gauss_val = 0
    for agent in agents:
        if not np.isnan(agent.trajectory[idx][0]):
            R0 = (1-agent.eta[idx])*agent.event_list[idx].activity.p

            diff = x - np.array(agent.trajectory[idx]).reshape(3, 1)  
            squared_dist = np.sum(diff**2, axis=0)       
            gauss_val += agent.scale[idx]*R0*np.exp(-0.5 * squared_dist / sigma**2) / ((2 * np.pi * sigma**2) ** (gdim/2))
        else:
            gauss_val += np.zeros(x.shape[1],)
    return gauss_val

def get_inf_risk(domain, all_locs, sol_ls):
        
    V = fem.functionspace(domain, ("Lagrange", 1))
    bb_tree = geometry.bb_tree(domain, domain.topology.dim)

    points = np.array(all_locs, dtype=domain.geometry.x.dtype)


    potential_colliding_cells = geometry.compute_collisions_points(bb_tree, points)

    colliding_cells = geometry.compute_colliding_cells(domain, potential_colliding_cells, points)

    points_on_proc = []
    points_ids = []
    cells = []

    for i, point in enumerate(points):
        if len(colliding_cells.links(i)) > 0:
            points_ids.append(i)
            points_on_proc.append(point)
            cells.append(colliding_cells.links(i)[0])
        else:print(point)
    
    points_on_proc = np.array(points_on_proc, dtype=np.float64).reshape(-1, 3)
    print(f"Points lost: {len(points) - len(points_on_proc)}")
    
    cells = np.array(cells, dtype=np.int32)

    point_sol_time_dict = {}
    for i in range(len(sol_ls)):
        uh = fem.Function(V)
        uh.x.array[:] = sol_ls[i]
        keys = points_ids
        point_sol_time_dict[i] = dict(zip(keys, uh.eval(points_on_proc, cells)))

    return point_sol_time_dict


def occupant_inf_risk(param):
    # Map values by accessing from the param dict
    start_time = param['start_time']
    end_time = param['end_time']
    time_step = param['time_step']

    k = param['k']
    r_d = param['r_d']

    D = param['D']
    gdim = param['gdim']
    mu = param['mu']
    sigma = param['sigma']

    eta = param['eta']
    selected_inf_resident_ls = param['selected_inf_resident_ls']
    use_compliance = param['use_compliance']

    # %%
    agents = pickle.load(open(f"agents.pkl", "rb"))

    ## for compliance factor inclusion
    n_residents = len([agent.name for agent in agents if agent.type == 'Resident'])
    n_staff = len(agents) - n_residents
    resident_names = [agent.name for agent in agents if agent.type == 'Resident']
    staff_names = [agent.name for agent in agents if agent.type!='Resident']

    if use_compliance:
        rng_r = np.random.default_rng(42)
        c_res, k_res = 0.6056, 0.51
        compliance_residents = eta*rng_r.beta(c_res*k_res, (1-c_res)*k_res, size=n_residents)
        resident_eff_eta_map = {agent_name:compliance_residents[i] for i,agent_name in enumerate(resident_names)}

        rng_s = np.random.default_rng(42)
        c_sta, k_sta = 0.91, 44
        compliance_staff = eta*rng_s.beta(c_sta*k_sta, (1-c_sta)*k_sta, size=n_staff)
        staff_name_eta_map = {agent_name:compliance_staff[i] for i,agent_name in enumerate(staff_names)}

    else:
        resident_eff_eta_map = {agent_name:eta for i,agent_name in enumerate(resident_names)}
        staff_name_eta_map = {agent_name:eta for i,agent_name in enumerate(staff_names)}

    for agent in agents:
        agent.eta = []

        if agent.type == "Resident":
            for event in agent.event_list:
                if event.desc in ["morning_activity", "evening_activity"] or event.activity == "walking":
                    agent.eta.append(resident_eff_eta_map[agent.name])
                else:
                    agent.eta.append(0)
        else:
            agent.eta = [staff_name_eta_map[agent.name]] * len(agent.event_list)

        if agent.name in selected_inf_resident_ls:
            agent.mu = mu
            agent.infectious = True


    # %%
    domain = adios4dolfinx.read_mesh(
        filename=f"mesh.bp",
        engine="BPFile",
        comm = MPI.COMM_WORLD
    )

    cell_markers = adios4dolfinx.read_meshtags(
                    filename=f"mesh.bp",
                    mesh = domain,
                    meshtag_name="cell_markers",
                    engine="BPFile",
                )

    facet_tags = adios4dolfinx.read_meshtags(
                        filename=f"mesh.bp",
                        mesh = domain,
                        meshtag_name="facet_markers",
                        engine="BPFile",
                    )

    time_steps = np.arange(start_time, end_time, time_step)
    dt = time_step

    tdim = domain.topology.dim
    fdim = tdim - 1

    domain.topology.create_entities(fdim)
    domain.topology.create_connectivity(fdim, tdim)

    V = fem.functionspace(domain, ("Lagrange", 1))

    # Precompute spatial scales, caching by rounded location.
    scale_cache = {}
    for agent in tqdm(agents, desc=f"scale"):
        uniq_loc = [list(s) for s in set(
            tuple(loc) for loc in agent.trajectory
        )]
        tmp = {}
        for loc in uniq_loc:
            key = "_".join(map(str, np.round(loc, 1)))
            if key not in scale_cache:
                scale_cache[key] = get_scale(loc, V, domain, sigma, gdim)
            tmp[key] = scale_cache[key]
        agent.scale = [
            tmp["_".join(map(str, np.round(loc, 1)))]
            for loc in agent.trajectory
        ]

    u_n = fem.Function(V)
    u_n.name = "u_n"
    u_n.x.array[:] = 0

    uh = fem.Function(V)
    uh.name = "uh"
    uh.x.array[:] = 0

    R = fem.Function(V)
    R.name = "R"
    R.x.array[:] = 0

    u, v = ufl.TrialFunction(V), ufl.TestFunction(V)
    a = (
        (1 + (k - r_d) * dt + R * dt) * u * v * ufl.dx
        + D * dt * ufl.dot(ufl.grad(u), ufl.grad(v)) * ufl.dx
    )

    ds = ufl.Measure("ds", domain=domain, subdomain_data=facet_tags)
    a += r_d * ufl.inner(u, v) * ds

    L = u_n * v * ufl.dx

    bilinear_form = fem.form(a)
    linear_form = fem.form(L)

    A = assemble_matrix(bilinear_form)
    A.assemble()
    b = assemble_vector(linear_form)

    solver = PETSc.KSP().create(domain.comm)
    solver.setOperators(A)
    solver.setType(PETSc.KSP.Type.PREONLY)
    solver.getPC().setType(PETSc.PC.Type.LU)

    sol_ls = []

    for i, t in tqdm(enumerate(time_steps), desc=f"PDE"):

        uD = fem.Function(V)
        uD.name = "uD"
        uD.interpolate(lambda x: source_condition(
            x=x, agents=agents, sigma=sigma, idx=i, dt=dt, gdim=gdim
        ))

        uD.x.array[uD.x.array < 0] = 0

        if t % dt == 0:
            u_n.x.array[:] = uh.x.array + uD.x.array

            R = fem.Function(V)
            R.name = "R"
            R.interpolate(lambda x: sink_condition(
                x=x, agents=agents, sigma=sigma, idx=i, gdim=gdim
            ))
            R.x.array[R.x.array < 0] = 0
        else:
            u_n.x.array[:] = uh.x.array
            R = fem.Constant(domain, 0.0)

        bilinear_form = fem.form(a)
        linear_form = fem.form(L)

        A = assemble_matrix(bilinear_form)
        A.assemble()

        with b.localForm() as loc_b:
            loc_b.set(0)
        assemble_vector(b, linear_form)

        solver.solve(b, uh.x.petsc_vec)
        uh.x.scatter_forward()
        uh.x.array[uh.x.array < 0] = 0

        sol_ls.append(uh.x.array.copy())

    

    # Unique location indexing
    all_locs = []
    loc_to_id = {}

    for agent in agents:
        agent.location_index = []

        for loc in agent.trajectory:
            if not np.isnan(loc[0]):
                rounded_loc = tuple(np.round(loc, 6))
                if rounded_loc not in loc_to_id:
                    loc_to_id[rounded_loc] = len(all_locs)
                    agent.location_index.append(len(all_locs))

                    if gdim == 2:
                        all_locs.append([loc[0], loc[1], 0])
                    else:
                        all_locs.append(loc)
                else:
                    agent.location_index.append(loc_to_id[rounded_loc])
            else:
                agent.location_index.append(np.nan)

    point_sol_time_dict = get_inf_risk(domain, all_locs, sol_ls)

    for agent in agents:
        agent.virus_load = np.array([])
        agent.risk = np.array([])

    for t_idx in range(len(sol_ls)):
        for agent in agents:
            if not agent.infectious and not np.isnan(agent.trajectory[t_idx][0]):
                loc_idx = agent.location_index[t_idx]
                try:
                    concentration = point_sol_time_dict[t_idx][loc_idx]
                except Exception:
                    concentration = 0

                virus_load = (
                    (1 - agent.eta[t_idx])
                    * agent.event_list[t_idx].activity.p
                    * concentration
                )
                agent.virus_load = np.append(agent.virus_load, virus_load)
            else:
                agent.virus_load = np.append(agent.virus_load, 0)

    for agent in agents:
        if not agent.infectious:
            agent.risk = 1 - np.exp(
                -cumulative_trapezoid(
                    agent.virus_load, time_steps, initial=0
                ) * agent.I
            )

    infection_risk_matrix = np.array([time_steps])

    for agent in agents:
        if not agent.infectious:
            infection_risk_matrix = np.vstack(
                [infection_risk_matrix, agent.risk]
            )
        else:
            infection_risk_matrix = np.vstack([
                infection_risk_matrix,
                np.full(len(time_steps), np.nan)
            ])

    agent_names = [agent.name for agent in agents]
    inf_agent = [
        agent.name for agent in agents if agent.infectious
    ][0]

    inf_mat_df = pd.DataFrame(infection_risk_matrix).T
    inf_mat_df.columns = ["time"] + agent_names
    inf_mat_df["inf_agent"] = inf_agent

    pickle.dump(inf_mat_df, open(f"{param['folder_name']}/inf_mat_df_{param['file_ext']}.pkl", "wb"))



