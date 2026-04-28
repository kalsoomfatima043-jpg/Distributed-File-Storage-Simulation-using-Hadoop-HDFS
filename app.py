from flask import Flask, request, jsonify, send_file, render_template_string
from flask_cors import CORS
import subprocess
import io
import os

app = Flask(__name__)
CORS(app)  # Allow frontend to connect from any origin

# ─── Serve Frontend ───────────────────────────────────────────────────────────
@app.route('/')
def index():
    return send_file('index.html')

# ─── Get All HDFS Files ───────────────────────────────────────────────────────
@app.route('/files')
def list_files():
    try:
        result = subprocess.run(
            ['hdfs', 'dfs', '-ls', '-R', '/user'],
            capture_output=True, text=True
        )
        files = []
        for line in result.stdout.strip().split('\n'):
            parts = line.split()
            if len(parts) >= 8 and not line.startswith('d'):
                path = parts[-1]
                size_bytes = int(parts[4])
                replication = int(parts[2])
                name = path.split('/')[-1]

                if size_bytes >= 1024 * 1024:
                    size_str = f"{size_bytes / (1024*1024):.1f} MB"
                elif size_bytes >= 1024:
                    size_str = f"{size_bytes / 1024:.1f} KB"
                else:
                    size_str = f"{size_bytes} B"

                files.append({
                    'name': name,
                    'path': path,
                    'size': size_str,
                    'size_kb': round(size_bytes / 1024, 2),
                    'replication': replication,
                    'status': 'HEALTHY'
                })
        return jsonify({'success': True, 'files': files})
    except Exception as e:
        return jsonify({'success': False, 'msg': str(e)})

# ─── View File Content ────────────────────────────────────────────────────────
@app.route('/view')
def view_file():
    path = request.args.get('path', '')
    try:
        result = subprocess.run(
            ['hdfs', 'dfs', '-cat', path],
            capture_output=True, text=True
        )
        content = result.stdout[:5000]  # limit to 5000 chars
        if not content:
            content = result.stderr or 'File is empty or could not be read.'
        return jsonify({'content': content})
    except Exception as e:
        return jsonify({'content': f'Error: {str(e)}'})

# ─── Create File ──────────────────────────────────────────────────────────────
@app.route('/create', methods=['POST'])
def create_file():
    filename = request.form.get('filename', '').strip()
    content  = request.form.get('content', '')

    if not filename:
        return jsonify({'success': False, 'msg': 'Filename required'}), 400

    hdfs_path = f'/user/{os.getenv("USER", "hadoop")}/input/{filename}'
    tmp_path  = f'/tmp/{filename}'

    try:
        with open(tmp_path, 'w') as f:
            f.write(content)

        subprocess.run(['hdfs', 'dfs', '-mkdir', '-p',
                        f'/user/{os.getenv("USER", "hadoop")}/input'],
                       capture_output=True)
        result = subprocess.run(
            ['hdfs', 'dfs', '-put', '-f', tmp_path, hdfs_path],
            capture_output=True, text=True
        )
        os.remove(tmp_path)

        if result.returncode == 0:
            return jsonify({'success': True, 'msg': f'{filename} saved to HDFS!'})
        else:
            return jsonify({'success': False, 'msg': result.stderr})
    except Exception as e:
        return jsonify({'success': False, 'msg': str(e)})

# ─── Download File ────────────────────────────────────────────────────────────
@app.route('/download')
def download_file():
    path = request.args.get('path', '')
    name = request.args.get('name', 'file.txt')
    tmp  = f'/tmp/{name}'
    try:
        subprocess.run(['hdfs', 'dfs', '-get', '-f', path, tmp],
                       capture_output=True)
        return send_file(tmp, as_attachment=True, download_name=name)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ─── Delete File ──────────────────────────────────────────────────────────────
@app.route('/delete', methods=['POST'])
def delete_file():
    path = request.args.get('path', '')
    try:
        result = subprocess.run(
            ['hdfs', 'dfs', '-rm', path],
            capture_output=True, text=True
        )
        if result.returncode == 0:
            return jsonify({'success': True})
        else:
            return jsonify({'success': False, 'msg': result.stderr})
    except Exception as e:
        return jsonify({'success': False, 'msg': str(e)})

# ─── HDFS Stats ───────────────────────────────────────────────────────────────
@app.route('/stats')
def get_stats():
    try:
        result = subprocess.run(
            ['hdfs', 'dfsadmin', '-report'],
            capture_output=True, text=True
        )
        report = result.stdout
        stats = {
            'datanodes': 0,
            'storage_used': 'N/A',
            'storage_total': 'N/A',
        }
        for line in report.split('\n'):
            if 'Live datanodes' in line:
                stats['datanodes'] = int(''.join(filter(str.isdigit, line)) or 0)
            if 'DFS Used' in line and 'DFS Used%' not in line:
                stats['storage_used'] = line.split(':', 1)[-1].strip()
            if 'Configured Capacity' in line:
                stats['storage_total'] = line.split(':', 1)[-1].strip()
        return jsonify({'success': True, 'stats': stats})
    except Exception as e:
        return jsonify({'success': False, 'msg': str(e)})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
