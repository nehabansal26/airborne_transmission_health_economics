# %%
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
## parameters
parser = argparse.ArgumentParser(description="Simulation parameters")

parser.add_argument("--start_time", type=int, default=7,help="Simulation start time in seconds")
parser.add_argument("--end_time", type=int, default=20,help="Simulation end time in seconds")
parser.add_argument("--time_step", type=int, default=60,help="Time step in seconds")

parser.add_argument("--beta", type=float, default=1.7e-4,help="Inactivation rate beta")
parser.add_argument("--sigma", type=float, default=1.1e-4,help="gravitation settling")
parser.add_argument("--lambda_", type=float, default=3.3e-5,help="ventilation removal rate lambda") ## very poor ventilation rate

parser.add_argument("--D", type=float, default=0.0001,help="Diffusion coefficient")
parser.add_argument("--rm_ht", type=float, default=3,help="Room height")
parser.add_argument("--gdim", type=int, default=3,help="Geometric dimension")

parser.add_argument("--file_ext", type=str, default="",help="File extension suffix")
parser.add_argument("--mask_efficiency", type=float, default=0)
parser.add_argument("--viral_load", type=float, default=0.325)


args = parser.parse_args()

# Assign variables
start_time = args.start_time*3600
end_time = args.end_time*3600
time_step = args.time_step

beta = args.beta
sigma_ = args.sigma
lambda_ = args.lambda_
k = beta + sigma_ + lambda_

D = args.D
rm_ht = args.rm_ht
gdim = args.gdim
eta = args.mask_efficiency
mu = args.viral_load
sigma = 0.2 
file_ext = args.file_ext

agents = pickle.load(open(f"agents.pkl", "rb"))
domain_path = f"mesh.xdmf"
with XDMFFile(MPI.COMM_WORLD, domain_path,"r") as infile:
    domain = infile.read_mesh()

selected_inf_resident_ls = pickle.load(open("selected_inf_resident_ls.pkl","rb"))

for agent in agents:
    # agent.eta = eta

    ## new logic eta per time step
    agent.eta = []
    if agent.type == "Resident":
        for event in agent.event_list:
            if event.desc in ['morning activity','walking',"evening activity"]:
                agent.eta.append(eta)
            else:
                agent.eta.append(0)
    elif agent.type == "Staff":
        agent.eta = [eta] * len(agent.event_list)
    elif agent.type == "Visitor":
        agent.eta = [eta] * len(agent.event_list)

    if agent.name in selected_inf_resident_ls:
        agent.mu = mu 
        agent.infectious = True
    else:
        agent.mu = 0
        agent.infectious = False
    

# %% [markdown]
# ## virus concentration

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

# %%
time_steps = np.arange(start_time, end_time, time_step)
dt = time_step

V = fem.functionspace(domain, ("Lagrange", 1))

### change the dictionary mapping to index 
for agent in tqdm(agents):
    uniq_loc = [list(s) for s in set([tuple(loc) for loc in agent.trajectory])]
    tmp_dict = {}
    for loc in uniq_loc:
        tmp_dict["_".join(map(str,np.round(loc,1)))] = get_scale(loc,V,domain,sigma,gdim)
    agent.scale = [tmp_dict["_".join(map(str,np.round(loc,1)))] for loc in agent.trajectory]

        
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
a = (1 + k * dt + R * dt) * u * v * ufl.dx + D * dt * ufl.dot(ufl.grad(u), ufl.grad(v)) * ufl.dx
L = u_n  * v * ufl.dx 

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
for i,t in tqdm(enumerate(time_steps)):

    uD = fem.Function(V)
    uD.name = "uD"
    uD.interpolate(lambda x: source_condition(x=x, agents=agents,sigma=sigma, idx=i, dt=dt,gdim=gdim ))
    if gdim == 2:
        uD.x.array[:] =  uD.x.array[:]/rm_ht
    else:
        uD.x.array[:] =  uD.x.array[:]
    uD.x.array[uD.x.array<0] = 0

    if t%dt == 0:
        u_n.x.array[:] = uh.x.array + uD.x.array #* dt
    
        R = fem.Function(V)
        R.name = "R"
        R.interpolate(lambda x: sink_condition(x=x, agents=agents,sigma=sigma, idx=i,gdim=gdim ))
        R.x.array[R.x.array<0] = 0
        
    else :
        u_n.x.array[:] = uh.x.array
        R = fem.Constant(domain, 0.0)
        
    bilinear_form = fem.form(a)
    linear_form = fem.form(L)
    
    A = assemble_matrix(bilinear_form)
    A.assemble()
    
    # Update the right hand side reusing the initial vector
    with b.localForm() as loc_b:
        loc_b.set(0)
    assemble_vector(b, linear_form)

    # Solve linear problem
    solver.solve(b, uh.x.petsc_vec)
    uh.x.scatter_forward()
    
    uh.x.array[uh.x.array<0] = 0

    sol_ls.append(uh.x.array.copy())

