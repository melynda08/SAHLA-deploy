"""Small LOCAL viewer for Person 3: upload a photo/PDF, see what the AI read.

Run (from backend/):  py -3.13 -m scripts.viewer
Open:                 http://127.0.0.1:8001

Local test tool only. Do not commit test photos. Not part of the product.
"""

from __future__ import annotations

import tempfile
from pathlib import Path

import uvicorn
from fastapi import FastAPI, File, UploadFile
from fastapi.responses import HTMLResponse, JSONResponse

from app.ai.extract_document import ExtractionProvider

app = FastAPI(title="SAHLA extraction viewer")
provider = ExtractionProvider()

# Simple test procedure. Edit the lists to try other papers.
PROCEDURE = {
    "id": "viewer",
    "requirements": [
        {
            "document_type": "birth_certificate",
            "required_fields": ["full_name", "birth_date", "birth_place"],
        },
        {"document_type": "national_id", "required_fields": ["full_name", "expiry_date"]},
    ],
}

PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>SAHLA viewer</title>
<style>
body{font-family:system-ui,sans-serif;max-width:900px;margin:24px auto;padding:0 16px}
.row{display:flex;gap:20px;flex-wrap:wrap;margin-top:16px}
.box{flex:1;min-width:300px}
img{max-width:100%;border:1px solid #ccc;border-radius:6px}
table{border-collapse:collapse;width:100%}
td,th{border:1px solid #ddd;padding:8px;text-align:left;vertical-align:top}
th{background:#f4f4f4;width:35%}
.val{unicode-bidi:plaintext;font-size:18px}
.null{color:#999;font-style:italic}
.tag{display:inline-block;padding:2px 10px;border-radius:12px;color:#fff}
.high{background:#2e7d32}.medium{background:#ef6c00}.low{background:#c62828}
#err{color:#c62828;white-space:pre-wrap}
button{padding:8px 18px;font-size:16px}
</style></head><body>
<h2>SAHLA - what the AI read</h2>
<input type="file" id="f" accept="image/*,application/pdf" multiple>
<button onclick="go()">Read</button> <span id="st"></span>
<div id="err"></div>
<div class="row">
 <div class="box" id="prev"></div>
 <div class="box" id="out"></div>
</div>
<script>
const esc=s=>String(s).replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));
function cell(v){return v===null||v===undefined||v===''?'<span class="null">null</span>':'<span class="val" dir="auto">'+esc(v)+'</span>';}
async function go(){
  const files=document.getElementById('f').files;
  if(!files.length)return;
  document.getElementById('err').textContent='';
  document.getElementById('out').innerHTML='';
  document.getElementById('st').textContent='Reading... (can take up to 40 s)';
  const prev=document.getElementById('prev');prev.innerHTML='';
  for(const f of files){ if(f.type.startsWith('image/')){const i=document.createElement('img');i.src=URL.createObjectURL(f);prev.appendChild(i);} else prev.innerHTML+='<p>'+esc(f.name)+'</p>'; }
  const fd=new FormData();for(const f of files)fd.append('files',f);
  try{
    const r=await fetch('/extract',{method:'POST',body:fd});
    const d=await r.json();
    document.getElementById('st').textContent='';
    if(!r.ok){document.getElementById('err').textContent=d.error||JSON.stringify(d);return;}
    let h='<table>';
    const keys=['document_type','readable','unreadable_reason','name_on_document_raw','issue_date_raw','expiry_date_raw','issuing_authority','handwritten'];
    for(const k of keys)h+='<tr><th>'+k+'</th><td>'+cell(d[k])+'</td></tr>';
    h+='<tr><th>confidence</th><td><span class="tag '+d.confidence+'">'+d.confidence+'</span></td></tr>';
    for(const x of (d.fields||[]))h+='<tr><th>field: '+esc(x.key)+'</th><td>'+cell(x.value)+'</td></tr>';
    h+='</table>';
    document.getElementById('out').innerHTML=h;
  }catch(e){document.getElementById('st').textContent='';document.getElementById('err').textContent=String(e);}
}
</script></body></html>"""


@app.get("/", response_class=HTMLResponse)
async def index() -> str:
    return PAGE


@app.post("/extract")
async def extract(files: list[UploadFile] = File(...)):
    with tempfile.TemporaryDirectory() as tmp:
        paths = []
        for i, up in enumerate(files):
            p = Path(tmp) / f"{i}_{Path(up.filename or 'file').name}"
            p.write_bytes(await up.read())
            paths.append(p)
        try:
            result = await provider.extract_document(files=paths, procedure=PROCEDURE)
        except Exception as exc:  # show the real error to the developer
            return JSONResponse({"error": f"{type(exc).__name__}: {exc}"}, status_code=500)
    return result


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8001)