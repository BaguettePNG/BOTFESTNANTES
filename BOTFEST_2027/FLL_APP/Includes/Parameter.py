from flask import Flask, render_template, request, redirect, url_for, flash, abort, send_file
from flask_sqlalchemy import SQLAlchemy
import pandas as pd
from datetime import datetime
from io import BytesIO
import os
basedir = os.path.abspath(os.path.dirname(__file__))

# Configuration des chemins pour les templates et fichiers statiques
project_dir = os.path.abspath(os.path.join(basedir, os.pardir))
template_dir = os.path.join(project_dir, 'templates')
static_dir = os.path.join(project_dir, 'static')

if not os.path.isdir(template_dir):
	legacy_root = os.path.abspath(
		os.path.join(project_dir, os.pardir, os.pardir, 'BOTFEST_2026', 'FLL_APP')
	)
	legacy_templates = os.path.join(legacy_root, 'templates')
	legacy_static = os.path.join(legacy_root, 'static')

	if os.path.isdir(legacy_templates):
		template_dir = legacy_templates
	if os.path.isdir(legacy_static):
		static_dir = legacy_static

app = Flask(__name__, template_folder=template_dir, static_folder=static_dir)
app.secret_key = 'ton_secret_key'  # Nécessaire pour utiliser flash messages
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'equipes.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)