from typing import List
SAMPLE_MARKET = {
    'sample-city': {
        'onion': [{'vendor':'StoreA','price':0.5},{'vendor':'StoreB','price':0.45}],
        'tomato': [{'vendor':'StoreA','price':0.8},{'vendor':'StoreB','price':0.7}],
        'egg': [{'vendor':'StoreA','price':0.2},{'vendor':'StoreB','price':0.18}],
    }
}

def optimize_shopping_list(items: List[dict], region='sample-city'):
    results = []
    market = SAMPLE_MARKET.get(region, {})
    total = 0.0
    for it in items:
        name = it.get('name')
        qty = float(it.get('qty',1))
        offers = market.get(name.lower(), [])
        if offers:
            best = min(offers, key=lambda x:x['price'])
            cost = best['price'] * qty
            total += cost
            results.append({'item':name,'best_vendor':best['vendor'],'unit_price':best['price'],'qty':qty,'cost':cost})
        else:
            results.append({'item':name,'note':'no offers found in sample market'})
    return {'results': results, 'estimated_total': total}
