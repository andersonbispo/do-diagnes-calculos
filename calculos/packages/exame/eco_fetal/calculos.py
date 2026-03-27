import math
from datetime import date, timedelta, datetime
from decimal import Decimal, ROUND_HALF_UP


def _parse(value):
    """Convert string/float/int to Decimal; return None if invalid or zero."""
    if value is None or value == '' or str(value) == 'None':
        return None
    try:
        s = str(value).replace(',', '.')
        return Decimal(s)
    except Exception:
        return None


def _parse_int(value):
    if value is None or value == '' or str(value) == 'None':
        return None
    try:
        return int(str(value).replace(',', '.').split('.')[0])
    except Exception:
        return None


def _parse_date(value):
    """Parse DD/MM/YYYY date string."""
    if not value:
        return None
    try:
        return datetime.strptime(str(value).strip(), '%d/%m/%Y').date()
    except Exception:
        return None


def _number_format_br(value, decimal_pos=2):
    """Format Decimal with Brazilian locale (comma as decimal separator)."""
    if value is None:
        return ''
    quantize_str = '0.' + '0' * decimal_pos if decimal_pos > 0 else '0'
    formatted = str(Decimal(str(value)).quantize(Decimal(quantize_str), rounding=ROUND_HALF_UP))
    return formatted.replace('.', ',')


def _is_nan(value):
    try:
        return value.is_nan()
    except AttributeError:
        return False


# --- Embedded constants (from EcoFetalConstants) ---

# Fields using log-linear regression: z = (log(param/divisor) - (multiplier*log(ega) + intercept)) / rmse
FATORES_LOG = {
    'valva_mitral':            {'divisor': Decimal('10.0'), 'intercept': Decimal('-4.084'),  'multiplier': Decimal('1.173'), 'rmse': Decimal('0.1315')},
    've_menor':                {'divisor': Decimal('10.0'), 'intercept': Decimal('-4.292'),  'multiplier': Decimal('1.298'), 'rmse': Decimal('0.1560')},
    've_maior':                {'divisor': Decimal('10.0'), 'intercept': Decimal('-3.231'),  'multiplier': Decimal('1.193'), 'rmse': Decimal('0.1376')},
    'valva_aortica':           {'divisor': Decimal('10.0'), 'intercept': Decimal('-5.019'),  'multiplier': Decimal('1.263'), 'rmse': Decimal('0.1282')},
    'aorta_ascendente':        {'divisor': Decimal('10.0'), 'intercept': Decimal('-4.886'),  'multiplier': Decimal('1.261'), 'rmse': Decimal('0.1330')},
    'aorta_descendente':       {'divisor': Decimal('10.0'), 'intercept': Decimal('-5.365'),  'multiplier': Decimal('1.360'), 'rmse': Decimal('0.1216')},
    'valva_tricuspide':        {'divisor': Decimal('10.0'), 'intercept': Decimal('-4.766'),  'multiplier': Decimal('1.395'), 'rmse': Decimal('0.1394')},
    'vd_menor':                {'divisor': Decimal('10.0'), 'intercept': Decimal('-4.455'),  'multiplier': Decimal('1.363'), 'rmse': Decimal('0.1442')},
    'vd_maior':                {'divisor': Decimal('10.0'), 'intercept': Decimal('-3.566'),  'multiplier': Decimal('1.277'), 'rmse': Decimal('0.1658')},
    'valva_pulmonar':          {'divisor': Decimal('10.0'), 'intercept': Decimal('-5.114'),  'multiplier': Decimal('1.352'), 'rmse': Decimal('0.1208')},
    'tronco_pulmonar':         {'divisor': Decimal('10.0'), 'intercept': Decimal('-5.025'),  'multiplier': Decimal('1.347'), 'rmse': Decimal('0.1570')},
    'arteria_pulmonar_esquerda': {'divisor': Decimal('10.0'), 'intercept': Decimal('-5.390'), 'multiplier': Decimal('1.231'), 'rmse': Decimal('0.1966')},
    'arteria_pulmonar_direita':  {'divisor': Decimal('10.0'), 'intercept': Decimal('-5.307'), 'multiplier': Decimal('1.230'), 'rmse': Decimal('0.1802')},
    'istmos':                  {'divisor': Decimal('1.0'),  'intercept': Decimal('-2.822'),  'multiplier': Decimal('1.224'), 'rmse': Decimal('0.164')},
    'ducto':                   {'divisor': Decimal('1.0'),  'intercept': Decimal('-3.359'),  'multiplier': Decimal('1.396'), 'rmse': Decimal('0.176')},
    'istmos_sagital':          {'divisor': Decimal('1.0'),  'intercept': Decimal('-2.489'),  'multiplier': Decimal('1.109'), 'rmse': Decimal('0.182')},
}

