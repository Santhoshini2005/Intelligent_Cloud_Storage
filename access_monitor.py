# File Access Monitor Pannum

from datetime import datetime

from file_manager import update_tier
from tier_management import get_tier

# Last Access la Irundhu Evlo Days
def days_since(last_access):

    last_date = datetime.strptime(last_access, "%Y-%m-%d")

    today = datetime.now()

    days = (today - last_date).days

    return days

# Ella File Tier-um Check Panni Maathum
def check_and_update_tiers(files):

    for file in files:

        file_id = file[0]
        old_tier = file[4]
        last_access = file[6]

        days = days_since(last_access)

        new_tier = get_tier(days)

        if new_tier != old_tier:
            update_tier(file_id, new_tier)
