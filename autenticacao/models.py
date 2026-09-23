from django.db import models

class Usuario(models.Model):
    nome_usuario = models.CharField(max_length=30, unique=True)
    email = models.EmailField(unique=True, blank=True, null=True)
    telefone = models.CharField(max_length=20, blank=True, null=True)
    data_nascimento = models.DateField()
    senha_hash = models.CharField(max_length=255)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'usuarios'

    def __str__(self):
        return self.nome_usuario


class Post(models.Model):
    autor = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='posts')
    conteudo = models.TextField()
    imagem_url = models.URLField(blank=True, null=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'posts'
        ordering = ['-criado_em']

    def __str__(self):
        return f"{self.autor.nome_usuario}: {self.conteudo[:30]}"