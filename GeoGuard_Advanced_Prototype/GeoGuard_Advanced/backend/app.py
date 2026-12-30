
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
from pathlib import Path
from datetime import datetime, timezone
import json, csv, io, random

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)
DB = DATA / "geoguard.json"

app = Flask(__name__, static_folder=str(ROOT / "frontend"), static_url_path="")
CORS(app)

DEFAULT = {
  "sites": [
    {"id":"GG-001","name":"Tawang Ghat","state":"Arunachal Pradesh","lat":27.586,"lon":91.864,"slope":41,"rain24":96,"rain72":218,"moisture":72,"susceptibility":78,"landcover":35,"seismic":5,"population":11200,"sensors":6,"status":"DEMO"},
    {"id":"GG-002","name":"Sohra Hills","state":"Meghalaya","lat":25.270,"lon":91.732,"slope":38,"rain24":118,"rain72":264,"moisture":81,"susceptibility":86,"landcover":28,"seismic":4,"population":18500,"sensors":5,"status":"DEMO"},
    {"id":"GG-003","name":"Mangan Ridge","state":"Sikkim","lat":27.509,"lon":88.530,"slope":34,"rain24":74,"rain72":181,"moisture":64,"susceptibility":72,"landcover":46,"seismic":5,"population":9200,"sensors":4,"status":"DEMO"},
    {"id":"GG-004","name":"Tupul Slope","state":"Manipur","lat":24.850,"lon":93.650,"slope":36,"rain24":88,"rain72":201,"moisture":70,"susceptibility":80,"landcover":32,"seismic":4,"population":7600,"sensors":3,"status":"DEMO"},
    {"id":"GG-005","name":"Aizawl Hill Ward","state":"Mizoram","lat":23.727,"lon":92.717,"slope":31,"rain24":52,"rain72":143,"moisture":58,"susceptibility":69,"landcover":42,"seismic":4,"population":14400,"sensors":4,"status":"DEMO"},
    {"id":"GG-006","name":"Kohima Ridge","state":"Nagaland","lat":25.675,"lon":94.108,"slope":29,"rain24":41,"rain72":119,"moisture":54,"susceptibility":63,"landcover":51,"seismic":4,"population":8100,"sensors":3,"status":"DEMO"},
    {"id":"GG-007","name":"Dibang Valley Cut","state":"Arunachal Pradesh","lat":28.100,"lon":95.900,"slope":44,"rain24":104,"rain72":230,"moisture":76,"susceptibility":83,"landcover":30,"seismic":5,"population":5400,"sensors":2,"status":"DEMO"},
    {"id":"GG-008","name":"Haflong Slope","state":"Assam","lat":25.170,"lon":93.020,"slope":27,"rain24":35,"rain72":98,"moisture":49,"susceptibility":57,"landcover":58,"seismic":3,"population":6800,"sensors":2,"status":"DEMO"}
  ],
  "reports": [],
  "alerts": [],
  "sensor_queue": [],
  "settings": {"mode":"DEMO","language":"English"}
}

def load_db():
    if not DB.exists():
        save_db(DEFAULT)
    try:
        return json.loads(DB.read_text(encoding="utf-8"))
    except Exception:
        return DEFAULT

def save_db(data):
    DB.write_text(json.dumps(data, indent=2), encoding="utf-8")

def risk_for(s):
    # Transparent illustrative weighted score; not a calibrated probability.
    rain = min(100, (float(s.get("rain24",0))*0.55 + float(s.get("rain72",0))*0.18))
    slope = min(100, float(s.get("slope",0))*2)
    moisture = float(s.get("moisture",0))
    susceptibility = float(s.get("susceptibility",0))
    land = 100 - float(s.get("landcover",50))
    seismic = float(s.get("seismic",0))*18
    score = round(rain*.30 + moisture*.20 + slope*.20 + susceptibility*.15 + land*.10 + seismic*.05)
    level = "LOW" if score <= 30 else "MODERATE" if score <= 50 else "HIGH" if score <= 70 else "SEVERE"
    factors = [
      {"name":"Rainfall","value":round(rain*.30,1),"share":"30%"},
      {"name":"Soil moisture","value":round(moisture*.20,1),"share":"20%"},
      {"name":"Slope","value":round(slope*.20,1),"share":"20%"},
      {"name":"Historical susceptibility","value":round(susceptibility*.15,1),"share":"15%"},
      {"name":"Land-cover condition","value":round(land*.10,1),"share":"10%"},
      {"name":"Seismic activity","value":round(seismic*.05,1),"share":"5%"}
    ]
    return {"score":score,"level":level,"factors":factors,"confidence":72,"method":"Weighted rule-based demo model"}

