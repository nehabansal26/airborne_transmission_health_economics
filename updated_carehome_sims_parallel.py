from dolfinx.fem.petsc import assemble_vector, assemble_matrix, create_vector
from dolfinx import geometry,fem,plot
import dolfinx.io.gmsh as gmshio
from dolfinx.io import XDMFFile
from petsc4py import PETSc
from mpi4py import MPI
from tqdm import tqdm
import numpy as np
import pickle
import ufl
nan = np.nan
import argparse
import random
# from agent_creation import individual, event, activity

from topologicpy.Wire import Wire
from topologicpy.Vertex import Vertex
from topologicpy.Helper import Helper
from topologicpy.Graph import Graph
from topologicpy.Cluster import Cluster
from topologicpy.Topology import Topology
from topologicpy.Dictionary import Dictionary
from topologicpy.Face import Face
from topologicpy.Shell import Shell

from scipy.integrate import cumulative_trapezoid
from dolfinx import fem,geometry
from dolfinx.io import XDMFFile
from mpi4py import MPI
import numpy as np
import pickle
nan = np.nan

from concurrent.futures import ProcessPoolExecutor, as_completed
import os
import pandas as pd
import psutil

# %%
def get_inf_risk(domain, all_locs, sol_ls,scenario):
    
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
            
            # S0 = agent.mu*(1-agent.eta)*agent.event_list[idx].activity.Rt*dt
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
            # R0 = (1-agent.eta)*agent.event_list[idx].activity.p
            ## change for eta for each time step
            R0 = (1-agent.eta[idx])*agent.event_list[idx].activity.p

            diff = x - np.array(agent.trajectory[idx]).reshape(3, 1)  
            squared_dist = np.sum(diff**2, axis=0)       
            gauss_val += agent.scale[idx]*R0*np.exp(-0.5 * squared_dist / sigma**2) / ((2 * np.pi * sigma**2) ** (gdim/2))
        else:
            gauss_val += np.zeros(x.shape[1],)
    return gauss_val

class individual:
    def __init__(self, name="Untitled", infectious=False, mu=0.065, dm=100, rep=None, speed=1.5, 
                eta=0, schedule=None, event_list=None, trajectory=None, height = 1.8, edgeKey = "length",
                agent_type = "resident"):
        self.name = name
        self.infectious = infectious
        self.rep = rep
        self.speed = speed
        self.schedule = schedule
        self.event_list = event_list if event_list is not None else []      # corresponding to time_steps
        self.trajectory = trajectory if trajectory is not None else []      # corresponding to time_steps
        self.location = None                # current location
        self.path = None                    # current path
        self.event = None                   # current event
        self.mu = mu
        self.dm = dm
        self.I = np.log(0.5)/(-dm)
        self.eta = eta                      # mask efficiency, 0 for not wearing a mask
        self.virus_load = np.array([0])
        self.risk = np.array([0])
        self.height = height                # height of the individual
        self.edgeKey = edgeKey
        self.type = agent_type
        
    def get_current_event(self, current_time):
        current_event = None
        # Compute target_location based on current_time. Where should this agent be?
        events = self.schedule.events #The events are sorted by start time and duration.
        for event in events:
            start_time = event.start_time
            end_time = event.end_time
            if start_time <= current_time < end_time:
                current_event = event
                break
        if current_event:
            return current_event
        else:
            return None
    
    def get_current_position(self, current_time, previous_time, graph):
        # Based on current time, the agent can be at one of two events or travelling between them.
        self.event = self.get_current_event(current_time)
        # Set the default status of the agent as stationary
        self.moving = False
        if self.event:
            previous_event = self.get_current_event(previous_time)
            if self.schedule.events.index(self.event) == len(self.schedule.events) - 1:
                return Graph.NearestVertex(graph, Vertex.ByCoordinates(self.event.location))
            target_event = self.schedule.events[self.schedule.events.index(self.event)+1]
            # path: get positions, find nearest vertex, compute shortest distance
            current_location = self.event.location
            c_vertex = Graph.NearestVertex(graph, Vertex.ByCoordinates(current_location))
            if self.path == None or self.event!=previous_event:
                target_location = target_event.location
                t_vertex = Graph.NearestVertex(graph, Vertex.ByCoordinates(target_location))
                self.path = Graph.ShortestPath(graph, c_vertex, t_vertex, edgeKey=self.edgeKey)
            if not self.path == None:
                distance = Wire.Length(self.path)
                if distance == None:
                    distance = 0
                # agent needs to be at target_event at its start time.
                duration = distance/self.speed
                # find out the time to leave (tl) = target_event.start_time - duration.
                time_to_leave = target_event.start_time - duration
                # If tl is larger than or equal to current_time then return the current_event's position.
                if time_to_leave >= current_time:
                    return c_vertex # It is not time to leave yet.
                elif current_time >= target_event.start_time:
                    return Graph.NearestVertex(graph, Vertex.ByCoordinates(target_event.location))
                else:
                    # Find the fraction by dividing (current_time - tl)/duration. Call that u.
                    # Find a vertex on the shortest path by using Wire.VertexByParameter(path, u)
                    self.moving = True
                    u = (current_time - time_to_leave)/duration
                    if u>1:
                        print(self.name, current_time, target_event.start_time,distance)
                    return Wire.VertexByParameter(self.path, u)
            return c_vertex
        else:
            return None