# %%
# pickle.dump(sol_ls, open(f"virus_conc_{file_ext}.pkl","wb"))

# %%
# sol_ls

# %%
# import pyvista as pv
# grid = pv.UnstructuredGrid(*plot.vtk_mesh(V))
# grid['virus_conc'] = sol_ls[100] 
# # Furniture edges once
# furniture_edges = grid.extract_feature_edges(
#     boundary_edges=True,
#     feature_edges=True,
#     manifold_edges=True,
#     non_manifold_edges=True,
#     feature_angle=30.0,
# )


# %%
# grid = pv.UnstructuredGrid(*plot.vtk_mesh(V))
# grid['virus_conc'] = sol_ls[100] 
# plotter = pv.Plotter()
# plotter.add_mesh(grid.outline())
# # plotter.add_mesh(furniture_edges, color='black', line_width=0.5, opacity=0.5)
# plotter.add_mesh(grid.slice("z",(0,0,0.3)), show_edges=False, scalars="virus_conc", cmap='plasma')
# # plotter.add_volume(grid, scalars="virus_conc", cmap='plasma')
# # plotter.add_mesh(grid.slice("z",(0,0,0.3)), show_edges=True,opacity=0.5)
# # plotter.add_points(np.array([[2.0,   8.05, 0.3 ],
# #                             [ 8.0,   29.05, 0.3 ],
# #                             [12.05, 29.0,    0.3 ]]), color="red")
# plotter.camera_position = (0,-1,1)
# plotter.show()

# %%
# import pyvista as pv
# import numpy as np

# # Create grid
# grid = pv.UnstructuredGrid(*plot.vtk_mesh(V))
# grid["virus_conc"] = sol_ls[0]

# # Create slice once
# slice_mesh = grid.slice("z", (0, 0, 0.3))

# # Plotter
# plotter = pv.Plotter(off_screen=True)
# plotter.open_movie("virus_concentration.mp4", framerate=10)

# # Add static objects
# plotter.add_mesh(grid.outline(), color="black")

# plotter.camera_position = (0, -1, 1)

# # Write frames with dynamic colorbar
# for sol in sol_ls:
#     grid["virus_conc"] = sol

#     # Re-slice with updated scalars
#     slice_mesh = grid.slice("z", (0, 0, 0.3))

#     # Compute dynamic color limits for this frame
#     vmin = float(np.min(slice_mesh["virus_conc"]))
#     vmax = float(np.max(slice_mesh["virus_conc"]))

#     # Remove previous slice actor and re-add with updated clim
#     plotter.remove_actor("slice_actor")
#     plotter.add_mesh(
#         slice_mesh,
#         scalars="virus_conc",
#         cmap="plasma",
#         show_edges=False,
#         clim=[vmin, vmax],
#         scalar_bar_args={"title": "Virus Conc"},
#         name="slice_actor",   # <-- key: named actor allows clean removal
#     )

#     plotter.write_frame()

# plotter.close()

# %% [markdown]
# ## infection risk

# %%
from scipy.integrate import cumulative_trapezoid
from dolfinx import fem,geometry
from dolfinx.io import XDMFFile
from mpi4py import MPI
import numpy as np
import pickle
nan = np.nan

