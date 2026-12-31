from cost_analysis import calculate_savings
from tier_management import HOT_PRICE, WARM_PRICE, COLD_PRICE

def get_comparison(files):

    hot_cost, current_cost, savings = calculate_savings(files)

    if hot_cost > 0:
        savings_percent = (savings / hot_cost) * 100
    else:
        savings_percent = 0

    comparison = {
        "traditional_cost": hot_cost,
        "optimized_cost": current_cost,
        "savings": savings,
        "savings_percent": savings_percent
    }

    return comparison

def get_tier_prices():

    prices = {
        "Hot": HOT_PRICE,
        "Warm": WARM_PRICE,
        "Cold": COLD_PRICE
    }

    return prices
