from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from datetime import datetime
from app import db
from app.models import Ativo, Escola, Categoria, Movimentacao, Manutencao, Usuario
from app.forms import AtivoForm, MovimentacaoForm, AbrirManutencaoForm, FecharManutencaoForm, LoginForm, EscolaForm, CategoriaForm
from sqlalchemy import func

bp = Blueprint("main", __name__)


@bp.route("/")
@login_required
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
@login_required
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
@login_required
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
@login_required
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
@login_required
def excluir_ativo(ativo_id):
    ativo = Ativo.query.get_or_404(ativo_id)
    patrimonio = ativo.numero_patrimonio
    db.session.delete(ativo)
    db.session.commit()
    flash(f"Ativo {patrimonio} excluído.", "sucesso")
    return redirect(url_for("main.listar_ativos"))

@bp.route("/ativos/<int:ativo_id>")
@login_required
def detalhe_ativo(ativo_id):
    ativo = Ativo.query.get_or_404(ativo_id)
    form_mov = MovimentacaoForm()
    form_abrir = AbrirManutencaoForm()
    form_fechar = FecharManutencaoForm()

    movimentacoes = (
        Movimentacao.query.filter_by(ativo_id=ativo.id)
        .order_by(Movimentacao.data_movimentacao.desc())
        .all()
    )
    manutencoes = (
        Manutencao.query.filter_by(ativo_id=ativo.id)
        .order_by(Manutencao.data_abertura.desc())
        .all()
    )
    manutencao_aberta = next(
        (m for m in manutencoes if m.status in ("aberto", "em_andamento")), None
    )

    return render_template(
        "ativo_detalhe.html",
        ativo=ativo,
        form=form_mov,
        form_abrir=form_abrir,
        form_fechar=form_fechar,
        movimentacoes=movimentacoes,
        manutencoes=manutencoes,
        manutencao_aberta=manutencao_aberta,
    )


@bp.route("/ativos/<int:ativo_id>/movimentacao", methods=["POST"])
@login_required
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

@bp.route("/ativos/<int:ativo_id>/manutencao/abrir", methods=["POST"])
@login_required
def abrir_manutencao(ativo_id):
    ativo = Ativo.query.get_or_404(ativo_id)
    form = AbrirManutencaoForm()

    if not form.validate_on_submit():
        flash("Descreva o problema antes de abrir a manutenção.", "erro")
        return redirect(url_for("main.detalhe_ativo", ativo_id=ativo.id))

    ja_aberta = Manutencao.query.filter(
        Manutencao.ativo_id == ativo.id,
        Manutencao.status.in_(["aberto", "em_andamento"]),
    ).first()
    if ja_aberta:
        flash("Já existe uma manutenção em aberto para este ativo.", "erro")
        return redirect(url_for("main.detalhe_ativo", ativo_id=ativo.id))

    manutencao = Manutencao(
        ativo_id=ativo.id,
        descricao_problema=form.descricao_problema.data.strip(),
        status="aberto",
    )
    ativo.situacao = "em_manutencao"

    db.session.add(manutencao)
    db.session.commit()

    flash("Chamado de manutenção aberto.", "sucesso")
    return redirect(url_for("main.detalhe_ativo", ativo_id=ativo.id))


@bp.route("/ativos/<int:ativo_id>/manutencao/<int:manutencao_id>/fechar", methods=["POST"])
@login_required
def fechar_manutencao(ativo_id, manutencao_id):
    ativo = Ativo.query.get_or_404(ativo_id)
    manutencao = Manutencao.query.get_or_404(manutencao_id)

    if manutencao.ativo_id != ativo.id:
        flash("Manutenção não pertence a este ativo.", "erro")
        return redirect(url_for("main.detalhe_ativo", ativo_id=ativo.id))

    if manutencao.status == "concluido":
        flash("Esta manutenção já está concluída.", "erro")
        return redirect(url_for("main.detalhe_ativo", ativo_id=ativo.id))

    form = FecharManutencaoForm()
    if not form.validate_on_submit():
        flash("Descreva a solução antes de fechar.", "erro")
        return redirect(url_for("main.detalhe_ativo", ativo_id=ativo.id))

    manutencao.descricao_solucao = form.descricao_solucao.data.strip()
    manutencao.status = "concluido"
    manutencao.data_fechamento = datetime.utcnow()
    ativo.situacao = "em_uso"

    db.session.commit()

    flash("Manutenção concluída.", "sucesso")
    return redirect(url_for("main.detalhe_ativo", ativo_id=ativo.id))

