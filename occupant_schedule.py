# # Step 3: Occupant schedules


import numpy as np
import pandas as pd
nan = np.nan
import pickle
import random
from itertools import chain
from topologicpy.Vertex import Vertex
from topologicpy.Topology import Topology
from pathlib import Path
import glob


def compute_bed_loc(bed_key, bed_location):
    bk = bed_key
    bl = bed_location[bk]
    if   "EB0" in bk: loc = [bl[0][j] + bl[j+1] for j in range(3)]
    elif "EB1" in bk or "EB2" in bk: loc = [bl[0][0] + bl[1], bl[0][1], 1.8]
    elif "EB3" in bk: loc = list(bl[0])
    elif "WB0" in bk: loc = [bl[0][0], bl[0][1] + bl[2], 1.8]
    elif "WB1" in bk: loc = [bl[0][0] + bl[1], bl[0][1], 1.8]
    loc[-1] = 1.8
    return loc



def occupant_schedules():
    ## read the schedule generated using script carehome_occupant_schedule.ipynb
    schedule_df = pd.read_csv("schedule_df_without_locs.csv").drop(columns = ['start_time_lag','lag_diff','Visitor'])

    topology_agent_dict = pickle.load(open(f"topology_agents.pkl","rb"))
    east_wing_beds_param_dict = topology_agent_dict["east_wing_beds_param_dict"]
    west_wing_beds_param_dict =topology_agent_dict["west_wing_beds_param_dict"]
    dining_room_furniture_param_dict =topology_agent_dict["dining_room_furniture_param_dict"]
    east_wing_double_br_param_dict = topology_agent_dict["east_wing_double_br_param_dict"]
    west_wing_single_br_param_dict = topology_agent_dict["west_wing_single_br_param_dict"]

    mis_room_furniture_param_dict = topology_agent_dict["mis_room_furniture_param_dict"]
    atrium_furniture_param_dict = topology_agent_dict["atrium_furniture_param_dict"]

    bed_keys = list(east_wing_beds_param_dict.keys()) + list(west_wing_beds_param_dict.keys())
    bed_location = {**east_wing_beds_param_dict, **west_wing_beds_param_dict}
    bedroom_location = {**east_wing_double_br_param_dict, **west_wing_single_br_param_dict}

    bedroom_chair_location = {**topology_agent_dict["east_wing_chair_param_dict"],
                            **topology_agent_dict["west_wing_chair_param_dict"]}


    items_files = glob.glob("*items.brep")
    item_locations = []
    for filepath in items_files:
        if filepath.replace("_items.brep","") in ['TV','lounge']:
            print(filepath)
            items = Topology.ByBREPPath(filepath)
            item_vertices = Topology.Vertices(items)
            for v in item_vertices:
                item_locations.append([Vertex.X(v),Vertex.Y(v),0.6])
    activity_locs = {i: loc for i,loc in enumerate(item_locations)}

    items_files
    kitchen_locs = {}
    items = Topology.ByBREPPath('kitchen_items.brep')
    item_vertices = Topology.Vertices(items)
    for i,v in enumerate(item_vertices):
        kitchen_locs[f"K{i}"] = [Vertex.X(v),Vertex.Y(v),0.6]

    nursing_locs = {}
    items = Topology.ByBREPPath('nursing_items.brep')
    item_vertices = Topology.Vertices(items)
    for i,v in enumerate(item_vertices):
        nursing_locs[f"N{i}"] = [Vertex.X(v),Vertex.Y(v),0.6]

    reception_locs = {}
    items = Topology.ByBREPPath('reception_wait_items.brep')
    item_vertices = Topology.Vertices(items)
    for i,v in enumerate(item_vertices):
        reception_locs[f"R{i}"] = [Vertex.X(v),Vertex.Y(v),0.6]

    staff_room_keys = [key for key in mis_room_furniture_param_dict.keys() if key.find("SRT")>=0 or key.find("SRC")>=0]
    dining_lounge_mis_keys = list(dining_room_furniture_param_dict.keys()) + list(atrium_furniture_param_dict.keys()) + list(activity_locs.keys()) + staff_room_keys 


    ### bedroom assignment
    res_names = schedule_df[schedule_df.AgentType == 'Resident']['AgentName'].unique()
    bedroom_assignment = {res_names[i]:[bed_keys[i], compute_bed_loc(bed_keys[i],bed_location)] for i in range(len(res_names))}

    ### dining chair assignment
    dining_chair_keys = list(dining_room_furniture_param_dict.keys())
    occupied_dining_chairs = []
    dining_chair_assignment = {}
    for i,res in enumerate(res_names):
        if res.find("RBR")<0:
            options = [key for key in dining_chair_keys if key not in occupied_dining_chairs]
            chosen = random.sample(options, 1)[0]
            occupied_dining_chairs.append(chosen)
            dining_chair_assignment[res] = [chosen, dining_room_furniture_param_dict[chosen][0]]

    ### lounge chair assignment
    ## morning activity
    lounge_chair_keys = list(activity_locs.keys())
    occupied_lounge_morning_chairs = []
    morning_lounge_chair_assignment = {}
    for i,res in enumerate(res_names):  
        if res.find("RBR")<0:
            options = [key for key in lounge_chair_keys if key not in occupied_lounge_morning_chairs]
            chosen = random.sample(options, 1)[0]
            occupied_lounge_morning_chairs.append(chosen)
            morning_lounge_chair_assignment[res] = [chosen, activity_locs[chosen]]

    ## evening activity
    lounge_chair_keys = list(activity_locs.keys())
    occupied_lounge_evening_chairs = []
    evening_lounge_chair_assignment = {}
    for i,res in enumerate(res_names):  
        if res.find("RBR")<0:
            options = [key for key in lounge_chair_keys if key not in occupied_lounge_evening_chairs]
            chosen = random.sample(options, 1)[0]
            occupied_lounge_evening_chairs.append(chosen)
            evening_lounge_chair_assignment[res] = [chosen, activity_locs[chosen]]


    schedule_df['Location'] = 'NA'
    schedule_df['Coordinates'] = 'NA'
    def get_location(loc, activity, agent):
        if loc == 'bedroom':
            return bedroom_assignment[agent][0]
        elif loc == 'dining':
            return dining_chair_assignment[agent][0]
        elif loc == 'lounge':
            if activity in ['morning_activity','morning_visit']:
                return morning_lounge_chair_assignment[agent][0]
            elif activity in ['evening_activity','evening_visit']:
                return evening_lounge_chair_assignment[agent][0]
        else: return 'NA'


    schedule_df['Location'] = schedule_df[['location','Activity Name','AgentName','AgentType']].apply(lambda x : get_location(x['location'],x['Activity Name'],x['AgentName']) if x['AgentType'] == 'Resident' else 'NA', axis=1)

    def get_location_staff(res_loc, activity, agent):
        if res_loc.find("_")>=0 and res_loc not in ['nursing_room','staff_room','dining_lounge_mis','main_gate']:
            # print(res_loc)
            res, loc = res_loc.split("_")
            if loc == 'bedroom' or activity.find("routine")>=0:
                return bedroom_assignment[res][0]
            elif loc == 'dining':
                return dining_chair_assignment[res][0]
            elif loc == 'lounge':
                if activity.find("morning_activity") >=0 or activity.find("morning_rest")>=0 or activity.find("morning_visit")>=0:
                    return morning_lounge_chair_assignment[res][0]
                elif activity.find("evening_activity") >=0 or activity.find("evening_rest")>=0 or activity.find("evening_visit")>=0:
                    return evening_lounge_chair_assignment[res][0]
        elif res_loc.find("_")<0 and activity.find("routine")>=0:
            return bedroom_assignment[res_loc][0]
        elif res_loc.find("_")<0 and res_loc == 'dining':
            return random.sample(dining_chair_keys, k = 1)[0]
        elif res_loc.find("_")<0 and res_loc == 'lounge':
            return random.sample(lounge_chair_keys, k = 1)[0]
        elif res_loc.find("_")>=0 and res_loc == 'nursing_room':
            return random.sample(list(nursing_locs.keys()), k = 1)[0]
        elif res_loc.find("_")<0 and res_loc == 'kitchen':
            return random.sample(list(kitchen_locs.keys()), k = 1)[0]
        elif res_loc.find("_")>=0 and res_loc == 'staff_room':
            return random.sample(staff_room_keys, k = 1)[0]
        elif res_loc.find("_")>=0 and res_loc == 'dining_lounge_mis':
            return random.sample(dining_lounge_mis_keys, k = 1)[0]
        elif res_loc.find("_")<0 and res_loc == 'reception':
            return random.sample(list(reception_locs.keys()), k = 1)[0]
        elif res_loc == 'main_gate':
            return 'MG'
        else: return 'NA'
    schedule_df['Location'] = schedule_df[['location','Activity Name','AgentName','AgentType','Location']].apply(lambda x : get_location_staff(x['location'],x['Activity Name'],x['AgentName'])
                                                                                                    if x['AgentType'] != 'Resident' else x['Location'], axis=1)

    loc_coordinate_map = { **activity_locs, **kitchen_locs, **reception_locs, **nursing_locs, 
                            **{key: value[0] for key,value in mis_room_furniture_param_dict.items()},
                            **{key: value[0] for key,value in dining_room_furniture_param_dict.items()},
                            **{key: value[0] for key,value in atrium_furniture_param_dict.items()},
                            **{value[0]:value[1] for key,value in bedroom_assignment.items()},
                            **{"MG":[20,1,0]}
                        }                       

    schedule_df['Coordinates'] = schedule_df['Location'].apply(lambda x: loc_coordinate_map[x])
    schedule_df['Start_Time'] = schedule_df['Start_Time'].round(2)
    schedule_df['End_Time'] = schedule_df['End_Time'].round(2)
    schedule_df['Coordinates'] = schedule_df['Coordinates'].apply(lambda x: [x[0],x[1], 1.8])

    pickle.dump(schedule_df,open("schedule_df.pkl","wb"))
