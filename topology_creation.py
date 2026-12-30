# %%
from topologicpy.Vertex import Vertex
from topologicpy.Edge import Edge
from topologicpy.Wire import Wire
from topologicpy.Face import Face
from topologicpy.Shell import Shell
from topologicpy.Cell import Cell
from topologicpy.CellComplex import CellComplex
from topologicpy.Cluster import Cluster
from topologicpy.Topology import Topology
from topologicpy.Graph import Graph
from topologicpy.Dictionary import Dictionary
from topologicpy.Vector import Vector
from topologicpy.Helper import Helper
from topologicpy.Plotly import Plotly
import numpy as np
import pandas as pd
nan = np.nan
import topologic_core as topologic
import pickle
import random
from itertools import chain


# %% [markdown]
# ## Topology creation

# %%
def topo_to_gmsh_format(object_coords_ls):
    
    object_coords_df = pd.DataFrame(object_coords_ls, 
                                columns=['sn_num','X_coord','Y_coord','Z_coord'])

    object_coords_df = object_coords_df.groupby('sn_num')\
        .agg({'X_coord':['min','max'],
            'Y_coord':['min','max'],
            'Z_coord':['min','max']}).reset_index()
    object_coords_df.columns = ['sn_num', 'X_min', 'X_max', 'Y_min', 
                            'Y_max','Z_min','Z_max']

    object_coords_df['length1'] = object_coords_df['X_max'] - object_coords_df['X_min']
    object_coords_df['length2'] = object_coords_df['Y_max'] - object_coords_df['Y_min']
    object_coords_df['length3'] = object_coords_df['Z_max'] - object_coords_df['Z_min']

    return object_coords_df

# %%
east_wing_double_br_param_dict = {f"E{i}": [(0, i*4, 0), 7.2, 4, 3] for i in range(5)}                     
east_wing_double_br_param_dict.update({f"E{5+j}":[(j*4,21.8,0),4,7.2,3 ] for j in range(3)})

west_wing_single_br_param_dict = {f"W{i}": [(32.8, i*3.3, 0), 5.8, 3.3, 3] for i in range(6)}
west_wing_single_br_param_dict.update({f"W{6+j}":[(25.4+j*3.3,21.8,0),3.3,5.8,3 ] for j in range(4)})

mis_rooms_param_dict = {"LS":[(8, 29, 0), 4, 2.5, 3],
                       "SR":[(12, 29.4, 0), 6, 3.5, 3],
                       "LR":[(18, 29.4, 0), 5, 3.5, 3],
                       "AB":[(23, 29.4, 0), 4, 3.5, 3],
                       "AWC":[(27, 29.4, 0), 3.5, 3.5, 3],
                       "DR1":[(9,1,0),7,19,3 ],
                       "DR2":[(24,1,0),7,18.8,3 ],
                       "AT":[(16,0,0),8,24,3]
                       }

corridor_param_dict = {"EC1":[(7.2, 0, 0), 1.8, 20, 3],
                       "EC2":[(0,20,0),16,1.8,3],
                       "WC1":[(31,0,0),1.8,19.8,3],
                       "WC2":[(12,27.6,0),26.6,1.8,3],
                       "WC3":[(24,19.8,0),14.6,2,3],
                       "SC1":[(12,21.8,0),4,5.8,3],
                       "SC2":[(24,21.8,0),1.4,5.8,3],
                       "SC3":[(16,24,0),8,3.6,3]
                       }

all_br_param_dict = {**east_wing_double_br_param_dict, 
                     **west_wing_single_br_param_dict, 
                     **corridor_param_dict,
                     **mis_rooms_param_dict}


# %%
br_dict = {}
for key, val in all_br_param_dict.items():
    origin = Vertex.ByCoordinates(*val[0])
    br = Cell.Prism(origin=origin, width=val[1], length=val[2], height=val[3], placement="lowerleft")
    br_dict[key] = br

# %%
house = CellComplex.ByCells(list(br_dict.values())) 

