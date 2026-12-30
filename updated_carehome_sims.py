# # %% [markdown]
# # # Topology generation

# # %%
# from topologicpy.Vertex import Vertex
# from topologicpy.Edge import Edge
# from topologicpy.Wire import Wire
# from topologicpy.Face import Face
# from topologicpy.Shell import Shell
# from topologicpy.Cell import Cell
# from topologicpy.CellComplex import CellComplex
# from topologicpy.Cluster import Cluster
# from topologicpy.Topology import Topology
# from topologicpy.Graph import Graph
# from topologicpy.Dictionary import Dictionary
# from topologicpy.Vector import Vector
# from topologicpy.Helper import Helper
# from topologicpy.Plotly import Plotly
# import numpy as np
# import pandas as pd
# nan = np.nan
# import topologic_core as topologic
# import pickle
# import random
# import math
# from itertools import chain


# # %%
# def topo_to_gmsh_format(object_coords_ls):
    
#     object_coords_df = pd.DataFrame(object_coords_ls, 
#                                 columns=['sn_num','X_coord','Y_coord','Z_coord'])

#     object_coords_df = object_coords_df.groupby('sn_num')\
#         .agg({'X_coord':['min','max'],
#             'Y_coord':['min','max'],
#             'Z_coord':['min','max']}).reset_index()
#     object_coords_df.columns = ['sn_num', 'X_min', 'X_max', 'Y_min', 
#                             'Y_max','Z_min','Z_max']

#     object_coords_df['length1'] = object_coords_df['X_max'] - object_coords_df['X_min']
#     object_coords_df['length2'] = object_coords_df['Y_max'] - object_coords_df['Y_min']
#     object_coords_df['length3'] = object_coords_df['Z_max'] - object_coords_df['Z_min']

#     return object_coords_df


# # %%
# east_wing_double_br_param_dict = {f"E{i}": [(0, i*4, 0), 7.2, 4, 3] for i in range(5)}                     
# east_wing_double_br_param_dict.update({f"E{5+j}":[(j*4,21.8,0),4,7.2,3 ] for j in range(3)})

# west_wing_single_br_param_dict = {f"W{i}": [(32.8, i*3.3, 0), 5.9, 3.3, 3] for i in range(6)}
# west_wing_single_br_param_dict['W5'] = [(32.8, 16.5, 0), 5.9,3.5,3]
# west_wing_single_br_param_dict.update({f"W{6+j}":[(25.5+j*3.3,21.8,0),3.3,5.8,3 ] for j in range(4)})

# mis_rooms_param_dict = {"LS":[(8, 29, 0), 4, 2.5, 3],
#                        "SR":[(12, 29.4, 0), 6, 3.5, 3],
#                        "NS":[(18, 29.4, 0), 5, 3.5, 3],## nurse's room, earlier it was laundary room
#                        "AB":[(23, 29.4, 0), 4, 3.5, 3], 
#                        "AWC":[(27, 29.4, 0), 3.5, 3.5, 3],
#                        "KT": [(30.5, 29.4, 0), 8.2, 3.5, 3], ## new addition of kitchen
#                        "DR":[(9,12,0),22,8,3 ], ## combined dining room
#                        "LR1":[(9,1,0),7,11,3 ], ## combine lounge area
#                        "LR2":[(24,1,0), 7, 11,3],
#                        "AT":[(16,0,0),8,12,3]
#                        }

# corridor_param_dict = {"EC1":[(7.2,0,0),1.8,20,3],
#                        "EC2":[(0,20,0),12,1.8,3],
#                        "WC1":[(31,0,0), 1.8,20,3],
#                        "WC2":[(25.5,20,0),13.2,1.8,3],
#                        "SC1":[(12, 20,0),13.5,7.6,3],
#                        "SC2":[(12,27.6,0),26.7, 1.8,3]
#                        }

# all_br_param_dict = {**east_wing_double_br_param_dict, 
#                      **west_wing_single_br_param_dict, 
#                      **corridor_param_dict,
#                      **mis_rooms_param_dict}

# # %%
# br_dict = {}
# for key, val in all_br_param_dict.items():
#     origin = Vertex.ByCoordinates(*val[0])
#     br = Cell.Prism(origin=origin, width=val[1], length=val[2], height=val[3], placement="lowerleft")
#     br_dict[key] = br

# house = CellComplex.ByCells(list(br_dict.values())) 

# # %%
# # Topology.Show(house)

# # %%
# east_wing_doors_param_dict = { f"ED{i}":[(7.2,2.5+i*4,0.05), 2.1,1,"lowerleft", [0,-1,0], 90] for i in range(5)}
# east_wing_doors_param_dict.update({ f"ED{5+j}":[(2.5+j*4,21.8,0.05), 1,2.1,"lowerleft", [1,0,0], 90] for j in range(3)})

# west_wing_doors_param_dict = { f"WD{i}":[(32.8,2+i*3.3,0.05), 2.1,1,"lowerleft", [0,-1,0], 90] for i in range(6)}
# west_wing_doors_param_dict.update({ f"WD{6+j}":[(25.4+2+j*3.3,21.8,0.05), 1,2.1,"lowerleft", [1,0,0], 90] for j in range(4)})

# cooridor_doors_param_dict = {"WC2D1":[(18.5, 27.6, 0.05), 3,2.1,"lowerleft",[1,0,0],90],
#                                   "EC1D1": [(7.2,20,0), 1.8,3,"lowerleft", [1,0,0], 90],
#                                   "WC1D1": [(31,20,0), 1.8,3,"lowerleft", [1,0,0], 90],
#                                   'EC2D2':[(12,20,0.05), 3,1.8,"lowerleft",[0,-1,0],90],
#                                   'WC1D2':[(25.5,20,0.05),3,1.8,"lowerleft",[0,-1,0],90]
#                                   }

# mis_doors_param_dict = {"LSD": [(12,29+1,0.05), 2.1,1,"lowerleft", [0,-1,0], 90],
#                         "SRD": [(12+3,29.4,0.05), 1,2.1,"lowerleft", [1,0,0], 90],
#                         "LRD": [(18+2.5,29.4,0.05), 1,2.1,"lowerleft", [1,0,0], 90],
#                         "ABD": [(23+2,29.4,0.05), 1,2.1,"lowerleft", [1,0,0], 90],
#                         "AWCD": [(27+2,29.4,0.05), 1,2.1,"lowerleft", [1,0,0], 90],
#                         "KFD":[(33,29.4, 0.05), 2,2.1,"lowerleft",[1,0,0],90],
#                         "KBD":[(33,32.9,0.05),1,2.1,"lowerleft",[1,0,0],90],
#                         "DR1D1": [(9,6,0.05), 2.1,1,"lowerleft", [0,-1,0], 90],
#                         "DR1D2": [(9,18,0.05), 2.1,1,"lowerleft", [0,-1,0], 90],
#                         "DR2D1": [(31,6,0.05), 2.1,1,"lowerleft", [0,-1,0], 90],
#                         "DR2D2": [(31,17.8,0.05), 2.1,1,"lowerleft", [0,-1,0], 90],
#                         "ATD1": [(16,10,0.05), 2.2,1,"lowerleft", [0,-1,0], 90],
#                         "ATD2": [(24,10,0.05), 2.2,1,"lowerleft", [0,-1,0], 90],
#                         "ATD3": [(18.5,0,0.05),3, 2.1,"lowerleft", [1,0,0], 90],
#                         "ATD4": [(18.5,20,0.05), 3,2.1,"lowerleft", [1,0,0], 90],
#                         }

