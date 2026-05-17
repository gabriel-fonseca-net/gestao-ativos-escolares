from app import create_app, db
from app.models import Escola, Categoria, Ativo, Usuario

app = create_app()

with app.app_context():
    if Ativo.query.first():
        print("Banco ja tem dados. Saindo.")
        exit()

    admin = Usuario(
        nome="Administrador",
        email="admin@cotia.sp.gov.br",
        ativo=True,
    )
    admin.set_senha("admin123")
    db.session.add(admin)

    escolas = [
        Escola(nome="EMEF Professor Jose da Silva"),
        Escola(nome="EMEI Tia Maria"),
        Escola(nome="Creche Sonho Feliz"),
        Escola(nome="Secretaria Municipal de Educacao"),
    ]
    db.session.add_all(escolas)

    categorias = [
        Categoria(nome="Notebook"),
        Categoria(nome="Desktop"),
        Categoria(nome="Lousa Digital"),
        Categoria(nome="Projetor"),
        Categoria(nome="Tablet"),
        Categoria(nome="Roteador"),
    ]
    db.session.add_all(categorias)

    db.session.commit()

    ativos = [
        Ativo(
            numero_patrimonio="PAT-00001",
            descricao="Notebook Dell Latitude 7420",
            marca="Dell",
            modelo="Latitude 7420",
            numero_serie="DL7420-A1B2C3",
            situacao="em_uso",
            localizacao="Sala 12",
            responsavel="Maria Santos",
            escola_id=escolas[0].id,
            categoria_id=categorias[0].id,
        ),
        Ativo(
            numero_patrimonio="PAT-00002",
            descricao="Lousa Digital Promethean 65",
            marca="Promethean",
            modelo="ActivPanel 65",
            situacao="em_uso",
            localizacao="Sala 8",
            responsavel="Joao Pereira",
            escola_id=escolas[0].id,
            categoria_id=categorias[2].id,
        ),
        Ativo(
            numero_patrimonio="PAT-00003",
            descricao="Projetor Epson PowerLite",
            marca="Epson",
            modelo="PowerLite X49",
            situacao="em_manutencao",
            localizacao="Almoxarifado",
            responsavel="Coordenacao",
            escola_id=escolas[1].id,
            categoria_id=categorias[3].id,
        ),
        Ativo(
            numero_patrimonio="PAT-00004",
            descricao="Desktop antigo Windows 10",
            marca="HP",
            modelo="ProDesk 400",
            situacao="inativo",
            localizacao="Deposito",
            observacoes="Sistema operacional desatualizado, sem suporte de seguranca",
            escola_id=escolas[3].id,
            categoria_id=categorias[1].id,
        ),
    ]
    db.session.add_all(ativos)
    db.session.commit()

    print(f"Inseridos: 1 usuario admin, {len(escolas)} escolas, {len(categorias)} categorias, {len(ativos)} ativos.")
    print("Login: admin@cotia.sp.gov.br")
    print("Senha: admin123")