# %%
# Topology.Show(house)

# %%
east_wing_doors_param_dict = { f"ED{i}":[(7.2,2.5+i*4,0.05), 2.1,1,"lowerleft", [0,-1,0], 90] for i in range(5)}
east_wing_doors_param_dict.update({ f"ED{5+j}":[(2.5+j*4,21.8,0.05), 1,2.1,"lowerleft", [1,0,0], 90] for j in range(3)})

west_wing_doors_param_dict = { f"WD{i}":[(32.8,2+i*3.3,0.05), 2.1,1,"lowerleft", [0,-1,0], 90] for i in range(6)}
west_wing_doors_param_dict.update({ f"WD{6+j}":[(25.4+2+j*3.3,21.8,0.05), 1,2.1,"lowerleft", [1,0,0], 90] for j in range(4)})

cooridor_doors_param_dict = {f"WC2D{j}": [(12+1+j*3.5,27.6,0.05), 1,2.1,"lowerleft", [1,0,0], 90] for j in range(4)}
cooridor_doors_param_dict.update({"EC1D1": [(7.2,20,0), 1.8,3,"lowerleft", [1,0,0], 90],
                                  "WC1D1": [(31,19.8,0), 1.8,3,"lowerleft", [1,0,0], 90],
                                  "EC2D1": [(12,21.8,0), 4,3,"lowerleft", [1,0,0], 90],
                                  "WC3D1": [(24,21.8,0), 1.4,3,"lowerleft", [1,0,0], 90],
                                  "SC3D1": [(16,24,0), 3,3.6,"lowerleft", [0,-1,0], 90],
                                  "SC3D2": [(24,24,0), 3,3.6,"lowerleft", [0,-1,0], 90],
                                  })

mis_doors_param_dict = {"LSD": [(12,29+1,0.05), 2.1,1,"lowerleft", [0,-1,0], 90],
                        "SRD": [(12+3,29.4,0.05), 1,2.1,"lowerleft", [1,0,0], 90],
                        "LRD": [(18+2.5,29.4,0.05), 1,2.1,"lowerleft", [1,0,0], 90],
                        "ABD": [(23+2,29.4,0.05), 1,2.1,"lowerleft", [1,0,0], 90],
                        "AWCD": [(27+2,29.4,0.05), 1,2.1,"lowerleft", [1,0,0], 90],
                        "DR1D1": [(9,2,0.05), 2.1,1,"lowerleft", [0,-1,0], 90],
                        "DR1D2": [(9,18,0.05), 2.1,1,"lowerleft", [0,-1,0], 90],
                        "DR1D3": [(14,20,0.05), 1,2.1,"lowerleft", [1,0,0], 90],
                        "DR2D1": [(31,2,0.05), 2.1,1,"lowerleft", [0,-1,0], 90],
                        "DR2D2": [(31,17.8,0.05), 2.1,1,"lowerleft", [0,-1,0], 90],
                        "DR2D3": [(29,19.8,0.05), 1,2.1,"lowerleft", [1,0,0], 90],
                        "ATD1": [(16,12,0.05), 2.2,1,"lowerleft", [0,-1,0], 90],
                        "ATD2": [(24,12,0.05), 2.2,1,"lowerleft", [0,-1,0], 90],
                        "ATD3": [(18.5,0,0.05),3, 2.1,"lowerleft", [1,0,0], 90],
                        "ATD4": [(18.5,24,0.05), 3,2.1,"lowerleft", [1,0,0], 90],
                        }

doors_param_dict = {**east_wing_doors_param_dict, **west_wing_doors_param_dict, **mis_doors_param_dict,
                    **cooridor_doors_param_dict
                    }

# %%
door_dict = {}
for key, val in doors_param_dict.items():
    orig = Vertex.ByCoordinates(*val[0])
    d = Face.Rectangle(origin=orig, width=val[1], length=val[2], placement=val[3])
    d = Topology.Rotate(d, origin=orig, axis = val[4], angle=val[5])
    door_dict[key] = d

