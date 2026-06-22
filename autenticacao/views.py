from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .models import Usuario
import bcrypt

@api_view(['POST'])
def cadastrar(request):
    dados = request.data

    nome = dados.get('nome')
    email = dados.get('email')
    celular = dados.get('celular')
    senha = dados.get('senha')
    data_nascimento = dados.get('data_nascimento')
    aceite_termos = dados.get('aceite_termos')

    if not all([nome, email, senha, aceite_termos]):
        return Response({'sucesso': False, 'mensagem': 'Preencha todos os campos obrigatórios'}, status=status.HTTP_400_BAD_REQUEST)

    if Usuario.objects.filter(email=email).exists():
        return Response({'sucesso': False, 'mensagem': 'Email já cadastrado'}, status=status.HTTP_409_CONFLICT)

    senha_hash = bcrypt.hashpw(senha.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

    usuario = Usuario.objects.create(
        nome=nome,
        email=email,
        celular=celular,
        senha_hash=senha_hash,
        data_nascimento=data_nascimento if data_nascimento else None,
        aceite_termos=aceite_termos,
    )

    return Response({'sucesso': True, 'mensagem': 'Cadastro realizado com sucesso'}, status=status.HTTP_201_CREATED)


@api_view(['POST'])
def login(request):
    dados = request.data

    email = dados.get('email')
    senha = dados.get('senha')

    if not all([email, senha]):
        return Response({'sucesso': False, 'mensagem': 'Preencha todos os campos'}, status=status.HTTP_400_BAD_REQUEST)

    try:
        usuario = Usuario.objects.get(email=email)
    except Usuario.DoesNotExist:
        return Response({'sucesso': False, 'mensagem': 'Email ou senha inválidos'}, status=status.HTTP_401_UNAUTHORIZED)

    senha_correta = bcrypt.checkpw(senha.encode('utf-8'), usuario.senha_hash.encode('utf-8'))
    if not senha_correta:
        return Response({'sucesso': False, 'mensagem': 'Email ou senha inválidos'}, status=status.HTTP_401_UNAUTHORIZED)

    dados_usuario = {
        'id': usuario.id,
        'nome': usuario.nome,
        'email': usuario.email,
        'celular': usuario.celular,
        'data_nascimento': str(usuario.data_nascimento) if usuario.data_nascimento else None,
    }

    return Response({'sucesso': True, 'usuario': dados_usuario}, status=status.HTTP_200_OK)

from .models import Post

@api_view(['GET'])
def listar_posts_usuario(request, usuario_id):
    try:
        usuario = Usuario.objects.get(id=usuario_id)
    except Usuario.DoesNotExist:
        return Response({'sucesso': False, 'mensagem': 'Usuário não encontrado'}, status=status.HTTP_404_NOT_FOUND)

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
        'nome': usuario.nome,
        'email': usuario.email,
        'celular': usuario.celular,
        'data_nascimento': str(usuario.data_nascimento) if usuario.data_nascimento else None,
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
        return Response({'sucesso': False, 'mensagem': 'Preencha todos os campos obrigatórios'}, status=status.HTTP_400_BAD_REQUEST)

    try:
        usuario = Usuario.objects.get(id=usuario_id)
    except Usuario.DoesNotExist:
        return Response({'sucesso': False, 'mensagem': 'Usuário não encontrado'}, status=status.HTTP_404_NOT_FOUND)

    post = Post.objects.create(
        autor=usuario,
        conteudo=conteudo,
        imagem_url=imagem_url if imagem_url else None,
    )

    return Response({'sucesso': True, 'mensagem': 'Post criado com sucesso', 'post_id': post.id}, status=status.HTTP_201_CREATED)