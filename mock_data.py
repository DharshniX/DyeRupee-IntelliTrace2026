import pandas as pd
import random
from datetime import datetime, timedelta

def generate_mock_data():
    channels = ["MobileApp", "Web", "UPI", "Wallet", "ATM"]
    data = []
    for i in range(150):
        acc_from = random.randint(100000, 999999)
        acc_to = random.randint(100000, 999999) if random.random() > 0.3 else acc_from + 1
        amount = round(random.uniform(500, 50000), 2)
        channel = random.choice(channels)
        ts = datetime.now() - timedelta(minutes=random.randint(1, 60))
        data.append([acc_from, acc_to, amount, channel, ts])
    
    df = pd.DataFrame(data, columns=["from_account","to_account","amount","channel","timestamp"])
    return df