# %%
doors = list(door_dict.values())

# %%
# Topology.Show(house,doors)

# %%
house1 = Topology.AddApertures(house, doors, exclusive=True, subTopologyType="face", tolerance=0.001)

interior_wall_thickness = 0.1
dic = CellComplex.Decompose(house1)
ivf = dic['internalVerticalFaces']
ivf = [Cell.ByThickenedFace(x, interior_wall_thickness, tolerance=0.01) for x in ivf]
interior_walls = ivf[0]
for wall in ivf[1:]:
    interior_walls = Topology.Union(interior_walls, wall)
cells = Topology.Cells(interior_walls)
# interior_walls = [Cell.ByFaces(Topology.Faces(Topology.RemoveCoplanarFaces(cell)), tolerance=0.0001, ) for cell in cells]
interior_walls = cells

# %%
# Topology.Show(cells)

# %%
cutters = [Cell.ByThickenedFace(f, thickness=0.3) for f in doors]
cluster = Cluster.ByTopologies(cutters)
interior_walls02 = Topology.Difference(Cluster.ByTopologies(interior_walls), cluster)

# %%
# Topology.Show(interior_walls02)

# %%
bhf = dic['bottomHorizontalFaces']
shell = Shell.ByFaces(bhf)
horiz_slab = Face.ByShell(shell)
wire = Wire.RemoveCollinearEdges(Face.Wire(horiz_slab), angTolerance=2)
ext_offset = Wire.ByOffset(wire, offset=0.3)
face = Face.ByWires(ext_offset, [wire])
normal = Face.Normal(face)
if normal[2] < 0:
    face = Face.Invert(face)
normal = Edge.ByFaceNormal(face)
exterior_walls02 = Cell.ByThickenedFace(face, thickness=3, bothSides=False, tolerance=0.001)

interior_walls03 = Topology.Difference(interior_walls02, exterior_walls02)
all_walls = Topology.Union(exterior_walls02, interior_walls03)

# %%
# Topology.Show(exterior_walls02)

# %%


# %%
# Topology.Show(all_walls)

# %%
east_wing_beds_param_dict = {f"EB{0}{i}":[(0,0+i*4,0), 2,1.2,0.6,"lowerleft"] for i in range(5)}
east_wing_beds_param_dict.update({f"EB{1}{i}":[(0,2.8+i*4,0), 2,1.2,0.6,"lowerleft"] for i in range(5)})
east_wing_beds_param_dict.update({f"EB{2}{i}":[(0+i*4,27,0), 1.2,2,0.6,"lowerleft"] for i in range(3)})
east_wing_beds_param_dict.update({f"EB{3}{i}":[(2.8+i*4,27,0), 1.2,2,0.6,"lowerleft"] for i in range(3)})

west_wing_beds_param_dict = {f"WB{0}{i}":[(36.6,0+i*3.3,0), 2,1.2,0.6,"lowerleft"] for i in range(6)}
west_wing_beds_param_dict.update({f"WB{1}{i}":[(25.4+i*3.3,25.6,0), 1.2,2,0.6,"lowerleft"] for i in range(4)})

east_wing_table_param_dict = {f"ET{0}{i}":[(3.5,0+i*4,0), 1.5,0.7,0.6,"lowerleft"] for i in range(5)}
east_wing_table_param_dict.update({f"ET{1}{i}":[(3.5,3.3+i*4,0), 1.5,0.7,0.6,"lowerleft"] for i in range(5)})
east_wing_table_param_dict.update({f"ET{2}{i}":[(0+i*4,24,0), 0.7,1.5,0.6,"lowerleft"] for i in range(3)})
east_wing_table_param_dict.update({f"ET{3}{i}":[(3.3+i*4,24,0), 0.7,1.5,0.6,"lowerleft"] for i in range(3)})

