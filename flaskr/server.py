import socket
import threading

from flask import Flask, Response, abort, redirect, render_template, url_for
from flask_socketio import SocketIO, emit

HTTP_PORT = 9999
app = Flask(__name__, instance_relative_config=True)
app.secret_key = 'sen yoluna ben yoluma'
socketio = SocketIO(app)

# The song the visualizer plays. It stays until a new upload is complete.
song = {'data': None}
# The upload in progress. Starting a new one cancels it: its pieces carry an id that no longer matches.
upload = {'id': 0, 'num_chunks': 0, 'chunks': {}}
lock = threading.Lock()


def reset():
    with lock:
        song['data'] = None
        upload['num_chunks'] = 0
        upload['chunks'] = {}


def get_local_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(('8.8.8.8', 80))
        return s.getsockname()[0]
    except OSError:
        try:
            return socket.gethostbyname(socket.gethostname())
        except OSError:
            return '127.0.0.1'
    finally:
        s.close()


def create_app_socket(test_config=None):

    if test_config is None:
        app.config.from_pyfile('config.py', silent=True)
    else:
        app.config.from_mapping(test_config)

    @app.route('/')
    def welcome():
        return render_template('index.html')

    @app.route('/sketch/')
    def sketch():
        if song['data'] is None:
            return redirect(url_for('welcome'))
        return render_template('index_sketch.html', song_url=url_for('song_file'))

    @app.route('/song.mp3')
    def song_file():
        data = song['data']
        if data is None:
            abort(404)
        res = Response(data, mimetype='audio/mpeg')
        # one address for every song, so never reuse an old one
        res.headers['Cache-Control'] = 'no-store'
        return res

    return app, socketio


create_app_socket()


@socketio.on('message')
def message(data):
    print(data)


@socketio.on('new_song')
def new_song(data):
    num_chunks = int(data['num_chunks'])
    if num_chunks < 1:
        return False
    with lock:
        upload['id'] += 1
        upload['num_chunks'] = num_chunks
        upload['chunks'] = {}
        return {'upload_id': upload['id']}


@socketio.on('new_song_chunk')
def new_song_chunk(data):
    chunk_id = int(data['chunk_id'])
    with lock:
        if data.get('upload_id') != upload['id']:
            return False
        num_chunks = upload['num_chunks']
        if not 0 <= chunk_id < num_chunks:
            return False
        upload['chunks'][chunk_id] = data['chunk']
        complete = len(upload['chunks']) == num_chunks
        if complete:
            song['data'] = b''.join(upload['chunks'][i] for i in range(num_chunks))
            upload['num_chunks'] = 0
            upload['chunks'] = {}
    if complete:
        emit('song_complete', {'url': url_for('sketch')})
    return True


if __name__ == '__main__':
    host = get_local_ip()
    print(f'synaesth: open http://{host}:{HTTP_PORT}/', flush=True)
    # a local toy, so the development server is fine
    socketio.run(app, host=host, port=HTTP_PORT, allow_unsafe_werkzeug=True)
