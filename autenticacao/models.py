from django.db import models

class Usuario(models.Model):
    nome = models.CharField(max_length=150)
    email = models.EmailField(unique=True)
    celular = models.CharField(max_length=20, blank=True, null=True)
    senha_hash = models.CharField(max_length=255)
    data_nascimento = models.DateField(blank=True, null=True)
    aceite_termos = models.BooleanField(default=False)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'usuarios'

    def __str__(self):
        return self.nome


class Post(models.Model):
    autor = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='posts')
    conteudo = models.TextField()
    imagem_url = models.URLField(blank=True, null=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'posts'
        ordering = ['-criado_em']

    def __str__(self):
        return f"{self.autor.nome}: {self.conteudo[:30]}"