@bp.route("/relatorios")
@login_required
def relatorios_index():
    return render_template("relatorios_index.html")


@bp.route("/relatorios/conferencia")
@login_required
def relatorio_conferencia():
    escolas = Escola.query.filter_by(ativa=True).order_by(Escola.nome).all()
    categorias = Categoria.query.order_by(Categoria.nome).all()

    contagens = (
        db.session.query(
            Ativo.escola_id,
            Ativo.categoria_id,
            func.count(Ativo.id),
        )
        .group_by(Ativo.escola_id, Ativo.categoria_id)
        .all()
    )

    mapa = {}
    for escola_id, categoria_id, total in contagens:
        mapa[(escola_id, categoria_id)] = total

    linhas = []
    totais_por_categoria = {c.id: 0 for c in categorias}
    total_geral = 0

    for escola in escolas:
        celulas = []
        total_escola = 0
        for categoria in categorias:
            qtd = mapa.get((escola.id, categoria.id), 0)
            celulas.append(qtd)
            total_escola += qtd
            totais_por_categoria[categoria.id] += qtd
        linhas.append({
            "escola": escola,
            "celulas": celulas,
            "total": total_escola,
        })
        total_geral += total_escola

    return render_template(
        "relatorio_conferencia.html",
        categorias=categorias,
        linhas=linhas,
        totais_por_categoria=[totais_por_categoria[c.id] for c in categorias],
        total_geral=total_geral,
    )


@bp.route("/relatorios/manutencoes-abertas")
@login_required
def relatorio_manutencoes_abertas():
    manutencoes = (
        Manutencao.query.filter(
            Manutencao.status.in_(["aberto", "em_andamento"])
        )
        .order_by(Manutencao.data_abertura.asc())
        .all()
    )

    agora = datetime.utcnow()
    itens = []
    for m in manutencoes:
        delta = agora - m.data_abertura
        itens.append({
            "manutencao": m,
            "dias_aberto": delta.days,
        })

    return render_template(
        "relatorio_manutencoes_abertas.html",
        itens=itens,
    )



@bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.index"))

    form = LoginForm()

    if form.validate_on_submit():
        usuario = Usuario.query.filter_by(email=form.email.data.strip().lower()).first()

        if usuario is None or not usuario.verificar_senha(form.senha.data):
            flash("Email ou senha inválidos.", "erro")
            return render_template("login.html", form=form)

        if not usuario.ativo:
            flash("Usuário desativado. Procure o administrador.", "erro")
            return render_template("login.html", form=form)

        login_user(usuario)
        flash(f"Bem-vindo, {usuario.nome}.", "sucesso")
        return redirect(url_for("main.index"))

    return render_template("login.html", form=form)


@bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Sessão encerrada.", "sucesso")
    return redirect(url_for("main.login"))


# ============== Escolas ==============

@bp.route("/escolas")
@login_required
def listar_escolas():
    escolas = Escola.query.order_by(Escola.nome).all()
    return render_template("escolas_lista.html", escolas=escolas)


@bp.route("/escolas/nova", methods=["GET", "POST"])
@login_required
def nova_escola():
    form = EscolaForm()

    if form.validate_on_submit():
        nome = form.nome.data.strip()

        if Escola.query.filter_by(nome=nome).first():
            flash(f"Já existe uma escola com o nome '{nome}'.", "erro")
            return render_template("escola_form.html", form=form, titulo="Nova escola")

        escola = Escola(nome=nome, ativa=form.ativa.data)
        db.session.add(escola)
        db.session.commit()
        flash(f"Escola '{nome}' cadastrada com sucesso.", "sucesso")
        return redirect(url_for("main.listar_escolas"))

    return render_template("escola_form.html", form=form, titulo="Nova escola")


