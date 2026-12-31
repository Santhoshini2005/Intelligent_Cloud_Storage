# Storage Tier Decide Pannum

# Tier Price (per GB per month)
HOT_PRICE = 0.023
WARM_PRICE = 0.0125
COLD_PRICE = 0.004

# Days Vachu Tier Sollum
def get_tier(days):

    if days <= 10:
        return "Hot"

    elif days <= 30:
        return "Warm"

    else:
        return "Cold"

# Tier Price Sollum
def get_price(tier):

    if tier == "Hot":
        return HOT_PRICE

    elif tier == "Warm":
        return WARM_PRICE

    else:
        return COLD_PRICE

# File Cost Calculate Pannum
def calculate_cost(size_mb, tier):

    size_gb = size_mb / 1024

    price = get_price(tier)

    cost = size_gb * price

    return cost
