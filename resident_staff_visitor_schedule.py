# %%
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
from pathlib import Path
import argparse

parser = argparse.ArgumentParser(description="Agent Schedule")
parser.add_argument("--epoch", type=str, default="0")
parser.add_argument("--file_ext", type=str, default="")

args = parser.parse_args()

# %% [markdown]
# ### Residents

# %%
##Parameter
num_residents = 26
mu = 0.0325
mask_efficiency = 0

# %% [markdown]
# ## Data load

# %%
# 
topology_agent_dict = pickle.load(open(f"topology_agents.pkl","rb"))
east_wing_beds_param_dict = topology_agent_dict["east_wing_beds_param_dict"]
west_wing_beds_param_dict =topology_agent_dict["west_wing_beds_param_dict"]
dining_room_furniture_param_dict =topology_agent_dict["dining_room_furniture_param_dict"]
east_wing_double_br_param_dict = topology_agent_dict["east_wing_double_br_param_dict"]
west_wing_single_br_param_dict = topology_agent_dict["west_wing_single_br_param_dict"]

mis_room_furniture_param_dict = topology_agent_dict["mis_room_furniture_param_dict"]
atrium_furniture_param_dict = topology_agent_dict["atrium_furniture_param_dict"]
# %%

items = Topology.ByBREPPath("items.brep")
agent_dict = {f"R{i}":{} for i in range(num_residents)}

bed_keys = list(east_wing_beds_param_dict.keys()) + list(west_wing_beds_param_dict.keys())
bed_location = {**east_wing_beds_param_dict, **west_wing_beds_param_dict}
bedroom_location = {**east_wing_double_br_param_dict, **west_wing_single_br_param_dict}

bedroom_chair_location = {**topology_agent_dict["east_wing_chair_param_dict"], **topology_agent_dict["west_wing_chair_param_dict"]}

item_vertices = Topology.Vertices(items)
item_locations = []
for v in item_vertices:
    item_locations.append([Vertex.X(v),Vertex.Y(v),0.6])
activity_locs = {i: loc for i,loc in enumerate(item_locations)}



# %% [markdown]
# ## resident schedule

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
# %%
agent_schedule_ls = [[[key]+ls for ls in value["schedule"]] for key,value in agent_dict.items() ]
agent_schedule_flat_ls = list(chain.from_iterable(agent_schedule_ls))

agent_schedule_df = pd.DataFrame(agent_schedule_flat_ls, columns = ['AgentName','Location', 'Start_Time', 'End_Time',
                                                'Coordinates', 'Activity', 'Activity Name'])

agent_schedule_df['Coordinates'] = agent_schedule_df['Coordinates'].apply(lambda x : [x[0],x[1],0])
agent_schedule_df['AgentType'] = 'Resident'
# %%
agent_schedule_df.head()


# %% [markdown]
# ## visitor schedule

# %%
num_visitors = 13
entry_coords = [20,0,0]
entry_coords_ls = [[18.5+i,0,0] for i in np.arange(0,3,0.2)]
random.shuffle(entry_coords_ls)
visit_time = 45*60
chosen_residents = random.sample(list(agent_schedule_df.AgentName.unique()), num_visitors)
visitor_names = [f"V{resident}" for resident in chosen_residents]
agents_new_schedule_ls = []

