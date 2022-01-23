import os
from flask import Flask, render_template, url_for
from flask_socketio import SocketIO


def create_app_socket(test_config=None):

    app = Flask(__name__, instance_relative_config=True)
    socketio = SocketIO(app)

    if test_config is None:
        app.config.from_pyfile('config.py', silent=True)
    else:
        app.config.from_mapping(test_config)

    @app.route('/')
    def hello():
        return render_template('index.html')

    @app.route('/sketch_js')
    def sketch_js():
        return render_template('js/sketch.js')

    return app, socketio


if __name__ == '__main__':
    app, socketio = create_app_socket()
    socketio.run(app)