# doors_param_dict = {**east_wing_doors_param_dict, **west_wing_doors_param_dict, **mis_doors_param_dict,
#                     **cooridor_doors_param_dict
#                     }

# # %%
# door_dict = {}
# for key, val in doors_param_dict.items():
#     orig = Vertex.ByCoordinates(*val[0])
#     d = Face.Rectangle(origin=orig, width=val[1], length=val[2], placement=val[3])
#     d = Topology.Rotate(d, origin=orig, axis = val[4], angle=val[5])
#     door_dict[key] = d

# # %%
# doors = list(door_dict.values())

# # %%
# # Topology.Show(house,doors)

# # %%
# house1 = Topology.AddApertures(house, doors, exclusive=True, subTopologyType="face", tolerance=0.001)

# interior_wall_thickness = 0.1
# dic = CellComplex.Decompose(house1)
# ivf = dic['internalVerticalFaces']
# ivf = [Cell.ByThickenedFace(x, interior_wall_thickness, tolerance=0.01) for x in ivf]
# interior_walls = ivf[0]
# for wall in ivf[1:]:
#     interior_walls = Topology.Union(interior_walls, wall)
# cells = Topology.Cells(interior_walls)
# # interior_walls = [Cell.ByFaces(Topology.Faces(Topology.RemoveCoplanarFaces(cell)), tolerance=0.0001, ) for cell in cells]
# interior_walls = cells

# # %%
# # Topology.Show(cells)

# # %%
# cutters = [Cell.ByThickenedFace(f, thickness=0.3) for f in doors]
# cluster = Cluster.ByTopologies(cutters)
# interior_walls02 = Topology.Difference(Cluster.ByTopologies(interior_walls), cluster)

# # %%
# # Topology.Show(interior_walls02)

# # %%
# bhf = dic['bottomHorizontalFaces']
# shell = Shell.ByFaces(bhf)
# horiz_slab = Face.ByShell(shell)
# wire = Wire.RemoveCollinearEdges(Face.Wire(horiz_slab), angTolerance=2)
# ext_offset = Wire.ByOffset(wire, offset=0.3)
# face = Face.ByWires(ext_offset, [wire])
# normal = Face.Normal(face)
# if normal[2] < 0:
#     face = Face.Invert(face)
# normal = Edge.ByFaceNormal(face)
# exterior_walls02 = Cell.ByThickenedFace(face, thickness=3, bothSides=False, tolerance=0.001)

# interior_walls03 = Topology.Difference(interior_walls02, exterior_walls02)
# all_walls = Topology.Union(exterior_walls02, interior_walls03)

# # %%
# # Topology.Show(all_walls)

# # %%
# east_wing_beds_param_dict = {f"EB{0}{i}":[(0,0+i*4,0), 2,1.2,0.6,"lowerleft"] for i in range(5)}
# east_wing_beds_param_dict.update({f"EB{1}{i}":[(0,2.8+i*4,0), 2,1.2,0.6,"lowerleft"] for i in range(5)})
# east_wing_beds_param_dict.update({f"EB{2}{i}":[(0+i*4,27,0), 1.2,2,0.6,"lowerleft"] for i in range(3)})
# east_wing_beds_param_dict.update({f"EB{3}{i}":[(2.8+i*4,27,0), 1.2,2,0.6,"lowerleft"] for i in range(3)})

# west_wing_beds_param_dict = {f"WB{0}{i}":[(36.6,0+i*3.3,0), 2,1.2,0.6,"lowerleft"] for i in range(6)}
# west_wing_beds_param_dict.update({f"WB{1}{i}":[(25.4+i*3.3,25.6,0), 1.2,2,0.6,"lowerleft"] for i in range(4)})

# east_wing_table_param_dict = {f"ET{0}{i}":[(3.5,0+i*4,0), 1.5,0.7,0.6,"lowerleft"] for i in range(5)}
# east_wing_table_param_dict.update({f"ET{1}{i}":[(3.5,3.3+i*4,0), 1.5,0.7,0.6,"lowerleft"] for i in range(5)})
# east_wing_table_param_dict.update({f"ET{2}{i}":[(0+i*4,24,0), 0.7,1.5,0.6,"lowerleft"] for i in range(3)})
# east_wing_table_param_dict.update({f"ET{3}{i}":[(3.3+i*4,24,0), 0.7,1.5,0.6,"lowerleft"] for i in range(3)})

# west_wing_table_param_dict = {f"WT{0}{i}":[(33.6,0+i*3.3,0), 1.5,0.7,0.6,"lowerleft"] for i in range(6)}
# west_wing_table_param_dict.update({f"WT{1}{i}":[(25.4+i*3.3,22.6,0), 0.7,1.5,0.6,"lowerleft"] for i in range(4)})

# east_wing_chair_param_dict = {f"EC{0}{i}":[(4,0.8+i*4,0), 0.5,0.5,0.6,"lowerleft"] for i in range(5)}
# east_wing_chair_param_dict.update({f"EC{1}{i}":[(4,2.7+i*4,0), 0.5,0.5,0.6,"lowerleft"] for i in range(5)})
# east_wing_chair_param_dict.update({f"EC{2}{i}":[(0.8+i*4,24.5,0), 0.5,0.5,0.6,"lowerleft"] for i in range(3)})
# east_wing_chair_param_dict.update({f"EC{3}{i}":[(2.7+i*4,24.5,0), 0.5,0.5,0.6,"lowerleft"] for i in range(3)})

# west_wing_chair_param_dict = {f"WC{0}{i}":[(34.1,0.8+i*3.3,0), 0.5,0.5,0.6,"lowerleft"] for i in range(6)}
# west_wing_chair_param_dict.update({f"WC{1}{i}":[(26.2+i*3.3,23.1,0), 0.5,0.5,0.6,"lowerleft"] for i in range(4)})

# # %%


# atrium_furniture_param_dict = {
#                                "RD":[(17,2,0), 1.5,3,1,"lowerleft"],
#                                "B2":[(23.2,4,0), 0.8,4,0.6,"lowerleft"],
#                                "T2":[(22.5,5.5,0), 0.5,1,0.6,"lowerleft"],
#                                "RC": [(16.25,3.75,0), 0.5,0.5,0.6,"lowerleft"],
#                                 }

