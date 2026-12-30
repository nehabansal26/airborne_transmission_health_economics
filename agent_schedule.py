# %% [markdown]
# ## Agent Schedule

# %%
import numpy as np
import pandas as pd
nan = np.nan
import pickle
import random
from itertools import chain
from topologicpy.Vertex import Vertex
from topologicpy.Topology import Topology

import argparse



# %%
##Parameter
parser = argparse.ArgumentParser()
parser.add_argument("--num_residents",   type=int,   default=26)
# parser.add_argument("--mu",              type=float, default=0.0325)
# parser.add_argument("--mask_efficiency", type=float, default=0)
args = parser.parse_args()

num_residents   = args.num_residents
# mu              = args.mu
# mask_efficiency = args.mask_efficiency

# file_ext = f"eta{mask_efficiency}"

# %%
topology_agent_dict = pickle.load(open(f"topology_agents.pkl","rb") )
east_wing_beds_param_dict = topology_agent_dict["east_wing_beds_param_dict"]
west_wing_beds_param_dict =topology_agent_dict["west_wing_beds_param_dict"]
dining_room_furniture_param_dict =topology_agent_dict["dining_room_furniture_param_dict"]
east_wing_double_br_param_dict = topology_agent_dict["east_wing_double_br_param_dict"]
west_wing_single_br_param_dict = topology_agent_dict["west_wing_single_br_param_dict"]

# %%

items = Topology.ByBREPPath("items.brep")
agent_dict = {f"R{i}":{} for i in range(num_residents)}

bed_keys = list(east_wing_beds_param_dict.keys()) + list(west_wing_beds_param_dict.keys())
bed_location = {**east_wing_beds_param_dict, **west_wing_beds_param_dict}
bedroom_location = {**east_wing_double_br_param_dict, **west_wing_single_br_param_dict}


item_vertices = Topology.Vertices(items)
item_locations = []
for v in item_vertices:
    item_locations.append([Vertex.X(v),Vertex.Y(v),0.6])
activity_locs = {i: loc for i,loc in enumerate(item_locations)}

# %%
# occupied_dininig_chairs_bf = []
# occupied_dininig_chairs_lunch = []
# occupied_dininig_chairs_dinner = []
# occupied_dininig_chairs_snacks = []

# occupied_activity_locs_morning = []
# occupied_activity_locs_evening = []


# for i,key in enumerate(agent_dict.keys()):
#     agent_dict[key]["Bedroom"] = bed_keys[i]
#     chair_options_bf = [(key1,value[0]) for key1, value in dining_room_furniture_param_dict.items() 
#                      if key1.find(f"DR1BTC")>=0 or key1.find(f"DR2BTC")>=0 and key1 not in occupied_dininig_chairs_bf]
#     chair_options_lunch = [(key1,value[0]) for key1, value in dining_room_furniture_param_dict.items() 
#                      if key1.find(f"DR1BTC")>=0 or key1.find(f"DR2BTC")>=0 and key1 not in occupied_dininig_chairs_lunch]
#     chair_options_dinner = [(key1,value[0]) for key1, value in dining_room_furniture_param_dict.items() 
#                      if key1.find(f"DR1BTC")>=0 or key1.find(f"DR2BTC")>=0 and key1 not in occupied_dininig_chairs_dinner]
#     chair_options_snacks = [(key1,value[0]) for key1, value in dining_room_furniture_param_dict.items() 
#                      if key1.find(f"DR1BTC")>=0 or key1.find(f"DR2BTC")>=0 and key1 not in occupied_dininig_chairs_snacks]

#     selected_chair_bf = random.choice(chair_options_bf)
#     occupied_dininig_chairs_bf.append(selected_chair_bf[0])

#     selected_chair_lunch = random.choice(chair_options_lunch)
#     occupied_dininig_chairs_lunch.append(selected_chair_lunch[0])

#     selected_chair_dinner = random.choice(chair_options_dinner)
#     occupied_dininig_chairs_dinner.append(selected_chair_dinner[0])

#     selected_chair_snacks = random.choice(chair_options_snacks)
#     occupied_dininig_chairs_snacks.append(selected_chair_snacks[0])

#     activity_options_morning = [(key2,value) for key2, value in activity_locs.items() if key2 not in occupied_activity_locs_morning]
#     activity_options_evening = [(key3,value) for key3, value in activity_locs.items() if key3 not in occupied_activity_locs_evening]

#     selected_activity_loc_morning = random.choice(activity_options_morning)
#     occupied_activity_locs_morning.append(selected_activity_loc_morning[0])