west_wing_table_param_dict = {f"WT{0}{i}":[(33.6,0+i*3.3,0), 1.5,0.7,0.6,"lowerleft"] for i in range(6)}
west_wing_table_param_dict.update({f"WT{1}{i}":[(25.4+i*3.3,22.6,0), 0.7,1.5,0.6,"lowerleft"] for i in range(4)})

east_wing_chair_param_dict = {f"EC{0}{i}":[(4,0.8+i*4,0), 0.5,0.5,0.6,"lowerleft"] for i in range(5)}
east_wing_chair_param_dict.update({f"EC{1}{i}":[(4,2.7+i*4,0), 0.5,0.5,0.6,"lowerleft"] for i in range(5)})
east_wing_chair_param_dict.update({f"EC{2}{i}":[(0.8+i*4,24.5,0), 0.5,0.5,0.6,"lowerleft"] for i in range(3)})
east_wing_chair_param_dict.update({f"EC{3}{i}":[(2.7+i*4,24.5,0), 0.5,0.5,0.6,"lowerleft"] for i in range(3)})

west_wing_chair_param_dict = {f"WC{0}{i}":[(34.1,0.8+i*3.3,0), 0.5,0.5,0.6,"lowerleft"] for i in range(6)}
west_wing_chair_param_dict.update({f"WC{1}{i}":[(26.2+i*3.3,23.1,0), 0.5,0.5,0.6,"lowerleft"] for i in range(4)})

dining_room_furniture_param_dict = {"DR1T":[(12,5.25,0),1,1,0.6,"lowerleft"],
                                    "DR2T":[(27,5.25,0),1,1,0.6,"lowerleft"],
                                    "DR1S1":[(11.75,7.05,0),1.5,0.8,0.6,"lowerleft"],
                                    "DR1S2":[(11.75,3.85,0),1.5,0.8,0.6,"lowerleft"],
                                    "DR1S3":[(10.6,5.25,0),0.8,1.5,0.6,"lowerleft"],
                                    "DR1S4":[(13.6,5.25,0),0.8,1.5,0.6,"lowerleft"],
                                    "DR2S1":[(26.75,7.05,0),1.5,0.8,0.6,"lowerleft"],
                                    "DR2S2":[(26.75,3.85,0),1.5,0.8,0.6,"lowerleft"],
                                    "DR2S3":[(25.6,5.25,0),0.8,1.5,0.6,"lowerleft"],
                                    "DR2S4":[(28.6,5.25,0),0.8,1.5,0.6,"lowerleft"],
                                    "DR1BT": [(11.5,12.75,0),2,5,0.6,"lowerleft"],
                                    "DR2BT": [(26.5,12.75,0),2,5,0.6,"lowerleft"]
                                    }
dining_room_furniture_param_dict.update({f"DR1BTC{i}":[(10.8,13+i*1,0), 0.5,0.5,0.6,"lowerleft"] for i in range(5)})
dining_room_furniture_param_dict.update({f"DR1BTC{6+i}":[(13.7,13+i*1,0), 0.5,0.5,0.6,"lowerleft"] for i in range(5)})
dining_room_furniture_param_dict.update({f"DR1BTC{11+i}":[(11.75+i*1,12.05,0), 0.5,0.5,0.6, "lowerleft"] for i in range(2)})
dining_room_furniture_param_dict.update({f"DR1BTC{13+i}":[(11.75+i*1,17.95,0), 0.5,0.5,0.6, "lowerleft"] for i in range(2)})

dining_room_furniture_param_dict.update({f"DR2BTC{i}":[(25.8,13+i*1,0), 0.5,0.5,0.6, "lowerleft"] for i in range(5)})
dining_room_furniture_param_dict.update({f"DR2BTC{6+i}":[(28.7,13+i*1,0), 0.5,0.5,0.6, "lowerleft"] for i in range(5)})
dining_room_furniture_param_dict.update({f"DR2BTC{11+i}":[(26.75+i*1,12.05,0), 0.5,0.5,0.6, "lowerleft"] for i in range(2)})
dining_room_furniture_param_dict.update({f"DR2BTC{13+i}":[(26.75+i*1,17.95,0), 0.5,0.5,0.6, "lowerleft"] for i in range(2)})

