from flask import Blueprint, render_template, request, redirect, url_for, flash
from app import db
from app.models import Ativo, Escola, Categoria, Movimentacao
from app.forms import AtivoForm, MovimentacaoForm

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


def _popular_opcoes(form):
    """Preenche os SelectFields de escola e categoria com dados do banco."""
    form.escola_id.choices = [
        (e.id, e.nome)
        for e in Escola.query.filter_by(ativa=True).order_by(Escola.nome).all()
    ]
    form.categoria_id.choices = [
        (c.id, c.nome) for c in Categoria.query.order_by(Categoria.nome).all()
    ]


@bp.route("/ativos/novo", methods=["GET", "POST"])
def novo_ativo():
    form = AtivoForm()
    _popular_opcoes(form)

    if form.validate_on_submit():
        ativo = Ativo(
            numero_patrimonio=form.numero_patrimonio.data.strip(),
            descricao=form.descricao.data.strip(),
            marca=form.marca.data.strip() or None,
            modelo=form.modelo.data.strip() or None,
            numero_serie=form.numero_serie.data.strip() or None,
            situacao=form.situacao.data,
            localizacao=form.localizacao.data.strip() or None,
            responsavel=form.responsavel.data.strip() or None,
            observacoes=form.observacoes.data.strip() or None,
            escola_id=form.escola_id.data,
            categoria_id=form.categoria_id.data,
        )

        existe = Ativo.query.filter_by(
            numero_patrimonio=ativo.numero_patrimonio
        ).first()
        if existe:
            flash(
                f"Já existe um ativo com o patrimônio {ativo.numero_patrimonio}.",
                "erro",
            )
            return render_template(
                "ativo_form.html",
                form=form,
                titulo="Novo ativo",
                subtitulo="Cadastrar um novo equipamento no sistema",
            )

        db.session.add(ativo)
        db.session.commit()
        flash(f"Ativo {ativo.numero_patrimonio} cadastrado com sucesso.", "sucesso")
        return redirect(url_for("main.listar_ativos"))

    return render_template(
        "ativo_form.html",
        form=form,
        titulo="Novo ativo",
        subtitulo="Cadastrar um novo equipamento no sistema",
    )


@bp.route("/ativos/<int:ativo_id>/editar", methods=["GET", "POST"])
def editar_ativo(ativo_id):
    ativo = Ativo.query.get_or_404(ativo_id)
    form = AtivoForm(obj=ativo)
    _popular_opcoes(form)

    if form.validate_on_submit():
        novo_patrimonio = form.numero_patrimonio.data.strip()
        if novo_patrimonio != ativo.numero_patrimonio:
            existe = Ativo.query.filter_by(numero_patrimonio=novo_patrimonio).first()
            if existe:
                flash(
                    f"Já existe outro ativo com o patrimônio {novo_patrimonio}.",
                    "erro",
                )
                return render_template(
                    "ativo_form.html",
                    form=form,
                    titulo="Editar ativo",
                    subtitulo=f"Patrimônio original: {ativo.numero_patrimonio}",
                )

        ativo.numero_patrimonio = novo_patrimonio
        ativo.descricao = form.descricao.data.strip()
        ativo.marca = form.marca.data.strip() or None
        ativo.modelo = form.modelo.data.strip() or None
        ativo.numero_serie = form.numero_serie.data.strip() or None
        ativo.situacao = form.situacao.data
        ativo.localizacao = form.localizacao.data.strip() or None
        ativo.responsavel = form.responsavel.data.strip() or None
        ativo.observacoes = form.observacoes.data.strip() or None
        ativo.escola_id = form.escola_id.data
        ativo.categoria_id = form.categoria_id.data

        db.session.commit()
        flash(f"Ativo {ativo.numero_patrimonio} atualizado com sucesso.", "sucesso")
        return redirect(url_for("main.listar_ativos"))

    return render_template(
        "ativo_form.html",
        form=form,
        titulo="Editar ativo",
        subtitulo=f"Patrimônio: {ativo.numero_patrimonio}",
    )


@bp.route("/ativos/<int:ativo_id>/excluir", methods=["POST"])
def excluir_ativo(ativo_id):
    ativo = Ativo.query.get_or_404(ativo_id)
    patrimonio = ativo.numero_patrimonio
    db.session.delete(ativo)
    db.session.commit()
    flash(f"Ativo {patrimonio} excluído.", "sucesso")
    return redirect(url_for("main.listar_ativos"))

@bp.route("/ativos/<int:ativo_id>")
def detalhe_ativo(ativo_id):
    ativo = Ativo.query.get_or_404(ativo_id)
    form = MovimentacaoForm()
    movimentacoes = (
        Movimentacao.query.filter_by(ativo_id=ativo.id)
        .order_by(Movimentacao.data_movimentacao.desc())
        .all()
    )
    return render_template(
        "ativo_detalhe.html",
        ativo=ativo,
        form=form,
        movimentacoes=movimentacoes,
    )


@bp.route("/ativos/<int:ativo_id>/movimentacao", methods=["POST"])
def nova_movimentacao(ativo_id):
    ativo = Ativo.query.get_or_404(ativo_id)
    form = MovimentacaoForm()

    if not form.validate_on_submit():
        flash("Preencha a nova localização.", "erro")
        return redirect(url_for("main.detalhe_ativo", ativo_id=ativo.id))

    destino = form.localizacao_destino.data.strip()
    origem = ativo.localizacao

    if destino == origem:
        flash("A nova localização é igual à atual.", "erro")
        return redirect(url_for("main.detalhe_ativo", ativo_id=ativo.id))

    movimentacao = Movimentacao(
        ativo_id=ativo.id,
        localizacao_origem=origem,
        localizacao_destino=destino,
        motivo=form.motivo.data.strip() or None,
    )

    ativo.localizacao = destino

    db.session.add(movimentacao)
    db.session.commit()


    flash(f"Movimentação registrada: {origem or '—'} → {destino}.", "sucesso")
    return redirect(url_for("main.detalhe_ativo", ativo_id=ativo.id))

