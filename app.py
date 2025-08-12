from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
import jose
import dynaconf
import datetime

#Classe usuário, a ser manipulada pela API
class User(db.Model):
    id= db.Column(db.integer, primaryKey=True)
    username = db.column(db.string(80), unique=True, nullable=False)
    email = db.column(db.string(120), unique=True, nullable=False)
    password = db.column(db.string(120), nullable=False)
    def __repr__(self):
        #Função para o retorno ser o usuário e não um número pouco intuitivo
        return "<User %r>" % self.username

#Inicialização do SQLAlchemy e o dynaconf
app=Flask(__name__)
db=SQLAlchemy(app)
settings= FlaskDynaconf(
    app,
    settings_files=["settings.toml",".secrets.toml"],
)

app.config['SQLALCHEMY_DATABASE_URI'] = settings.DATABASE_URI
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = settings.MODIFICATIONS
app.config['SECRET_KEY']=settings.SECRETKEY

