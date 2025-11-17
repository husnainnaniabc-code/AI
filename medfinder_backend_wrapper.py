import os
from flask import Flask, request, jsonify
from ai.ebay_api import get_access_token, search_ebay

app = Flask(__name__)

@app.route('/')
def index():
    return jsonify({"message":"MedFinder AI backend running successfully!","routes":["/api/search","/api/live"],"status":"OK"})

@app.route('/api/live')
def api_live():
    q = request.args.get('q','')
    limit = int(request.args.get('limit',10))
    if not q.strip():
        return jsonify({"error":"no query provided"}), 400
    try:
        token = get_access_token()
        results = search_ebay(q, token, limit)
        return jsonify({"query":q, "limit":limit, "results":results})
    except Exception as e:
        return jsonify({"error":"search failed","detail":str(e)}), 500

if __name__=="__main__":
    port = int(os.getenv('PORT',8501))
    app.run(host='0.0.0.0', port=port)
