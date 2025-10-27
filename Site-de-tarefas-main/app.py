from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os

app = Flask(__name__)

# Configuração do banco SQLite
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///tarefas.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Modelo da tabela Tarefa
class Tarefa(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(100), nullable=False)
    descricao = db.Column(db.String(200), nullable=True)
    prioridade = db.Column(db.String(20), nullable=False)
    data_adicao = db.Column(db.DateTime, default=datetime.utcnow)
    data_conclusao = db.Column(db.DateTime, nullable=True)

    def __repr__(self):
        return f"<Tarefa {self.titulo}>"

# Apaga banco antigo (caso exista) para criar do zero
if os.path.exists("tarefas.db"):
    os.remove("tarefas.db")
    print("Banco antigo removido.")

# Cria o banco e as tabelas
with app.app_context():
    db.create_all()
    print("Banco 'tarefas.db' criado com sucesso!")

# Rota principal - lista todas as tarefas
@app.route('/')
def index():
    tarefas = Tarefa.query.order_by(Tarefa.data_adicao.desc()).all()
    return render_template('index.html', tarefas=tarefas)

# Rota para adicionar uma tarefa
@app.route('/adicionar', methods=['GET', 'POST'])
def adicionar():
    if request.method == 'POST':
        titulo = request.form['titulo']
        descricao = request.form['descricao']
        prioridade = request.form['prioridade']

        nova_tarefa = Tarefa(titulo=titulo, descricao=descricao, prioridade=prioridade)
        db.session.add(nova_tarefa)
        db.session.commit()
        return redirect(url_for('index'))

    return render_template('menu.html')

# Rota para concluir uma tarefa
@app.route('/concluir/<int:id>')
def concluir(id):
    tarefa = Tarefa.query.get_or_404(id)
    tarefa.data_conclusao = datetime.utcnow()
    db.session.commit()
    return redirect(url_for('index'))

# Rota para excluir uma tarefa
@app.route('/excluir/<int:id>')
def excluir(id):
    tarefa = Tarefa.query.get_or_404(id)
    db.session.delete(tarefa)
    db.session.commit()
    return redirect(url_for('index'))

if __name__ == "__main__":
    app.run(debug=True)