# mis_room_furniture_param_dict = {"SRT":[(14,30.65,0),2,1,0.6,"lowerleft"],
#                                  "SRC1":[(14.25,29.95,0), 0.5,0.5,0.6,"lowerleft"],
#                                  "SRC2":[(15.25,29.95,0), 0.5,0.5,0.6,"lowerleft"],
#                                  "SRC3":[(14.25,32.05,0), 0.5,0.5,0.6,"lowerleft"],
#                                  "SRC4":[(15.25,32.05,0), 0.5,0.5,0.6,"lowerleft"],
#                                  "SRC5": [(13.3,30.9,0),0.5,0.5,0.6,"lowerleft" ],
#                                  "SRC6": [(16.2,30.9,0),0.5,0.5,0.6,"lowerleft" ],
#                                  "LRT": [(19,30.9,0), 3,1,0.6,"lowerleft"],
#                                  "NRT": [(32,30.9,0), 3,1, 0.6, "lowerleft"],
#                                  }




# # %%
# # =========================
# # Parameters
# # =========================
# # Table
# table_radius = 0.75          # m
# table_thickness = 0.05      # m
# table_height = 0.6        # m (to top surface)

# # Leg
# leg_radius = 0.08           # m (approximate, using square leg)
# leg_width = 0.12            # m (square leg width)
# leg_depth = 0.12            # m
# leg_height = table_height - table_thickness  # from floor to underside of top

# # Chairs
# chair_width = 0.45          # m
# chair_depth = 0.45          # m
# chair_height = 0.6        # m (seat height)

# num_chairs = 5
# distance_from_table_center = 1.0  # m (radius of chair arrangement)

# def create_cuboid(origin, width, depth, height):
#     """Create a cuboid (Cell) with given origin and dimensions."""
#     v_origin = Vertex.ByCoordinates(origin[0], origin[1], origin[2])
#     box = Cell.Prism(
#         origin=v_origin,
#         width=width,
#         length=depth,
#         height=height,
#         placement="center"  # origin is at center of base
#     )
#     return box


# def create_table_with_leg(table_center_x=0, table_center_y=0):
#     """Create a circular table top plus a central leg."""
#     # Table top face (circle)
#     z_face = table_height - table_thickness * 0.5
#     v_origin = Vertex.ByCoordinates(table_center_x, table_center_y, z_face)
#     circle_face = Face.Circle(
#         origin=v_origin,
#         radius=table_radius,
#         sides=32,
#         direction=[0, 0, 1],
#         placement="center"
#     )
#     table_top = Cell.ByThickenedFace(
#         face=circle_face,
#         thickness=table_thickness,
#         bothSides=True,
#         reverse=False
#     )

#     # Central leg: a vertical cuboid from z=0 up to underside of top
#     leg_center_z = leg_height * 0.5
#     leg = create_cuboid(
#         origin=[table_center_x, table_center_y, leg_center_z],
#         width=leg_width,
#         depth=leg_depth,
#         height=leg_height
#     )
#     return table_top, leg

# def create_chairs(table_center_x,table_center_y):
#     """Create 6 cuboid chairs arranged circularly around the table."""
#     chairs = []
#     for i in range(num_chairs):
#         theta = 2 * math.pi * i / num_chairs

#         cx = distance_from_table_center * math.cos(theta) + table_center_x
#         cy = distance_from_table_center * math.sin(theta) + table_center_y
#         cz = 0

#         chair = create_cuboid(
#             origin=[cx, cy, cz],
#             width=chair_width,
#             depth=chair_depth,
#             height=chair_height
#         )
#         chairs.append([chair,[cx,cy,cz]])

#     return chairs


# # %%
# dining_fancy_furn = []
# dining_room_chair_param_dict = {}
# chair_cnt = 0
# for i in range(5):
#     table_top, leg = create_table_with_leg(12 + i*4,13.75)
#     tmp_chairs = create_chairs(12 + i*4,13.75)
#     chairs = [ls[0] for ls in tmp_chairs]
#     dining_fancy_furn.append([table_top,leg, chairs])

#     for j,ls in enumerate(tmp_chairs):
#         dining_room_chair_param_dict[f"DT{chair_cnt}C{j}"] = [(ls[1][0]-0.225,ls[1][1]-0.225,0),0.45,0.45,0.6,"lowerleft"]
#     chair_cnt+=1



# for i in [0,1,3,4]:
#     table_top, leg = create_table_with_leg(12+i*4,15+3)
#     tmp_chairs = create_chairs(12+i*4 ,15+3)
#     chairs = [ls[0] for ls in tmp_chairs]
#     dining_fancy_furn.append([table_top,leg, chairs])

#     for j,ls in enumerate(tmp_chairs):
#         dining_room_chair_param_dict[f"DT{chair_cnt}C{j}"] = [(ls[1][0]-0.225,ls[1][1]-0.225,0),0.45,0.45,0.6,"lowerleft"]
#     chair_cnt+=1



# # %%
# furniture_dict = {}
# for i,dininig_tables in enumerate(dining_fancy_furn):
#     furniture_dict[f"DT{i}"] = dininig_tables[0]
#     furniture_dict[f"DTL{i}"] = dininig_tables[1]
#     for j,chair in enumerate(dininig_tables[2]):
#         furniture_dict[f"DT{i}C{j}"] = chair

# # %%

# TV_room_furniture_param_dict = {"TV":[(24.25,2,0),1,2,1,"lowerleft"]}
# TV_room_furniture_param_dict.update({f"TVC{i}{j}":[(26+i*1, 2+j*1,0), 0.5,0.5,0.6,"lowerleft"] 
#                                         for i in range(5) for j in range(4)})
# TV_room_furniture_param_dict.update({"TVT":[(27,7.5,0),1,2,0.6,"lowerleft"]})
# TV_room_furniture_param_dict.update({f"TVTC{i}{j}":[(25+i*5, 7+j*2,0), 0.5,0.5,0.6,"lowerleft"] 
#                                         for i in range(2) for j in range(3)} )
# TV_room_furniture_param_dict.update({"TVT1":[(27,11,0),0.5,0.5,0.6,"lowerleft"]})


# # %%
# lounge_room_furniture_param_dict = {"LT1":[(12,7.5,0),1,2,0.6,"lowerleft"],
#                                         "LT2":[(12,4,0),1,2,0.6,"lowerleft"],
#                                         "LT2C1":[(13,11,0),0.5,0.5,0.6,'lowerleft'],
#                                         "LT2C2":[(12,2,0),0.5,0.5,0.6,'lowerleft']
#                                         }
# lounge_room_furniture_param_dict.update({f"LT1C{i}{j}":[(10+i*5, 2+j*2,0), 0.5,0.5,0.6,"lowerleft"] 
#                                         for i in range(2) for j in range(5)} )

# # %%
# furniture_param_dict = {**east_wing_beds_param_dict,**west_wing_beds_param_dict,
#                         **east_wing_table_param_dict, **west_wing_table_param_dict,
#                         **east_wing_chair_param_dict, **west_wing_chair_param_dict,
#                         **atrium_furniture_param_dict,
#                         **mis_room_furniture_param_dict, **TV_room_furniture_param_dict,
#                         **lounge_room_furniture_param_dict,
#                         }
# for key, val in furniture_param_dict.items():
#     origin = Vertex.ByCoordinates(*val[0])
#     furniture = Cell.Prism(origin=origin, width=val[1], length=val[2], height=val[3], placement=val[4])
#     furniture_dict[key] = furniture


