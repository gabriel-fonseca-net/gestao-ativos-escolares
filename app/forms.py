from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, PasswordField, BooleanField
from wtforms.validators import DataRequired, Length, Optional

class AtivoForm(FlaskForm):
    numero_patrimonio = StringField(
        "Número de patrimônio",
        validators=[DataRequired(message="Obrigatório"), Length(max=50)],
    )
    descricao = StringField(
        "Descrição",
        validators=[DataRequired(message="Obrigatório"), Length(max=255)],
    )
    marca = StringField("Marca", validators=[Optional(), Length(max=100)])
    modelo = StringField("Modelo", validators=[Optional(), Length(max=100)])
    numero_serie = StringField(
        "Número de série", validators=[Optional(), Length(max=100)]
    )
    situacao = SelectField(
        "Situação",
        choices=[
            ("em_uso", "Em uso"),
            ("em_manutencao", "Em manutenção"),
            ("inativo", "Inativo"),
        ],
        validators=[DataRequired()],
    )
    localizacao = StringField(
        "Localização", validators=[Optional(), Length(max=150)]
    )
    responsavel = StringField(
        "Responsável", validators=[Optional(), Length(max=150)]
    )
    observacoes = TextAreaField("Observações", validators=[Optional()])
    escola_id = SelectField(
        "Escola", coerce=int, validators=[DataRequired(message="Selecione")]
    )
    categoria_id = SelectField(
        "Categoria", coerce=int, validators=[DataRequired(message="Selecione")]
    )


class MovimentacaoForm(FlaskForm):
    localizacao_destino = StringField(
        "Nova localização",
        validators=[DataRequired(message="Obrigatório"), Length(max=150)],
    )
    motivo = TextAreaField("Motivo (opcional)", validators=[Optional()])

class AbrirManutencaoForm(FlaskForm):
    descricao_problema = TextAreaField(
        "Descrição do problema",
        validators=[DataRequired(message="Descreva o problema"), Length(max=2000)],
    )


class FecharManutencaoForm(FlaskForm):
    descricao_solucao = TextAreaField(
        "Descrição da solução",
        validators=[DataRequired(message="Descreva como foi resolvido"), Length(max=2000)],
    )



class LoginForm(FlaskForm):
    email = StringField(
        "Email",
        validators=[DataRequired(message="Obrigatório"), Length(max=150)],
    )
    senha = PasswordField(
        "Senha",
        validators=[DataRequired(message="Obrigatório")],
    )



class EscolaForm(FlaskForm):
    nome = StringField(
        "Nome da escola",
        validators=[DataRequired(message="Obrigatório"), Length(max=200)],
    )
    ativa = BooleanField("Escola ativa", default=True)


class CategoriaForm(FlaskForm):
    nome = StringField(
        "Nome da categoria",
        validators=[DataRequired(message="Obrigatório"), Length(max=100)],
    )