visitor_schedule_ls = []
for i,visitor in enumerate(visitor_names):
    chosen_visit_time = random.sample(["rest after snacks","rest after evening activity"],k =1)[0]
    visit_time_df = agent_schedule_df[(agent_schedule_df['AgentName'] == visitor.replace("V","")) & 
                                        (agent_schedule_df['Activity Name'] == chosen_visit_time)]
    
    bed_key = visit_time_df['Location'].values[0]
    chair_loc = bedroom_chair_location[bed_key.replace("B","C")][0]
    visit_end_time = visit_time_df['Start_Time'].iloc[0] + visit_time

    visitor_schedule_ls.append([visitor, "MainDoor",visit_time_df['Start_Time'].iloc[0] - 5, 
                                visit_time_df['Start_Time'].iloc[0], entry_coords_ls[i], "walking","entering","Visitor" ])
    visitor_schedule_ls.append([visitor, bed_key.replace("B","C"),visit_time_df['Start_Time'].iloc[0], 
                                visit_end_time , chair_loc, "talking","visiting","Visitor" ])
    visitor_schedule_ls.append([visitor, "MainDoor",visit_end_time, visit_end_time + 5, entry_coords_ls[i], 
                                "walking","existing","Visitor" ])

    
    agent_new_schedule1 = visit_time_df.copy()
    agent_new_schedule1.loc[:,"Activity"] = 'talking'
    agent_new_schedule1.loc[:,"End_Time"] = visit_end_time
    agent_new_schedule1.loc[:,"Activity Name"] = "visiting"

    if float(visit_end_time) < float(visit_time_df['End_Time'].values[0]):
        agent_new_schedule2 = visit_time_df.copy()
        agent_new_schedule2.loc[:,"Start_Time"] = visit_end_time
        agent_new_schedule1 = pd.concat([agent_new_schedule1,agent_new_schedule2])
    
    agents_new_schedule_ls.append(agent_new_schedule1)

    

# %%
agents_new_schedule_df = pd.concat(agents_new_schedule_ls)

end_times = (
    agents_new_schedule_df[agents_new_schedule_df['AgentName'].isin(chosen_residents)]
    .groupby('AgentName')['End_Time']
    .max()
    .rename('max_end')
)

agent_schedule_df = (
    agent_schedule_df
    .merge(end_times, left_on='AgentName', right_index=True, how='left')
)

agent_schedule_df = agent_schedule_df.loc[
    ~(
        agent_schedule_df['AgentName'].isin(chosen_residents) &
        (agent_schedule_df['End_Time'] == agent_schedule_df['max_end'])
    )
].drop(columns='max_end')

agent_schedule_df = pd.concat([agent_schedule_df, agents_new_schedule_df]).sort_values(by = ['AgentName','Start_Time'])


# %%
visitors_schedule_df  = pd.DataFrame(visitor_schedule_ls, columns = agent_schedule_df.columns )

# %% [markdown]
# ## staff schedule

# %%
# ### Staff

# %%
def meal_time_schedules(t_s, t_e,meal_help_dur,valid_chair_keys,DR_furn_dict,mis_furn_dict, meal_type,
                        num_CS=6,CS_shift="Day"):
    chosen_idx = random.sample(range(1,num_CS), k = 2)
    helpers = [f"CS{CS_shift}{i}" for i in chosen_idx]
    not_helpers = [f"CS{CS_shift}{i}" for i in range(1,num_CS) if i not in chosen_idx]
    
    DR1chairs = random.sample([chair for chair in valid_chair_keys if chair.find("DR1")>=0], k = 6)
    DR2chairs = random.sample([chair for chair in valid_chair_keys if chair.find("DR2")>=0], k = 6)

    time_at_loc = meal_help_dur/6
    help_time_ls = [[t_s*3600+time_at_loc*i*60, t_s*3600+time_at_loc*(i+1)*60,helpers[0],DR1chairs[i]] 
                    for i in range(6)]
    help_time_ls.extend([[t_s*3600+time_at_loc*i*60, t_s*3600+time_at_loc*(i+1)*60,helpers[1],DR2chairs[i]]
                         for i in range(6)])
    t_e_helpers = (t_s*3600+time_at_loc*6*60)/3600

    help_time_df = pd.DataFrame(help_time_ls, columns=['StartTime','EndTime','AgentName','Location'])
    help_time_df['Coordinates'] = help_time_df['Location'].apply(lambda x : DR_furn_dict[x][0])
    help_time_df['Activity'] = "talking"
    help_time_df['Activity Name'] = f"{meal_type} help"
    help_time_df['AgentType'] = "Staff"

    staff_room_chairs = [(key, value[0]) for key,value in mis_furn_dict.items()
                             if key.find("SRC")>=0]
    random.shuffle(staff_room_chairs)
    non_helpers = [[name,t_s*3600,t_e*3600,"talking","staff room", "Staff",
                        staff_room_chairs[i][0],staff_room_chairs[i][1]]
                        for i,name in enumerate(not_helpers)]

    non_helpers.extend([[name,t_e_helpers*3600,t_e*3600,"talking","staff room", "Staff",
                        staff_room_chairs[i+3][0],staff_room_chairs[i+3][1]]
                        for i,name in enumerate(helpers)])
    non_helper_df = pd.DataFrame(non_helpers,
                                    columns = ['AgentName','StartTime','EndTime','Activity','Activity Name','AgentType','Location','Coordinates']
                                    )

    return pd.concat([non_helper_df,help_time_df])

