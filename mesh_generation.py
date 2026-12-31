import gmsh
import pickle
from mpi4py import MPI
import dolfinx.io.gmsh as gmshio
from dolfinx.io import XDMFFile
from dolfinx import geometry,fem,plot
import adios4dolfinx


def create_mesh():
    ### parameters
    L = 38.7
    W = 32.9
    H = 3
    gdim = 3
    mesh_size = 0.2
    t = 0.1

  
    topology_output = pickle.load(open(f'topology.pkl', 'rb'))
    walls_coords = topology_output['walls_coords']
    doors_coords_df = topology_output['doors_coords_df']
    furniture_coords_df = topology_output['furniture_coords_df']
    outer_walls_df = topology_output["outer_walls_df"]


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
    domain, cell_markers, facet_markers = output.mesh, output.cell_tags, output.facet_tags

    gmsh.finalize()

    num_cells = domain.topology.index_map(domain.topology.dim).size_global
    
    cell_markers.name = "cell_markers"
    facet_markers.name = "facet_markers"

    adios4dolfinx.write_mesh(
    filename=f"mesh.bp",
    mesh=domain,
    engine="BPFile",
    )

    adios4dolfinx.write_meshtags(
        filename=f"mesh.bp",
        mesh = domain,
        meshtags=cell_markers,
        engine="BPFile",
    )

    adios4dolfinx.write_meshtags(
        filename=f"mesh.bp",
        mesh = domain,
        meshtags=facet_markers,
        engine="BPFile",
    )

    print(f"Mesh saved successfully with {num_cells} cells.")