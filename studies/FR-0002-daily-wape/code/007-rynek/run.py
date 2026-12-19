from fit import *
validate(Path(__file__).parent,'price_hour_group_market',stride=5,rounds=120,loss='fair')
