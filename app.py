from flask import Flask,render_template,request,jsonify
import math
app=Flask(__name__); K=8.99e9
def F(q,qt,dx,dy):
 r=math.hypot(dx,dy)
 if r==0: raise ValueError("No se permite una posición coincidente.")
 m=K*abs(q*qt)/r**2; s=1 if q*qt>0 else -1
 return s*m*dx/r,s*m*dy/r,r,m
def E(q,dx,dy):
 r=math.hypot(dx,dy)
 if r==0: raise ValueError("Un punto de campo no puede estar sobre una carga.")
 m=K*abs(q)/r**2; s=1 if q>0 else -1
 return s*m*dx/r,s*m*dy/r,r,m
@app.get("/")
def home(): return render_template("index.html")
@app.post("/api/simulate")
def sim():
 try:
  d=request.get_json(); dim=d["dimension"]; qf=d.get("charge_unit_factor",1e-6); df=d.get("distance_unit_factor",1)
  cs=[]; seen=set()
  for i,c in enumerate(d["charges"],1):
   q=float(c["q"])*qf;x=float(c["x"])*df;y=0 if dim=="1D" else float(c.get("y",0))*df
   key=(round(x,12),round(y,12))
   if key in seen: raise ValueError("Hay cargas en la misma posición.")
   seen.add(key);cs.append({"i":i,"q":q,"qin":float(c["q"]),"x":x,"y":y})
  t=d["test_charge"];qt=float(t["q"])*qf;tx=float(t["x"])*df;ty=0 if dim=="1D" else float(t.get("y",0))*df
  if qt==0: raise ValueError("q₀ no puede ser cero.")
  if (round(tx,12),round(ty,12)) in seen: raise ValueError("q₀ coincide con una carga.")
  fs=[];fx=fy=0
  for c in cs:
   a,b,r,m=F(c["q"],qt,tx-c["x"],ty-c["y"]);fx+=a;fy+=b
   fs.append({"i":c["i"],"q":c["qin"],"r":r,"fx":a,"fy":b,"f":m,"angle":math.degrees(math.atan2(b,a))})
  fn=math.hypot(fx,fy);fa=math.degrees(math.atan2(fy,fx))
  ps=[]
  for j,p in enumerate(d["field_points"],1):
   x=float(p["x"])*df;y=0 if dim=="1D" else float(p.get("y",0))*df;ex=ey=0
   for c in cs:
    a,b,r,m=E(c["q"],x-c["x"],y-c["y"]);ex+=a;ey+=b
   em=math.hypot(ex,ey);ps.append({"i":j,"x":x,"y":y,"ex":ex,"ey":ey,"e":em,"angle":math.degrees(math.atan2(ey,ex))})
  return jsonify({"ok":True,"dimension":dim,"charges":[{"i":c["i"],"q":c["qin"],"x":c["x"],"y":c["y"]} for c in cs],"test_charge":{"q":qt,"x":tx,"y":ty},"forces":fs,"net_force":{"fx":fx,"fy":fy,"f":fn,"angle":fa},"fields":ps,"k":K})
 except Exception as e:return jsonify(error=str(e)),400
@app.get("/api/case/<int:n>")
def case(n):
 C={1:{"name":"Caso 1 — Fuerza 1D","dimension":"1D","charges":[{"q":2,"x":0},{"q":-3,"x":2}],"test_charge":{"q":1,"x":1},"field_points":[{"x":-1},{"x":1.5},{"x":3}]},2:{"name":"Caso 2 — Fuerza 2D","dimension":"2D","charges":[{"q":2,"x":0,"y":0},{"q":-3,"x":2,"y":0},{"q":1,"x":0,"y":2}],"test_charge":{"q":1,"x":1,"y":1},"field_points":[{"x":-1,"y":-1},{"x":2.5,"y":1},{"x":1,"y":3}]},3:{"name":"Caso 3 — Campo eléctrico","dimension":"2D","charges":[{"q":4,"x":-1,"y":0},{"q":-2,"x":1,"y":0},{"q":3,"x":0,"y":2}],"test_charge":{"q":1,"x":3,"y":3},"field_points":[{"x":-2,"y":1},{"x":2,"y":1},{"x":0,"y":-1}]}}
 return jsonify(C.get(n,{}))
if __name__ == "__main__":
    import os
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