def activity_time_schedules(t_s,t_e,activity_locs,act_time):
    act_locs = random.sample(list(activity_locs.keys()), k = 28)
    dur = (t_e-t_s)*60/8
    act_coordinator = [["Staff","ASDay", act_locs[i], activity_locs[act_locs[i]],
                            t_s*3600+dur*i*60,t_s*3600+dur*(i+1)*60,
                            "talking",f"{act_time} activity"]
                            for i in range(8)]
    dur_help = (t_e-t_s)*60/4
    act_coordinator.extend([["Staff",f"CSDay{j+1}", act_locs[8+i+4*j], activity_locs[act_locs[8+i+4*j]],
                                    t_s*3600+dur_help*i*60,t_s*3600+dur_help*(i+1)*60,
                                    "talking",f"{act_time} activity"]
                                    for i in range(4) for j in range(5)])
    act_coordinator_df = pd.DataFrame(act_coordinator,
                                    columns = ['AgentType','AgentName','Location','Coordinates','StartTime','EndTime','Activity','Activity Name',]
                                    )
    return act_coordinator_df

# %%
def staff_break_time_schedule(mis_furn_dict,num_staff, CS_shift,t_s,t_e):
    staff_room_chairs = [(key, value[0]) for key,value in mis_furn_dict.items() if key.find("SRC")>=0]
    random.shuffle(staff_room_chairs)

    staff_room_break = [[f"CS{CS_shift}{i+1}", "Staff",staff_room_chairs[i][0],staff_room_chairs[i][1],
                        t_s*3600,t_e*3600,"talking","break time"]
                        for i in range(num_staff)]
    staff_room_break_df = pd.DataFrame(staff_room_break,
                                    columns = ['AgentName','AgentType','Location','Coordinates','StartTime','EndTime','Activity','Activity Name',]
                                    )
    return staff_room_break_df

# %%
num_residents = len(agent_schedule_df.AgentName.unique())
resident_names = agent_schedule_df.AgentName.unique()

# %%
nursing_station_items = Topology.ByBREPPath("nursing_station_items.brep")
nursing_station_item_vertices = Topology.Vertices(nursing_station_items)
nursing_station_activity_locs = []
for idx,v in enumerate(nursing_station_item_vertices):
    nursing_station_activity_locs.append([idx,[Vertex.X(v),Vertex.Y(v),0.6]])


# %%
staff_schedule_df = pd.DataFrame()
staff_schedule_df['AgentName'] = ['RNDay','CSDay1','CSDay2','CSDay3','CSDay4','CSDay5','RNNight','CSNight1','CSNight2']
staff_schedule_df['AgentType'] = 'Staff'
# %%
day_handover_chosen = random.sample(nursing_station_activity_locs,k=9)
day_handover_chosen_df = pd.DataFrame(day_handover_chosen, columns = ['Location',"Coordinates"])
day_handover_chosen_df['AgentName'] = staff_schedule_df['AgentName'].unique()
day_handover_chosen_df['StartTime'] = 6*3600
day_handover_chosen_df['EndTime'] = 7*3600
day_handover_chosen_df['Activity'] = "talking"
day_handover_chosen_df['Activity Name'] = "Shift handover morning"

staff_schedule_df = pd.merge(staff_schedule_df, day_handover_chosen_df, on=["AgentName"], how='left')

