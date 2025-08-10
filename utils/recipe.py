import os, random, asyncio
from typing import List, Dict
from dotenv import load_dotenv
load_dotenv()

OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
try:
    import openai
    if OPENAI_API_KEY:
        openai.api_key = OPENAI_API_KEY
except Exception:
    openai = None

# simple substitution mapping
SUBSTITUTIONS = {
    'butter': ['olive oil', 'margarine', 'ghee'],
    'milk': ['almond milk', 'soy milk', 'water + milk powder'],
    'egg': ['chia seed gel', 'banana', 'silken tofu'],
    'sugar': ['honey', 'maple syrup', 'stevia']
}

async def generate_with_openai(pantry, payload):
    prompt = f"""You are a helpful chef. Given pantry items: {pantry}
    and constraints: {payload}, produce a single recipe with title, ingredients (using pantry when possible), steps, estimated_time, nutrition_estimate and approximate_cost."""
    if not openai:
        raise RuntimeError('openai package not available')
    resp = openai.ChatCompletion.create(
        model='gpt-4o-mini' if getattr(openai, 'gpt4o', None) else 'gpt-4o-mini',
        messages=[{'role':'user','content':prompt}],
        max_tokens=900
    )
    text = resp['choices'][0]['message']['content']
    return {'source':'openai','text':text}

async def local_recipe_generator(pantry, payload):
    # very small heuristic generator: pick up to 4 pantry items + protein + starch + veg
    names = [i['name'] for i in pantry]
    chosen = random.sample(names, min(len(names), max(1, min(4, len(names)))) ) if names else []
    title = "Quick " + (chosen[0].title() if chosen else 'Pantry') + " Mix"
    ingredients = [{'name':n,'qty':1,'unit':'unit'} for n in chosen]
    steps = [f"Use {', '.join(chosen)}. Season and cook until done."] if chosen else ["Order takeout 😅 — your pantry is empty."]
    return {
        'source':'local',
        'title': title,
        'ingredients': ingredients,
        'steps': steps,
        'estimated_time': payload.get('max_time', 25),
        'nutrition_estimate': {'calories': 400},
        'approximate_cost': 3.5
    }

async def generate_recipe(pantry, payload):
    if OPENAI_API_KEY and openai:
        try:
            return await generate_with_openai(pantry, payload)
        except Exception as e:
            # fall back to local generator
            return await local_recipe_generator(pantry, payload)
    else:
        return await local_recipe_generator(pantry, payload)

def substitute_ingredient(ingredient: str):
    k = ingredient.lower().strip()
    return SUBSTITUTIONS.get(k, ['No good substitution found — try similar flavored ingredient'])

# Flavor lab - naive combinatorial "novelty" generator using spice pairings
FLAVOR_BASE = {
    'chicken': ['rosemary','lemon','coriander','honey'],
    'mango': ['chili','lime','ginger','coconut'],
    'tofu': ['soy','sesame','scallion','miso'],
    'chocolate': ['chili','orange','coffee','salt']
}

def flavor_lab(base_ingredients: List[str]):
    suggestions = []
    for b in base_ingredients[:3]:
        pairings = FLAVOR_BASE.get(b.lower(), ['sea salt','lemon','pepper'])
        chosen = random.sample(pairings, min(2,len(pairings)))
        suggestions.append({'base':b,'pairings':chosen, 'idea': f"{b} with {' & '.join(chosen)} glaze"})
    return {'ideas': suggestions}
