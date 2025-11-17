import os, json, base64, requests
from ai import config

def get_access_token(force_refresh=False):
    token_file = config.TOKEN_FILE

    # Use cached token if exists
    if not force_refresh and os.path.exists(token_file):
        try:
            with open(token_file, "r") as f:
                token_data = json.load(f)
                if token_data.get("access_token"):
                    return token_data["access_token"]
        except:
            pass

    if not config.CLIENT_ID or not config.CLIENT_SECRET or not config.REFRESH_TOKEN:
        raise RuntimeError("eBay credentials missing")

    auth = base64.b64encode(f"{config.CLIENT_ID}:{config.CLIENT_SECRET}".encode()).decode()
    headers = {"Authorization": f"Basic {auth}", "Content-Type": "application/x-www-form-urlencoded"}
    data = {
        "grant_type": "refresh_token",
        "refresh_token": config.REFRESH_TOKEN,
        "scope": "https://api.ebay.com/oauth/api_scope"
    }

    r = requests.post(config.OAUTH_URL, headers=headers, data=data)
    r.raise_for_status()
    token_data = r.json()

    # Save token to file
    try:
        with open(token_file, "w") as f:
            json.dump(token_data, f)
    except:
        pass

    return token_data["access_token"]

def search_ebay(query, token, limit=10):
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    params = {"q": query, "limit": limit}

    r = requests.get(config.BUY_BROWSE_URL, headers=headers, params=params)
    if r.status_code != 200:
        return []

    data = r.json()
    results = []
    for it in data.get("itemSummaries", []):
        results.append({
            "title": it.get("title",""),
            "price": it.get("price",{}).get("value","N/A"),
            "currency": it.get("price",{}).get("currency","USD"),
            "url": it.get("itemWebUrl","#"),
            "condition": it.get("condition","N/A"),
            "image": it.get("image",{}).get("imageUrl","")
        })
    return results[:limit]