# Fields using polynomial regression: z = (param - predicted) / stddev
# predicted = a*ega^3 + b*ega^2 + c*ega + d  (a,b optional)
# stddev = e*ega + f
FATORES_POLY = {
    'velocidade_aortica':  {'b': Decimal('-0.000365'), 'c': Decimal('0.0457'),  'd': Decimal('-0.0413'), 'e': Decimal('0.00403'), 'f': Decimal('0.0189')},
    'velocidade_pulmonar': {'a': Decimal('-0.000027'), 'b': Decimal('0.00244'), 'c': Decimal('-0.0523'), 'd': Decimal('0.904'),   'e': Decimal('0.00260'), 'f': Decimal('0.0379')},
    'fracao_encurtamento': {'c': Decimal('-0.00902'),  'd': Decimal('34.3'),    'e': Decimal('-0.116'),  'f': Decimal('8.079')},
}

# Velocity fields: input is in cm/s, must be /100 for calculation (→ m/s)
VELOCITY_FIELDS = {'velocidade_aortica', 'velocidade_pulmonar'}

# List-based reference fields: reference is a list, grau is 'alterado' or 'normal'
LIST_REFERENCIAS = {
    'triv':               ['< 50'],
    'frequencia_cardiaca': [120, 180],
    'pr_mecanico':        [90, 150],
    'pico_sistolico':     ['< 150'],
    'pico_diastolico':    ['< 35'],
}

# relacao_ea: dict keyed by max EGA weeks
RELACAO_EA_REFERENCIAS = {12: '< 0,5', 24: '< 0,7', 45: '< 0,8'}

ZSCORE_LIMITES = {'normal': (-2, 2), 'discreto': (-3, 3), 'moderado': (-4, 4)}


# --- Z-score engine ---

