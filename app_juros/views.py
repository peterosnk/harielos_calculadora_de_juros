from .models import Historico
from django.contrib import messages
from django.contrib.auth.models import User
from django.shortcuts import redirect, render
from django.utils.formats import number_format
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login as auth_login

#parte do login
def login(request):
    if request.method == 'GET':
        return render(request,'usuarios/login.html')
    else:
        nome_usuario = request.POST.get('nome_usuario')
        senha = request.POST.get('senha')

        user = authenticate(request, username=nome_usuario, password=senha)

        if user:
            auth_login(request, user)
            return redirect('home')
        else:
            messages.error(request, 'Usuário ou senha inválidos.')
            return render(request, 'usuarios/login.html')

#parte do cadastro
def registro(request):
    if request.method == 'GET':
        return render(request,'usuarios/registro.html')
    
    else:
        nome_usuario = request.POST.get('nome_usuario')
        email = request.POST.get('email')
        senha = request.POST.get('senha')
        confirmar_senha = request.POST.get('confirmar_senha')

        if senha != confirmar_senha:
            messages.error(request, 'As senhas não coincidem.')
            return render(request, 'usuarios/registro.html')

        # Verificar se o nome de usuário já existe
        user = User.objects.filter(username=nome_usuario).first()

        if user:
            messages.warning(request, "Usuário já existe.")
            return render(request, 'usuarios/registro.html')

        user = User.objects.create_user(username=nome_usuario, email=email)
        user.set_password(senha)
        user.save()

        return redirect('home')
    
