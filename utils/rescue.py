def rescue_advice(payload: dict):
    problem = payload.get('problem','').lower()
    if 'salty' in problem:
        return ['Add acid (lemon/vinegar) in small amounts.', 'Add potato or sugar depending on dish type.','Dilute with neutral liquid like water or stock.']
    if 'burn' in problem or 'smok' in problem:
        return ['Turn off heat, move to cooler burner, transfer unburnt portion to new pan.','Add fresh liquid and adjust seasoning.']
    if 'wat' in problem or 'soupy' in problem:
        return ['Simmer uncovered to reduce.', 'Add a thickener: slurry of flour/cornstarch or reduce with mashed veg.']
    return ['Describe the problem in more detail for targeted advice.']