@app.get("/")
def home():
    return send_from_directory(ROOT / "frontend", "index.html")

@app.get("/api/health")
def health():
    return jsonify({"ok":True,"mode":"DEMO","message":"GeoGuard API is running"})

@app.get("/api/dashboard")
def dashboard():
    db=load_db()
    sites=[{**s,"risk":risk_for(s)} for s in db["sites"]]
    return jsonify({"sites":sites,"reports":db["reports"],"alerts":db["alerts"],"mode":"DEMO","updated":datetime.now(timezone.utc).isoformat()})

@app.post("/api/risk")
def calculate_risk():
    s=request.get_json(force=True)
    return jsonify({**risk_for(s),"status":"DEMO","note":"Illustrative score only; not an operational warning."})

@app.post("/api/reports")
def add_report():
    payload=request.get_json(force=True)
    db=load_db()
    item={"id":"RPT-"+str(len(db["reports"])+1).zfill(4),"type":payload.get("type","Slope observation"),
          "location":payload.get("location","Unspecified"),"details":payload.get("details",""),
          "severity":payload.get("severity","Medium"),"created":datetime.now(timezone.utc).isoformat()}
    db["reports"].insert(0,item); save_db(db)
    return jsonify(item),201

@app.post("/api/alerts")
def add_alert():
    payload=request.get_json(force=True); db=load_db()
    item={"id":"ALT-"+str(len(db["alerts"])+1).zfill(4),"site":payload.get("site","All monitored sites"),
          "level":payload.get("level","HIGH"),"message":payload.get("message","Demo alert"),"created":datetime.now(timezone.utc).isoformat(),"acknowledged":False}
    db["alerts"].insert(0,item); save_db(db)
    return jsonify(item),201

@app.post("/api/alerts/<alert_id>/ack")
def ack_alert(alert_id):
    db=load_db()
    for a in db["alerts"]:
        if a["id"]==alert_id: a["acknowledged"]=True
    save_db(db); return jsonify({"ok":True})

@app.post("/api/sensors/ingest")
def ingest_sensor():
    payload=request.get_json(force=True); db=load_db()
    payload["received"]=datetime.now(timezone.utc).isoformat()
    db["sensor_queue"].insert(0,payload); save_db(db)
    return jsonify({"accepted":True,"mode":"DEMO_QUEUE","item":payload}),202

@app.get("/api/export.csv")
def export_csv():
    db=load_db(); out=io.StringIO()
    fields=["id","name","state","slope","rain24","rain72","moisture","susceptibility","landcover","seismic","population","sensors"]
    w=csv.DictWriter(out,fieldnames=fields); w.writeheader()
    for s in db["sites"]: w.writerow({k:s.get(k,"") for k in fields})
    return app.response_class(out.getvalue(),mimetype="text/csv",headers={"Content-Disposition":"attachment; filename=geoguard_sites_demo.csv"})

@app.get("/api/simulation")
def simulation():
    rain=float(request.args.get("rain",100)); moisture=float(request.args.get("moisture",70)); slope=float(request.args.get("slope",35))
    return jsonify(risk_for({"rain24":rain,"rain72":rain*1.8,"moisture":moisture,"slope":slope,"susceptibility":70,"landcover":40,"seismic":4}))

if __name__=="__main__":
    app.run(host="127.0.0.1",port=5000,debug=True)
