from flask import Flask, render_template, request, send_file
from werkzeug.utils import secure_filename
import os
import json
from diagram_generator import generate_annotated_diagram

from threatEngine import ThreatEngine
from models import SystemModel
from UMLParser import parse_uml
from openAPI_Parser import parse_openapi
from iac_Parser import parse_iac
from source_code_Parser import parse_source_code

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# --- Helper function ---
def parse_file(file_path, parser_type, system_model):
    if parser_type == "uml":
        parse_func = parse_uml
    elif parser_type == "openapi":
        parse_func = parse_openapi
    elif parser_type == "iac":
        parse_func = parse_iac
    elif parser_type == "source":
        parse_func = parse_source_code
    else:
        return None

    model = parse_func(file_path)

    # merge parsed model into system model
    if hasattr(model, "components"):
        for c in model.components:
            system_model.add_component(c)
    if hasattr(model, "datastores"):
        for d in model.datastores:
            system_model.add_datastore(d)
    if hasattr(model, "dataflows"):
        for f in model.dataflows:
            system_model.add_dataflow(f)

    return model

# --- Routes ---
@app.route("/", methods=["GET", "POST"])
def index():
    threats = []
    uploaded_files = []
    diagram_filename = None   # <--- ensure this ALWAYS exists

    if request.method == "POST":
        system_model = SystemModel()
        files = request.files.getlist("files[]")
        types = request.form.getlist("types[]")

        for f, t in zip(files, types):
            filename = secure_filename(f.filename)
            path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            f.save(path)
            parse_file(path, t, system_model)
            uploaded_files.append(filename)

        engine = ThreatEngine()
        threats = engine.analyze(system_model)

        # Save JSON report for download
        report_path = os.path.join(app.config['UPLOAD_FOLDER'], "threat_report.json")
        with open(report_path, "w", encoding="utf-8") as rpt:
            json.dump(threats, rpt, indent=2)

        # Generate annotated diagram (only if there is at least one component/flow)
        try:
            if threats and (hasattr(system_model, "components") or hasattr(system_model, "dataflows")):
                diagram_path = generate_annotated_diagram(system_model, threats, out_dir=app.config['UPLOAD_FOLDER'])
                diagram_filename = os.path.basename(diagram_path)
        except Exception as e:
            # Log but do not crash the request — keep using diagram_filename = None
            print("[WARN] Diagram generation failed:", e)
            diagram_filename = None

    return render_template("index.html", threats=threats, files=uploaded_files, diagram_filename=diagram_filename)



@app.route("/download_report")
def download_report():
    report_path = os.path.join(app.config['UPLOAD_FOLDER'], "threat_report.json")
    return send_file(report_path, as_attachment=True)


@app.route("/uploads/<path:filename>")
def download_file(filename):
    return send_file(os.path.join(app.config['UPLOAD_FOLDER'], filename))

if __name__ == "__main__":
    app.run(debug=True)