class FetalZScore:
    SEMANAS_GESTACAO = 40
    DIAS_NA_SEMANA = 7

    def __init__(self, semanas=None, dias=None, femur=None, data=None):
        if data is None:
            data = date.today()

        if not semanas and not dias and femur and not _is_nan(femur):
            self.ega = self._calcula_ega_por_femur(femur)
            if self.ega:
                frac, intpart = math.modf(float(self.ega))
                semanas = int(intpart)
                dias = round(frac * 7)
        else:
            self.ega = self._calcula_ega(semanas, dias)

        self.semanas = semanas
        self.dias = dias

        self.lmp = self._calcula_lmp(semanas, dias, data)
        self.edd = self._calcula_edd(semanas, dias, data)

    def _calcula_ega(self, semanas, dias):
        if semanas is not None and dias is not None and dias != '':
            return semanas + round(dias / 7, 1)
        return None

    def _calcula_ega_por_femur(self, femur):
        if not femur:
            return None
        try:
            fl = float(femur)
            return round(math.exp(0.034375 * fl - 0.0037254 * fl * math.log(fl) + 2.306), 1)
        except Exception:
            return None

    def _calcula_lmp(self, semanas, dias, data):
        if semanas is not None and dias is not None and dias != '':
            total_dias = semanas * self.DIAS_NA_SEMANA + dias
            return data - timedelta(days=total_dias)
        return None

    def _calcula_edd(self, semanas, dias, data):
        if semanas is not None and dias is not None and dias != '':
            tempo_restante = self.SEMANAS_GESTACAO - semanas
            dias_restante = 0
            if dias > 0:
                tempo_restante -= 1
                dias_restante = self.DIAS_NA_SEMANA - dias
            dias_restante = tempo_restante * self.DIAS_NA_SEMANA + dias_restante
            return data + timedelta(days=dias_restante)
        return None

    def _medida_prevista(self, fatores):
        if not self.ega:
            return None
        ega = Decimal(str(self.ega))
        medida = fatores['c'] * ega + fatores['d']
        if 'b' in fatores:
            medida = fatores['b'] * (ega ** 2) + medida
        if 'a' in fatores:
            medida = fatores['a'] * (ega ** 3) + medida
        return medida

    def _desvio_padrao(self, fatores):
        if not self.ega:
            return None
        ega = Decimal(str(self.ega))
        return fatores['e'] * ega + fatores['f']

    def calcular_log(self, fatores, parametro):
        """Z-score for log-linear regression fields (valves, vessels)."""
        if not self.ega or not parametro or parametro == Decimal('0'):
            return None
        try:
            predicted = fatores['multiplier'] * Decimal(str(math.log(float(self.ega)))) + fatores['intercept']
            zscore = (Decimal(str(math.log(float(parametro / fatores['divisor'])))) - predicted) / fatores['rmse']
            return round(zscore, 2)
        except (ValueError, Exception):
            return None

    def calcular_poly(self, fatores, parametro):
        """Z-score for polynomial regression fields (velocities, fracao_encurtamento)."""
        if not self.ega or parametro is None:
            return None
        try:
            medida = self._medida_prevista(fatores)
            dp = self._desvio_padrao(fatores)
            if medida is None or dp is None or dp == 0:
                return None
            return round((Decimal(str(parametro)) - medida) / dp, 2)
        except Exception:
            return None

    def referencia_log(self, fatores, zscore_val):
        """Reference value at given z-score for log-linear fields."""
        if not self.ega:
            return None
        try:
            predicted = fatores['multiplier'] * Decimal(str(math.log(float(self.ega)))) + fatores['intercept']
            return round(Decimal(str(math.exp(float(predicted + zscore_val * fatores['rmse'])))), 2)
        except Exception:
            return None

    def referencia_poly(self, fatores, zscore_val):
        """Reference value at given z-score for polynomial fields."""
        medida = self._medida_prevista(fatores)
        dp = self._desvio_padrao(fatores)
        if medida is None or dp is None:
            return None
        return medida + dp * zscore_val

    def normal_range_log(self, fatores, converte=False):
        """Return 'min - max' reference string for log-linear fields."""
        minimo = self.referencia_log(fatores, Decimal('-2'))
        maximo = self.referencia_log(fatores, Decimal('2'))
        if minimo is None or maximo is None:
            return ''
        if converte:
            minimo = minimo * 100
            maximo = maximo * 100
        return '%s - %s' % (_number_format_br(minimo, 2), _number_format_br(maximo, 2))

    def normal_range_poly(self, fatores, converte=False):
        """Return 'min - max' reference string for polynomial fields."""
        minimo = self.referencia_poly(fatores, Decimal('-2'))
        maximo = self.referencia_poly(fatores, Decimal('2'))
        if minimo is None or maximo is None:
            return ''
        if converte:
            minimo = minimo * 100
            maximo = maximo * 100
        return '%s - %s' % (_number_format_br(minimo, 2), _number_format_br(maximo, 2))


def _grau_zscore(zscore):
    if zscore is None or _is_nan(zscore):
        return ''
    z = float(zscore)
    if ZSCORE_LIMITES['normal'][0] < z < ZSCORE_LIMITES['normal'][1]:
        return 'normal'
    if ZSCORE_LIMITES['discreto'][0] < z < ZSCORE_LIMITES['discreto'][1]:
        return 'discreto'
    if ZSCORE_LIMITES['moderado'][0] < z < ZSCORE_LIMITES['moderado'][1]:
        return 'moderado'
    return 'importante'


def _get_list_reference_str(referencia):
    if len(referencia) == 1:
        return str(referencia[0])
    return ' - '.join(str(x) for x in referencia)


