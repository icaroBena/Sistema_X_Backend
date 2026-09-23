from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .models import Usuario, Post
from datetime import date
import bcrypt


def calcular_idade(data_nascimento):
    hoje = date.today()
    idade = hoje.year - data_nascimento.year
    if (hoje.month, hoje.day) < (data_nascimento.month, data_nascimento.day):
        idade -= 1
    return idade


@api_view(['POST'])
def cadastrar(request):
    dados = request.data

    nome_usuario = dados.get('nome_usuario', '').strip()
    email = dados.get('email', '').strip() or None
    telefone = dados.get('telefone', '').strip() or None
    senha = dados.get('senha', '')
    data_nascimento_str = dados.get('data_nascimento', '')

    # Campos obrigatórios
    if not nome_usuario:
        return Response({'sucesso': False, 'mensagem': 'Nome de usuário é obrigatório.'}, status=status.HTTP_400_BAD_REQUEST)

    if not data_nascimento_str:
        return Response({'sucesso': False, 'mensagem': 'Data de nascimento é obrigatória.'}, status=status.HTTP_400_BAD_REQUEST)

    if not senha:
        return Response({'sucesso': False, 'mensagem': 'Senha é obrigatória.'}, status=status.HTTP_400_BAD_REQUEST)

    # Nome de usuário: máximo 30 caracteres
    if len(nome_usuario) > 30:
        return Response({'sucesso': False, 'mensagem': 'Nome de usuário deve ter no máximo 30 caracteres.'}, status=status.HTTP_400_BAD_REQUEST)

    # Email ou telefone obrigatório
    if not email and not telefone:
        return Response({'sucesso': False, 'mensagem': 'Informe um e-mail ou telefone válido.'}, status=status.HTTP_400_BAD_REQUEST)

    # Senha mínimo 8 caracteres
    if len(senha) < 8:
        return Response({'sucesso': False, 'mensagem': 'Senha deve possuir no mínimo 8 caracteres.'}, status=status.HTTP_400_BAD_REQUEST)

    # Data de nascimento
    try:
        from datetime import datetime
        data_nascimento = datetime.strptime(data_nascimento_str, '%Y-%m-%d').date()
    except ValueError:
        return Response({'sucesso': False, 'mensagem': 'Data de nascimento inválida.'}, status=status.HTTP_400_BAD_REQUEST)

    # Idade mínima 18 anos
    if calcular_idade(data_nascimento) < 18:
        return Response({'sucesso': False, 'mensagem': 'Usuário deve possuir 18 anos ou mais.'}, status=status.HTTP_400_BAD_REQUEST)

    # Nome de usuário único
    if Usuario.objects.filter(nome_usuario=nome_usuario).exists():
        return Response({'sucesso': False, 'mensagem': 'Nome de usuário já está em uso.'}, status=status.HTTP_409_CONFLICT)

    # Email único
    if email and Usuario.objects.filter(email=email).exists():
        return Response({'sucesso': False, 'mensagem': 'E-mail já cadastrado.'}, status=status.HTTP_409_CONFLICT)

    senha_hash = bcrypt.hashpw(senha.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

    Usuario.objects.create(
        nome_usuario=nome_usuario,
        email=email,
        telefone=telefone,
        data_nascimento=data_nascimento,
        senha_hash=senha_hash,
    )

    return Response({'sucesso': True, 'mensagem': 'Cadastro realizado com sucesso.'}, status=status.HTTP_201_CREATED)


@api_view(['POST'])
def login(request):
    dados = request.data

    identificador = dados.get('identificador', '').strip()
    senha = dados.get('senha', '')

    if not all([identificador, senha]):
        return Response({'sucesso': False, 'mensagem': 'Preencha todos os campos.'}, status=status.HTTP_400_BAD_REQUEST)

    # Busca por email ou nome de usuário
    usuario = Usuario.objects.filter(email=identificador).first() or \
              Usuario.objects.filter(nome_usuario=identificador).first()

    if not usuario:
        return Response({'sucesso': False, 'mensagem': 'Usuário ou senha inválidos.'}, status=status.HTTP_401_UNAUTHORIZED)

    senha_correta = bcrypt.checkpw(senha.encode('utf-8'), usuario.senha_hash.encode('utf-8'))
    if not senha_correta:
        return Response({'sucesso': False, 'mensagem': 'Usuário ou senha inválidos.'}, status=status.HTTP_401_UNAUTHORIZED)

    dados_usuario = {
        'id': usuario.id,
        'nome_usuario': usuario.nome_usuario,
        'email': usuario.email,
        'telefone': usuario.telefone,
        'data_nascimento': str(usuario.data_nascimento),
    }

    return Response({'sucesso': True, 'usuario': dados_usuario}, status=status.HTTP_200_OK)


@api_view(['GET'])
def listar_posts_usuario(request, usuario_id):
    try:
        usuario = Usuario.objects.get(id=usuario_id)
    except Usuario.DoesNotExist:
        return Response({'sucesso': False, 'mensagem': 'Usuário não encontrado.'}, status=status.HTTP_404_NOT_FOUND)

    posts = Post.objects.filter(autor=usuario)

    posts_lista = [
        {
            'id': post.id,
            'conteudo': post.conteudo,
            'imagem_url': post.imagem_url,
            'criado_em': post.criado_em.strftime('%d/%m/%Y %H:%M'),
        }
        for post in posts
    ]

    dados_usuario = {
        'id': usuario.id,
        'nome_usuario': usuario.nome_usuario,
        'email': usuario.email,
        'telefone': usuario.telefone,
        'data_nascimento': str(usuario.data_nascimento),
        'total_posts': posts.count(),
    }

    return Response({'sucesso': True, 'usuario': dados_usuario, 'posts': posts_lista}, status=status.HTTP_200_OK)


@api_view(['POST'])
def criar_post(request):
    dados = request.data

    usuario_id = dados.get('usuario_id')
    conteudo = dados.get('conteudo')
    imagem_url = dados.get('imagem_url')

    if not all([usuario_id, conteudo]):
        return Response({'sucesso': False, 'mensagem': 'Preencha todos os campos obrigatórios.'}, status=status.HTTP_400_BAD_REQUEST)

    try:
        usuario = Usuario.objects.get(id=usuario_id)
    except Usuario.DoesNotExist:
        return Response({'sucesso': False, 'mensagem': 'Usuário não encontrado.'}, status=status.HTTP_404_NOT_FOUND)

    post = Post.objects.create(
        autor=usuario,
        conteudo=conteudo,
        imagem_url=imagem_url if imagem_url else None,
    )

    return Response({'sucesso': True, 'mensagem': 'Post criado com sucesso.', 'post_id': post.id}, status=status.HTTP_201_CREATED)

@api_view(['PUT'])
def editar_usuario(request, usuario_id):
    try:
        usuario = Usuario.objects.get(id=usuario_id)
    except Usuario.DoesNotExist:
        return Response({'sucesso': False, 'mensagem': 'Usuário não encontrado.'}, status=status.HTTP_404_NOT_FOUND)

    dados = request.data

    nome_usuario = dados.get('nome_usuario', '').strip()
    email = dados.get('email', '').strip() or None
    telefone = dados.get('telefone', '').strip() or None
    senha_atual = dados.get('senha_atual', '')
    nova_senha = dados.get('nova_senha', '')

    # Valida senha atual
    if not bcrypt.checkpw(senha_atual.encode('utf-8'), usuario.senha_hash.encode('utf-8')):
        return Response({'sucesso': False, 'mensagem': 'Senha atual incorreta.'}, status=status.HTTP_401_UNAUTHORIZED)

    # Valida nome de usuário
    if nome_usuario and len(nome_usuario) > 30:
        return Response({'sucesso': False, 'mensagem': 'Nome de usuário deve ter no máximo 30 caracteres.'}, status=status.HTTP_400_BAD_REQUEST)

    if nome_usuario and nome_usuario != usuario.nome_usuario:
        if Usuario.objects.filter(nome_usuario=nome_usuario).exists():
            return Response({'sucesso': False, 'mensagem': 'Nome de usuário já está em uso.'}, status=status.HTTP_409_CONFLICT)
        usuario.nome_usuario = nome_usuario

    # Valida email
    if not email and not telefone:
        return Response({'sucesso': False, 'mensagem': 'Informe um e-mail ou telefone válido.'}, status=status.HTTP_400_BAD_REQUEST)

    if email and email != usuario.email:
        if Usuario.objects.filter(email=email).exists():
            return Response({'sucesso': False, 'mensagem': 'E-mail já cadastrado.'}, status=status.HTTP_409_CONFLICT)
        usuario.email = email

    if telefone:
        usuario.telefone = telefone

    # Nova senha
    if nova_senha:
        if len(nova_senha) < 8:
            return Response({'sucesso': False, 'mensagem': 'Nova senha deve ter no mínimo 8 caracteres.'}, status=status.HTTP_400_BAD_REQUEST)
        usuario.senha_hash = bcrypt.hashpw(nova_senha.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

    usuario.save()

    dados_usuario = {
        'id': usuario.id,
        'nome_usuario': usuario.nome_usuario,
        'email': usuario.email,
        'telefone': usuario.telefone,
        'data_nascimento': str(usuario.data_nascimento),
    }

    return Response({'sucesso': True, 'mensagem': 'Dados atualizados com sucesso.', 'usuario': dados_usuario}, status=status.HTTP_200_OK)


@api_view(['DELETE'])
def excluir_usuario(request, usuario_id):
    try:
        usuario = Usuario.objects.get(id=usuario_id)
    except Usuario.DoesNotExist:
        return Response({'sucesso': False, 'mensagem': 'Usuário não encontrado.'}, status=status.HTTP_404_NOT_FOUND)

    dados = request.data
    senha = dados.get('senha', '')

    if not bcrypt.checkpw(senha.encode('utf-8'), usuario.senha_hash.encode('utf-8')):
        return Response({'sucesso': False, 'mensagem': 'Senha incorreta.'}, status=status.HTTP_401_UNAUTHORIZED)

    usuario.delete()

    return Response({'sucesso': True, 'mensagem': 'Conta excluída com sucesso.'}, status=status.HTTP_200_OK)