# %%
morn_med_time_ls = [[9*3600+1*i*60, 9*3600+1*(i+1)*60] for i in range(num_residents)]
morn_med_time_ls[-1] = [morn_med_time_ls[-1][0], 9.5*3600]
morn_med_time_df = pd.DataFrame(morn_med_time_ls, columns =['StartTime','EndTime'])
random.shuffle(resident_names)
morn_med_time_df['ResidentName'] = resident_names
morn_med_time_df['AgentName'] = 'RNDay'
morn_med_time_df['Activity'] = "talking"
morn_med_time_df['Activity Name'] = "morning medication round"


agent_schedule_df_sub = agent_schedule_df[agent_schedule_df['Activity Name']=="rest after breakfast"][['AgentName','Location','Coordinates']]
agent_schedule_df_sub.rename(columns={'AgentName': 'ResidentName'},inplace=True)

morn_med_time_df = pd.merge(morn_med_time_df, agent_schedule_df_sub, on = ['ResidentName'], how='left')
morn_med_time_df['AgentType'] = 'Staff'

morn_med_time_df.drop(columns = ['ResidentName'],inplace=True)

staff_schedule_df = pd.concat([staff_schedule_df,morn_med_time_df], axis=0)

nursing_station_loc = random.choice(nursing_station_activity_locs)
day_nurse = [["RNDay",'Staff',"NS", atrium_furniture_param_dict['NC'][0],7*3600, 9*3600,"resting", "sitting"],
            ["RNDay",'Staff',"NS", atrium_furniture_param_dict['NC'][0],9.5*3600, 17*3600,"resting", "sitting"],
            ["RNDay",'Staff',nursing_station_loc[0], nursing_station_loc[1],17*3600, 17.5*3600,"talking", "Shift handover evening"],
            ]
staff_schedule_df.loc[len(staff_schedule_df)] = day_nurse[0]
staff_schedule_df.loc[len(staff_schedule_df)] = day_nurse[1]
staff_schedule_df.loc[len(staff_schedule_df)] = day_nurse[2]

# %%
###change###
morning_wake_up_call = pd.DataFrame()
morning_wake_up_call['ResidentName'] = resident_names
morning_wake_up_call['group_idx'] = [ np.floor(x/5)+1 if np.floor(x/5)+1<=5 else 5 for x in range(26)]
morning_wake_up_call['row_num'] = (morning_wake_up_call.groupby('group_idx').cumcount() + 1)
morning_wake_up_call['AgentName'] = morning_wake_up_call['group_idx'].apply(lambda x: f"CSDay{int(x)}")
morning_wake_up_call['dur'] = morning_wake_up_call['group_idx'].apply(lambda x : 12 if x<5 else 10)
morning_wake_up_call['StartTime'] = morning_wake_up_call.apply(lambda x: 7*3600+x['dur']*(x['row_num']-1)*60, axis=1)
morning_wake_up_call['EndTime'] = morning_wake_up_call.apply(lambda x: 7*3600+x['dur']*x['row_num']*60, axis=1)

morning_wake_up_call['AgentType'] = "Staff"
morning_wake_up_call['Activity'] = "talking"
morning_wake_up_call['Activity Name'] = "morning wake up call"
morning_wake_up_call = pd.merge(morning_wake_up_call, agent_schedule_df_sub, on = ['ResidentName'], how='left')

morning_wake_up_call.drop(columns = ['ResidentName','group_idx','row_num','dur'],inplace=True)

staff_schedule_df = pd.concat([staff_schedule_df,morning_wake_up_call], axis=0)

# %%
staff_schedule_df = pd.concat([staff_schedule_df,
                    meal_time_schedules(8, 9.5,60,valid_chair_keys,
                    dining_room_furniture_param_dict,mis_room_furniture_param_dict
                            , "breakfast")])

# %%
staff_schedule_df = pd.concat([staff_schedule_df,
                    activity_time_schedules(9.5,11.5,activity_locs,"morning")])

# %%
staff_schedule_df = pd.concat([staff_schedule_df,
                    meal_time_schedules(11.5, 12,15,valid_chair_keys,
                    dining_room_furniture_param_dict,mis_room_furniture_param_dict
                            , "snacks")])

# %%
staff_schedule_df = pd.concat([staff_schedule_df,
                               staff_break_time_schedule(mis_room_furniture_param_dict,5, "Day",12,13)])

