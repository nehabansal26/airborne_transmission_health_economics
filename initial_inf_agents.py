import numpy as np
nan = np.nan
import pickle
from tqdm import tqdm
import argparse
import random
import pandas as pd
import os

parser = argparse.ArgumentParser(description="Initial infectious person")
parser.add_argument("--initial_inf", type=int, default=1)
parser.add_argument("--who_brought_inf", type=str, default="Resident")
parser.add_argument("--epoch", type=str, default="0")

args = parser.parse_args()
num_inf = args.initial_inf
inf_agent_type = args.who_brought_inf

agents_schedule_df  = pickle.load(open(f"schedule_df.pkl", "rb"))

selected_inf_resident_ls = random.sample(list(agents_schedule_df[agents_schedule_df['AgentType']==inf_agent_type].AgentName.unique()), int(num_inf))

pickle.dump(selected_inf_resident_ls,open("selected_inf_resident_ls.pkl","wb"))

tmp_df = pd.DataFrame([[args.epoch,inf_agent_type, selected_inf_resident_ls[0]]],columns = ['epoch',"inf_agent_type","inf_resident"], index=[0])

path = f"infectious_agent_per_epoch_{inf_agent_type}.csv"
write_header = not os.path.exists(path)

tmp_df.to_csv(
    path,
    mode="a",
    index=False,
    header=write_header
)
