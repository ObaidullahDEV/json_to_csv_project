from flask import Blueprint, render_template, request, jsonify, send_file
import json
import os
import math
from services.json_processor import process_json
from services.csv_service import append_to_csv, reset_csv, get_csv_stats, get_csv_preview, CSV_FILE_PATH

main_blueprint = Blueprint('main', __name__)

@main_blueprint.route('/')
def index():
    stats_rows, stats_cols = get_csv_stats()
    return render_template('index.html', rows=stats_rows, cols=stats_cols)

@main_blueprint.route('/upload', methods=['POST'])
def upload():
    try:
        json_data = None
        
        # Check if file upload
        if 'file' in request.files and request.files['file'].filename != '':
            file = request.files['file']
            try:
                json_data = json.load(file)
            except json.JSONDecodeError as e:
                return jsonify({"error": f"Invalid JSON file: {str(e)}"}), 400
                
        # Check if raw text upload
        elif 'raw_json' in request.form and request.form['raw_json'].strip():
            try:
                json_data = json.loads(request.form['raw_json'])
            except json.JSONDecodeError as e:
                return jsonify({"error": f"Invalid raw JSON text: {str(e)}"}), 400
                
        if json_data is None:
            return jsonify({"error": "No JSON data provided."}), 400
            
        flattened = process_json(json_data)
        result = append_to_csv(flattened)
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@main_blueprint.route('/reset', methods=['POST'])
def reset():
    try:
        reset_csv()
        return jsonify({"message": "CSV reset successful."}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@main_blueprint.route('/stats', methods=['GET'])
def stats():
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 50))
    rows, cols = get_csv_stats()
    headers, preview_rows = get_csv_preview(page, per_page)
    total_pages = max(1, math.ceil(rows / per_page)) if rows > 0 else 1
    return jsonify({"rows": rows, "cols": cols, "headers": headers, "preview": preview_rows, "page": page, "total_pages": total_pages}), 200

@main_blueprint.route('/download', methods=['GET'])
def download():
    if os.path.exists(CSV_FILE_PATH):
        return send_file(os.path.abspath(CSV_FILE_PATH), as_attachment=True, download_name='output.csv')
    return jsonify({"error": "No CSV file found."}), 404

@main_blueprint.route('/delete/<int:row_index>', methods=['DELETE'])
def delete_row_route(row_index):
    from services.csv_service import delete_row
    try:
        success = delete_row(row_index)
        if success:
            return jsonify({"message": f"Row {row_index} deleted successfully."}), 200
        else:
            return jsonify({"error": "Failed to delete row. It may not exist."}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500
