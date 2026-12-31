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
import math
from itertools import chain

# =========================
# Parameters for dining arrangement
# =========================
# Table
table_radius = 0.75          # m
table_thickness = 0.05      # m
table_height = 0.6        # m (to top surface)

# Leg
leg_radius = 0.08           # m (approximate, using square leg)
leg_width = 0.12            # m (square leg width)
leg_depth = 0.12            # m
leg_height = table_height - table_thickness  # from floor to underside of top

# Chairs
chair_width = 0.45          # m
chair_depth = 0.45          # m
chair_height = 0.6        # m (seat height)

num_chairs = 5
distance_from_table_center = 1.0  # m (radius of chair arrangement)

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

def create_cuboid(origin, width, depth, height):
    """Create a cuboid (Cell) with given origin and dimensions."""
    v_origin = Vertex.ByCoordinates(origin[0], origin[1], origin[2])
    box = Cell.Prism(
        origin=v_origin,
        width=width,
        length=depth,
        height=height,
        placement="center"  # origin is at center of base
    )
    return box

def create_table_with_leg(table_center_x=0, table_center_y=0):
    """Create a square table top plus a central leg."""
    # Table top face (square)
    z_face = table_height - table_thickness * 0.5
    v_origin = Vertex.ByCoordinates(table_center_x, table_center_y, z_face)
    table_side = table_radius * 2  # or replace with a dedicated table_width variable

    square_face = Face.Rectangle(
        origin=v_origin,
        width=table_side,
        length=table_side,
        direction=[0, 0, 1],
        placement="center"
    )
    table_top = Cell.ByThickenedFace(
        face=square_face,
        thickness=table_thickness,
        bothSides=True,
        reverse=False
    )

    # Central leg: a vertical cuboid from z=0 up to underside of top
    leg_center_z = leg_height * 0.5
    leg = create_cuboid(
        origin=[table_center_x, table_center_y, leg_center_z],
        width=leg_width,
        depth=leg_depth,
        height=leg_height
    )
    return table_top, leg

def create_chairs(table_center_x,table_center_y):
    """Create 6 cuboid chairs arranged circularly around the table."""
    chairs = []
    for i in range(num_chairs):
        theta = 2 * math.pi * i / num_chairs

        cx = distance_from_table_center * math.cos(theta) + table_center_x
        cy = distance_from_table_center * math.sin(theta) + table_center_y
        cz = 0

        chair = create_cuboid(
            origin=[cx, cy, cz],
            width=chair_width,
            depth=chair_depth,
            height=chair_height
        )
        chairs.append([chair,[cx,cy,cz]])

    return chairs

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

    items = Topology.Translate(Cluster.ByTopologies(viewpoints,silent=True),z=-0.3)
    return items


