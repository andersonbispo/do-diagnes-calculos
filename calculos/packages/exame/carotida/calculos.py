from datetime import date, datetime
from decimal import Decimal, ROUND_HALF_UP


def _parse(value):
    """Converte string/float/int para Decimal, retorna None se inválido."""
    if value is None or value == '' or value == 'None':
        return None
    try:
        s = str(value).replace(',', '.')
        return Decimal(s)
    except Exception:
        return None


def _fmt(value, decimal_places=2):
    """Formata Decimal para string com casas decimais fixas e vírgula como separador."""
    if value is None:
        return None
    quantize_str = '0.' + '0' * decimal_places if decimal_places > 0 else '0'
    return str(value.quantize(Decimal(quantize_str), rounding=ROUND_HALF_UP)).replace('.', ',')


def _ir(vps, vpd):
    """Índice de Resistência = (VPS - VPD) / VPS"""
    vps = _parse(vps)
    vpd = _parse(vpd)
    if vps is None or vpd is None:
        return None
    if vps == Decimal('0'):
        return Decimal('0')
    return (vps - vpd) / vps


def _razao(vps_aci, vps_acc):
    """Razão VPS ACI / VPS ACC"""
    vps_aci = _parse(vps_aci)
    vps_acc = _parse(vps_acc)
    if vps_aci is None or vps_acc is None:
        return None
    if vps_aci == Decimal('0') and vps_acc == Decimal('0'):
        return Decimal('0')
    if vps_acc is None or vps_acc == Decimal('0'):
        return None
    return vps_aci / vps_acc


def _superficie_corporal(altura, peso):
    """Fórmula de Mosteller: sqrt(peso * altura / 3600)"""
    import math
    altura = _parse(altura)
    peso = _parse(peso)
    if altura is None or peso is None:
        return None
    if altura <= 0 or peso <= 0:
        return None
    return Decimal(str(math.sqrt(float(peso) * float(altura) / 3600)))


def _imc(altura, peso):
    """IMC = peso / (altura/100)^2"""
    altura = _parse(altura)
    peso = _parse(peso)
    if altura is None or peso is None:
        return None
    if altura <= 0:
        return None
    altura_m = altura / Decimal('100')
    return peso / (altura_m * altura_m)


def _idade(data_nascimento_str, data_exame_str=None):
    """Calcula idade em anos a partir de string dd/mm/yyyy."""
    if not data_nascimento_str:
        return None
    try:
        nascimento = datetime.strptime(str(data_nascimento_str).strip(), '%d/%m/%Y').date()
        referencia = date.today()
        if data_exame_str:
            try:
                referencia = datetime.strptime(str(data_exame_str).strip(), '%d/%m/%Y').date()
            except Exception:
                pass
        anos = referencia.year - nascimento.year
        if (referencia.month, referencia.day) < (nascimento.month, nascimento.day):
            anos -= 1
        return Decimal(str(anos))
    except Exception:
        return None


def _grau_imc(imc, sexo):
    """Classifica IMC: normal se < 30, obeso/obesa se >= 30."""
    if imc is None:
        return None
    if imc >= Decimal('30'):
        return 'obesa' if str(sexo).upper() == 'F' else 'obeso'
    return 'normal'


class Carotida:

    REFERENCIA_IMC = '< 30'

    def __init__(self, args):
        self.args = args

    def montar(self):
        a = self.args

        resultado = {}

        # --- Biometria ---
        idade = _idade(a.get('paciente_data_nascimento'), a.get('data'))
        if idade is not None:
            resultado['idade'] = _fmt(idade, 0)

        sc = _superficie_corporal(a.get('altura'), a.get('peso'))
        if sc is not None:
            resultado['superficie_corporal'] = _fmt(sc, 2)

        imc = _imc(a.get('altura'), a.get('peso'))
        if imc is not None:
            grau = _grau_imc(imc, a.get('paciente_sexo', ''))
            resultado['indice_massa_corporea'] = [_fmt(imc, 1), grau, None, self.REFERENCIA_IMC]

        # --- Índices de Resistência ---
        segmentos = [
            ('acc', 'direita'), ('acc', 'esquerda'),
            ('aci', 'direita'), ('aci', 'esquerda'),
            ('ace', 'direita'), ('ace', 'esquerda'),
            ('ave', 'direita'), ('ave', 'esquerda'),
        ]
        for arteria, lado in segmentos:
            vps = a.get(f'{arteria}_vps_{lado}')
            vpd = a.get(f'{arteria}_vpd_{lado}')
            ir = _ir(vps, vpd)
            if ir is not None:
                resultado[f'ir_{arteria}_{lado}'] = [_fmt(ir, 2), None, None, None]

        # --- Razões ACI/ACC ---
        for lado in ('direita', 'esquerda'):
            vps_aci = a.get(f'aci_vps_{lado}')
            vps_acc = a.get(f'acc_vps_{lado}')
            razao = _razao(vps_aci, vps_acc)
            if razao is not None:
                resultado[f'razao_aci_acc_{lado}'] = [_fmt(razao, 2), None, None, None]

        return resultado
