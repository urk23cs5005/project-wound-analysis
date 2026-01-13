import os
import sys
import traceback
import numpy as np
from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename
from utils.image_processing import preprocess_image, extract_features
from model.prediction import predict_healing_time

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max upload size
app.secret_key = 'wound_analysis_secret_key'

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    try:
        print("Upload request received", file=sys.stderr)
        
        if 'file' not in request.files:
            print("No file part in request", file=sys.stderr)
            return jsonify({'error': 'No file part'}), 400
        
        file = request.files['file']
        print(f"File received: {file.filename}", file=sys.stderr)
        
        if file.filename == '':
            print("Empty filename", file=sys.stderr)
            return jsonify({'error': 'No selected file'}), 400
        
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            print(f"Saving file to: {file_path}", file=sys.stderr)
            file.save(file_path)
            
            # Process the image
            try:
                print("Starting image preprocessing", file=sys.stderr)
                processed_image = preprocess_image(file_path)
                
                print("Extracting features", file=sys.stderr)
                features = extract_features(processed_image)
                
                print("Predicting healing time", file=sys.stderr)
                healing_time, confidence = predict_healing_time(features)
                
                result = {
                    'filename': filename,
                    'file_url': f'/static/uploads/{filename}',
                    'healing_time': healing_time,
                    'confidence': confidence,
                    'features': {
                        'size': features.get('size', 'N/A'),
                        'color': features.get('color', 'N/A'),
                        'texture': features.get('texture', 'N/A')
                    }
                }
                
                print("Processing successful, returning result", file=sys.stderr)
                return jsonify(result)
            except Exception as e:
                error_msg = str(e)
                print(f"Error processing image: {error_msg}", file=sys.stderr)
                print(traceback.format_exc(), file=sys.stderr)
                return jsonify({'error': error_msg}), 500
        
        print("File type not allowed", file=sys.stderr)
        return jsonify({'error': 'File type not allowed'}), 400
    except Exception as e:
        error_msg = str(e)
        print(f"Unexpected error in upload_file: {error_msg}", file=sys.stderr)
        print(traceback.format_exc(), file=sys.stderr)
        return jsonify({'error': f"Server error: {error_msg}"}), 500

@app.route('/about')
def about():
    return render_template('about.html')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=9876, debug=True)