#     selected_activity_loc_evening = random.choice(activity_options_evening)
#     occupied_activity_locs_evening.append(selected_activity_loc_evening[0])

#     if bed_keys[i].find("EB0")>=0:
#         bed_loc = [bed_location[bed_keys[i]][0][j] + bed_location[bed_keys[i]][j+1] for j in range(3)]
#     elif bed_keys[i].find("EB1")>=0 or bed_keys[i].find("EB2")>=0:
#         bed_loc = [bed_location[bed_keys[i]][0][0] + bed_location[bed_keys[i]][1], bed_location[bed_keys[i]][0][1], 1.8]
#     elif bed_keys[i].find("EB3")>=0:
#         bed_loc = list(bed_location[bed_keys[i]][0])
#     elif bed_keys[i].find("WB0")>=0:
#         bed_loc = [bed_location[bed_keys[i]][0][0] , bed_location[bed_keys[i]][0][1]+ bed_location[bed_keys[i]][2], 1.8]
#     elif  bed_keys[i].find("WB1")>=0:
#         bed_loc = [bed_location[bed_keys[i]][0][0] + bed_location[bed_keys[i]][1], bed_location[bed_keys[i]][0][1], 1.8]
    
#     bed_loc[-1] = 1.8

    
#     agent_dict[key]["schedule"] = [[bed_keys[i],7*3600, 8*3600,bed_loc , "resting"], ## morning routine in bedroom
#                                    [selected_chair_bf[0],8*3600, 9*3600, selected_chair_bf[1],"talking"], ## breakfast time
#                                    [bed_keys[i],9*3600, 9.5*3600, bed_loc, "resting"], ## resting in bedrooms
#                                    [selected_activity_loc_morning[0],9.5*3600, 11.5*3600, selected_activity_loc_morning[1],"talking"], ## morning activity
#                                    [selected_chair_snacks[0],11.5*3600, 12*3600, selected_chair_snacks[1],"talking"], ## snack time
#                                    [bed_keys[i],12*3600, 13*3600, bed_loc, "resting"], ## resting in bedrooms
#                                    [selected_chair_lunch[0], 13*3600, 14*3600, selected_chair_lunch[1], "talking"], ## lunch time
#                                    [selected_activity_loc_evening[0],14*3600, 16.5*3600, selected_activity_loc_evening[1],"talking"], ## evening activity time
#                                    [bed_keys[i],16.5*3600, 17.5*3600, bed_loc,"resting"], ## resting in bedroom
#                                    [selected_chair_dinner[0],17.5*3600, 19*3600, selected_chair_dinner[1],"talking"], ## dinner and activity time
#                                    [bed_keys[i],19*3600, 20*3600, bed_loc ,"resting"], ## night routine in bedrooms
#                                    ]
    

# %%

meal_sessions = ["bf", "lunch", "dinner", "snacks"]
activity_sessions = ["morning", "evening"]

occupied_dining_chairs = {s: [] for s in meal_sessions}
occupied_activity_locs  = {s: [] for s in activity_sessions}

valid_chair_keys = [k for k in dining_room_furniture_param_dict if "DR1BTC" in k or "DR2BTC" in k]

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

def stagger(window_start, window_end, duration, granularity=300):
    """
    Pick a random start within [window_start, window_end - duration].
    granularity: step size in seconds (default 5 min = 300s).
    Returns (start, end) in seconds.
    """
    latest_start = window_end - duration
    steps = int((latest_start - window_start) / granularity)
    start = window_start + random.randint(0, steps) * granularity
    return start, start + duration

H = 3600

# Activity durations (seconds)
DUR = {
    "bf":       0.5 * H,
    "snacks":   0.25 * H,
    "lunch":    0.5 * H,
    "dinner":   1 * H,
    "morning":  1.5 * H,
    "evening":  2 * H,
    "rest_mid": 1 * H,     # bedroom rests between activities (fixed, kept as-is)
}

# Fixed windows for staggerable activities [window_open, window_close]
WINDOWS = {
    "bf":      (8*H,   9*H),   # breakfast window
    "morning": (9.5*H,   11.5*H),    # morning activity window
    "snacks":  (11.5*H,  12*H),  # snack window
    "lunch":   (13*H, 14*H),   # lunch window
    "evening": (14*H,  16.5*H),    # evening activity window
    "dinner":  (17.5*H,  19*H),  # dinner window
}