atrium_furniture_param_dict = {"B1":[(16,4,0), 0.8,4,0.6,"lowerleft"],
                               "B2":[(23.2,4,0), 0.8,4,0.6,"lowerleft"],
                               "B3":[(16,16,0), 0.8,4,0.6,"lowerleft"],
                               "B4":[(23.2,16,0), 0.8,4,0.6,"lowerleft"],
                               "T1":[(17,5.5,0), 0.5,1,0.6,"lowerleft"],
                               "T2":[(22.5,5.5,0), 0.5,1,0.6,"lowerleft"],
                               "NT": [(19,18,0), 3, 2,0.6,"lowerleft"],
                               "NC": [(20.25,17.3,0), 0.5,0.5,0.6,"lowerleft"],
                                }

mis_room_furniture_param_dict = {"SRT":[(14,30.65,0),2,1,0.6,"lowerleft"],
                                 "SRC1":[(14.25,29.95,0), 0.5,0.5,0.6,"lowerleft"],
                                 "SRC2":[(15.25,29.95,0), 0.5,0.5,0.6,"lowerleft"],
                                 "SRC3":[(14.25,32.05,0), 0.5,0.5,0.6,"lowerleft"],
                                 "SRC4":[(15.25,32.05,0), 0.5,0.5,0.6,"lowerleft"],
                                 "SRC5": [(13.3,30.9,0),0.5,0.5,0.6,"lowerleft" ],
                                 "SRC6": [(16.2,30.9,0),0.5,0.5,0.6,"lowerleft" ],
                                 "LRT": [(19,30.9,0), 3,1,0.6,"lowerleft"]
                                 
                                 }

furniture_param_dict = {**east_wing_beds_param_dict,**west_wing_beds_param_dict,
                        **east_wing_table_param_dict, **west_wing_table_param_dict,
                        **east_wing_chair_param_dict, **west_wing_chair_param_dict,
                        **dining_room_furniture_param_dict, **atrium_furniture_param_dict,
                        **mis_room_furniture_param_dict
                        }

# %%
furniture_dict = {}
for key, val in furniture_param_dict.items():
    origin = Vertex.ByCoordinates(*val[0])
    furniture = Cell.Prism(origin=origin, width=val[1], length=val[2], height=val[3], placement=val[4])
    furniture_dict[key] = furniture
furniture = list(furniture_dict.values())

# %%
# Topology.Show(all_walls, list(furniture_dict.values()))

# %%
furn_cluster = Cluster.ByTopologies(furniture)
doors_cluster = Cluster.ByTopologies(doors)

# %%
height = 0.3
wall_vertices = Topology.Vertices(all_walls)
wall_vertices_x = [Vertex.X(i) for i in wall_vertices]
wall_vertices_y = [Vertex.Y(i) for i in wall_vertices]
x_centre = (max(wall_vertices_x)+min(wall_vertices_x))/2
y_centre = (max(wall_vertices_y)+min(wall_vertices_y))/2
width = max(wall_vertices_x)-min(wall_vertices_x)
length = max(wall_vertices_y)-min(wall_vertices_y)
# create the face bounded by walls
rect = Face.Rectangle(Vertex.ByCoordinates(x_centre,y_centre,height), width=width+2, length=length+2)
ob = Face.Wire(rect) #Outer boundary
floorplan = Topology.SelfMerge(Topology.Difference(rect, all_walls))
furniture_face = Topology.Difference(rect, furn_cluster)
furniture_vertices = Topology.Vertices(furniture_face)
floorplan_furniture = Topology.SelfMerge(Topology.Difference(floorplan, furn_cluster))
faces = Topology.Faces(floorplan_furniture)
final_face = faces[1]