# # %%
# furniture = list(furniture_dict.values())

# # %%
# Topology.Show(all_walls, furniture)

# # %%
# furn_cluster = Cluster.ByTopologies(furniture)
# doors_cluster = Cluster.ByTopologies(doors)

# # %%
# height = 0.3
# wall_vertices = Topology.Vertices(all_walls)
# wall_vertices_x = [Vertex.X(i) for i in wall_vertices]
# wall_vertices_y = [Vertex.Y(i) for i in wall_vertices]
# x_centre = (max(wall_vertices_x)+min(wall_vertices_x))/2
# y_centre = (max(wall_vertices_y)+min(wall_vertices_y))/2
# width = max(wall_vertices_x)-min(wall_vertices_x)
# length = max(wall_vertices_y)-min(wall_vertices_y)
# # create the face bounded by walls
# rect = Face.Rectangle(Vertex.ByCoordinates(x_centre,y_centre,height), width=width+2, length=length+2)
# ob = Face.Wire(rect) #Outer boundary
# floorplan = Topology.SelfMerge(Topology.Difference(rect, all_walls))
# furniture_face = Topology.Difference(rect, furn_cluster)
# furniture_vertices = Topology.Vertices(furniture_face)
# floorplan_furniture = Topology.SelfMerge(Topology.Difference(floorplan, furn_cluster))
# faces = Topology.Faces(floorplan_furniture)
# final_face = faces[1]

# # %%
# # Topology.Show(final_face)

# # %%
# def create_viewpoints(req_furn_keys, furn_dict, rect_floor_face):
#     req_furn_cluster =  Cluster.ByTopologies([value for key, value in furn_dict.items() if key in req_furn_keys ])
#     req_furn_face = Topology.Difference(rect_floor_face, req_furn_cluster)
#     viewpoints = []
#     req_furniture_faces = [req_furn_face]
#     for face in req_furniture_faces:
#         if Face.Area(face)>2:
#             edges = Face.Edges(face)
#             for edge in edges:
#                 if Edge.Length(edge)>2 and Edge.Length(edge)<10:
#                     for i in range(5):
#                         vertex = Edge.VertexByParameter(edge,i/5)
#                         viewpoints.append(vertex)
#                 elif Edge.Length(edge)<=2:
#                     for i in range(2):
#                         vertex = Edge.VertexByParameter(edge,i/2)
#                         viewpoints.append(vertex)

#     items = Topology.Translate(Cluster.ByTopologies(viewpoints,silent=True),z=-height)

    
#     return items


# # %%
# dining_furn_keys = [key for key in furniture_dict.keys() if key.find("DT")>=0]
# lounge_furn_keys = [key for key in furniture_dict.keys() if key.find("LT")>=0]
# TV_furn_keys = [key for key in furniture_dict.keys() if key.find("TV")>=0]
# reception_desk_furn_keys = ['RD','RC']
# reception_seating_furn_keys = ['B2','T2']
# nursing_room_desk = ['LRT']
# kitchen_tabel = ['NRT']

# # %%
# viewpoints_dict = {}
# for key,value in {'dining':dining_furn_keys,'lounge':lounge_furn_keys,
#                   'TV':TV_furn_keys,'reception':reception_desk_furn_keys,
#                   'reception_wait':reception_seating_furn_keys, 'nursing':nursing_room_desk, 'kitchen':kitchen_tabel}.items():
#     viewpoints_dict[key] = create_viewpoints(value, furniture_dict, rect)

# # %%
# # for key,value in viewpoints_dict.items():
# #     print(key, len(Cluster.Vertices(value)))

# # %%
# dic = CellComplex.Decompose(house)
# ivf = dic['internalVerticalFaces']
# inner_vertex_coords = []
# for i,face in enumerate(ivf):
#     for vertex in Face.Vertices(face):
#         inner_vertex_coords.append([i,Vertex.X(vertex), Vertex.Y(vertex),0])

# walls_coords_df = topo_to_gmsh_format(inner_vertex_coords)

# doors_coords = []
# for i, dr in enumerate(doors):
#     for vertex in Face.Vertices(dr):
#         doors_coords.append([i,Vertex.X(vertex), Vertex.Y(vertex), Vertex.Z(vertex)])
# doors_coords_df = topo_to_gmsh_format(doors_coords)

# furniture_coords = []
# for i, fur in enumerate(furniture):
#     for vertex in Cell.Vertices(fur):
#         furniture_coords.append([i,Vertex.X(vertex), Vertex.Y(vertex), Vertex.Z(vertex)])

# furniture_coords_df = topo_to_gmsh_format(furniture_coords)

# # %%
# dic = CellComplex.Decompose(house)
# outer_vertex_coords = []
# for i,face in enumerate(dic['externalVerticalFaces']):
#     for vertex in Face.Vertices(face):
#         outer_vertex_coords.append([i,Vertex.X(vertex), Vertex.Y(vertex),0])
# outer_walls = topo_to_gmsh_format(outer_vertex_coords)


# # %%
# # location in common areas
# for key, value in viewpoints_dict.items():
#     Topology.ExportToBREP(Cluster.ByTopologies(value,silent=True), f"results_updated_carehome/{key}_items.brep", overwrite=True)


# Topology.ExportToBREP(final_face, path="results_updated_carehome/graph_face.brep", overwrite=True)

# pickle.dump({"walls_coords":walls_coords_df,
#             "doors_coords_df":doors_coords_df,
#             "furniture_coords_df":furniture_coords_df,
#             "outer_walls_df": outer_walls
#             },
#             open(f"results_updated_carehome/topology.pkl","wb"))

# # %%
# pickle.dump({"east_wing_beds_param_dict":east_wing_beds_param_dict,
#             "west_wing_beds_param_dict": west_wing_beds_param_dict,
#             "dining_room_furniture_param_dict":dining_room_chair_param_dict,
#             "lounge_room_furniture_param_dict":lounge_room_furniture_param_dict,
#             "TV_room_furniture_param_dict":TV_room_furniture_param_dict,
#             "east_wing_double_br_param_dict": east_wing_double_br_param_dict,
#             "west_wing_single_br_param_dict":west_wing_single_br_param_dict,
#             'mis_room_furniture_param_dict':mis_room_furniture_param_dict,
#             'atrium_furniture_param_dict':atrium_furniture_param_dict,
#             "east_wing_chair_param_dict":east_wing_chair_param_dict,
#             "west_wing_chair_param_dict":west_wing_chair_param_dict
#             },
#             open(f"results_updated_carehome/topology_agents.pkl","wb")
#             )



# # %% [markdown]
# # # Mesh generation

# # %%
# # %%
# import gmsh
# import pickle
# from mpi4py import MPI
# import dolfinx.io.gmsh as gmshio
# from dolfinx.io import XDMFFile
# from dolfinx import geometry,fem,plot

