#!/usr/bin/env python3
"""
Baixar Música — Backend local (Flask + yt-dlp + ffmpeg)
Uso pessoal em Termux/Android.
"""
import os
import io
import shutil
import tempfile
from urllib.parse import urlparse, parse_qs
from flask import Flask, request, jsonify, send_file, send_from_directory
from flask_cors import CORS
import yt_dlp

APP_VERSION = '1.0'
PORT = int(os.environ.get('PORT', '5000'))
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# Só estes arquivos do app são entregues pelo servidor.
APP_FILES = {'index.html', 'manifest.webmanifest', 'sw.js'}

app = Flask(__name__)
CORS(app, expose_headers=['Content-Disposition'])

ALLOWED_FORMATS = {'mp3', 'm4a', 'flac', 'opus', 'wav'}
DEFAULT_QUALITY = '192'


def resolve_url(url):
    """Link de busca do SoundCloud vira o primeiro resultado da busca."""
    u = urlparse(url)
    host = (u.hostname or '').lower()
    if host in ('soundcloud.com', 'www.soundcloud.com', 'm.soundcloud.com') \
            and u.path.rstrip('/') in ('/search', '/search/sounds'):
        query = parse_qs(u.query).get('q', [''])[0].strip()
        if query:
            return 'scsearch1:' + query
    return url


@app.route('/', methods=['GET'])
def index():
    return send_from_directory(BASE_DIR, 'index.html')


@app.route('/<name>', methods=['GET'])
def app_file(name):
    if name not in APP_FILES:
        return jsonify({'error': 'Não encontrado.'}), 404
    return send_from_directory(BASE_DIR, name)


@app.route('/icons/<path:name>', methods=['GET'])
def icons(name):
    return send_from_directory(os.path.join(BASE_DIR, 'icons'), name)


@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({
        'ok': True,
        'version': APP_VERSION,
        'yt_dlp': yt_dlp.version.__version__,
    })


@app.route('/api/download', methods=['POST', 'OPTIONS'])
def download():
    if request.method == 'OPTIONS':
        return '', 204

    data = request.get_json(silent=True) or {}
    url = (data.get('url') or '').strip()
    fmt = (data.get('format') or 'mp3').lower()
    quality = str(data.get('quality') or DEFAULT_QUALITY)

    if not url:
        return jsonify({'error': 'URL obrigatória.'}), 400
    if not (url.startswith('http://') or url.startswith('https://')):
        return jsonify({'error': 'URL inválida. Use um link completo.'}), 400
    if fmt not in ALLOWED_FORMATS:
        return jsonify({'error': f'Formato inválido. Use: {", ".join(ALLOWED_FORMATS)}'}), 400

    tmp = tempfile.mkdtemp(prefix='bm_')
    try:
        opts = {
            'format': 'bestaudio/best',
            'outtmpl': os.path.join(tmp, '%(title)s.%(ext)s'),
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': fmt,
                'preferredquality': quality,
            }],
            'quiet': True,
            'no_warnings': True,
            'noplaylist': True,
            'no_color': True,
            'js_runtimes': {'deno': {}, 'node': {}},
        }

        try:
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(resolve_url(url), download=True)
        except yt_dlp.utils.DownloadError as e:
            return jsonify({'error': f'Falha ao baixar: {str(e)[:200]}'}), 400

        if info and 'entries' in info and not list(info['entries']):
            return jsonify({'error': 'A busca não encontrou nenhuma faixa.'}), 404

        final = None
        for f in os.listdir(tmp):
            if f.lower().endswith('.' + fmt):
                final = os.path.join(tmp, f)
                break
        if not final:
            for f in os.listdir(tmp):
                if any(f.lower().endswith(ext) for ext in ('.mp3', '.m4a', '.flac', '.opus', '.wav')):
                    final = os.path.join(tmp, f)
                    break
        if not final:
            return jsonify({'error': f'Nenhum áudio gerado. Arquivos: {os.listdir(tmp) or "nenhum"}'}), 500

        filename = os.path.basename(final)

        with open(final, 'rb') as f:
            buf = io.BytesIO(f.read())
        buf.seek(0)

        mimetype = {
            'mp3': 'audio/mpeg',
            'm4a': 'audio/mp4',
            'flac': 'audio/flac',
            'opus': 'audio/opus',
            'wav': 'audio/wav',
        }.get(fmt, 'application/octet-stream')

        return send_file(buf, as_attachment=True, download_name=filename, mimetype=mimetype)
    except Exception as e:
        return jsonify({'error': f'Erro inesperado: {str(e)[:200]}'}), 500
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == '__main__':
    print(f'Baixar Música backend v{APP_VERSION} — http://localhost:{PORT}')
    app.run(host='127.0.0.1', port=PORT, debug=False)
