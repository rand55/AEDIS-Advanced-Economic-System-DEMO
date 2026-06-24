# extensions.py
"""
Single shared SQLAlchemy instance.

This file exists so models.py and app.py both import the *same* `db`
object. The original spec had models.py build its own standalone
declarative_base(), completely disconnected from the `db = SQLAlchemy(app)`
in app.py. That meant db.create_all() created zero tables and every
Model.query call raised AttributeError - the app could never actually run.
"""
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
