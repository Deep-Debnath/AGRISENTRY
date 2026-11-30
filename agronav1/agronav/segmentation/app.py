import os, threading, time, requests
from flask import Flask, render_template, jsonify, Response, request
from disease import DiseaseModel
from navigation import AgroNav

ESP="http://192.168.4.1"
CAM_STREAM="http://192.168.4.1:81/stream"
app=Flask(__name__)
disease=DiseaseModel(os.path.join("models","best_model.pth"))
nav=AgroNav()
nav_thread=None

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/api/status")
def status():
    try:
        r=requests.get(ESP+"/status",timeout=2)
        return Response(r.text,status=r.status_code,content_type=r.headers.get("content-type","application/json"))
    except Exception as e:
        return jsonify({"connected":False,"error":str(e)}),503

@app.route("/camera/on",methods=["POST"])
def cam_on():
    try: return requests.get(ESP+"/camera?on=1",timeout=3).text
    except Exception as e: return str(e),503

@app.route("/camera/off",methods=["POST"])
def cam_off():
    try: return requests.get(ESP+"/camera?on=0",timeout=3).text
    except Exception as e: return str(e),503

@app.route("/stream")
def stream():
    try:
        upstream=requests.get(CAM_STREAM,stream=True,timeout=5)
        return Response(upstream.iter_content(8192),content_type=upstream.headers.get("content-type","multipart/x-mixed-replace; boundary=frame"))
    except Exception as e:
        return str(e),503

@app.route("/drive",methods=["POST"])
def drive():
    left=int(request.form.get("left",0)); right=int(request.form.get("right",0))
    left=max(-255,min(255,left)); right=max(-255,min(255,right))
    try: return requests.get(ESP+f"/drive?left={left}&right={right}",timeout=2).text
    except Exception as e: return str(e),503

@app.route("/stop",methods=["POST"])
def stop():
    nav.stop()
    try: return requests.get(ESP+"/stop",timeout=2).text
    except Exception as e: return str(e),503

@app.route("/pump",methods=["POST"])
def pump():
    on=request.form.get("on","0")
    try: return requests.get(ESP+f"/pump?on={on}",timeout=2).text
    except Exception as e: return str(e),503

@app.route("/nav/start",methods=["POST"])
def nav_start():
    global nav_thread
    if nav_thread and nav_thread.is_alive(): return jsonify({"running":True})
    nav_thread=threading.Thread(target=nav.run,daemon=True)
    nav_thread.start()
    return jsonify({"running":True})

@app.route("/nav/stop",methods=["POST"])
def nav_stop():
    nav.stop()
    try: requests.get(ESP+"/stop",timeout=2)
    except: pass
    return jsonify({"running":False})

@app.route("/disease",methods=["POST"])
def disease_check():
    if "image" not in request.files: return jsonify({"error":"Upload an image"}),400
    f=request.files["image"]
    try:
        result=disease.predict_bytes(f.read())
        return jsonify(result)
    except Exception as e:
        return jsonify({"error":str(e)}),500

if __name__=="__main__":
    print("AgriSentry dashboard: http://127.0.0.1:5000")
    print("Connect your laptop to AGRISENTRY-TEST Wi-Fi first.")
    app.run(host="0.0.0.0",port=5000,threaded=True)