def _get_list_grau(referencia, valor):
    """Mimic Graus.get_grau for list-based references."""
    if not referencia:
        return ''
    if isinstance(referencia[0], str):
        # Single limit like '< 50' or '> 5'
        operacao = 'valor %s' % referencia[0].replace(',', '.')
        try:
            if not eval(operacao):
                if '<' in referencia[0]:
                    return 'aumentado'
                if '>' in referencia[0]:
                    return 'diminuido'
        except Exception:
            pass
        return 'normal'
    if len(referencia) == 2:
        if valor < referencia[0]:
            return 'diminuido'
        if valor > referencia[1]:
            return 'aumentado'
        return 'normal'
    return ''


def _get_relacao_ea_reference(ega):
    for key, val in RELACAO_EA_REFERENCIAS.items():
        if ega <= key:
            return val
    return ''


def _get_relacao_ea_grau(reference_str, valor):
    if not reference_str:
        return ''
    operacao = 'valor %s' % reference_str.replace(',', '.')
    try:
        if not eval(operacao):
            return 'aumentado'
    except Exception:
        pass
    return 'normal'


# --- Main calculation class ---

class EcoFetal:

    def __init__(self, args):
        self.args = args

    def montar(self):
        a = self.args
        resultado = {}

        semanas = _parse_int(a.get('semanas'))
        dias = _parse_int(a.get('dias'))
        femur = _parse(a.get('tamanho_femur'))
        data_str = a.get('data')
        data = _parse_date(data_str) or date.today()

        # Compute EGA / lmp / edd
        zscore_calc = FetalZScore(semanas=semanas, dias=dias, femur=femur, data=data)

        # Return computed semanas/dias (from femur if not provided)
        if zscore_calc.semanas is not None:
            resultado['semanas'] = zscore_calc.semanas
        if zscore_calc.dias is not None:
            resultado['dias'] = zscore_calc.dias

        # lmp / edd: only set if not already touched by user
        lmp_input = a.get('lmp')
        edd_input = a.get('edd')
        if not lmp_input and zscore_calc.lmp:
            resultado['lmp'] = zscore_calc.lmp.strftime('%d/%m/%Y')
        if not edd_input and zscore_calc.edd:
            resultado['edd'] = zscore_calc.edd.strftime('%d/%m/%Y')

        if not zscore_calc.ega:
            return resultado

        # --- Log-linear z-score fields ---
        for field, fatores in FATORES_LOG.items():
            value = _parse(a.get(field))
            if value is None or value == Decimal('0'):
                continue

            zscore = zscore_calc.calcular_log(fatores, value)
            if zscore is None:
                continue

            grau = _grau_zscore(zscore)
            reference = zscore_calc.normal_range_log(fatores)
            resultado[field] = [
                _number_format_br(value, 2),
                grau,
                str(zscore).replace(".", ",").replace(".", ","),
                reference,
            ]

        # --- Polynomial z-score fields ---
        for field, fatores in FATORES_POLY.items():
            value = _parse(a.get(field))
            if value is None or value == Decimal('0'):
                continue

            converte = field in VELOCITY_FIELDS
            param = value / Decimal('100') if converte else value

            zscore = zscore_calc.calcular_poly(fatores, param)
            if zscore is None:
                continue

            grau = _grau_zscore(zscore)
            reference = zscore_calc.normal_range_poly(fatores, converte)
            resultado[field] = [
                _number_format_br(value, 2),
                grau,
                str(zscore).replace(".", ","),
                reference,
            ]

        # --- List-based reference fields ---
        for field, referencia in LIST_REFERENCIAS.items():
            value = _parse(a.get(field))
            if value is None:
                continue

            reference_str = _get_list_reference_str(referencia)
            grau = _get_list_grau(referencia, float(value))
            if grau not in ('normal', ''):
                grau = 'alterado'

            resultado[field] = [
                _number_format_br(value, 0),
                grau,
                None,
                reference_str,
            ]

        # --- relacao_ea ---
        relacao_ea_value = _parse(a.get('relacao_ea'))
        if relacao_ea_value is not None and zscore_calc.ega:
            reference_str = _get_relacao_ea_reference(zscore_calc.ega)
            grau = _get_relacao_ea_grau(reference_str, float(relacao_ea_value))
            resultado['relacao_ea'] = [
                _number_format_br(relacao_ea_value, 2),
                grau,
                None,
                reference_str,
            ]

        return resultado
