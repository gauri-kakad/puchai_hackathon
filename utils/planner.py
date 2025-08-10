import random, copy
def weekly_planner(pantry, payload):
    days = int(payload.get('days',7))
    household = int(payload.get('household_size',1))
    budget_mode = payload.get('budget_mode','balanced')
    names = [i['name'] for i in pantry] if pantry else []
    plan = []
    # reuse algorithm: choose base items and reuse across days
    if not names:
        return {'plan': [], 'note': 'Pantry empty - add items!'} 
    base = random.choice(names)
    for d in range(days):
        main = random.choice(names)
        reuse = base if d%3==0 else main
        plan.append({'day': d+1, 'recipe': f"{reuse.title()} Bowl", 'uses': [reuse], 'household_servings': household})
    return {'plan': plan, 'budget_mode': budget_mode}
