
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import math
from random import uniform
import random

def create_schedule():
    # #### Creating labels for care home residents, care staff, and visitors
    num_residents = 26
    assisted_residents = 7 ##int(num_residents*0.3)
    room_bound_residents = 2 ##int(num_residents*0.1)
    non_assisted_residents = 17 ##num_residents - assisted_residents - room_bound_residents

    # resident ids
    non_assist_res_names = [f"NAR{i}" for i in range(non_assisted_residents)]
    assist_res_names = [f"AR{i}" for i in range(assisted_residents)]
    room_bound_res_names = [f"RBR{i}" for i in range(room_bound_residents)]

    # visitors ids and map with host residents
    visit_strt_times = [10,11,13,14,15]
    visit_dur = 1
    visited_res = int(num_residents*0.5) - 1
    non_assisted_visit_residents = int(visited_res * non_assisted_residents / (num_residents - room_bound_residents))
    non_assited_visit_res = random.sample(non_assist_res_names, k = non_assisted_visit_residents)
    assisted_visit_res = random.sample(assist_res_names, k = visited_res - non_assisted_visit_residents)
    room_bound_visit_res = random.sample(room_bound_res_names , k = 1)

    # care staff ids
    morning_staff = [f"MS{i}" for i in range(5)]
    evening_staff = [f"ES{i}" for i in range(3)]
    night_staff = [f"NS{i}" for i in range(2)]


    # morning shift care staff to resident mapping
    non_assist_per_staff = int(np.ceil(non_assisted_residents/5))
    assist_per_staff = int(np.ceil(assisted_residents/5))
    morning_staff_res = {staff:non_assist_res_names[i*non_assist_per_staff:i*non_assist_per_staff+non_assist_per_staff] +
                        assist_res_names[i*assist_per_staff:i*assist_per_staff+assist_per_staff] 
                        for i, staff in enumerate(morning_staff)}
    morning_staff_res['MS4'].extend(room_bound_res_names)



    # evening shift care staff to resident mapping
    non_assist_per_staff = int(np.ceil(non_assisted_residents/3))

    assist_per_staff = int(np.ceil(assisted_residents/3))
    evening_staff_res = {staff:non_assist_res_names[i*non_assist_per_staff:i*non_assist_per_staff+non_assist_per_staff] +
                        assist_res_names[i*assist_per_staff:i*assist_per_staff+assist_per_staff] 
                        for i, staff in enumerate(evening_staff)}
    evening_staff_res['ES2'].extend(room_bound_res_names)

    assist_transfer = [res for res in evening_staff_res['ES2'] if res.find("AR")>=0 and res.find("NAR")<0]
    evening_staff_res['ES1'].extend(assist_transfer)

    evening_staff_res['ES2'] = [res for res in evening_staff_res['ES2'] if res not in assist_transfer]



    # night shift care staff to resident mapping
    non_assist_per_staff = int(np.ceil(non_assisted_residents/2))
    assist_per_staff = int(np.ceil(assisted_residents/2))
    night_staff_res = {staff:non_assist_res_names[i*non_assist_per_staff:i*non_assist_per_staff+non_assist_per_staff] +
                        assist_res_names[i*assist_per_staff:i*assist_per_staff+assist_per_staff] 
                        for i, staff in enumerate(night_staff)}
    night_staff_res['NS1'].extend(room_bound_res_names)



    # #### utility functions


    ## unit test for continuous end time and start time of the agents
    def continuous_time_unit_test(df,grp_ls=['AgentName']):
        df.sort_values(by=['AgentName','Start_Time'], inplace=True)
        df['start_time_lag'] = df.groupby(grp_ls)['Start_Time'].shift(-1)
        df['lag_diff'] = df['End_Time'] - df['start_time_lag']
        unit_test_df = df[(~df.start_time_lag.isna()) & (df.lag_diff!=0)]
        if len(unit_test_df) > 0 :
            print(unit_test_df)
        else:
            print("continuous time check passed with flying colours!")


    # #### non assisted residents' schedule


    ### one with no visitors
    def no_assist_no_visitor_res(agent_name):

        meal_strt_t = {meal_type:np.round(uniform(0,0.15),2) for meal_type in ['breakfast','lunch','dinner']}

        agent_schedule_ls = [[7, 8+meal_strt_t['breakfast'], "bedroom", "morning_routine", "resting"],
                            [8+meal_strt_t['breakfast'], 9, "dining", "breakfast", "talking"],
                            [ 9, 11, "lounge", "morning_activity", "talking"],
                            [ 11, 12+meal_strt_t['lunch'], "bedroom", "morning_rest", "resting"],
                            [ 12+meal_strt_t['lunch'], 13, "dining", "lunch", "talking"],
                            [ 13, 16, "lounge", "evening_activity", "talking"],
                            [ 16, 17.5+meal_strt_t['dinner'], "bedroom", "evening_rest", "resting"],
                            [ 17.5+meal_strt_t['dinner'], 18.5, "dining", "dinner", "talking"],
                            [ 18.5, 21, "bedroom","night_rest", "resting"]
                            ]
        agent_sched_df = pd.DataFrame(agent_schedule_ls,columns = ["Start_Time",'End_Time','location','Activity Name','Activity Type'])
        agent_sched_df['AgentName'] = agent_name
        agent_sched_df['AgentType'] = 'Resident'
        agent_sched_df['Visitor'] = 'NA'

        return agent_sched_df



    ### one with a visitor
    def no_assist_with_visitor_res(agent_name):
        visit_hour = random.sample(visit_strt_times, k = 1)[0]

        meal_strt_t = {meal_type:np.round(uniform(0,0.15),2) for meal_type in ['breakfast','lunch','dinner']}

        if visit_hour == 10:
            agent_schedule_ls = [[7, 8+meal_strt_t['breakfast'], "bedroom", "morning_routine", "resting"],
                            [8+meal_strt_t['breakfast'], 9, "dining", "breakfast", "talking"],
                            [ 9, 10, "lounge", "morning_activity", "talking"],
                            [ 10, 11, "lounge", "morning_visit", "talking"],
                            [ 11, 12+meal_strt_t['lunch'], "bedroom", "morning_rest", "resting"],
                            [ 12+meal_strt_t['lunch'], 13, "dining", "lunch", "talking"],
                            [ 13, 16, "lounge", "evening_activity", "talking"],
                            [ 16, 17.5+meal_strt_t['dinner'], "bedroom", "evening_rest", "resting"],
                            [ 17.5+meal_strt_t['dinner'], 18.5, "dining", "dinner", "talking"],
                            [ 18.5, 21, "bedroom","night_rest", "resting"]
                            ]
        elif visit_hour == 11:
            agent_schedule_ls = [[7, 8+meal_strt_t['breakfast'], "bedroom", "morning_routine", "resting"],
                                [8+meal_strt_t['breakfast'], 9, "dining", "breakfast", "talking"],
                                [ 9, 11, "lounge", "morning_activity", "talking"],
                                [ 11, 12+meal_strt_t['lunch'], "bedroom", "morning_visit", "talking"],
                                [ 12+meal_strt_t['lunch'], 13, "dining", "lunch", "talking"],
                                [ 13, 16, "lounge", "evening_activity", "talking"],
                                [ 16, 17.5+meal_strt_t['dinner'], "bedroom", "evening_rest", "resting"],
                                [ 17.5+meal_strt_t['dinner'], 18.5, "dining", "dinner", "talking"],
                                [ 18.5, 21, "bedroom","night_rest", "resting"]
                                ]
        elif visit_hour == 13:
            agent_schedule_ls = [[7, 8+meal_strt_t['breakfast'], "bedroom", "morning_routine", "resting"],
                                [8+meal_strt_t['breakfast'], 9, "dining", "breakfast", "talking"],
                                [ 9, 11, "lounge", "morning_activity", "talking"],
                                [ 11, 12+meal_strt_t['lunch'], "bedroom", "morning_rest", "resting"],
                                [ 12+meal_strt_t['lunch'], 13, "dining", "lunch", "talking"],
                                [ 13, 14, "lounge", "evening_visit", "talking"],
                                [ 14, 16, "lounge", "evening_activity", "talking"],
                                [ 16, 17.5+meal_strt_t['dinner'], "bedroom", "evening_rest", "resting"],
                                [ 17.5+meal_strt_t['dinner'], 18.5, "dining", "dinner", "talking"],
                                [ 18.5, 21, "bedroom","night_rest", "resting"]
                                ]  
        elif visit_hour == 14:
            agent_schedule_ls = [[7, 8+meal_strt_t['breakfast'], "bedroom", "morning_routine", "resting"],
                            [8+meal_strt_t['breakfast'], 9, "dining", "breakfast", "talking"],
                            [ 9, 11, "lounge", "morning_activity", "talking"],
                            [ 11, 12+meal_strt_t['lunch'], "bedroom", "morning_rest", "resting"],
                            [ 12+meal_strt_t['lunch'], 13, "dining", "lunch", "talking"],
                            [ 13, 14, "lounge", "evening_activity", "talking"],
                            [ 14, 15, "lounge", "evening_visit", "talking"],
                            [ 15, 16, "lounge", "evening_activity", "talking"],
                            [ 16, 17.5+meal_strt_t['dinner'], "bedroom", "evening_rest", "resting"],
                            [ 17.5+meal_strt_t['dinner'], 18.5, "dining", "dinner", "talking"],
                            [ 18.5, 21, "bedroom","night_rest", "resting"]
                            ]  
        elif visit_hour == 15:
            agent_schedule_ls = [[7, 8+meal_strt_t['breakfast'], "bedroom", "morning_routine", "resting"],
                            [8+meal_strt_t['breakfast'], 9, "dining", "breakfast", "talking"],
                            [ 9, 11, "lounge", "morning_activity", "talking"],
                            [ 11, 12+meal_strt_t['lunch'], "bedroom", "morning_rest", "resting"],
                            [ 12+meal_strt_t['lunch'], 13, "dining", "lunch", "talking"],
                            [ 13, 15, "lounge", "evening_activity", "talking"],
                            [ 15, 16, "lounge", "evening_visit", "talking"],
                            [ 16, 17.5+meal_strt_t['dinner'], "bedroom", "evening_rest", "resting"],
                            [ 17.5+meal_strt_t['dinner'], 18.5, "dining", "dinner", "talking"],
                            [ 18.5, 21, "bedroom","night_rest", "resting"]
                            ] 

        agent_sched_df = pd.DataFrame(agent_schedule_ls,columns = ["Start_Time",'End_Time','location','Activity Name','Activity Type'])
        agent_sched_df['AgentName'] = agent_name
        agent_sched_df['AgentType'] = 'Resident'
        agent_sched_df['Visitor'] = f"V{agent_name}"

        return agent_sched_df


    no_assist_schedule_ls = []
    for res in non_assist_res_names:
        if res in non_assited_visit_res:
            schedule_df = no_assist_with_visitor_res(res)
        else:
            schedule_df = no_assist_no_visitor_res(res)
        no_assist_schedule_ls.append(schedule_df)

    no_assist_schedule = pd.concat(no_assist_schedule_ls)


    continuous_time_unit_test(no_assist_schedule)


    # #### room bound residents' schedule


    room_bound_schedule_ls = []
    for res in room_bound_res_names:
        if res in room_bound_visit_res:
            schedule_df = no_assist_with_visitor_res(res)
        else:
            schedule_df = no_assist_no_visitor_res(res)
        room_bound_schedule_ls.append(schedule_df)

    room_bound_schedule = pd.concat(room_bound_schedule_ls)


    room_bound_schedule['location'] = 'bedroom'
    room_bound_schedule['Activity Type'] = room_bound_schedule['Activity Name'].apply(lambda x: 'talking' if x in ['breakfast','lunch','dinner']
                                                                                                or x.find("visit")>=0 else 'resting')


    continuous_time_unit_test(room_bound_schedule)


    #### staff required: meals and hourly check-in
    def room_bound_staff_meal_sched(morn_agent_name, eve_agent_name):
        meal_times = {'breakfast': 8,'lunch': 12,'dinner' : 17.5,}
        agent_schedule_ls = []
        for meal_type in ['breakfast','lunch','dinner']:
            st_t = meal_times[meal_type]
            if meal_type != 'dinner': 
                agent_name =  morn_agent_name
                round_max = 0.8
            else: 
                agent_name = eve_agent_name
                round_max = 0.5
                
            agent_schedule_ls.append([agent_name,st_t-0.25, st_t - 0.15, "kitchen", f"{meal_type}_collect", "talking" , "NA"])
            agent_schedule_ls.append([agent_name,st_t-0.15, st_t, "dining", f"{meal_type}_deliver", "talking" , "NA"])
            agent_schedule_ls.append([agent_name,st_t, st_t + 0.1, "kitchen", f"{meal_type}_collect", "talking" , "NA"])
            agent_schedule_ls.append([agent_name,st_t + 0.1, st_t + 0.2, "bedroom", f"{meal_type}_deliver", "talking", "RBR0"])
            agent_schedule_ls.append([agent_name,st_t + 0.2, st_t + 0.3, "bedroom", f"{meal_type}_deliver", "talking", "RBR1"])

            for num_rounds in np.arange(0.3,round_max,0.2):
                agent_schedule_ls.append([agent_name,st_t+num_rounds, st_t + num_rounds + 0.1, "kitchen", f"{meal_type}_collect", "talking" , "NA"])
                agent_schedule_ls.append([agent_name,st_t+num_rounds + 0.1, st_t+num_rounds + 0.2, "dining", f"{meal_type}_deliver", "talking" , "NA"])

        agent_sched_df = pd.DataFrame(agent_schedule_ls,columns = ['AgentName',"Start_Time",'End_Time','location','Activity Name','Activity Type','Assigned_Res'])
        agent_sched_df['AgentType'] = 'Staff'

        return agent_sched_df

            


    def room_bound_checkins(morn_agent_name, eve_agent_name):
        check_ins = {'morning':[morn_agent_name, [9.5, 10.5, 11.5]],
                    'afternoon':[morn_agent_name, [13.5]],
                    'evening':[eve_agent_name, [14.5, 15.5, 16.5]],
                    }
        agent_schedule_ls = []
        for shift, checks in check_ins.items():
            time_ls = checks[1]
            for st_t in time_ls:
                agent_schedule_ls.append([checks[0],st_t, st_t+0.1, "bedroom",f"{shift}_checkin","talking",'RBR0'])
                agent_schedule_ls.append([checks[0],st_t+0.1, st_t+0.2, "bedroom",f"{shift}_checkin","talking",'RBR1'])
        agent_sched_df = pd.DataFrame(agent_schedule_ls,columns = ['AgentName',"Start_Time",'End_Time','location','Activity Name','Activity Type','Assigned_Res'])
        agent_sched_df['AgentType'] = 'Staff'

        return agent_sched_df


    room_bound_staff_schedule = pd.concat([room_bound_staff_meal_sched('MS4', 'ES2'),
                                            room_bound_checkins('MS4', 'ES2')]
                                        )


    # #### walking assistance staff schedule


    def walk_assist_staff_schedule(morn_agent_name = 'NA', eve_agent_name = 'NA',assist_num = []):

        agent_schedule_ls = []
        activity_times = {'breakfast': {'start_time':8, 'pickup':'bedroom', 'drop':'dining'},
                            'morning_activity':{'start_time':9, 'pickup':'dining', 'drop':'lounge'},
                            'morning_rest':{'start_time':11, 'pickup':'lounge', 'drop':'bedroom'},
                            'lunch': {'start_time':12, 'pickup':'bedroom', 'drop':'dining'},
                            'evening_activity':{'start_time':13, 'pickup':'dining', 'drop':'lounge'},
                            'evening_rest':{'start_time':16, 'pickup':'lounge', 'drop':'bedroom'},
                            'dinner' : {'start_time':17.5, 'pickup':'bedroom', 'drop':'dining'},
                            'night_rest':{'start_time':18.5, 'pickup':'dining', 'drop':'bedroom'},
                            }

        if morn_agent_name!='NA':
            req_act_times = {key:value for key,value in activity_times.items() if value['start_time']<=13}
            agent_name = morn_agent_name
        elif eve_agent_name!='NA':
            req_act_times = {key:value for key,value in activity_times.items() if value['start_time']>13}
            agent_name = eve_agent_name
        else:
            print("Not a morning or evening staff!")

        for act_type, act_info in req_act_times.items():
            st_t = act_info['start_time']
            for res_num,res in enumerate(assist_num):
                agent_schedule_ls.extend([[agent_name,st_t+0.08*2*res_num, st_t+0.08*(2*res_num+1), act_info['pickup'],f"collect_{act_type}_assist","talking",res,act_type,'collect'],
                                            [agent_name,st_t+0.08*(2*res_num+1), st_t + 0.08*(2*res_num+2), act_info['drop'],f"deliver_{act_type}_assist","talking",res,act_type,'deliver'],]
                                            )
        
        agent_sched_df = pd.DataFrame(agent_schedule_ls,columns = ["AgentName","Start_Time",'End_Time','location','Activity Name','Activity Type','Assigned_Res','act_type','staff_action'])
        agent_sched_df['AgentName'] = agent_name
        agent_sched_df['AgentType'] = 'Staff'

        return agent_sched_df
        


    assist_staff_schedule_ls = []
    for morn_agent_name,res_ls in morning_staff_res.items():
        assist_num = [res for res in res_ls if res.find("AR") >=0 and res.find("NAR")<0]
        if len(assist_num)>0:
            tmp_schedule_df = walk_assist_staff_schedule(morn_agent_name=morn_agent_name,assist_num=assist_num)
            assist_staff_schedule_ls.append(tmp_schedule_df)

    for eve_agent_name,res_ls in evening_staff_res.items():
        assist_num = [res for res in res_ls if res.find("AR") >=0 and res.find("NAR")<0]
        if len(assist_num)>0:
            tmp_schedule_df = walk_assist_staff_schedule(eve_agent_name=eve_agent_name,assist_num=assist_num)
            assist_staff_schedule_ls.append(tmp_schedule_df)


    assist_staff_schedule = pd.concat(assist_staff_schedule_ls)
    continuous_time_unit_test(assist_staff_schedule,['AgentName','act_type'])


    # #### walking assitance residents' schedule with no visitors


    ## no visitor assisted agent
    def assist_no_visitor(agent_name, assist_staff_sched_df):
        agent_sched_df_filtered = assist_staff_sched_df[(assist_staff_sched_df.Assigned_Res == agent_name) &
                                                        (assist_staff_sched_df.staff_action == 'deliver') 
                                                        ]

        start_time_assist_map = (agent_sched_df_filtered
                                .drop_duplicates(subset=['act_type'])
                                .set_index('act_type')['Start_Time']
                                .to_dict())

        collect_drop_t = 0.08

        resident_schedule_ls = [
                                [7, start_time_assist_map['breakfast']-collect_drop_t, "bedroom", "morning_routine", "resting"], 
                                [start_time_assist_map['breakfast']-collect_drop_t, start_time_assist_map['breakfast'], "bedroom", "morning_routine", "resting"],
                                [start_time_assist_map['breakfast'], start_time_assist_map['morning_activity']-collect_drop_t, "dining", "breakfast", "talking"],
                                [start_time_assist_map['morning_activity']-collect_drop_t, start_time_assist_map['morning_activity'], "dining", "breakfast", "talking"],
                                [start_time_assist_map['morning_activity'], start_time_assist_map['morning_rest']-collect_drop_t, "lounge", "morning_activity", "talking"],
                                [start_time_assist_map['morning_rest']-collect_drop_t, start_time_assist_map['morning_rest'], "lounge", "morning_activity", "talking"],
                                [start_time_assist_map['morning_rest'], start_time_assist_map['lunch']-collect_drop_t, "bedroom", "morning_rest", "resting"],
                                [start_time_assist_map['lunch']-collect_drop_t, start_time_assist_map['lunch'], "bedroom", "morning_rest", "resting"],
                                [start_time_assist_map['lunch'], start_time_assist_map['evening_activity']-collect_drop_t, "dining", "lunch", "talking"],
                                [start_time_assist_map['evening_activity']-collect_drop_t, start_time_assist_map['evening_activity'], "dining", "lunch", "talking"],
                                [start_time_assist_map['evening_activity'], start_time_assist_map['evening_rest']-collect_drop_t, "lounge", "evening_activity", "talking"],
                                [start_time_assist_map['evening_rest']-collect_drop_t, start_time_assist_map['evening_rest'], "lounge", "evening_activity", "talking"],
                                [start_time_assist_map['evening_rest'], start_time_assist_map['dinner']-collect_drop_t, "bedroom", "evening_rest", "resting"],
                                [start_time_assist_map['dinner']-collect_drop_t, start_time_assist_map['dinner'], "bedroom", "evening_rest", "resting"],
                                [start_time_assist_map['dinner'], start_time_assist_map['night_rest']-collect_drop_t, "dining", "dinner", "talking"],
                                [start_time_assist_map['night_rest']-collect_drop_t, start_time_assist_map['night_rest'], "dining", "dinner", "talking"],
                                [start_time_assist_map['night_rest'], 21, "bedroom","night_rest", "resting"]
                            ]
            
        resident_schedule_df = pd.DataFrame(resident_schedule_ls,columns = ["Start_Time",'End_Time','location','Activity Name','Activity Type'])
        resident_schedule_df['AgentName'] = agent_name
        resident_schedule_df['AgentType'] = 'Resident'
        resident_schedule_df['Visitor'] = 'NA'   

        return resident_schedule_df                


    assit_no_visitor_schedule_ls = []
    for res in assist_res_names:
        if res not in assisted_visit_res:
            print(res)
            tmpdf_assist_res = assist_no_visitor(agent_name=res, assist_staff_sched_df=assist_staff_schedule)
            assit_no_visitor_schedule_ls.append(tmpdf_assist_res)
            continuous_time_unit_test(tmpdf_assist_res)
            print("*"*100)


    # #### walking assitance residents' schedule with no visitors


    ## with visitor assisted agent
    def assist_with_visitor(agent_name, assist_staff_sched_df):
        agent_sched_df_filtered = assist_staff_sched_df[(assist_staff_sched_df.Assigned_Res == agent_name) &
                                                        (assist_staff_sched_df.staff_action == 'deliver') 
                                                        ]

        start_time_assist_map = (agent_sched_df_filtered
                                .drop_duplicates(subset=['act_type'])
                                .set_index('act_type')['Start_Time']
                                .to_dict())

        collect_drop_t = 0.08

        visit_hour = random.sample(visit_strt_times, k = 1)[0]

        if visit_hour == 10:
            resident_schedule_ls = [
                                    [7, start_time_assist_map['breakfast']-collect_drop_t, "bedroom", "morning_routine", "resting"], 
                                    [start_time_assist_map['breakfast']-collect_drop_t, start_time_assist_map['breakfast'], "bedroom", "morning_routine", "resting"],
                                    [start_time_assist_map['breakfast'], start_time_assist_map['morning_activity']-collect_drop_t, "dining", "breakfast", "talking"],
                                    [start_time_assist_map['morning_activity']-collect_drop_t, start_time_assist_map['morning_activity'], "dining", "breakfast", "talking"],
                                    [start_time_assist_map['morning_activity'], 10, "lounge", "morning_activity", "talking"],
                                    [10,start_time_assist_map['morning_rest']-collect_drop_t, "lounge", "morning_visit", "talking"],
                                    [start_time_assist_map['morning_rest']-collect_drop_t, start_time_assist_map['morning_rest'], "lounge", "morning_activity", "talking"],
                                    [start_time_assist_map['morning_rest'], start_time_assist_map['lunch']-collect_drop_t, "bedroom", "morning_rest", "resting"],
                                    [start_time_assist_map['lunch']-collect_drop_t, start_time_assist_map['lunch'], "bedroom", "morning_rest", "resting"],
                                    [start_time_assist_map['lunch'], start_time_assist_map['evening_activity']-collect_drop_t, "dining", "lunch", "talking"],
                                    [start_time_assist_map['evening_activity']-collect_drop_t, start_time_assist_map['evening_activity'], "dining", "lunch", "talking"],
                                    [start_time_assist_map['evening_activity'], start_time_assist_map['evening_rest']-collect_drop_t, "lounge", "evening_activity", "talking"],
                                    [start_time_assist_map['evening_rest']-collect_drop_t, start_time_assist_map['evening_rest'], "lounge", "evening_activity", "talking"],
                                    [start_time_assist_map['evening_rest'], start_time_assist_map['dinner']-collect_drop_t, "bedroom", "evening_rest", "resting"],
                                    [start_time_assist_map['dinner']-collect_drop_t, start_time_assist_map['dinner'], "bedroom", "evening_rest", "resting"],
                                    [start_time_assist_map['dinner'], start_time_assist_map['night_rest']-collect_drop_t, "dining", "dinner", "talking"],
                                    [start_time_assist_map['night_rest']-collect_drop_t, start_time_assist_map['night_rest'], "dining", "dinner", "talking"],
                                    [start_time_assist_map['night_rest'], 21, "bedroom","night_rest", "resting"]
                                ]
        elif visit_hour == 11:
            resident_schedule_ls = [
                                [7, start_time_assist_map['breakfast']-collect_drop_t, "bedroom", "morning_routine", "resting"], 
                                [start_time_assist_map['breakfast']-collect_drop_t, start_time_assist_map['breakfast'], "bedroom", "morning_routine", "resting"],
                                [start_time_assist_map['breakfast'], start_time_assist_map['morning_activity']-collect_drop_t, "dining", "breakfast", "talking"],
                                [start_time_assist_map['morning_activity']-collect_drop_t, start_time_assist_map['morning_activity'], "dining", "breakfast", "talking"],
                                [start_time_assist_map['morning_activity'], start_time_assist_map['morning_rest']-collect_drop_t, "lounge", "morning_activity", "talking"],
                                [start_time_assist_map['morning_rest']-collect_drop_t, start_time_assist_map['morning_rest'], "lounge", "morning_activity", "talking"],
                                [start_time_assist_map['morning_rest'], start_time_assist_map['lunch']-collect_drop_t, "bedroom", "morning_visit", "talking"],
                                [start_time_assist_map['lunch']-collect_drop_t, start_time_assist_map['lunch'], "bedroom", "morning_rest", "resting"],
                                [start_time_assist_map['lunch'], start_time_assist_map['evening_activity']-collect_drop_t, "dining", "lunch", "talking"],
                                [start_time_assist_map['evening_activity']-collect_drop_t, start_time_assist_map['evening_activity'], "dining", "lunch", "talking"],
                                [start_time_assist_map['evening_activity'], start_time_assist_map['evening_rest']-collect_drop_t, "lounge", "evening_activity", "talking"],
                                [start_time_assist_map['evening_rest']-collect_drop_t, start_time_assist_map['evening_rest'], "lounge", "evening_activity", "talking"],
                                [start_time_assist_map['evening_rest'], start_time_assist_map['dinner']-collect_drop_t, "bedroom", "evening_rest", "resting"],
                                [start_time_assist_map['dinner']-collect_drop_t, start_time_assist_map['dinner'], "bedroom", "evening_rest", "resting"],
                                [start_time_assist_map['dinner'], start_time_assist_map['night_rest']-collect_drop_t, "dining", "dinner", "talking"],
                                [start_time_assist_map['night_rest']-collect_drop_t, start_time_assist_map['night_rest'], "dining", "dinner", "talking"],
                                [start_time_assist_map['night_rest'], 21, "bedroom","night_rest", "resting"]
                            ]
        
        elif visit_hour == 13:
            resident_schedule_ls = [
                                [7, start_time_assist_map['breakfast']-collect_drop_t, "bedroom", "morning_routine", "resting"], 
                                [start_time_assist_map['breakfast']-collect_drop_t, start_time_assist_map['breakfast'], "bedroom", "morning_routine", "resting"],
                                [start_time_assist_map['breakfast'], start_time_assist_map['morning_activity']-collect_drop_t, "dining", "breakfast", "talking"],
                                [start_time_assist_map['morning_activity']-collect_drop_t, start_time_assist_map['morning_activity'], "dining", "breakfast", "talking"],
                                [start_time_assist_map['morning_activity'], start_time_assist_map['morning_rest']-collect_drop_t, "lounge", "morning_activity", "talking"],
                                [start_time_assist_map['morning_rest']-collect_drop_t, start_time_assist_map['morning_rest'], "lounge", "morning_activity", "talking"],
                                [start_time_assist_map['morning_rest'], start_time_assist_map['lunch']-collect_drop_t, "bedroom", "morning_rest", "resting"],
                                [start_time_assist_map['lunch']-collect_drop_t, start_time_assist_map['lunch'], "bedroom", "morning_rest", "resting"],
                                [start_time_assist_map['lunch'], start_time_assist_map['evening_activity']-collect_drop_t, "dining", "lunch", "talking"],
                                [start_time_assist_map['evening_activity']-collect_drop_t, start_time_assist_map['evening_activity'], "dining", "lunch", "talking"],
                                [start_time_assist_map['evening_activity'], 14, "lounge", "evening_visit", "talking"],
                                [14, start_time_assist_map['evening_rest']-collect_drop_t, "lounge", "evening_activity", "talking"],
                                [start_time_assist_map['evening_rest']-collect_drop_t, start_time_assist_map['evening_rest'], "lounge", "evening_activity", "talking"],
                                [start_time_assist_map['evening_rest'], start_time_assist_map['dinner']-collect_drop_t, "bedroom", "evening_rest", "resting"],
                                [start_time_assist_map['dinner']-collect_drop_t, start_time_assist_map['dinner'], "bedroom", "evening_rest", "resting"],
                                [start_time_assist_map['dinner'], start_time_assist_map['night_rest']-collect_drop_t, "dining", "dinner", "talking"],
                                [start_time_assist_map['night_rest']-collect_drop_t, start_time_assist_map['night_rest'], "dining", "dinner", "talking"],
                                [start_time_assist_map['night_rest'], 21, "bedroom","night_rest", "resting"]
                            ]
        elif visit_hour == 14:
            resident_schedule_ls = [
                                        [7, start_time_assist_map['breakfast']-collect_drop_t, "bedroom", "morning_routine", "resting"], 
                                        [start_time_assist_map['breakfast']-collect_drop_t, start_time_assist_map['breakfast'], "bedroom", "morning_routine", "resting"],
                                        [start_time_assist_map['breakfast'], start_time_assist_map['morning_activity']-collect_drop_t, "dining", "breakfast", "talking"],
                                        [start_time_assist_map['morning_activity']-collect_drop_t, start_time_assist_map['morning_activity'], "dining", "breakfast", "talking"],
                                        [start_time_assist_map['morning_activity'], start_time_assist_map['morning_rest']-collect_drop_t, "lounge", "morning_activity", "talking"],
                                        [start_time_assist_map['morning_rest']-collect_drop_t, start_time_assist_map['morning_rest'], "lounge", "morning_activity", "talking"],
                                        [start_time_assist_map['morning_rest'], start_time_assist_map['lunch']-collect_drop_t, "bedroom", "morning_rest", "resting"],
                                        [start_time_assist_map['lunch']-collect_drop_t, start_time_assist_map['lunch'], "bedroom", "morning_rest", "resting"],
                                        [start_time_assist_map['lunch'], start_time_assist_map['evening_activity']-collect_drop_t, "dining", "lunch", "talking"],
                                        [start_time_assist_map['evening_activity']-collect_drop_t, start_time_assist_map['evening_activity'], "dining", "lunch", "talking"],
                                        [start_time_assist_map['evening_activity'], 14, "lounge", "evening_activity", "talking"],
                                        [14, 15, "lounge", "evening_visit", "talking"],
                                        [15, start_time_assist_map['evening_rest']-collect_drop_t, "lounge", "evening_activity", "talking"],
                                        [start_time_assist_map['evening_rest']-collect_drop_t, start_time_assist_map['evening_rest'], "lounge", "evening_activity", "talking"],
                                        [start_time_assist_map['evening_rest'], start_time_assist_map['dinner']-collect_drop_t, "bedroom", "evening_rest", "resting"],
                                        [start_time_assist_map['dinner']-collect_drop_t, start_time_assist_map['dinner'], "bedroom", "evening_rest", "resting"],
                                        [start_time_assist_map['dinner'], start_time_assist_map['night_rest']-collect_drop_t, "dining", "dinner", "talking"],
                                        [start_time_assist_map['night_rest']-collect_drop_t, start_time_assist_map['night_rest'], "dining", "dinner", "talking"],
                                        [start_time_assist_map['night_rest'], 21, "bedroom","night_rest", "resting"]
                                    ]
        elif visit_hour == 15:
            resident_schedule_ls = [
                                        [7, start_time_assist_map['breakfast']-collect_drop_t, "bedroom", "morning_routine", "resting"], 
                                        [start_time_assist_map['breakfast']-collect_drop_t, start_time_assist_map['breakfast'], "bedroom", "morning_routine", "resting"],
                                        [start_time_assist_map['breakfast'], start_time_assist_map['morning_activity']-collect_drop_t, "dining", "breakfast", "talking"],
                                        [start_time_assist_map['morning_activity']-collect_drop_t, start_time_assist_map['morning_activity'], "dining", "breakfast", "talking"],
                                        [start_time_assist_map['morning_activity'], start_time_assist_map['morning_rest']-collect_drop_t, "lounge", "morning_activity", "talking"],
                                        [start_time_assist_map['morning_rest']-collect_drop_t, start_time_assist_map['morning_rest'], "lounge", "morning_activity", "talking"],
                                        [start_time_assist_map['morning_rest'], start_time_assist_map['lunch']-collect_drop_t, "bedroom", "morning_rest", "resting"],
                                        [start_time_assist_map['lunch']-collect_drop_t, start_time_assist_map['lunch'], "bedroom", "morning_rest", "resting"],
                                        [start_time_assist_map['lunch'], start_time_assist_map['evening_activity']-collect_drop_t, "dining", "lunch", "talking"],
                                        [start_time_assist_map['evening_activity']-collect_drop_t, start_time_assist_map['evening_activity'], "dining", "lunch", "talking"],
                                        [start_time_assist_map['evening_activity'], 15, "lounge", "evening_activity", "talking"],
                                        [15, start_time_assist_map['evening_rest']-collect_drop_t, "lounge", "evening_visit", "talking"],
                                        [start_time_assist_map['evening_rest']-collect_drop_t, start_time_assist_map['evening_rest'], "lounge", "evening_activity", "talking"],
                                        [start_time_assist_map['evening_rest'], start_time_assist_map['dinner']-collect_drop_t, "bedroom", "evening_rest", "resting"],
                                        [start_time_assist_map['dinner']-collect_drop_t, start_time_assist_map['dinner'], "bedroom", "evening_rest", "resting"],
                                        [start_time_assist_map['dinner'], start_time_assist_map['night_rest']-collect_drop_t, "dining", "dinner", "talking"],
                                        [start_time_assist_map['night_rest']-collect_drop_t, start_time_assist_map['night_rest'], "dining", "dinner", "talking"],
                                        [start_time_assist_map['night_rest'], 21, "bedroom","night_rest", "resting"]
                                    ]
                
        resident_schedule_df = pd.DataFrame(resident_schedule_ls,columns = ["Start_Time",'End_Time','location','Activity Name','Activity Type'])
        resident_schedule_df['AgentName'] = agent_name
        resident_schedule_df['AgentType'] = 'Resident'
        resident_schedule_df['Visitor'] = f'V{agent_name}'   

        return resident_schedule_df                


    assit_with_visitor_schedule_ls = []
    for res in assisted_visit_res:
        print(res)
        tmpdf_assist_res = assist_with_visitor(agent_name=res, assist_staff_sched_df=assist_staff_schedule)
        assit_with_visitor_schedule_ls.append(tmpdf_assist_res)
        continuous_time_unit_test(tmpdf_assist_res)
        print("*"*100)


    assist_resident_schedule = pd.concat(assit_no_visitor_schedule_ls + assit_with_visitor_schedule_ls)


    continuous_time_unit_test(assist_resident_schedule)


    # #### staff schedule


    activity_times = {'breakfast': {'start_time':8, 'end_time':9, 'location':'dining'},
                            'morning_activity':{'start_time':9, 'end_time':11, 'location':'lounge'},
                            'morning_rest':{'start_time':11,'end_time':12,'location':'dining'},
                            'lunch': {'start_time':12, 'end_time':13,'location':'dining'},
                            'evening_activity':{'start_time':13,'end_time':16, 'location':'lounge'},
                            'evening_rest':{'start_time':16, 'end_time':17.5, 'location':'dining'},
                            'dinner' : {'start_time':17.5, 'end_time':19,'location':'dining'},
                            }


    handover_ls = []
    for staff in morning_staff + night_staff:
        handover_ls.append([staff, 7, 7.5,'nursing_room','morning_handover','talking'])

    for staff in evening_staff + night_staff:
        handover_ls.append([staff, 19, 19.5,'nursing_room','night_handover','talking'])

    handover_schedule_df = pd.DataFrame(handover_ls, columns = ['AgentName','Start_Time','End_Time','location','Activity Name','Activity Type'])


    routine_ls = []
    for staff,res_ls in morning_staff_res.items():
        room_bound = [res for res in res_ls if res.find("RBR")>=0]
        if len(room_bound)==0:
            dur = np.round(0.5/len(res_ls),2)
            for i in range(len(res_ls)):
                routine_ls.append([staff,7.5+dur*i, 7.5+dur*(i+1), res_ls[i],'morning_routine','talking'])
        else:
            dur = np.round((room_bound_staff_schedule[room_bound_staff_schedule.AgentName == staff].Start_Time.min() - 7.5)/len(res_ls),2)
            for i in range(len(res_ls)):
                routine_ls.append([staff,7.5+dur*i, 7.5+dur*(i+1), res_ls[i],'morning_routine','talking'])

    for staff,res_ls in night_staff_res.items():
        duration = np.round(0.5/len(res_ls),2)
        for i in range(len(res_ls)):
            routine_ls.append([staff,20+dur*i,20+dur*(i+1) , res_ls[i],'night_routine','talking'])

    routine_schedule_df = pd.DataFrame(routine_ls, columns = ['AgentName','Start_Time','End_Time','location','Activity Name','Activity Type'])


    room_bound_staff_schedule['location'] = room_bound_staff_schedule[['location','Assigned_Res']].apply(lambda x: f"{x['Assigned_Res']}_{x['location']}" if x['Assigned_Res']!='NA' else x['location'],  axis = 1)
    assist_staff_schedule['location'] = assist_staff_schedule[['location','Assigned_Res']].apply(lambda x: f"{x['Assigned_Res']}_{x['location']}" if x['Assigned_Res']!='NA' else x['location'], axis = 1)


    morning_shift_end = []
    for staff_name in morning_staff:
        if staff_name not in ['MS2','MS3','MS4']:
            morning_shift_end.append([staff_name, 14, 14.2, 'nursing_room', 'morning_shift_end', 'talking'])


    evening_shift_start = []
    for staff_name in evening_staff + ['MS2','MS3','MS4']:
        evening_shift_start.append([staff_name, 14, 14.5, 'nursing_room', 'evening_shift_start', 'talking'])


    staff_schedule_df = pd.concat([assist_staff_schedule[['AgentName','Start_Time','End_Time','location','Activity Name','Activity Type']],
                        room_bound_staff_schedule[['AgentName','Start_Time','End_Time','location','Activity Name','Activity Type']],
                        handover_schedule_df,
                        routine_schedule_df,
                        pd.DataFrame(morning_shift_end, columns = ['AgentName','Start_Time','End_Time','location','Activity Name','Activity Type']),
                        pd.DataFrame(evening_shift_start, columns = ['AgentName','Start_Time','End_Time','location','Activity Name','Activity Type'])
                        ])

    # %%
    staff_schedule_df['AgentType'] = staff_schedule_df['AgentName'].apply(
        lambda x: (
            "morning staff" if isinstance(x, str) and "M" in x
            else "evening staff" if isinstance(x, str) and "E" in x
            else "night staff"
        )
    )

    # %%
    ## for staff without room bound residents 
    def staff_schedule_no_room_bound(staff_schedule_df, staff_name):
        sub_staff_schedule_df = staff_schedule_df[staff_schedule_df.AgentName==staff_name]

        sub_staff_schedule_df.sort_values(by=['Start_Time','End_Time'],inplace=True)
        sub_staff_schedule_df.reset_index(drop=True,inplace=True)
        sub_staff_schedule_df['start_time_lag'] = sub_staff_schedule_df.Start_Time.shift(-1)
        sub_staff_schedule_df['lag_diff'] = sub_staff_schedule_df.End_Time - sub_staff_schedule_df.start_time_lag

        new_staff_schedule_rows = []
        for row_idx, row in sub_staff_schedule_df[(sub_staff_schedule_df.lag_diff!=0) & (~sub_staff_schedule_df.start_time_lag.isna())].iterrows():
            if (row['Activity Name'] == 'morning_routine') or (row['Activity Name'] == 'night_handover'):
                sub_staff_schedule_df.at[row_idx, 'End_Time'] = row['start_time_lag']
            elif row['Activity Name'].find("breakfast")>=0 or row['Activity Name'].find("lunch")>=0 or row['Activity Name'].find("dinner")>=0:
                meal_type = row['Activity Name'].split("_")[1]
                st_t = row['End_Time']
                end_t = row['start_time_lag'] 
                if end_t - st_t <= 0.1:
                    sub_staff_schedule_df.at[row_idx, 'End_Time'] = row['start_time_lag']
                else:
                    for t_ in np.arange(st_t, end_t-0.1, 0.1):
                        if t_+0.1 <= end_t:
                            new_staff_schedule_rows.append([row['AgentName'],t_, t_+0.1, "dining", f"{meal_type}_help", "talking", row['AgentType']])
                    if t_ < end_t:
                        new_staff_schedule_rows.append([row['AgentName'],t_+0.1, end_t, "dining", f"{meal_type}_help", "talking", row['AgentType']])
            elif row['Activity Name'].find("morning_activity")>=0 or row['Activity Name'].find("evening_activity")>=0  or row['Activity Name'] == 'evening_shift_start':
                if row['Activity Name'] == 'evening_shift_start':
                    activity_type = 'evening_activity'
                else:
                    activity_type = "_".join(row['Activity Name'].split("_")[1:3])
                st_t = row['End_Time']
                end_t = row['start_time_lag'] 
                
                if end_t - st_t <= 0.1:
                    sub_staff_schedule_df.at[row_idx, 'End_Time'] = row['start_time_lag']
                else:
                    for t_ in np.arange(st_t, end_t-0.1, 0.1):
                        if t_+0.1 <= end_t:
                            new_staff_schedule_rows.append([row['AgentName'],t_, t_+0.1, "lounge", f"{activity_type}_help", "talking", row['AgentType']])
                    if t_ < end_t:
                        new_staff_schedule_rows.append([row['AgentName'],t_+0.1, end_t, "lounge", f"{activity_type}_help", "talking", row['AgentType']])

            elif row['Activity Name'].find("morning_rest")>=0 or row['Activity Name'].find("evening_rest")>=0 or row['Activity Name'].find("night_rest")>=0:
                    if row['Activity Name'].find("morning_rest")>=0:
                        activity_type = "lunch"
                        act_order = ['kitchen','dining']
                    elif row['Activity Name'].find("evening_rest")>=0:
                        activity_type = "dinner"  
                        act_order = ['kitchen','dining']
                    elif row['Activity Name'].find("night_rest")>=0:
                        activity_type = "dining_cleaning"
                        act_order = ['dining','kitchen']
                    st_t = row['End_Time']
                    end_t = row['start_time_lag'] 
                    dur = end_t - st_t
                    if end_t - st_t <= 0.1:
                        sub_staff_schedule_df.at[row_idx, 'End_Time'] = row['start_time_lag']
                    else:
                        new_staff_schedule_rows.append([row['AgentName'],st_t, st_t+dur/2, act_order[0], f"{activity_type}_help", "talking", row['AgentType']])
                        new_staff_schedule_rows.append([row['AgentName'],st_t+dur/2, end_t, act_order[1], f"{activity_type}_help", "talking", row['AgentType']])
                        
        updated_sub_staff_schedule_df  = pd.concat([pd.DataFrame(new_staff_schedule_rows, columns = ['AgentName','Start_Time','End_Time','location','Activity Name','Activity Type','AgentType']),
                                            sub_staff_schedule_df.drop(columns = ['start_time_lag','lag_diff'])
                                            ])
        updated_sub_staff_schedule_df['Start_Time'] = updated_sub_staff_schedule_df['Start_Time'].round(2)
        updated_sub_staff_schedule_df['End_Time'] = updated_sub_staff_schedule_df['End_Time'].round(2)
            
        return updated_sub_staff_schedule_df.sort_values(by=['Start_Time','End_Time']).reset_index(drop=True)

    # %%
    def staff_schedule_with_room_bound(staff_schedule_df, staff_name):
        sub_staff_schedule_df = staff_schedule_df[staff_schedule_df.AgentName==staff_name]
        sub_staff_schedule_df.sort_values(by=['Start_Time','End_Time'],inplace=True)
        sub_staff_schedule_df.reset_index(drop=True,inplace=True)
        sub_staff_schedule_df['start_time_lag'] = sub_staff_schedule_df.Start_Time.shift(-1)
        sub_staff_schedule_df['lag_diff'] = sub_staff_schedule_df.End_Time - sub_staff_schedule_df.start_time_lag


        new_staff_schedule_rows = []
        for row_idx, row in sub_staff_schedule_df[(sub_staff_schedule_df.lag_diff!=0) & (~sub_staff_schedule_df.start_time_lag.isna())].iterrows():
            if (row['Activity Name'] == 'morning_routine') or (row['Activity Name'] == 'night_handover'):
                sub_staff_schedule_df.at[row_idx, 'End_Time'] = row['start_time_lag']
            elif row['Activity Name'] == 'breakfast_deliver' or row['Activity Name'] == 'lunch_deliver' or row['Activity Name'] == 'dinner_deliver':
                meal_type = row['Activity Name'].split("_")[0]
                
                st_t = row['End_Time']
                end_t = row['start_time_lag'] 
                if end_t - st_t <= 0.1:
                    sub_staff_schedule_df.at[row_idx, 'End_Time'] = row['start_time_lag']
                else:
                    for t_ in np.arange(st_t, end_t-0.1, 0.1):
                        if t_+0.1 <= end_t:
                            new_staff_schedule_rows.append([row['AgentName'],t_, t_+0.1, "dining", f"{meal_type}_help", "talking", row['AgentType']])
                    if t_ < end_t:
                        new_staff_schedule_rows.append([row['AgentName'],t_+0.1, end_t, "dining", f"{meal_type}_help", "talking", row['AgentType']])

            elif row['Activity Name'] == 'afternoon_checkin' or row['Activity Name'] == 'morning_checkin' or row['Activity Name'] == 'evening_checkin':
                activity_type = row['Activity Name'].split("_")[0].replace("afternoon","evening")
                st_t = row['End_Time']
                end_t = row['start_time_lag'] 
                
                if end_t - st_t <= 0.1:
                    sub_staff_schedule_df.at[row_idx, 'End_Time'] = row['start_time_lag']
                else:
                    for t_ in np.arange(st_t, end_t-0.1, 0.1):
                        if t_+0.1 <= end_t:
                            new_staff_schedule_rows.append([row['AgentName'],t_, t_+0.1, "lounge", f"{activity_type}_checkin_help", "talking", row['AgentType']])
                    if t_ < end_t:
                        new_staff_schedule_rows.append([row['AgentName'],t_+0.1, end_t, "lounge", f"{activity_type}_checkin_help", "talking", row['AgentType']])   
            elif row['Activity Name'].find("evening_rest_assist")>=0 or row['Activity Name'].find("night_rest_assist")>=0:
                activity_type = 'evening'
                st_t = row['End_Time']
                end_t = row['start_time_lag'] 
                
                if end_t - st_t <= 0.1:
                    sub_staff_schedule_df.at[row_idx, 'End_Time'] = row['start_time_lag']
                else:
                    for t_ in np.arange(st_t, end_t-0.1, 0.1):
                        if t_+0.1 <= end_t:
                            new_staff_schedule_rows.append([row['AgentName'],t_, t_+0.1, "lounge", f"{activity_type}_checkin_help", "talking", row['AgentType']])
                    if t_ < end_t:
                        new_staff_schedule_rows.append([row['AgentName'],t_+0.1, end_t, "lounge", f"{activity_type}_checkin_help", "talking", row['AgentType']])   


        updated_sub_staff_schedule_df  = pd.concat([pd.DataFrame(new_staff_schedule_rows, columns = ['AgentName','Start_Time','End_Time','location','Activity Name','Activity Type','AgentType']),
                                                sub_staff_schedule_df.drop(columns = ['start_time_lag','lag_diff'])
                                                ])
        updated_sub_staff_schedule_df['Start_Time'] = updated_sub_staff_schedule_df['Start_Time'].round(2)
        updated_sub_staff_schedule_df['End_Time'] = updated_sub_staff_schedule_df['End_Time'].round(2)
        
        return updated_sub_staff_schedule_df.sort_values(by=['Start_Time','End_Time']).reset_index(drop=True)  

    # %%
    updated_staff_schedule_ls = []

    all_staff_res_map = {**morning_staff_res,**evening_staff_res,**night_staff_res}
    for staff_name,res_ls in all_staff_res_map.items():
        room_bound = [res for res in res_ls if res.find("RBR") >=0]
        if len(room_bound) == 0:
            print(staff_name, "has no room bound residents")
            updated_staff_schedule_df = staff_schedule_no_room_bound(staff_schedule_df, staff_name)
            continuous_time_unit_test(updated_staff_schedule_df)
            updated_staff_schedule_ls.append(updated_staff_schedule_df)
        else:
            print(staff_name, "has room bound residents")
            updated_staff_schedule_df = staff_schedule_with_room_bound(staff_schedule_df, staff_name)
            continuous_time_unit_test(updated_staff_schedule_df)
            updated_staff_schedule_ls.append(updated_staff_schedule_df)
        print("*"*100)


    # %% [markdown]
    # #### cleaning staff schedule

    # %%
    all_res_names = non_assist_res_names + assist_res_names + room_bound_res_names
    cleaning_staff_schedule = []
    for i in range(1,3,1):
        if i == 1: 
            res_ls = all_res_names[:13]
            shift = 'full_time'
        else: 
            res_ls = all_res_names[13:]
            shift = 'part_time'

        cleaning_staff_schedule.append([f'CS{i}', 8, 8.5,"staff_room","arrival","talking","cleaning staff"])

        strt_time = 8.5
        end_time = 14
        dur = (end_time - strt_time)/13
        prev_time = strt_time
        for idx, res in enumerate(res_ls):
            cleaning_staff_schedule.append([f'CS{i}', prev_time, prev_time+dur,f"{res}_bedroom","cleaning","talking","cleaning staff"])
            prev_time = prev_time+dur 

        if i == 1:
            for t_idx in np.arange(end_time, 19.5, 0.5):
                cleaning_staff_schedule.append([f'CS{i}',  t_idx, t_idx+0.5, "dining_lounge_mis","cleaning","talking","cleaning staff"])
        if i == 1:
            cleaning_staff_schedule.append([f'CS{i}',  19.5, 19.75, "dining_lounge_mis","departure","talking","cleaning staff"])
        if i == 2:
            cleaning_staff_schedule.append([f'CS{i}',  14,14.15, "dining_lounge_mis","departure","talking","cleaning staff"])
    cleaning_staff_schedule_final = pd.DataFrame(cleaning_staff_schedule, columns = ['AgentName','Start_Time','End_Time','location','Activity Name','Activity Type','AgentType'])

    cleaning_staff_schedule_final['Start_Time'] = cleaning_staff_schedule_final['Start_Time'].round(2)
    cleaning_staff_schedule_final['End_Time'] = cleaning_staff_schedule_final['End_Time'].round(2)


    # %%
    continuous_time_unit_test(cleaning_staff_schedule_final)

    # %% [markdown]
    # #### kitchen staff and static nurses

    # %%
    kitchen_staff = ['KS1',8,20,'kitchen',"cooking","talking",'kitchen staff']
    resident_nurse = [['MNS1',8,14,"nursing_room","sitting",'resting','morning resident nurse'],
                        ['ENS1',14,20,"nursing_room","sitting",'resting','evening resident nurse']
                    ]

    kitchen_staff_schedule = pd.DataFrame([kitchen_staff], columns=['AgentName','Start_Time','End_Time','location','Activity Name','Activity Type','AgentType'])
    nursing_staff_schedule = pd.DataFrame(resident_nurse, columns=['AgentName','Start_Time','End_Time','location','Activity Name','Activity Type','AgentType'])


    # %% [markdown]
    # #### collating staff and resident schedules

    # %%
    updated_staff_schedule_ls.extend([cleaning_staff_schedule_final, kitchen_staff_schedule, nursing_staff_schedule])

    # %%
    staff_schedule_df_final = pd.concat(updated_staff_schedule_ls)
    resident_schedule_df_final = pd.concat([no_assist_schedule,room_bound_schedule,assist_resident_schedule])

    # %%
    morn_eve_map = {'ES0':'MS2','ES1':'MS3','ES2':'MS4'}
    staff_schedule_df_final['AgentName'] = staff_schedule_df_final['AgentName'].apply(lambda x: morn_eve_map[x] if x in ['ES0','ES1','ES2'] else x)

    # %%
    # Create boolean mask for rows to REMOVE
    mask_to_remove = (
        (staff_schedule_df_final['location'] == 'nursing_room') & 
        (staff_schedule_df_final['Start_Time'] == 14.00) &
        (staff_schedule_df_final['End_Time'] == 14.5) &
        (staff_schedule_df_final['AgentType'] == 'morning staff')
    )

    # Keep rows that do NOT match (note the ~ operator)
    staff_schedule_df_filtered = staff_schedule_df_final[~mask_to_remove].reset_index(drop=True)

    # %%
    continuous_time_unit_test(staff_schedule_df_filtered)

    # %% [markdown]
    # #### visitors

    # %%
    visitor_df = resident_schedule_df_final[resident_schedule_df_final.Visitor!='NA'] 
    visitor_df['visit_flag'] = visitor_df.apply(lambda x: 1 if x['Activity Name'].find("visit")>=0 else 0, axis = 1)
    visitor_df_sub = visitor_df[visitor_df.visit_flag==1]

    # %%
    visitor_schedule_df = visitor_df_sub[['Visitor','Start_Time','End_Time','location','Activity Name','Activity Type']]
    visitor_schedule_df.rename(columns = {'Visitor':'AgentName'}, inplace = True)
    visitor_schedule_df['AgentType'] = 'Visitor'
    visitor_schedule_df['location'] = visitor_schedule_df[['location','AgentName']].apply(lambda x: f"{x['AgentName'][1:]}_{x['location']}", axis = 1)
    visitor_schedule_df.sort_values(by=['Start_Time','End_Time'],inplace=True)

    # %%
    new_visitor_schedule_rows = []
    for row_idx, row in visitor_schedule_df.iterrows():
        st_t = row['Start_Time']
        end_t = row['End_Time']
        entry_t = st_t - 0.1
        new_visitor_schedule_rows.append([row['AgentName'],entry_t, st_t-0.1, "main_gate", "entry", "talking", row['AgentType']])
        new_visitor_schedule_rows.append([row['AgentName'],st_t-0.1, st_t, "reception", "entry", "talking", row['AgentType']])
        new_visitor_schedule_rows.append([row['AgentName'],end_t, end_t+0.2, "main_gate", "exit", "talking", row['AgentType']])

    new_visitor_schedule_df = pd.DataFrame(new_visitor_schedule_rows, columns = ['AgentName','Start_Time','End_Time','location','Activity Name','Activity Type','AgentType'])


    # %%
    updated_visitor_schedule_df = pd.concat([visitor_schedule_df, new_visitor_schedule_df])
    continuous_time_unit_test(updated_visitor_schedule_df)

    # %% [markdown]
    # #### combining all occupant schedule

    # %%
    master_schedule_df = pd.concat([staff_schedule_df_filtered, resident_schedule_df_final, updated_visitor_schedule_df])
    master_schedule_df.to_csv("schedule_df_without_locs.csv", index=False)

    # %%



