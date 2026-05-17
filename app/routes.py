from flask import Blueprint, render_template, request
from app import db
from app.models import Ativo, Escola, Categoria

bp = Blueprint("main", __name__)


@bp.route("/")
def index():
    total_ativos = Ativo.query.count()
    total_escolas = Escola.query.filter_by(ativa=True).count()
    total_em_uso = Ativo.query.filter_by(situacao="em_uso").count()
    total_em_manutencao = Ativo.query.filter_by(situacao="em_manutencao").count()

    return render_template(
        "index.html",
        total_ativos=total_ativos,
        total_escolas=total_escolas,
        total_em_uso=total_em_uso,
        total_em_manutencao=total_em_manutencao,
    )


@bp.route("/ativos")
def listar_ativos():
    filtro_escola = request.args.get("escola", "").strip()
    filtro_situacao = request.args.get("situacao", "").strip()
    filtro_busca = request.args.get("busca", "").strip()

    query = Ativo.query

    if filtro_escola:
        query = query.filter(Ativo.escola_id == int(filtro_escola))

    if filtro_situacao:
        query = query.filter(Ativo.situacao == filtro_situacao)

    if filtro_busca:
        termo = f"%{filtro_busca}%"
        query = query.filter(
            db.or_(
                Ativo.numero_patrimonio.ilike(termo),
                Ativo.descricao.ilike(termo),
            )
        )

    ativos = query.order_by(Ativo.numero_patrimonio).all()
    escolas = Escola.query.filter_by(ativa=True).order_by(Escola.nome).all()

    return render_template(
        "ativos_lista.html",
        ativos=ativos,
        escolas=escolas,
        filtro_escola=filtro_escola,
        filtro_situacao=filtro_situacao,
        filtro_busca=filtro_busca,
    )