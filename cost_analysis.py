# Cost Calculate and Analysis

from tier_management import calculate_cost

# Ella File Total Cost
def total_cost(files):

    total = 0

    for file in files:

        size = file[3]
        tier = file[4]

        total = total + calculate_cost(size, tier)

    return total

# Tier Vachu Count, Size, Cost
def tier_summary(files):

    summary = {
        "Hot": {"count": 0, "size": 0, "cost": 0},
        "Warm": {"count": 0, "size": 0, "cost": 0},
        "Cold": {"count": 0, "size": 0, "cost": 0}
    }

    for file in files:

        size = file[3]
        tier = file[4]

        summary[tier]["count"] += 1
        summary[tier]["size"] += size
        summary[tier]["cost"] += calculate_cost(size, tier)

    return summary

# Hot laiye Vacha Evlo, Ippo Evlo Save
def calculate_savings(files):

    hot_cost = 0

    for file in files:

        size = file[3]

        hot_cost = hot_cost + calculate_cost(size, "Hot")

    current_cost = total_cost(files)

    savings = hot_cost - current_cost

    return hot_cost, current_cost, savings