# # %%


# # %%
# ### parameters
# L = 38.7
# W = 32.9
# H = 3
# gdim = 3
# mesh_size = 0.2
# t = 0.1

# # %%
# topology_output = pickle.load(open(f'results_updated_carehome/topology.pkl', 'rb'))
# walls_coords = topology_output['walls_coords']
# doors_coords_df = topology_output['doors_coords_df']
# furniture_coords_df = topology_output['furniture_coords_df']
# outer_walls_df = topology_output["outer_walls_df"]

# # %%
# gmsh.initialize()
# gmsh.option.setNumber("General.Terminal", 0)
# gmsh.model.add("room_with_walls_and_holes")


# # 1. Outer room
# room = gmsh.model.occ.addBox(0,0, 0, L, W, H)

# walls = []
# for index, row in walls_coords.iterrows():

#     if row['length1'] == 0:
#         tag = gmsh.model.occ.addBox(row['X_min'],row['Y_min'],0,t,row['length2'],H)
#     else :
#         tag = gmsh.model.occ.addBox(row['X_min'],row['Y_min'],0,row['length1'],t,H)

#     walls.append(tag)

# for index, row in outer_walls_df.iterrows():

#     if row['length1'] == 0:
#         tag = gmsh.model.occ.addBox(row['X_min'],row['Y_min'],0,0.3,row['length2'],H)
#     else :
#         tag = gmsh.model.occ.addBox(row['X_min'],row['Y_min'],0,row['length1'],0.3,H)

#     walls.append(tag)

# wall_entities = [(3, wall) for wall in walls]

# # # 3. cut out for doors
# doors = []
# for index, row in doors_coords_df.iterrows():
#     if row['length1'] == 0:
#         door = gmsh.model.occ.addBox(row['X_min'],row['Y_min'],row['Z_min'],
#                                     t,row['length2'],row['length3'])
#     elif row['length2'] == 0:
#         door = gmsh.model.occ.addBox(row['X_min'],row['Y_min'],row['Z_min'],
#                                     row['length1'],t,row['length3'])
#     else:
#         door = gmsh.model.occ.addBox(row['X_min'],row['Y_min'],row['Z_min'],
#                                     row['length1'],row['length2'],t)
#     doors.append(door)

# door_entities = [(3, door) for door in doors]

# # # 3. Furniture/holes (cutouts)
# furnitures = []
# for index, row in furniture_coords_df.iterrows():
#     fur = gmsh.model.occ.addBox(row['X_min'],row['Y_min'],row['Z_min'],
#                                     row['length1'],row['length2'],row['length3'])
    
#     furnitures.append(fur)

# furniture_entities = [(3, fur) for fur in furnitures]

# cut_wall_entities, _ = gmsh.model.occ.cut(wall_entities, door_entities, removeObject=True, removeTool=True)

# # 4. Partition room by walls
# volumes, _ = gmsh.model.occ.fragment([(3, room)], cut_wall_entities, removeObject=True, removeTool=True)

# # # 5. Cut out doors and furnitures
# final_volumes, _ = gmsh.model.occ.cut(volumes,  furniture_entities)

# ## removing walls 
# gmsh.model.occ.remove(cut_wall_entities, recursive=True)

# final_volumes_without_walls = gmsh.model.occ.getEntities(3)

# gmsh.model.occ.synchronize()

# # 6. Physical groups
# # All remaining sub-volumes (subdomains)
# subdomain_tags = [v[1] for v in final_volumes_without_walls if v[0] == 3]
# gmsh.model.addPhysicalGroup(3, subdomain_tags, 1)
# gmsh.model.setPhysicalName(3, 1, "Subdomains")

# # # All surfaces
# surface_tags = [s[1] for s in gmsh.model.getEntities(2)]
# gmsh.model.addPhysicalGroup(2, surface_tags, 2)
# gmsh.model.setPhysicalName(2, 2, "Boundaries")

# # # 7. Mesh generation
# gmsh.option.setNumber("Mesh.MeshSizeFactor", mesh_size)
# gmsh.model.mesh.generate(gdim)


# # # 8. Convert to Dolfinx mesh
# mesh_comm = MPI.COMM_WORLD
# output = gmshio.model_to_mesh(
#     gmsh.model, mesh_comm, 0, gdim=gdim
# )
# domain, cell_tags, facet_tags = output.mesh, output.cell_tags, output.facet_tags

# gmsh.finalize()

# # %%
# with XDMFFile(domain.comm, f"results_updated_carehome/mesh.xdmf", "w") as xdmf:
#     xdmf.write_mesh(domain)

# num_cells = domain.topology.index_map(domain.topology.dim).size_global
# print(f"Mesh saved successfully with {num_cells} cells.")

# # # Agents schedule: residents, staff, and visitors

# # %%
# import numpy as np
# import pandas as pd
# nan = np.nan
# import pickle
# import random
# from itertools import chain
# from topologicpy.Vertex import Vertex
# from topologicpy.Topology import Topology
# from pathlib import Path

# # %%
# def compute_bed_loc(bed_key, bed_location):
#     bk = bed_key
#     bl = bed_location[bk]
#     if   "EB0" in bk: loc = [bl[0][j] + bl[j+1] for j in range(3)]
#     elif "EB1" in bk or "EB2" in bk: loc = [bl[0][0] + bl[1], bl[0][1], 1.8]
#     elif "EB3" in bk: loc = list(bl[0])
#     elif "WB0" in bk: loc = [bl[0][0], bl[0][1] + bl[2], 1.8]
#     elif "WB1" in bk: loc = [bl[0][0] + bl[1], bl[0][1], 1.8]
#     loc[-1] = 1.8
#     return loc

# # %%
# topology_agent_dict = pickle.load(open(f"results_updated_carehome/topology_agents.pkl","rb"))
# east_wing_beds_param_dict = topology_agent_dict["east_wing_beds_param_dict"]
# west_wing_beds_param_dict =topology_agent_dict["west_wing_beds_param_dict"]
# dining_room_furniture_param_dict =topology_agent_dict["dining_room_furniture_param_dict"]
# east_wing_double_br_param_dict = topology_agent_dict["east_wing_double_br_param_dict"]
# west_wing_single_br_param_dict = topology_agent_dict["west_wing_single_br_param_dict"]

# mis_room_furniture_param_dict = topology_agent_dict["mis_room_furniture_param_dict"]
# atrium_furniture_param_dict = topology_agent_dict["atrium_furniture_param_dict"]

# # %%
# bed_keys = list(east_wing_beds_param_dict.keys()) + list(west_wing_beds_param_dict.keys())
# bed_location = {**east_wing_beds_param_dict, **west_wing_beds_param_dict}
# bedroom_location = {**east_wing_double_br_param_dict, **west_wing_single_br_param_dict}

# bedroom_chair_location = {**topology_agent_dict["east_wing_chair_param_dict"],
#                            **topology_agent_dict["west_wing_chair_param_dict"]}