@bp.route("/escolas/<int:escola_id>/editar", methods=["GET", "POST"])
@login_required
def editar_escola(escola_id):
    escola = Escola.query.get_or_404(escola_id)
    form = EscolaForm(obj=escola)

    if form.validate_on_submit():
        novo_nome = form.nome.data.strip()

        if novo_nome != escola.nome:
            existe = Escola.query.filter_by(nome=novo_nome).first()
            if existe:
                flash(f"Já existe outra escola com o nome '{novo_nome}'.", "erro")
                return render_template("escola_form.html", form=form, titulo="Editar escola")

        escola.nome = novo_nome
        escola.ativa = form.ativa.data
        db.session.commit()
        flash(f"Escola '{escola.nome}' atualizada.", "sucesso")
        return redirect(url_for("main.listar_escolas"))

    return render_template("escola_form.html", form=form, titulo="Editar escola")


@bp.route("/escolas/<int:escola_id>/excluir", methods=["POST"])
@login_required
def excluir_escola(escola_id):
    escola = Escola.query.get_or_404(escola_id)

    if escola.ativos:
        flash(
            f"Não é possível excluir '{escola.nome}': existem {len(escola.ativos)} ativos vinculados a esta escola.",
            "erro",
        )
        return redirect(url_for("main.listar_escolas"))

    nome = escola.nome
    db.session.delete(escola)
    db.session.commit()
    flash(f"Escola '{nome}' excluída.", "sucesso")
    return redirect(url_for("main.listar_escolas"))


# ============== Categorias ==============

@bp.route("/categorias")
@login_required
def listar_categorias():
    categorias = Categoria.query.order_by(Categoria.nome).all()
    return render_template("categorias_lista.html", categorias=categorias)


@bp.route("/categorias/nova", methods=["GET", "POST"])
@login_required
def nova_categoria():
    form = CategoriaForm()

    if form.validate_on_submit():
        nome = form.nome.data.strip()

        if Categoria.query.filter_by(nome=nome).first():
            flash(f"Já existe uma categoria com o nome '{nome}'.", "erro")
            return render_template("categoria_form.html", form=form, titulo="Nova categoria")

        categoria = Categoria(nome=nome)
        db.session.add(categoria)
        db.session.commit()
        flash(f"Categoria '{nome}' cadastrada com sucesso.", "sucesso")
        return redirect(url_for("main.listar_categorias"))

    return render_template("categoria_form.html", form=form, titulo="Nova categoria")


@bp.route("/categorias/<int:categoria_id>/editar", methods=["GET", "POST"])
@login_required
def editar_categoria(categoria_id):
    categoria = Categoria.query.get_or_404(categoria_id)
    form = CategoriaForm(obj=categoria)

    if form.validate_on_submit():
        novo_nome = form.nome.data.strip()

        if novo_nome != categoria.nome:
            existe = Categoria.query.filter_by(nome=novo_nome).first()
            if existe:
                flash(f"Já existe outra categoria com o nome '{novo_nome}'.", "erro")
                return render_template("categoria_form.html", form=form, titulo="Editar categoria")

        categoria.nome = novo_nome
        db.session.commit()
        flash(f"Categoria '{categoria.nome}' atualizada.", "sucesso")
        return redirect(url_for("main.listar_categorias"))

    return render_template("categoria_form.html", form=form, titulo="Editar categoria")


@bp.route("/categorias/<int:categoria_id>/excluir", methods=["POST"])
@login_required
def excluir_categoria(categoria_id):
    categoria = Categoria.query.get_or_404(categoria_id)

    if categoria.ativos:
        flash(
            f"Não é possível excluir '{categoria.nome}': existem {len(categoria.ativos)} ativos vinculados a esta categoria.",
            "erro",
        )
        return redirect(url_for("main.listar_categorias"))

    nome = categoria.nome
    db.session.delete(categoria)
    db.session.commit()
    flash(f"Categoria '{nome}' excluída.", "sucesso")
    return redirect(url_for("main.listar_categorias"))
