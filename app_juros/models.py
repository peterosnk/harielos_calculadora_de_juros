from django.db import models
from django.contrib.auth.models import User

class Usuario(models.Model):
    id_usuario = models.AutoField(primary_key=True)
    nome_usuario = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    senha = models.CharField(max_length=100)
    
    def __str__(self):
        return self.nome_usuario
    
class Historico(models.Model):
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    valor_inicial = models.DecimalField(max_digits=20, decimal_places=2)
    valor_mensal = models.DecimalField(max_digits=20, decimal_places=2)
    taxa = models.FloatField()
    periodo = models.IntegerField()
    tipo_periodo = models.CharField(max_length=10)
    tipo_taxa = models.CharField(max_length=10)
    valor_final = models.DecimalField(max_digits=20, decimal_places=2)
    data = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Histórico de {self.usuario.username} - {self.data.strftime('%Y-%m-%d %H:%M:%S')}"