def carehome_archi():
    east_wing_double_br_param_dict = {f"E{i}": [(0, i*4, 0), 7.2, 4, 3] for i in range(5)}                     
    east_wing_double_br_param_dict.update({f"E{5+j}":[(j*4,21.8,0),4,7.2,3 ] for j in range(3)})

    west_wing_single_br_param_dict = {f"W{i}": [(32.8, i*3.3, 0), 5.9, 3.3, 3] for i in range(6)}
    west_wing_single_br_param_dict['W5'] = [(32.8, 16.5, 0), 5.9,3.5,3]
    west_wing_single_br_param_dict.update({f"W{6+j}":[(25.5+j*3.3,21.8,0),3.3,5.8,3 ] for j in range(4)})

    mis_rooms_param_dict = {"LS":[(8, 29, 0), 4, 2.5, 3],
                        "SR":[(12, 29.4, 0), 6, 3.5, 3],
                        "NS":[(18, 29.4, 0), 5, 3.5, 3],## nurse's room, earlier it was laundary room
                        "AB":[(23, 29.4, 0), 4, 3.5, 3], 
                        "AWC":[(27, 29.4, 0), 3.5, 3.5, 3],
                        "KT": [(30.5, 29.4, 0), 8.2, 3.5, 3], ## new addition of kitchen
                        "DR":[(9,12,0),22,8,3 ], ## combined dining room
                        "LR1":[(9,1,0),7,11,3 ], ## combine lounge area
                        "LR2":[(24,1,0), 7, 11,3],
                        "AT":[(16,0,0),8,12,3]
                        }

    corridor_param_dict = {"EC1":[(7.2,0,0),1.8,20,3],
                        "EC2":[(0,20,0),12,1.8,3],
                        "WC1":[(31,0,0), 1.8,20,3],
                        "WC2":[(25.5,20,0),13.2,1.8,3],
                        "SC1":[(12, 20,0),13.5,7.6,3],
                        "SC2":[(12,27.6,0),26.7, 1.8,3]
                        }

    all_br_param_dict = {**east_wing_double_br_param_dict, 
                        **west_wing_single_br_param_dict, 
                        **corridor_param_dict,
                        **mis_rooms_param_dict}

 
    br_dict = {}
    for key, val in all_br_param_dict.items():
        origin = Vertex.ByCoordinates(*val[0])
        br = Cell.Prism(origin=origin, width=val[1], length=val[2], height=val[3], placement="lowerleft")
        br_dict[key] = br

    house = CellComplex.ByCells(list(br_dict.values())) 

 
    east_wing_doors_param_dict = { f"ED{i}":[(7.2,2.5+i*4,0.05), 2.1,1,"lowerleft", [0,-1,0], 90] for i in range(5)}
    east_wing_doors_param_dict.update({ f"ED{5+j}":[(2.5+j*4,21.8,0.05), 1,2.1,"lowerleft", [1,0,0], 90] for j in range(3)})

    west_wing_doors_param_dict = { f"WD{i}":[(32.8,2+i*3.3,0.05), 2.1,1,"lowerleft", [0,-1,0], 90] for i in range(6)}
    west_wing_doors_param_dict.update({ f"WD{6+j}":[(25.4+2+j*3.3,21.8,0.05), 1,2.1,"lowerleft", [1,0,0], 90] for j in range(4)})

    cooridor_doors_param_dict = {"WC2D1":[(18.5, 27.6, 0.05), 3,2.1,"lowerleft",[1,0,0],90],
                                    "EC1D1": [(7.2,20,0), 1.8,3,"lowerleft", [1,0,0], 90],
                                    "WC1D1": [(31,20,0), 1.8,3,"lowerleft", [1,0,0], 90],
                                    'EC2D2':[(12,20,0.05), 3,1.8,"lowerleft",[0,-1,0],90],
                                    'WC1D2':[(25.5,20,0.05),3,1.8,"lowerleft",[0,-1,0],90]
                                    }

    mis_doors_param_dict = {"LSD": [(12,29+1,0.05), 2.1,1,"lowerleft", [0,-1,0], 90],
                            "SRD": [(12+3,29.4,0.05), 1,2.1,"lowerleft", [1,0,0], 90],
                            "LRD": [(18+2.5,29.4,0.05), 1,2.1,"lowerleft", [1,0,0], 90],
                            "ABD": [(23+2,29.4,0.05), 1,2.1,"lowerleft", [1,0,0], 90],
                            "AWCD": [(27+2,29.4,0.05), 1,2.1,"lowerleft", [1,0,0], 90],
                            "KFD":[(33,29.4, 0.05), 2,2.1,"lowerleft",[1,0,0],90],
                            "KBD":[(33,32.9,0.05),1,2.1,"lowerleft",[1,0,0],90],
                            "DR1D1": [(9,6,0.05), 2.1,1,"lowerleft", [0,-1,0], 90],
                            "DR1D2": [(9,18,0.05), 2.1,1,"lowerleft", [0,-1,0], 90],
                            "DR2D1": [(31,6,0.05), 2.1,1,"lowerleft", [0,-1,0], 90],
                            "DR2D2": [(31,17.8,0.05), 2.1,1,"lowerleft", [0,-1,0], 90],
                            "ATD1": [(16,10,0.05), 2.2,1,"lowerleft", [0,-1,0], 90],
                            "ATD2": [(24,10,0.05), 2.2,1,"lowerleft", [0,-1,0], 90],
                            "ATD3": [(18.5,0,0.05),3, 2.1,"lowerleft", [1,0,0], 90],
                            "ATD4": [(18.5,20,0.05), 3,2.1,"lowerleft", [1,0,0], 90],
                            }

    doors_param_dict = {**east_wing_doors_param_dict, **west_wing_doors_param_dict, **mis_doors_param_dict,
                        **cooridor_doors_param_dict
                        }


    door_dict = {}
    for key, val in doors_param_dict.items():
        orig = Vertex.ByCoordinates(*val[0])
        d = Face.Rectangle(origin=orig, width=val[1], length=val[2], placement=val[3])
        d = Topology.Rotate(d, origin=orig, axis = val[4], angle=val[5])
        door_dict[key] = d
    doors = list(door_dict.values())

  
    house1 = Topology.AddApertures(house, doors, exclusive=True, subTopologyType="face", tolerance=0.001)

    interior_wall_thickness = 0.1
    dic = CellComplex.Decompose(house1)
    ivf = dic['internalVerticalFaces']
    ivf = [Cell.ByThickenedFace(x, interior_wall_thickness, tolerance=0.01) for x in ivf]
    interior_walls = ivf[0]
    for wall in ivf[1:]:
        interior_walls = Topology.Union(interior_walls, wall)
    cells = Topology.Cells(interior_walls)
    interior_walls = cells


    cutters = [Cell.ByThickenedFace(f, thickness=0.3) for f in doors]
    cluster = Cluster.ByTopologies(cutters)
    interior_walls02 = Topology.Difference(Cluster.ByTopologies(interior_walls), cluster)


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

 
    atrium_furniture_param_dict = {
                                "RD":[(17,2,0), 1.5,3,1,"lowerleft"],
                                "B2":[(23.2,4,0), 0.8,4,0.6,"lowerleft"],
                                "T2":[(22.5,5.5,0), 0.5,1,0.6,"lowerleft"],
                                "RC": [(16.25,3.75,0), 0.5,0.5,0.6,"lowerleft"],
                                    }

    mis_room_furniture_param_dict = {"SRT":[(14,30.65,0),2,1,0.6,"lowerleft"],
                                    "SRC1":[(14.25,29.95,0), 0.5,0.5,0.6,"lowerleft"],
                                    "SRC2":[(15.25,29.95,0), 0.5,0.5,0.6,"lowerleft"],
                                    "SRC3":[(14.25,32.05,0), 0.5,0.5,0.6,"lowerleft"],
                                    "SRC4":[(15.25,32.05,0), 0.5,0.5,0.6,"lowerleft"],
                                    "SRC5": [(13.3,30.9,0),0.5,0.5,0.6,"lowerleft" ],
                                    "SRC6": [(16.2,30.9,0),0.5,0.5,0.6,"lowerleft" ],
                                    "LRT": [(19,30.9,0), 3,1,0.6,"lowerleft"],
                                    "NRT": [(32,30.9,0), 3,1, 0.6, "lowerleft"],
                                    }


    dining_fancy_furn = []
    dining_room_chair_param_dict = {}
    chair_cnt = 0
    for i in range(5):
        table_top, leg = create_table_with_leg(12 + i*4,13.75)
        tmp_chairs = create_chairs(12 + i*4,13.75)
        chairs = [ls[0] for ls in tmp_chairs]
        dining_fancy_furn.append([table_top,leg, chairs])

        for j,ls in enumerate(tmp_chairs):
            dining_room_chair_param_dict[f"DT{chair_cnt}C{j}"] = [(ls[1][0]-0.225,ls[1][1]-0.225,0),0.45,0.45,0.6,"lowerleft"]
        chair_cnt+=1



    for i in [0,1,3,4]:
        table_top, leg = create_table_with_leg(12+i*4,15+3)
        tmp_chairs = create_chairs(12+i*4 ,15+3)
        chairs = [ls[0] for ls in tmp_chairs]
        dining_fancy_furn.append([table_top,leg, chairs])

        for j,ls in enumerate(tmp_chairs):
            dining_room_chair_param_dict[f"DT{chair_cnt}C{j}"] = [(ls[1][0]-0.225,ls[1][1]-0.225,0),0.45,0.45,0.6,"lowerleft"]
        chair_cnt+=1




    furniture_dict = {}
    for i,dininig_tables in enumerate(dining_fancy_furn):
        furniture_dict[f"DT{i}"] = dininig_tables[0]
        furniture_dict[f"DTL{i}"] = dininig_tables[1]
        for j,chair in enumerate(dininig_tables[2]):
            furniture_dict[f"DT{i}C{j}"] = chair



    TV_room_furniture_param_dict = {"TV":[(24.25,2,0),1,2,1,"lowerleft"]}
    TV_room_furniture_param_dict.update({f"TVC{i}{j}":[(26+i*1, 2+j*1,0), 0.5,0.5,0.6,"lowerleft"] 
                                            for i in range(5) for j in range(4)})
    TV_room_furniture_param_dict.update({"TVT":[(27,7.5,0),1,2,0.6,"lowerleft"]})
    TV_room_furniture_param_dict.update({f"TVTC{i}{j}":[(25+i*5, 7+j*2,0), 0.5,0.5,0.6,"lowerleft"] 
                                            for i in range(2) for j in range(3)} )
    TV_room_furniture_param_dict.update({"TVT1":[(27,11,0),0.5,0.5,0.6,"lowerleft"]})



    lounge_room_furniture_param_dict = {"LT1":[(12,7.5,0),1,2,0.6,"lowerleft"],
                                            "LT2":[(12,4,0),1,2,0.6,"lowerleft"],
                                            "LT2C1":[(13,11,0),0.5,0.5,0.6,'lowerleft'],
                                            "LT2C2":[(12,2,0),0.5,0.5,0.6,'lowerleft']
                                            }
    lounge_room_furniture_param_dict.update({f"LT1C{i}{j}":[(10+i*5, 2+j*2,0), 0.5,0.5,0.6,"lowerleft"] 
                                            for i in range(2) for j in range(5)} )


    furniture_param_dict = {**east_wing_beds_param_dict,**west_wing_beds_param_dict,
                            **east_wing_table_param_dict, **west_wing_table_param_dict,
                            **east_wing_chair_param_dict, **west_wing_chair_param_dict,
                            **atrium_furniture_param_dict,
                            **mis_room_furniture_param_dict, **TV_room_furniture_param_dict,
                            **lounge_room_furniture_param_dict,
                            }
    for key, val in furniture_param_dict.items():
        origin = Vertex.ByCoordinates(*val[0])
        furniture = Cell.Prism(origin=origin, width=val[1], length=val[2], height=val[3], placement=val[4])
        furniture_dict[key] = furniture

    furniture = list(furniture_dict.values())


    furn_cluster = Cluster.ByTopologies(furniture)
    doors_cluster = Cluster.ByTopologies(doors)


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



    dining_furn_keys = [key for key in furniture_dict.keys() if key.find("DT")>=0]
    lounge_furn_keys = [key for key in furniture_dict.keys() if key.find("LT")>=0]
    TV_furn_keys = [key for key in furniture_dict.keys() if key.find("TV")>=0]
    reception_desk_furn_keys = ['RD','RC']
    reception_seating_furn_keys = ['B2','T2']
    nursing_room_desk = ['LRT']
    kitchen_tabel = ['NRT']


    viewpoints_dict = {}
    for key,value in {'dining':dining_furn_keys,'lounge':lounge_furn_keys,
                    'TV':TV_furn_keys,'reception':reception_desk_furn_keys,
                    'reception_wait':reception_seating_furn_keys, 'nursing':nursing_room_desk, 'kitchen':kitchen_tabel}.items():
        viewpoints_dict[key] = create_viewpoints(value, furniture_dict, rect)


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


    dic = CellComplex.Decompose(house)
    outer_vertex_coords = []
    for i,face in enumerate(dic['externalVerticalFaces']):
        for vertex in Face.Vertices(face):
            outer_vertex_coords.append([i,Vertex.X(vertex), Vertex.Y(vertex),0])
    outer_walls = topo_to_gmsh_format(outer_vertex_coords)



    # location in common areas
    for key, value in viewpoints_dict.items():
        Topology.ExportToBREP(Cluster.ByTopologies(value,silent=True), f"{key}_items.brep", overwrite=True)


    Topology.ExportToBREP(final_face, path="graph_face.brep", overwrite=True)

    pickle.dump({"walls_coords":walls_coords_df,
                "doors_coords_df":doors_coords_df,
                "furniture_coords_df":furniture_coords_df,
                "outer_walls_df": outer_walls
                },
                open(f"topology.pkl","wb"))


    pickle.dump({"east_wing_beds_param_dict":east_wing_beds_param_dict,
                "west_wing_beds_param_dict": west_wing_beds_param_dict,
                "dining_room_furniture_param_dict":dining_room_chair_param_dict,
                "lounge_room_furniture_param_dict":lounge_room_furniture_param_dict,
                "TV_room_furniture_param_dict":TV_room_furniture_param_dict,
                "east_wing_double_br_param_dict": east_wing_double_br_param_dict,
                "west_wing_single_br_param_dict":west_wing_single_br_param_dict,
                'mis_room_furniture_param_dict':mis_room_furniture_param_dict,
                'atrium_furniture_param_dict':atrium_furniture_param_dict,
                "east_wing_chair_param_dict":east_wing_chair_param_dict,
                "west_wing_chair_param_dict":west_wing_chair_param_dict
                },
                open(f"topology_agents.pkl","wb")
                )
