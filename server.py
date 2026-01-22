from flask import Flask, request, jsonify, send_file
import json, time, random, string

app = Flask(__name__)

KEYS_FILE="keys.json"
USERS_FILE="users.json"

def load(f):
    try:
        return json.load(open(f))
    except:
        return {}

def save(f,d):
    json.dump(d,open(f,"w"),indent=4)

def gen_key():
    p1 = "".join(random.choices(string.ascii_uppercase + string.digits, k=5))
    p2 = "".join(random.choices(string.ascii_uppercase + string.digits, k=5))
    return f"SENNA-{p1}-{p2}"

@app.route("/")
def panel():
    return send_file("panel.html")

@app.route("/login",methods=["POST"])
def login():
    d=request.json
    users=load(USERS_FILE)
    if users.get(d["user"])==d["pass"]:
        return jsonify({"ok":True})
    return jsonify({"ok":False})

@app.route("/generate",methods=["POST"])
def generate():
    d=request.json
    keys=load(KEYS_FILE)
    out=[]
    for _ in range(int(d["amount"])):
        k=gen_key()
        exp=time.time()+{
            "daily":86400,
            "weekly":604800,
            "monthly":2592000,
            "quarterly":7776000,
            "lifetime":3153600000
        }[d["type"]]
        keys[k]={"type":d["type"],"expires":int(exp)}
        out.append(k)
    save(KEYS_FILE,keys)
    return jsonify(out)

@app.route("/delete",methods=["POST"])
def delete():
    k=request.json["key"]
    keys=load(KEYS_FILE)
    if k in keys:
        del keys[k]
        save(KEYS_FILE,keys)
    return jsonify(True)

@app.route("/keys")
def keys():
    return jsonify(load(KEYS_FILE))

app.run(host="0.0.0.0",port=5000)
