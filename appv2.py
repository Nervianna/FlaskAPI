from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
import jose
import dynaconf
import datetime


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

#Classe usuário, a ser manipulada pela API
class User(db.Model):
    id= db.Column(db.integer, primaryKey=True)
    username = db.column(db.string(80), unique=True, nullable=False)
    email = db.column(db.string(120), unique=True, nullable=False)
    password = db.column(db.string(120), nullable=False)
    def __repr__(self):
        #Função para o retorno ser o usuário e não um número pouco intuitivo
        return "<User %r>" % self.username
    

#Rota de autenticação JWT
def generate_jwt(payload):
    token = jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return token

def verify_jwt(token):
    try:
        header, payload, signature = jose.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload
    except jose.exceptions.JWTError as e:
        return None 

@app.route('/register', methods=['POST'])
def login():
    data= request.get_json()
    new_user= User(username=data['username'], password=data['password'])
    db.session.add(new_user)
    db.session.commit()
    return "Usuário foi criado!", 201

@app.route('/login', methods=['POST'])
def  login():
    data = request.get_json()
    user= User.query.filter_by(username=data['username'], password=data['password']).first()
    if user:
        payload = {
            'exp': datetime.datetime.utcnow() + datetime.timedelta(minutes=30),
            "iat": datetime.datetime.utcnow(),
            "sub": user.id
        }
        token = generate_jwt(payload)
        return jsonify({"token":token})
    return "Usuário ou senha inválidos.", 401