# %%
def get_inf_risk(domain, all_locs, sol_ls,scenario):
    
    V = fem.functionspace(domain, ("Lagrange", 1))
    bb_tree = geometry.bb_tree(domain, domain.topology.dim)

    points = np.array(all_locs, dtype=domain.geometry.x.dtype)

    if scenario == "courtroom":
        points[:,:2] += 1e-10
        
        min_coords = domain.geometry.x.min(axis=0) + 1e-10
        max_coords = domain.geometry.x.max(axis=0) - 1e-10
        points[:, :2] = np.clip(points[:, :2], min_coords[:2], max_coords[:2])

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

# %%

time_steps = np.arange(start_time, end_time, time_step)
all_locs = []
loc_to_id = {}

for agent in agents:
    agent.location_index = []
    for loc in agent.trajectory:
        if not np.isnan(loc[0]):
            rounded_loc  = tuple(np.round(loc,6))
            if rounded_loc not in loc_to_id.keys():
                loc_to_id[rounded_loc] = len(all_locs)
                agent.location_index.append(len(all_locs))
                if gdim == 2:
                    all_locs.append([loc[0],loc[1],0])
                else:
                    all_locs.append(loc)
            else:
                agent.location_index.append(loc_to_id[rounded_loc])
        else:
            agent.location_index.append(nan)
            

point_sol_time_dict = get_inf_risk(domain, all_locs, sol_ls,"carehome")

# %%
for agent in agents:
        agent.virus_load = np.array([])
        agent.risk = np.array([])

for t_idx in range(len(sol_ls)):
    for agent in agents:
        if agent.infectious == False and not np.isnan(agent.trajectory[t_idx][0]):
            loc_idx = agent.location_index[t_idx]
            try:
                agent_loc_concentration = point_sol_time_dict[t_idx][loc_idx]
            except:
                agent_loc_concentration = 0
            
            # virus_load = (1-agent.eta)*agent.event_list[t_idx].activity.p*agent_loc_concentration
            ## change for mask eta per time step
            virus_load = (1-agent.eta[t_idx])*agent.event_list[t_idx].activity.p*agent_loc_concentration

            agent.virus_load = np.append(agent.virus_load, virus_load)
        else :
            agent.virus_load = np.append(agent.virus_load, 0)

for agent in agents:
    if agent.infectious == False:
        agent.risk = 1-np.exp(-cumulative_trapezoid(agent.virus_load,time_steps,initial=0)*agent.I)

infection_risk_matrix = np.array([time_steps])
for agent in agents:
    if agent.infectious == False:
        infection_risk_matrix = np.vstack([infection_risk_matrix,agent.risk])
    else:
        infection_risk_matrix = np.vstack([infection_risk_matrix,np.array([nan for i in range(len(time_steps))])])

# %%
agent_names = [agent.name for agent in agents]
inf_agent = [agent.name for agent in agents if agent.infectious == True][0]

import pandas as pd
inf_mat_df = pd.DataFrame(infection_risk_matrix).T
inf_mat_df.columns = ['time'] + agent_names
inf_mat_df['inf_agent'] = inf_agent
inf_mat_df['file_ext'] = file_ext

# pickle.dump(infection_risk_matrix, open(f"infection_risk_matrix_{file_ext}.pkl", "wb")) 

pickle.dump(inf_mat_df, open(f"infection_risk_matrix_{file_ext}.pkl", "wb")) 

# %%
# import matplotlib.pyplot as plt
# import matplotlib as mpl
# mpl.rcParams["mathtext.fontset"] = "stix"
# mpl.rcParams["font.family"] = "STIXGeneral"

# plt.figure(figsize=(10,6))
# for i in range(26):
#     plt.plot(infection_risk_matrix[0,:]/3600,infection_risk_matrix[i+1,:], label=f"R{i}")
# plt.legend(loc=(1.01,0), ncols=2, fontsize=15)
# x_ticks = [7]
# x_ticks.extend(np.arange(8,22,2))
# plt.xticks(ticks = x_ticks, labels=['7am','8am','10am','12pm','2pm','4pm','6pm','8pm'], fontsize=15 )
# plt.yticks(fontsize=15)
# plt.ylabel("Probability of infection", fontsize=15)
# plt.axhline(y=0.5,color='red')
# plt.title("")

# %%


# %%



