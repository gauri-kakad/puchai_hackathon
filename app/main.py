import os
import json
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from utils.pantry import Pantry
from utils.recipe import generate_recipe, substitute_ingredient, flavor_lab
from utils.planner import weekly_planner
from utils.grocery import optimize_shopping_list
from utils.rescue import rescue_advice
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="Cooking MCP Server - FastAPI MVP")

# mount static demo
app.mount("/static", StaticFiles(directory="web/static"), name="static")

pantry = Pantry()  # simple persistent-backed pantry

class PantryItem(BaseModel):
    name: str
    qty: float = 1.0
    unit: str = "unit"
    perish_days: int | None = None

@app.get("/", response_class=HTMLResponse)
def index():
    return FileResponse('web/index.html')

@app.post("/pantry/add")
async def add_to_pantry(item: PantryItem):
    pantry.add_item(item.dict())
    return {"ok": True, "item": item.dict()}

@app.get("/pantry/list")
async def list_pantry():
    return pantry.list_items()

@app.post("/recipes/generate")
async def recipes_generate(payload: dict):
    # payload expected: {"preferences": {...}, "max_time": 30, "budget_mode": "balanced"}
    try:
        recipe = await generate_recipe(pantry.list_items(), payload)
        return recipe
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/recipes/substitute")
async def recipes_substitute(payload: dict):
    # {"ingredient": "butter" , "constraints": {...} }
    ing = payload.get('ingredient')
    sub = substitute_ingredient(ing)
    return {"original": ing, "suggested": sub}

@app.post("/planner/weekly")
async def planner_weekly(payload: dict):
    # payload: {"household_size":1, "budget_mode":"balanced", "days":7}
    plan = weekly_planner(pantry.list_items(), payload)
    return plan

@app.post("/grocery/optimize")
async def grocery_optimize(payload: dict):
    # payload: {"items": [{"name":..., "qty":...}], "region": "city"}
    return optimize_shopping_list(payload.get('items', []), region=payload.get('region','sample-city'))

@app.post("/rescue")
async def rescue(payload: dict):
    # payload: {"dish_name":"pasta","problem":"too salty", "step": 3}
    advice = rescue_advice(payload)
    return {"advice": advice}

@app.post("/flavor_lab")
async def flavor(payload: dict):
    # payload: {"base_ingredients": ["chicken","mango"] }
    return flavor_lab(payload.get('base_ingredients', []))


# --- MCP compatibility endpoints ---
from fastapi import Body
from fastapi.responses import JSONResponse, FileResponse
from pathlib import Path

@app.get('/.well-known/mcp.json')
def serve_mcp_manifest():
    p = Path('.well-known/mcp.json')
    if p.exists():
        return JSONResponse(content=json.loads(p.read_text()))
    return JSONResponse(content={'error':'manifest not found'}, status_code=404)

@app.get('/.well-known/ai-plugin.json')
def serve_ai_plugin():
    p = Path('.well-known/ai-plugin.json')
    if p.exists():
        return JSONResponse(content=json.loads(p.read_text()))
    return JSONResponse(content={'error':'plugin not found'}, status_code=404)

@app.post('/mcp/invoke')
async def mcp_invoke(payload: dict = Body(...)):
    """Generic MCP invoke endpoint.
    Expected payload: {"tool_id":"generate_recipe", "params": {...} }
    This endpoint routes calls to local functions and returns normalized JSON results.
    """
    tool_id = payload.get('tool_id')
    params = payload.get('params', {})
    if not tool_id:
        return JSONResponse({'error':'tool_id required'}, status_code=400)
    try:
        if tool_id == 'pantry_list':
            return JSONResponse({'ok':True,'result': pantry.list_items()})
        if tool_id == 'pantry_add':
            pantry.add_item(params)
            return JSONResponse({'ok':True,'result': params})
        if tool_id == 'generate_recipe':
            res = await generate_recipe(pantry.list_items(), params)
            return JSONResponse({'ok':True,'result': res})
        if tool_id == 'substitute_ingredient':
            ing = params.get('ingredient','')
            return JSONResponse({'ok':True,'result': substitute_ingredient(ing)})
        if tool_id == 'planner_weekly':
            return JSONResponse({'ok':True,'result': weekly_planner(pantry.list_items(), params)})
        if tool_id == 'grocery_optimize':
            return JSONResponse({'ok':True,'result': optimize_shopping_list(params.get('items',[]), region=params.get('region','sample-city'))})
        if tool_id == 'rescue':
            return JSONResponse({'ok':True,'result': rescue_advice(params)})
        if tool_id == 'flavor_lab':
            return JSONResponse({'ok':True,'result': flavor_lab(params.get('base_ingredients',[]))})
        return JSONResponse({'error':'unknown tool_id'}, status_code=400)
    except Exception as e:
        return JSONResponse({'error': str(e)}, status_code=500)