# # %%
# import glob
# items_files = glob.glob("results_updated_carehome/*items.brep")
# item_locations = []
# for filepath in items_files:
#     if filepath.replace("_items.brep","").replace("results_updated_carehome/","") in ['TV','lounge']:
#         print(filepath)
#         items = Topology.ByBREPPath(filepath)
#         item_vertices = Topology.Vertices(items)
#         for v in item_vertices:
#             item_locations.append([Vertex.X(v),Vertex.Y(v),0.6])
# activity_locs = {i: loc for i,loc in enumerate(item_locations)}

# # %%
# items_files
# kitchen_locs = {}
# items = Topology.ByBREPPath('results_updated_carehome/kitchen_items.brep')
# item_vertices = Topology.Vertices(items)
# for i,v in enumerate(item_vertices):
#     kitchen_locs[f"K{i}"] = [Vertex.X(v),Vertex.Y(v),0.6]

# nursing_locs = {}
# items = Topology.ByBREPPath('results_updated_carehome/nursing_items.brep')
# item_vertices = Topology.Vertices(items)
# for i,v in enumerate(item_vertices):
#     nursing_locs[f"N{i}"] = [Vertex.X(v),Vertex.Y(v),0.6]

# reception_locs = {}
# items = Topology.ByBREPPath('results_updated_carehome/reception_wait_items.brep')
# item_vertices = Topology.Vertices(items)
# for i,v in enumerate(item_vertices):
#     reception_locs[f"R{i}"] = [Vertex.X(v),Vertex.Y(v),0.6]

# staff_room_keys = [key for key in mis_room_furniture_param_dict.keys() if key.find("SRT")>=0 or key.find("SRC")>=0]
# dining_lounge_mis_keys = list(dining_room_furniture_param_dict.keys()) + list(atrium_furniture_param_dict.keys()) + list(activity_locs.keys()) + staff_room_keys 

# # %%
# schedule_df = pd.read_csv("results_updated_carehome/schedule_df.csv").drop(columns = ['start_time_lag','lag_diff','Visitor'])

# # %%
# ### bedroom assignment
# res_names = schedule_df[schedule_df.AgentType == 'Resident']['AgentName'].unique()
# bedroom_assignment = {res_names[i]:[bed_keys[i], compute_bed_loc(bed_keys[i],bed_location)] for i in range(len(res_names))}

# ### dining chair assignment
# dining_chair_keys = list(dining_room_furniture_param_dict.keys())
# occupied_dining_chairs = []
# dining_chair_assignment = {}
# for i,res in enumerate(res_names):
#     if res.find("RBR")<0:
#         options = [key for key in dining_chair_keys if key not in occupied_dining_chairs]
#         chosen = random.sample(options, 1)[0]
#         occupied_dining_chairs.append(chosen)
#         dining_chair_assignment[res] = [chosen, dining_room_furniture_param_dict[chosen][0]]

# ### lounge chair assignment
# ## morning activity
# lounge_chair_keys = list(activity_locs.keys())
# occupied_lounge_morning_chairs = []
# morning_lounge_chair_assignment = {}
# for i,res in enumerate(res_names):  
#     if res.find("RBR")<0:
#         options = [key for key in lounge_chair_keys if key not in occupied_lounge_morning_chairs]
#         chosen = random.sample(options, 1)[0]
#         occupied_lounge_morning_chairs.append(chosen)
#         morning_lounge_chair_assignment[res] = [chosen, activity_locs[chosen]]

# ## evening activity
# lounge_chair_keys = list(activity_locs.keys())
# occupied_lounge_evening_chairs = []
# evening_lounge_chair_assignment = {}
# for i,res in enumerate(res_names):  
#     if res.find("RBR")<0:
#         options = [key for key in lounge_chair_keys if key not in occupied_lounge_evening_chairs]
#         chosen = random.sample(options, 1)[0]
#         occupied_lounge_evening_chairs.append(chosen)
#         evening_lounge_chair_assignment[res] = [chosen, activity_locs[chosen]]

# # %%
# schedule_df['Location'] = 'NA'
# schedule_df['Coordinates'] = 'NA'

# # %%
# def get_location(loc, activity, agent):
#     if loc == 'bedroom':
#         return bedroom_assignment[agent][0]
#     elif loc == 'dining':
#         return dining_chair_assignment[agent][0]
#     elif loc == 'lounge':
#         if activity in ['morning_activity','morning_visit']:
#             return morning_lounge_chair_assignment[agent][0]
#         elif activity in ['evening_activity','evening_visit']:
#             return evening_lounge_chair_assignment[agent][0]
#     else: return 'NA'

# schedule_df['Location'] = schedule_df[['location','Activity Name','AgentName','AgentType']].apply(lambda x : get_location(x['location'],x['Activity Name'],x['AgentName']) if x['AgentType'] == 'Resident' else 'NA', axis=1)

# # %%
# def get_location_staff(res_loc, activity, agent):
#     if res_loc.find("_")>=0 and res_loc not in ['nursing_room','staff_room','dining_lounge_mis','main_gate']:
#         # print(res_loc)
#         res, loc = res_loc.split("_")
#         if loc == 'bedroom' or activity.find("routine")>=0:
#             return bedroom_assignment[res][0]
#         elif loc == 'dining':
#             return dining_chair_assignment[res][0]
#         elif loc == 'lounge':
#             if activity.find("morning_activity") >=0 or activity.find("morning_rest")>=0 or activity.find("morning_visit")>=0:
#                 return morning_lounge_chair_assignment[res][0]
#             elif activity.find("evening_activity") >=0 or activity.find("evening_rest")>=0 or activity.find("evening_visit")>=0:
#                 return evening_lounge_chair_assignment[res][0]
#     elif res_loc.find("_")<0 and activity.find("routine")>=0:
#         return bedroom_assignment[res_loc][0]
#     elif res_loc.find("_")<0 and res_loc == 'dining':
#         return random.sample(dining_chair_keys, k = 1)[0]
#     elif res_loc.find("_")<0 and res_loc == 'lounge':
#         return random.sample(lounge_chair_keys, k = 1)[0]
#     elif res_loc.find("_")>=0 and res_loc == 'nursing_room':
#         return random.sample(list(nursing_locs.keys()), k = 1)[0]
#     elif res_loc.find("_")<0 and res_loc == 'kitchen':
#         return random.sample(list(kitchen_locs.keys()), k = 1)[0]
#     elif res_loc.find("_")>=0 and res_loc == 'staff_room':
#         return random.sample(staff_room_keys, k = 1)[0]
#     elif res_loc.find("_")>=0 and res_loc == 'dining_lounge_mis':
#         return random.sample(dining_lounge_mis_keys, k = 1)[0]
#     elif res_loc.find("_")<0 and res_loc == 'reception':
#         return random.sample(list(reception_locs.keys()), k = 1)[0]
#     elif res_loc == 'main_gate':
#         return 'MG'
#     else: return 'NA'