#calculo de juros do dianbo!!!!!!!!!!!!
@login_required
def juros_compostos(request):
    tabela = []
    valor_final = None
    periodo_calculo = 0
    juros_acumulados = None
    periodo_digitado = None
    valor_inicial = valor_mensal = taxa = tipo_periodo = tipo_taxa = None

    #se for GET (inclusive ao clicar em "recalcular") pega os dados da URL
    if request.method == 'GET' and any([
        request.GET.get('valor_inicial'),
        request.GET.get('valor_mensal'),
        request.GET.get('taxa'),
        request.GET.get('periodo')
    ]):
        try:
            valor_inicial = float(request.GET.get('valor_inicial', 0))
        except (TypeError, ValueError):
            valor_inicial = 0
        try:
            valor_mensal = float(request.GET.get('valor_mensal', 0))
        except (TypeError, ValueError):
            valor_mensal = 0
        taxa_input = request.GET.get('taxa', '0').replace(',', '.')
        try:
            taxa = float(taxa_input) / 100
        except (TypeError, ValueError):
            taxa = 0
        try:
            periodo_digitado = int(request.GET.get('periodo', 0))
        except (TypeError, ValueError):
            periodo_digitado = 0
        tipo_periodo = request.GET.get('tipo_periodo', 'meses')
        tipo_taxa = request.GET.get('tipo_taxa', 'mensal')

        periodo_calculo = periodo_digitado
        if tipo_periodo == 'anos':
            periodo_calculo *= 12
        if tipo_taxa == 'anual':
            taxa = (1 + taxa) ** (1/12) - 1

        if taxa > 0:
            montante = valor_inicial * (1 + taxa) ** periodo_calculo
            montante += valor_mensal * (((1 + taxa) ** periodo_calculo - 1) / taxa)
        else:
            montante = valor_inicial + (valor_mensal * periodo_calculo)

        valor_final = round(montante, 2)
        total = valor_inicial + (valor_mensal * periodo_calculo)
        juros_acumulados = round(valor_final - total, 2)

    #se for POST pega os dados do formulário e salva no histórico
    elif request.method == 'POST':
        try:
            valor_inicial = float(request.POST.get('valor_inicial', 0))
        except (TypeError, ValueError):
            valor_inicial = 0
        try:
            valor_mensal = float(request.POST.get('valor_mensal', 0))
        except (TypeError, ValueError):
            valor_mensal = 0
        taxa_input = request.POST.get('taxa', '0').replace(',', '.')
        try:
            taxa = float(taxa_input) / 100
        except (TypeError, ValueError):
            taxa = 0
        try:
            periodo_digitado = int(request.POST.get('periodo', 0))
        except (TypeError, ValueError):
            periodo_digitado = 0
        tipo_periodo = request.POST.get('tipo_periodo', 'meses')
        tipo_taxa = request.POST.get('tipo_taxa', 'mensal')

        periodo_calculo = periodo_digitado
        if tipo_periodo == 'anos':
            periodo_calculo *= 12
        if tipo_taxa == 'anual':
            taxa = (1 + taxa) ** (1/12) - 1

        if taxa > 0:
            montante = valor_inicial * (1 + taxa) ** periodo_calculo
            montante += valor_mensal * (((1 + taxa) ** periodo_calculo - 1) / taxa)
        else:
            montante = valor_inicial + (valor_mensal * periodo_calculo)

        valor_final = round(montante, 2)
        total = valor_inicial + (valor_mensal * periodo_calculo)
        juros_acumulados = round(valor_final - total, 2)

        #salvar os dados no historico incluindo valor_final
        Historico.objects.create(
            usuario=request.user,
            valor_inicial=valor_inicial,
            valor_mensal=valor_mensal,
            taxa=float(taxa_input),
            periodo=periodo_digitado,
            tipo_periodo=tipo_periodo,
            tipo_taxa=tipo_taxa,
            valor_final=valor_final
        )
    else:
        valor_inicial = valor_mensal = taxa = periodo_digitado = tipo_periodo = tipo_taxa = None

    historico = Historico.objects.filter(
        usuario=request.user
    ).order_by('-data')[:5]

    #pra corrigir valores para input type=number
    def format_number(val):
        if val is None:
            return ''
        try:
            return str(float(val)).replace(',', '.')
        except Exception:
            return str(val)

    #proteção para evitar erros de execução
    if (
        periodo_calculo is not None and periodo_calculo > 0 and
        valor_inicial is not None and valor_mensal is not None and
        taxa is not None and isinstance(periodo_calculo, int) and isinstance(valor_inicial, (int, float)) and isinstance(valor_mensal, (int, float)) and isinstance(taxa, (int, float))
    ):
        total_acumulado = valor_inicial
        total_investido = valor_inicial
        total_juros = 0

        #mês 0
        juros_mes = total_acumulado * taxa
        total_juros += juros_mes
        total_acumulado += juros_mes

        tabela.append({
            'mes': 0,
            'juros_mes': round(juros_mes, 2),
            'total_investido': round(total_investido, 2),
            'total_juros': round(total_juros, 2),
            'total_acumulado': round(total_acumulado, 2)
        })

        #restante dos meses
        for mes in range(1, periodo_calculo):

            total_acumulado += valor_mensal
            total_investido += valor_mensal

            juros_mes = total_acumulado * taxa
            total_juros += juros_mes
            total_acumulado += juros_mes

            tabela.append({
                'mes': mes,
                'juros_mes': round(juros_mes, 2),
                'total_investido': round(total_investido, 2),
                'total_juros': round(total_juros, 2),
                'total_acumulado': round(total_acumulado, 2)
            })


    return render(request, 'usuarios/home.html', {
        'valor_final': number_format(valor_final, decimal_pos=2, use_l10n=True) if valor_final is not None else None,
        'juros_acumulados': number_format(juros_acumulados, decimal_pos=2, use_l10n=True) if juros_acumulados is not None else None,
        'historico': historico,
        'valor_inicial': format_number(valor_inicial),
        'valor_mensal': format_number(valor_mensal),
        'taxa': format_number(float(taxa_input) if 'taxa_input' in locals() else taxa),
        'periodo': periodo_digitado,
        'tipo_periodo': tipo_periodo,
        'tipo_taxa': tipo_taxa,
        'tabela': tabela,
        'meses': [item['mes'] for item in tabela],
        'investido': [item['total_investido'] for item in tabela],
        'juros_total': [item['total_juros'] for item in tabela]
    })