class schedule:
    def __init__(self, name="Untitled", events=[]):
        self.name = name
        start_times = [e.start_time for e in events]
        durations = [e.duration() for e in events]
        self.events = Helper.Sort(events, start_times, durations)

class event:
    def __init__(self, name, location, start_time, end_time, activity,desc):
        self.name = name
        self.location = location  
        self.start_time = start_time
        self.end_time = end_time
        self.activity = activity
        self.desc = desc ## added to differentiate between no mask and mask times
    def duration(self):
        return (self.end_time - self.start_time)

class activity:
    def __init__(self,name,p,Rt):
        self.name = name
        self.p = p
        self.Rt = Rt

# %%
L = 38.7
W = 32.9
H = 3

# %%
# Assign variables
start_time = 7*3600
end_time = 21*3600
time_step = 60

beta = 1.7e-4
sigma_ = 1.1e-4
lambda_ = 3.3e-5
k = beta + sigma_ + lambda_
r_d = 1.1e-4

D = 0.0001
rm_ht = 3
gdim = 3
# eta = 0
mu = 0.065
sigma = 0.2 

# %%
# # # Mesh generation
def mesh_generation():
    import gmsh
    import pickle
    from mpi4py import MPI
    import dolfinx.io.gmsh as gmshio
    from dolfinx.io import XDMFFile
    from dolfinx import geometry,fem,plot

   ### parameters
    L = 38.7
    W = 32.9
    H = 3
    gdim = 3
    mesh_size = 0.2
    t = 0.1

    # %%
    topology_output = pickle.load(open(f'results_updated_carehome/topology.pkl', 'rb'))
    walls_coords = topology_output['walls_coords']
    doors_coords_df = topology_output['doors_coords_df']
    furniture_coords_df = topology_output['furniture_coords_df']
    outer_walls_df = topology_output["outer_walls_df"]

    # %%
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.add("room_with_walls_and_holes")


    # 1. Outer room
    room = gmsh.model.occ.addBox(0,0, 0, L, W, H)

    walls = []
    for index, row in walls_coords.iterrows():

        if row['length1'] == 0:
            tag = gmsh.model.occ.addBox(row['X_min'],row['Y_min'],0,t,row['length2'],H)
        else :
            tag = gmsh.model.occ.addBox(row['X_min'],row['Y_min'],0,row['length1'],t,H)

        walls.append(tag)

    for index, row in outer_walls_df.iterrows():

        if row['length1'] == 0:
            tag = gmsh.model.occ.addBox(row['X_min'],row['Y_min'],0,0.3,row['length2'],H)
        else :
            tag = gmsh.model.occ.addBox(row['X_min'],row['Y_min'],0,row['length1'],0.3,H)

        walls.append(tag)

    wall_entities = [(3, wall) for wall in walls]

    # # 3. cut out for doors
    doors = []
    for index, row in doors_coords_df.iterrows():
        if row['length1'] == 0:
            door = gmsh.model.occ.addBox(row['X_min'],row['Y_min'],row['Z_min'],
                                        t,row['length2'],row['length3'])
        elif row['length2'] == 0:
            door = gmsh.model.occ.addBox(row['X_min'],row['Y_min'],row['Z_min'],
                                        row['length1'],t,row['length3'])
        else:
            door = gmsh.model.occ.addBox(row['X_min'],row['Y_min'],row['Z_min'],
                                        row['length1'],row['length2'],t)
        doors.append(door)

    door_entities = [(3, door) for door in doors]

    # # 3. Furniture/holes (cutouts)
    furnitures = []
    for index, row in furniture_coords_df.iterrows():
        fur = gmsh.model.occ.addBox(row['X_min'],row['Y_min'],row['Z_min'],
                                        row['length1'],row['length2'],row['length3'])
        
        furnitures.append(fur)

    furniture_entities = [(3, fur) for fur in furnitures]

    cut_wall_entities, _ = gmsh.model.occ.cut(wall_entities, door_entities, removeObject=True, removeTool=True)

    # 4. Partition room by walls
    volumes, _ = gmsh.model.occ.fragment([(3, room)], cut_wall_entities, removeObject=True, removeTool=True)

    # # 5. Cut out doors and furnitures
    final_volumes, _ = gmsh.model.occ.cut(volumes,  furniture_entities)

    ## removing walls 
    gmsh.model.occ.remove(cut_wall_entities, recursive=True)

    final_volumes_without_walls = gmsh.model.occ.getEntities(3)

    gmsh.model.occ.synchronize()

    # 6. Physical groups
    # All remaining sub-volumes (subdomains)
    subdomain_tags = [v[1] for v in final_volumes_without_walls if v[0] == 3]
    gmsh.model.addPhysicalGroup(3, subdomain_tags, 1)
    gmsh.model.setPhysicalName(3, 1, "Subdomains")

    # # All surfaces
    surface_tags = [s[1] for s in gmsh.model.getEntities(2)]
    gmsh.model.addPhysicalGroup(2, surface_tags, 2)
    gmsh.model.setPhysicalName(2, 2, "Boundaries")

    # # 7. Mesh generation
    gmsh.option.setNumber("Mesh.MeshSizeFactor", mesh_size)
    gmsh.model.mesh.generate(gdim)


    # # 8. Convert to Dolfinx mesh
    mesh_comm = MPI.COMM_WORLD
    output = gmshio.model_to_mesh(
        gmsh.model, mesh_comm, 0, gdim=gdim
    )
    domain, cell_tags, facet_tags = output.mesh, output.cell_tags, output.facet_tags

    gmsh.finalize()

    return domain, cell_tags, facet_tags