# schedule_df['Location'] = schedule_df[['location','Activity Name','AgentName','AgentType','Location']].apply(lambda x : get_location_staff(x['location'],x['Activity Name'],x['AgentName'])
#                                                                                                    if x['AgentType'] != 'Resident' else x['Location'], axis=1)

# # %%
# loc_coordinate_map = { **activity_locs, **kitchen_locs, **reception_locs, **nursing_locs, 
#                         **{key: value[0] for key,value in mis_room_furniture_param_dict.items()},
#                         **{key: value[0] for key,value in dining_room_furniture_param_dict.items()},
#                         **{key: value[0] for key,value in atrium_furniture_param_dict.items()},
#                         **{value[0]:value[1] for key,value in bedroom_assignment.items()},
#                         **{"MG":[20,1,0]}
#                     }                       

# # %%
# schedule_df['Coordinates'] = schedule_df['Location'].apply(lambda x: loc_coordinate_map[x])

# # %%
# schedule_df['Start_Time'] = schedule_df['Start_Time'].round(2)
# schedule_df['End_Time'] = schedule_df['End_Time'].round(2)

# schedule_df['Coordinates'] = schedule_df['Coordinates'].apply(lambda x: [x[0],x[1], 1.8])

# # # Agent creation

# # %%
# from topologicpy.Wire import Wire
# from topologicpy.Vertex import Vertex
# from topologicpy.Helper import Helper
# from topologicpy.Graph import Graph
# from topologicpy.Cluster import Cluster
# from topologicpy.Topology import Topology
# from topologicpy.Dictionary import Dictionary
# from topologicpy.Face import Face
# from topologicpy.Shell import Shell
# import numpy as np
# nan = np.nan
# import pickle
# from tqdm import tqdm
# import argparse


# # %%
# start_time      = 7*3600
# end_time        = 21*3600
# time_step       = 60
# gdim            = 3
# dm              = 100
# edgekey         = "length"

# # agent_sche_df = pickle.load(open(f"schedule_df.pkl","rb"))
# agent_sche_df = schedule_df.copy()
# graph_face = Topology.ByBREPPath(f"results_updated_carehome/graph_face.brep")


# # %%
# agent_sche_df['Start_Time'] *= 3600
# agent_sche_df['End_Time'] *= 3600

# # %%
# class individual:
#     def __init__(self, name="Untitled", infectious=False, mu=0.065, dm=100, rep=None, speed=1.5, 
#                  eta=0, schedule=None, event_list=None, trajectory=None, height = 1.8, edgeKey = "length",
#                    agent_type = "resident"):
#         self.name = name
#         self.infectious = infectious
#         self.rep = rep
#         self.speed = speed
#         self.schedule = schedule
#         self.event_list = event_list if event_list is not None else []      # corresponding to time_steps
#         self.trajectory = trajectory if trajectory is not None else []      # corresponding to time_steps
#         self.location = None                # current location
#         self.path = None                    # current path
#         self.event = None                   # current event
#         self.mu = mu
#         self.dm = dm
#         self.I = np.log(0.5)/(-dm)
#         self.eta = eta                      # mask efficiency, 0 for not wearing a mask
#         self.virus_load = np.array([0])
#         self.risk = np.array([0])
#         self.height = height                # height of the individual
#         self.edgeKey = edgeKey
#         self.type = agent_type
        
#     def get_current_event(self, current_time):
#         current_event = None
#         # Compute target_location based on current_time. Where should this agent be?
#         events = self.schedule.events #The events are sorted by start time and duration.
#         for event in events:
#             start_time = event.start_time
#             end_time = event.end_time
#             if start_time <= current_time < end_time:
#                 current_event = event
#                 break
#         if current_event:
#             return current_event
#         else:
#             return None
    
#     def get_current_position(self, current_time, previous_time, graph):
#         # Based on current time, the agent can be at one of two events or travelling between them.
#         self.event = self.get_current_event(current_time)
#         # Set the default status of the agent as stationary
#         self.moving = False
#         if self.event:
#             previous_event = self.get_current_event(previous_time)
#             if self.schedule.events.index(self.event) == len(self.schedule.events) - 1:
#                 return Graph.NearestVertex(graph, Vertex.ByCoordinates(self.event.location))
#             target_event = self.schedule.events[self.schedule.events.index(self.event)+1]
#             # path: get positions, find nearest vertex, compute shortest distance
#             current_location = self.event.location
#             c_vertex = Graph.NearestVertex(graph, Vertex.ByCoordinates(current_location))
#             if self.path == None or self.event!=previous_event:
#                 target_location = target_event.location
#                 t_vertex = Graph.NearestVertex(graph, Vertex.ByCoordinates(target_location))
#                 self.path = Graph.ShortestPath(graph, c_vertex, t_vertex, edgeKey=self.edgeKey)
#             if not self.path == None:
#                 distance = Wire.Length(self.path)
#                 if distance == None:
#                     distance = 0
#                 # agent needs to be at target_event at its start time.
#                 duration = distance/self.speed
#                 # find out the time to leave (tl) = target_event.start_time - duration.
#                 time_to_leave = target_event.start_time - duration
#                 # If tl is larger than or equal to current_time then return the current_event's position.
#                 if time_to_leave >= current_time:
#                     return c_vertex # It is not time to leave yet.
#                 elif current_time >= target_event.start_time:
#                     return Graph.NearestVertex(graph, Vertex.ByCoordinates(target_event.location))
#                 else:
#                     # Find the fraction by dividing (current_time - tl)/duration. Call that u.
#                     # Find a vertex on the shortest path by using Wire.VertexByParameter(path, u)
#                     self.moving = True
#                     u = (current_time - time_to_leave)/duration
#                     if u>1:
#                         print(self.name, current_time, target_event.start_time,distance)
#                     return Wire.VertexByParameter(self.path, u)
#             return c_vertex
#         else:
#             return None

# class schedule:
#     def __init__(self, name="Untitled", events=[]):
#         self.name = name
#         start_times = [e.start_time for e in events]
#         durations = [e.duration() for e in events]
#         self.events = Helper.Sort(events, start_times, durations)

# class event:
#     def __init__(self, name, location, start_time, end_time, activity,desc):
#         self.name = name
#         self.location = location  
#         self.start_time = start_time
#         self.end_time = end_time
#         self.activity = activity
#         self.desc = desc ## added to differentiate between no mask and mask times
#     def duration(self):
#         return (self.end_time - self.start_time)

# class activity:
#     def __init__(self,name,p,Rt):
#         self.name = name
#         self.p = p
#         self.Rt = Rt


# # %%
# def graph_with_edge_distance(face,edgekey):
#     triangles = Face.Triangulate(face, mode=1, silent=True)
#     shell = Shell.ByFaces(triangles, tolerance=0.0001, silent=True)
#     vertices = Topology.Vertices(shell)
#     edges = Topology.Edges(shell)
#     g = Graph.ByVerticesEdges(vertices, edges)


