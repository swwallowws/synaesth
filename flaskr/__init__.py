import os
from flask import Flask, render_template, url_for


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)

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

    @app.route('/aNewError.mp3')
    def song():
        return url_for('static', filename='aNewError.mp3')

    return app
