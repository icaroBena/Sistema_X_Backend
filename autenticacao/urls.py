from django.urls import path
from . import views

urlpatterns = [
    path('cadastro/', views.cadastrar, name='cadastrar'),
    path('login/', views.login, name='login'),
    path('usuario/<int:usuario_id>/posts/', views.listar_posts_usuario, name='listar_posts_usuario'),
    path('posts/', views.criar_post, name='criar_post'),
]