# %%
def create_viewpoints(req_furn_keys, furn_dict, rect_floor_face):
    req_furn_cluster =  Cluster.ByTopologies([value for key, value in furn_dict.items() if key in req_furn_keys ])
    req_furn_face = Topology.Difference(rect_floor_face, req_furn_cluster)
    viewpoints = []
    req_furniture_faces = [req_furn_face]
    for face in req_furniture_faces:
        if Face.Area(face)>2:
            edges = Face.Edges(face)
            for edge in edges:
                if Edge.Length(edge)>2 and Edge.Length(edge)<10:
                    for i in range(5):
                        vertex = Edge.VertexByParameter(edge,i/5)
                        viewpoints.append(vertex)
                elif Edge.Length(edge)<=2:
                    for i in range(2):
                        vertex = Edge.VertexByParameter(edge,i/2)
                        viewpoints.append(vertex)

    items = Topology.Translate(Cluster.ByTopologies(viewpoints,silent=True),z=-height)

    
    return items


dining_atrium_furn_keys = list(dining_room_furniture_param_dict.keys()) + list(atrium_furniture_param_dict.keys())
dining_atrium_items = create_viewpoints(dining_atrium_furn_keys, furniture_dict, rect)

nursed_station_furn_keys = ['NT','NC']
nurses_station_items = create_viewpoints(nursed_station_furn_keys, furniture_dict, rect)

# %%
dic = CellComplex.Decompose(house)
ivf = dic['internalVerticalFaces']
inner_vertex_coords = []
for i,face in enumerate(ivf):
    for vertex in Face.Vertices(face):
        inner_vertex_coords.append([i,Vertex.X(vertex), Vertex.Y(vertex),0])

walls_coords_df = topo_to_gmsh_format(inner_vertex_coords)

doors_coords = []
for i, dr in enumerate(doors):
    for vertex in Face.Vertices(dr):
        doors_coords.append([i,Vertex.X(vertex), Vertex.Y(vertex), Vertex.Z(vertex)])
doors_coords_df = topo_to_gmsh_format(doors_coords)

furniture_coords = []
for i, fur in enumerate(furniture):
    for vertex in Cell.Vertices(fur):
        furniture_coords.append([i,Vertex.X(vertex), Vertex.Y(vertex), Vertex.Z(vertex)])

furniture_coords_df = topo_to_gmsh_format(furniture_coords)


# %%
dic = CellComplex.Decompose(house)
outer_vertex_coords = []
for i,face in enumerate(dic['externalVerticalFaces']):
    for vertex in Face.Vertices(face):
        outer_vertex_coords.append([i,Vertex.X(vertex), Vertex.Y(vertex),0])
outer_walls = topo_to_gmsh_format(outer_vertex_coords)

# %%
# location in atrium and dininig room for resident schedule
Topology.ExportToBREP(Cluster.ByTopologies(dining_atrium_items,silent=True), "items.brep", overwrite=True)

# location at nurses station for staff schedule
Topology.ExportToBREP(Cluster.ByTopologies(nurses_station_items,silent=True), "nursing_station_items.brep", overwrite=True)


Topology.ExportToBREP(final_face, path="graph_face.brep", overwrite=True)
pickle.dump({"walls_coords":walls_coords_df,
            "doors_coords_df":doors_coords_df,
            "furniture_coords_df":furniture_coords_df,
            "outer_walls_df": outer_walls
            },
            open(f"topology.pkl","wb"))

# %%
pickle.dump({"east_wing_beds_param_dict":east_wing_beds_param_dict,
            "west_wing_beds_param_dict": west_wing_beds_param_dict,
            "dining_room_furniture_param_dict":dining_room_furniture_param_dict,
            "east_wing_double_br_param_dict": east_wing_double_br_param_dict,
            "west_wing_single_br_param_dict":west_wing_single_br_param_dict,
            'mis_room_furniture_param_dict':mis_room_furniture_param_dict,
            'atrium_furniture_param_dict':atrium_furniture_param_dict,
            "east_wing_chair_param_dict":east_wing_chair_param_dict,
            "west_wing_chair_param_dict":west_wing_chair_param_dict
            },
            open(f"topology_agents.pkl","wb")
            )