#     if edgekey=="dist":
#         edges = Topology.Edges(face)
#         cluster = Cluster.ByTopologies(edges)
#         edges = Graph.Edges(g)
#         distances = []
#         for e in edges:
#             dist = Topology.ShortestDistance(e, cluster, silent=True)
#             distances.append(dist)
#             d = Topology.Dictionary(e)
#             d = Dictionary.SetValueAtKey(d, "dist", dist)
#             e = Topology.SetDictionary(e, d)

#         max_dist = max(distances)
#         min_dist = min(distances)
#         for e in edges:
#             d = Topology.Dictionary(e)
#             dist = Dictionary.ValueAtKey(d, "dist")
#             dist = (dist-min_dist)/(max_dist-min_dist)
#             d = Topology.Dictionary(e)
#             d = Dictionary.SetValuesAtKeys(d, ["dist"], [1-dist])
#             e = Topology.SetDictionary(e, d)
        
#     return g

# activity_dict = {"resting" : activity('resting',1.8e-4,8),
#                 "talking" : activity('talking',2.2e-4,40),
#                 "talking_loudly" : activity('talking loudly',2.5e-4,80),
#                 "walking" : activity('walking',1.1e-3,145)}
# no_event = event('no_event',[nan,nan],start_time,end_time,activity_dict["resting"],"nothing")
# walking_event = event('walking',[nan,nan],start_time,end_time,activity_dict["walking"], "walking")
# g = graph_with_edge_distance(graph_face,edgekey)


# # %%
# agents = []
# for agent_name in agent_sche_df['AgentName'].unique():
#     sub_df = agent_sche_df[agent_sche_df.AgentName == agent_name]
#     event_ls = []
#     for i, row in sub_df.iterrows():
#         event_ls.append(event(row['Location'],row['Coordinates'], 
#                                 row['Start_Time'], row['End_Time'],
#                                 activity_dict[row['Activity Type']], 
#                                 row['Activity Name']
#                                 ))
    
#     agents.append(individual(name=agent_name,
#                                 # infectious=row['Infectious'],
#                                 infectious=False,
#                                 schedule=schedule(name=f"Schedule_{agent_name}", events = event_ls),
#                                 # mu=row['mu'],
#                                 mu = 0,
#                                 dm=dm,
#                                 # eta=row['eta'],
#                                 eta = 0,
#                                 speed=1.5,height=1.8,
#                                 edgeKey=edgekey,
#                                 agent_type=row['AgentType']
#                                 ))


# # %%
# for t in tqdm(range(start_time,end_time,time_step)):
#     for i, agent in enumerate(agents):
#         agent.location = agent.get_current_position(t, t-time_step, g)
#         # if the agent is inside the geometry
#         if agent.event:
#             agent.trajectory.append([Vertex.X(agent.location),Vertex.Y(agent.location),agent.height])
#             if agent.moving == False:
#                 agent.event_list.append(agent.event)
#             else:
#                 agent.event_list.append(walking_event)
#         else:
#             agent.event_list.append(no_event)
#             agent.trajectory.append([nan,nan,nan])

# # %%
# total_time_steps = len(range(start_time,end_time,time_step))
# # save simulation results
# agent_location_matrix = np.array(list(range(start_time,end_time,time_step)))
# for agent in agents:
#     agent_location_matrix = np.vstack([agent_location_matrix,[agent.trajectory[i][0] for i in range(total_time_steps)]])
#     agent_location_matrix = np.vstack([agent_location_matrix,[agent.trajectory[i][1] for i in range(total_time_steps)]])
#     agent_location_matrix = np.vstack([agent_location_matrix,[agent.trajectory[i][2] for i in range(total_time_steps) ]])

# agent_event_matrix = np.array([])
# for agent in agents:
#     agent_event_matrix = np.vstack([agent_event_matrix,[i.name for i in agent.event_list]]) if agent_event_matrix.size else np.array([i.name for i in agent.event_list])



# # %%
# pickle.dump({"agent_location_matrix": agent_location_matrix,
#                 "agent_event_matrix": agent_event_matrix
#                 },open(f"results_updated_carehome/agent_location_and_events.pkl",'wb'))

# for agent in agents:
#     agent.location = None
#     agent.path = None
#     agent.event = None

# pickle.dump(agents, open(f"results_updated_carehome/agents.pkl", "wb"))

# %% [markdown]
# # Virus concentration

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

D = 0.0001
rm_ht = 3
gdim = 3
# eta = 0
mu = 0.065
sigma = 0.2 

# %%
domain_path = f"results_updated_carehome/mesh.xdmf"
with XDMFFile(MPI.COMM_WORLD, domain_path,"r") as infile:
    domain = infile.read_mesh()
# selected_inf_resident_ls = ['MS0']

# %%
for inf_agent_name in ['AR0', 'AR1', 'AR2', 'AR3', 'AR4', 'AR5', 'AR6', 'CS1', 'CS2',
                        'ENS1', 'KS1', 'MNS1', 'MS0', 'MS1', 'MS2', 'MS3', 'MS4', 'NAR0',
                        'NAR1', 'NAR10', 'NAR11', 'NAR12', 'NAR13', 'NAR14', 'NAR15',
                        'NAR16', 'NAR2', 'NAR3', 'NAR4', 'NAR5', 'NAR6', 'NAR7', 'NAR8',
                        'NAR9', 'NS0', 'NS1', 'RBR0', 'RBR1', 'VAR0', 'VAR1', 'VAR3',
                        'VAR4', 'VNAR1', 'VNAR10', 'VNAR11', 'VNAR13', 'VNAR3', 'VNAR4',
                        'VNAR7', 'VNAR9', 'VRBR1']:
    selected_inf_resident_ls = [inf_agent_name]

    for eta in np.arange(0,1.1,0.1):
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

        file_ext = f"{inf_agent_name}_{eta}"
        agents = pickle.load(open(f"results_updated_carehome/agents.pkl", "rb"))
        for agent in agents:
            # agent.eta = 0

            # new logic eta per time step
            agent.eta = []
            if agent.type == "Resident":
                for event in agent.event_list:
                    if event.desc in ['morning_activity','evening_activity'] or event.activity == 'walking':
                        agent.eta.append(eta)
                    else:
                        agent.eta.append(0)
            elif agent.type!='Resident':
                agent.eta = [eta] * len(agent.event_list)
            
            if agent.name in selected_inf_resident_ls:
                agent.mu = mu 
                agent.infectious = True
                # agent.eta = [eta] * len(agent.event_list)
            # else:
            #     agent.mu = 0
            #     agent.infectious = False
            #     agent.eta = [0] * len(agent.event_list)
        
        time_steps = np.arange(start_time, end_time, time_step)
        dt = time_step

        V = fem.functionspace(domain, ("Lagrange", 1))

        ### change the dictionary mapping to index 
        for agent in tqdm(agents):
            # print(agent.name)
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

        # pickle.dump(infection_risk_matrix, open(f"results_updated_carehome/infection_risk_matrix_{file_ext}.pkl", "wb")) 
        pickle.dump(inf_mat_df, open(f"results_21oct_2026/inf_mat_df_{file_ext}.pkl", "wb"))

        print(f"Done for {file_ext}!")