# %%
staff_schedule_df = pd.concat([staff_schedule_df,
                    meal_time_schedules(13, 14,45,valid_chair_keys,
                    dining_room_furniture_param_dict,mis_room_furniture_param_dict
                            , "lunch")])

# %%
staff_schedule_df = pd.concat([staff_schedule_df,
                    activity_time_schedules(14,16.5,activity_locs,"evening")])

# %%
###change###
staff_schedule_df = pd.concat([staff_schedule_df,
                               staff_break_time_schedule(mis_room_furniture_param_dict,5, "Day",16.5,17)])

# %%
staff_schedule_df = pd.concat([staff_schedule_df,
                               staff_break_time_schedule(mis_room_furniture_param_dict,3, "Night",17,17.5)])



# %%
 

staff_schedule_df = pd.concat([staff_schedule_df,
                    meal_time_schedules(17.5, 19,60,valid_chair_keys,dining_room_furniture_param_dict
                    ,mis_room_furniture_param_dict, meal_type="dinner",
                        num_CS=4,CS_shift="Night")])

# %%
###change###
night_check_up_call = pd.DataFrame()
night_check_up_call['ResidentName'] = resident_names
night_check_up_call['group_idx'] = [ np.floor(x/8)+1 if np.floor(x/8)+1<=3 else 3 for x in range(26)]
night_check_up_call['row_num'] = (night_check_up_call.groupby('group_idx').cumcount() + 1)
night_check_up_call['dur'] = night_check_up_call['group_idx'].apply(lambda x : 7.5 if x<3 else 6)
night_check_up_call['StartTime'] = night_check_up_call.apply(lambda x: 19*3600+x['dur']*(x['row_num']-1)*60,axis=1)
night_check_up_call['EndTime'] = night_check_up_call.apply(lambda x: 19*3600+x['dur']*x['row_num']*60,axis=1)
night_check_up_call['AgentName'] = night_check_up_call['group_idx'].apply(lambda x: f"CSNight{int(x)}")
night_check_up_call['AgentType'] = "Staff"
night_check_up_call['Activity'] = "talking"
night_check_up_call['Activity Name'] = "night check up call"
night_check_up_call = pd.merge(night_check_up_call, agent_schedule_df_sub, on = ['ResidentName'], how='left')
night_check_up_call.drop(columns = ['ResidentName','group_idx','row_num','dur'],inplace=True)

staff_schedule_df = pd.concat([staff_schedule_df,night_check_up_call], axis=0)
# %%
staff_schedule_df = pd.concat([staff_schedule_df,staff_break_time_schedule(mis_room_furniture_param_dict,3, "Night",20,21.5)])

# %%
nursing_station_loc = random.choice(nursing_station_activity_locs)
night_nurse = [["RNNight",'Staff',nursing_station_loc[0], nursing_station_loc[1],17*3600, 17.5*3600,"talking", "Shift handover evening"],
                ["RNNight",'Staff',"NS", atrium_furniture_param_dict['NC'][0],17.5*3600, 21.5*3600,"resting", "sitting at nurse station"]
                ]
staff_schedule_df.loc[len(staff_schedule_df)] = night_nurse[0]
staff_schedule_df.loc[len(staff_schedule_df)] = night_nurse[1]
# %%
staff_schedule_df.rename(columns={'StartTime':'Start_Time', 'EndTime':'End_Time'},inplace=True)


# %%
# ### merging the schedules


# %%
resident_and_staff_schedule = pd.concat([agent_schedule_df, staff_schedule_df, visitors_schedule_df], axis =0).reset_index()

# %%
path = Path("schedule_df.pkl")
if path.exists():
    path.unlink()

with open(path, "wb") as f:
    pickle.dump(resident_and_staff_schedule, f)

####
resident_and_staff_schedule["epoch"]  = args.epoch
resident_and_staff_schedule["file_ext"]  = args.file_ext

import os
path = f"agent_schedules_per_epoch_{args.file_ext}.csv"
write_header = not os.path.exists(path)

resident_and_staff_schedule.to_csv(
                                    path,
                                    mode="a",
                                    index=False,
                                    header=write_header
                                )

# %%