INF_AGENTS = [
    'AR0', 'AR1', 'AR2', 'AR3', 'AR4', 'AR5', 'AR6', 'CS1', 'CS2',
    'ENS1', 'KS1', 'MNS1', 'MS0', 'MS1', 'MS2', 'MS3', 'MS4', 'NAR0',
    'NAR1', 'NAR10', 'NAR11', 'NAR12', 'NAR13', 'NAR14', 'NAR15',
    'NAR16', 'NAR2', 'NAR3', 'NAR4', 'NAR5', 'NAR6', 'NAR7', 'NAR8',
    'NAR9', 'NS0', 'NS1', 'RBR0', 'RBR1', 'VAR0', 'VAR1', 'VAR3',
    'VAR4', 'VNAR1', 'VNAR10', 'VNAR11', 'VNAR13', 'VNAR3', 'VNAR4',
    'VNAR7', 'VNAR9', 'VRBR1'
]

ETAS = np.arange(0, 1.1, 0.1)

def run_single_case(inf_agent_name, eta, config):
    """
    Run one (infectious agent, eta) simulation and save its result.
    """
    start_time = config["start_time"]
    end_time = config["end_time"]
    time_step = config["time_step"]
    mu = config["mu"]
    sigma = config["sigma"]
    gdim = config["gdim"]
    rm_ht = config["rm_ht"]
    D = config["D"]
    k = config["k"]

    os.makedirs(config["output_dir"], exist_ok=True)

    selected_inf_resident_ls = [inf_agent_name]
    file_ext = f"{inf_agent_name}_{eta:.1f}"

    agents = pickle.load(open(config["agents_path"], "rb"))

    ####-------------####
    ## for compliance factor inclusion
    rng_r = np.random.default_rng(42)
    n_residents = len([agent.name for agent in agents if agent.type == 'Resident'])
    c_res, k_res = 0.6056, 0.51
    compliance_residents = eta*rng_r.beta(c_res*k_res, (1-c_res)*k_res, size=n_residents)
    resident_names = [agent.name for agent in agents if agent.type == 'Resident']
    resident_eff_eta_map = {agent_name:compliance_residents[i] for i,agent_name in enumerate(resident_names)}

    n_staff = len(agents) - n_residents
    rng_s = np.random.default_rng(42)
    c_sta, k_sta = 0.91, 44
    compliance_staff = eta*rng_s.beta(c_sta*k_sta, (1-c_sta)*k_sta, size=n_staff)
    staff_names = [agent.name for agent in agents if agent.type!='Resident']
    staff_name_eta_map = {agent_name:compliance_staff[i] for i,agent_name in enumerate(staff_names)}
    ####-------------####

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

    time_steps = np.arange(start_time, end_time, time_step)
    dt = time_step

    domain, _ , facet_tags = mesh_generation()
    tdim = domain.topology.dim
    fdim = tdim - 1

    domain.topology.create_entities(fdim)
    domain.topology.create_connectivity(fdim, tdim)

    V = fem.functionspace(domain, ("Lagrange", 1))

    # Precompute spatial scales, caching by rounded location.
    scale_cache = {}
    for agent in tqdm(agents, desc=f"scale {file_ext}"):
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

    for i, t in tqdm(enumerate(time_steps), desc=f"PDE {file_ext}"):

        uD = fem.Function(V)
        uD.name = "uD"
        uD.interpolate(lambda x: source_condition(
            x=x, agents=agents, sigma=sigma, idx=i, dt=dt, gdim=gdim
        ))

        if gdim == 2:
            uD.x.array[:] = uD.x.array[:] / rm_ht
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

    point_sol_time_dict = get_inf_risk(
        domain, all_locs, sol_ls, "carehome"
    )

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
    inf_mat_df["file_ext"] = file_ext

    out_path = os.path.join(
        config["output_dir"], f"inf_mat_df_{file_ext}.pkl"
    )
    pickle.dump(inf_mat_df, open(out_path, "wb"))

    return file_ext, out_path


def main():
    config = {
        "start_time": start_time,
        "end_time": end_time,
        "time_step": time_step,
        "mu": mu,
        "sigma": sigma,
        "gdim": gdim,
        "rm_ht": rm_ht,
        "D": D,
        "k": k,
        "agents_path": "results_updated_carehome/agents.pkl",
        "output_dir": "results_compliance",
    }

    tasks = [
        (inf_agent_name, float(eta))
        for inf_agent_name in INF_AGENTS
        for eta in ETAS
    ]

    n_workers = min(
                10,
                os.cpu_count(),
                max(1, int(psutil.virtual_memory().available / (4 * 1024**3)))
                )

    with ProcessPoolExecutor(max_workers=n_workers) as executor:
        futures = {
            executor.submit(
                run_single_case,
                inf_agent_name,
                eta,
                config
            ): (inf_agent_name, eta)
            for inf_agent_name, eta in tasks
        }

        for future in as_completed(futures):
            agent_name, eta = futures[future]
            try:
                file_ext, out_path = future.result()
                print(f"Finished {file_ext}: {out_path}")
            except Exception as exc:
                print(f"FAILED {agent_name}, eta={eta}: {exc}")


if __name__ == "__main__":
    main()