for i, key in enumerate(agent_dict.keys()):
    bk = bed_keys[i]
    agent_dict[key]["Bedroom"] = bk

    # Assign dining chairs
    chairs = {}
    for s in meal_sessions:
        options = [(k, dining_room_furniture_param_dict[k][0])
                   for k in valid_chair_keys if k not in occupied_dining_chairs[s]]
        chosen = random.choice(options)
        occupied_dining_chairs[s].append(chosen[0])
        chairs[s] = chosen

    # Assign activity locations
    acts = {}
    for s in activity_sessions:
        options = [(k, v) for k, v in activity_locs.items()
                   if k not in occupied_activity_locs[s]]
        chosen = random.choice(options)
        occupied_activity_locs[s].append(chosen[0])
        acts[s] = chosen

    bed_loc = compute_bed_loc(bk, bed_location)

    # Stagger each activity independently
    bf_s,      bf_e      = stagger(*WINDOWS["bf"],      DUR["bf"])
    snacks_s,  snacks_e  = stagger(*WINDOWS["snacks"],  DUR["snacks"])
    lunch_s,   lunch_e   = stagger(*WINDOWS["lunch"],   DUR["lunch"])
    morning_s, morning_e = stagger(*WINDOWS["morning"], DUR["morning"])
    evening_s, evening_e = stagger(*WINDOWS["evening"], DUR["evening"])
    dinner_s,  dinner_e  = stagger(*WINDOWS["dinner"],  DUR["dinner"])

    agent_dict[key]["schedule"] = [
        [bk,                  7*H,       bf_s,       bed_loc,              "resting", "morning routine"],  # morning routine (fixed)
        [chairs["bf"][0],     bf_s,      bf_e,      chairs["bf"][1],      "talking",    "breakfast"],  # breakfast
        [bk,                  bf_e,      morning_s,    bed_loc,              "resting", "rest after breakfast"],  # rest after breakfast
        [acts["morning"][0],  morning_s, morning_e, acts["morning"][1],   "talking", "morning activity"],  # morning activity
        [chairs["snacks"][0], morning_e,  snacks_e,  chairs["snacks"][1],  "talking", "snacks"],  # snacks
        [bk,                  snacks_e,  lunch_s, bed_loc,             "resting", "rest after snacks"],  # rest after snacks
        [chairs["lunch"][0],  lunch_s,   lunch_e,   chairs["lunch"][1],   "talking", "lunch"],  # lunch
        [acts["evening"][0],  lunch_e, evening_e, acts["evening"][1],   "talking", "evening activity"],  # evening activity
        [bk,                  evening_e, dinner_s, bed_loc,            "resting", "rest after evening activity"],  # rest after evening activity
        [chairs["dinner"][0], dinner_s,  dinner_e,  chairs["dinner"][1],  "talking", "dinner"],  # dinner
        [bk,                  dinner_e,      20*H,      bed_loc,              "resting", "night routine"],  # night routine (fixed)
    ]

# %%
agent_schedule_ls = [[[key]+ls for ls in value["schedule"]] for key,value in agent_dict.items() ]
agent_schedule_flat_ls = list(chain.from_iterable(agent_schedule_ls))

agent_schedule_df = pd.DataFrame(agent_schedule_flat_ls, columns = ['AgentName','Location', 'Start_Time', 'End_Time',
                                                'Coordinates', 'Activity', 'Activity Name'])

# inf_prevalence = 0.07
# num_inf = np.ceil(num_residents * inf_prevalence)
# num_inf = 1
# selected_inf_resident_ls = random.sample(list(agent_schedule_df.AgentName.unique()), int(num_inf))

# # agent_schedule_df['eta'] = mask_efficiency
# agent_schedule_df['Infectious'] = agent_schedule_df.AgentName.apply(lambda x: True if x in selected_inf_resident_ls else False)
# agent_schedule_df['mu'] = agent_schedule_df['Infectious'].apply(lambda x: mu if x==True else 0.00)
agent_schedule_df['Coordinates'] = agent_schedule_df['Coordinates'].apply(lambda x : [x[0],x[1],0])
agent_schedule_df['AgentType'] = "Resident"

# pickle.dump(agent_schedule_df, open(f"schedule_df_{file_ext}.pkl", "wb"))
pickle.dump(agent_schedule_df, open(f"schedule_df.pkl", "wb"))

# %%
# agent_schedule_df.head()

# %%
# agent_schedule_df[agent_schedule_df['AgentName']=='R16']

# %%
# agent_schedule_df['activity_duration'] = (agent_schedule_df['End_Time'] - agent_schedule_df['Start_Time'])/3600

# %%
# agent_schedule_df.groupby(['Activity Name']).activity_duration.mean()


