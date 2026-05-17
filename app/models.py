from datetime import datetime
from app import db


class Escola(db.Model):
    __tablename__ = "escolas"

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(200), nullable=False, unique=True)
    ativa = db.Column(db.Boolean, default=True, nullable=False)

    ativos = db.relationship("Ativo", back_populates="escola")

    def __repr__(self):
        return f"<Escola {self.nome}>"


class Categoria(db.Model):
    __tablename__ = "categorias"

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False, unique=True)

    ativos = db.relationship("Ativo", back_populates="categoria")

    def __repr__(self):
        return f"<Categoria {self.nome}>"


class Usuario(db.Model):
    __tablename__ = "usuarios"

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(150), nullable=False, unique=True)
    senha_hash = db.Column(db.String(255), nullable=False)
    ativo = db.Column(db.Boolean, default=True, nullable=False)

    def set_senha(self, senha_texto):
        from werkzeug.security import generate_password_hash
        self.senha_hash = generate_password_hash(senha_texto)

    def verificar_senha(self, senha_texto):
        from werkzeug.security import check_password_hash
        return check_password_hash(self.senha_hash, senha_texto)

    @property
    def is_active(self):
        return self.ativo

    @property
    def is_authenticated(self):
        return True

    @property
    def is_anonymous(self):
        return False

    def get_id(self):
        return str(self.id)

    def __repr__(self):
        return f"<Usuario {self.email}>"


class Ativo(db.Model):
    __tablename__ = "ativos"

    id = db.Column(db.Integer, primary_key=True)
    numero_patrimonio = db.Column(db.String(50), nullable=False, unique=True)
    descricao = db.Column(db.String(255), nullable=False)
    marca = db.Column(db.String(100))
    modelo = db.Column(db.String(100))
    numero_serie = db.Column(db.String(100))
    situacao = db.Column(db.String(30), nullable=False, default="em_uso")
    localizacao = db.Column(db.String(150))
    responsavel = db.Column(db.String(150))
    observacoes = db.Column(db.Text)
    data_cadastro = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    escola_id = db.Column(db.Integer, db.ForeignKey("escolas.id"), nullable=False)
    categoria_id = db.Column(db.Integer, db.ForeignKey("categorias.id"), nullable=False)

    escola = db.relationship("Escola", back_populates="ativos")
    categoria = db.relationship("Categoria", back_populates="ativos")
    movimentacoes = db.relationship("Movimentacao", back_populates="ativo", cascade="all, delete-orphan")
    manutencoes = db.relationship("Manutencao", back_populates="ativo", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Ativo {self.numero_patrimonio} - {self.descricao}>"


class Movimentacao(db.Model):
    __tablename__ = "movimentacoes"

    id = db.Column(db.Integer, primary_key=True)
    ativo_id = db.Column(db.Integer, db.ForeignKey("ativos.id"), nullable=False)
    localizacao_origem = db.Column(db.String(150))
    localizacao_destino = db.Column(db.String(150), nullable=False)
    data_movimentacao = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    motivo = db.Column(db.Text)

    ativo = db.relationship("Ativo", back_populates="movimentacoes")

    def __repr__(self):
        return f"<Movimentacao ativo={self.ativo_id} para={self.localizacao_destino}>"


class Manutencao(db.Model):
    __tablename__ = "manutencoes"

    id = db.Column(db.Integer, primary_key=True)
    ativo_id = db.Column(db.Integer, db.ForeignKey("ativos.id"), nullable=False)
    descricao_problema = db.Column(db.Text, nullable=False)
    descricao_solucao = db.Column(db.Text)
    status = db.Column(db.String(30), nullable=False, default="aberto")
    data_abertura = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    data_fechamento = db.Column(db.DateTime)

    ativo = db.relationship("Ativo", back_populates="manutencoes")

    def __repr__(self):
        return f"<Manutencao ativo={self.ativo_id} status={self.status}>"