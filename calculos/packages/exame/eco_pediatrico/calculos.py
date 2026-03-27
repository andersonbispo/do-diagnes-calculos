import math
from datetime import date, datetime
from decimal import Decimal, ROUND_HALF_UP
from dateutil.relativedelta import relativedelta


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _parse(value):
    if value is None or value == '' or str(value) == 'None':
        return None
    try:
        return Decimal(str(value).replace(',', '.'))
    except Exception:
        return None


def _parse_date(value):
    if not value:
        return None
    try:
        return datetime.strptime(str(value).strip(), '%d/%m/%Y').date()
    except Exception:
        return None


def _fmt(value, decimal_pos=2):
    if value is None:
        return None
    quantize_str = '0.' + '0' * decimal_pos if decimal_pos > 0 else '0'
    return str(Decimal(str(value)).quantize(Decimal(quantize_str), rounding=ROUND_HALF_UP)).replace('.', ',')


def _is_nan(v):
    try:
        return v.is_nan()
    except AttributeError:
        return False


# ---------------------------------------------------------------------------
# BSA — Haycock formula
# ---------------------------------------------------------------------------

def _bsa_haycock(altura, peso):
    """BSA in m² using Haycock formula: 0.024265 * H^0.3964 * W^0.5378"""
    a = _parse(altura)
    p = _parse(peso)
    if a is None or p is None or a <= 0 or p <= 0:
        return None
    return Decimal('0.024265') * pow(a, Decimal('0.3964')) * pow(p, Decimal('0.5378'))


# ---------------------------------------------------------------------------
# Computed derived values (CalculoValorUnidadeField equivalents)
# ---------------------------------------------------------------------------

def _fracao_ejecao(ve_diastole, ve_sistole):
    d = _parse(ve_diastole)
    s = _parse(ve_sistole)
    if d is None or s is None or d == 0:
        return None
    d_cm = d / Decimal('10')
    s_cm = s / Decimal('10')
    vd = Decimal('7') * d_cm ** 3 / (Decimal('2.4') + d_cm)
    vs = Decimal('7') * s_cm ** 3 / (Decimal('2.4') + s_cm)
    return (vd - vs) / vd * 100


def _fracao_encurtamento(ve_diastole, ve_sistole):
    d = _parse(ve_diastole)
    s = _parse(ve_sistole)
    if d is None or s is None or d == 0:
        return None
    return (d - s) / d * 100


def _relacao_ae_ao(raiz_da_aorta, atrio_esquerdo):
    aorta = _parse(raiz_da_aorta)
    ae = _parse(atrio_esquerdo)
    if aorta is None or ae is None or aorta == 0:
        return None
    return ae / aorta


def _massa_ve(ve_diastole, septo, parede):
    d = _parse(ve_diastole)
    s = _parse(septo)
    p = _parse(parede)
    if d is None or s is None or p is None:
        return None
    d_cm = d / Decimal('10')
    s_cm = s / Decimal('10')
    p_cm = p / Decimal('10')
    return Decimal('0.8') * Decimal('1.04') * ((d_cm + s_cm + p_cm) ** 3 - d_cm ** 3) + Decimal('0.6')


def _indice_massa_ve(massa, sc):
    if massa is None or sc is None or sc == 0:
        return None
    return massa / sc


def _indice_massa_corporea(altura, peso):
    a = _parse(altura)
    p = _parse(peso)
    if a is None or p is None or a == 0:
        return None
    return p / ((a / 100) ** 2)


def _espessura_relativa(parede_posterior, ve_diastole):
    p = _parse(parede_posterior)
    d = _parse(ve_diastole)
    if p is None or d is None or d == 0:
        return None
    return 2 * p / d


def _volume_pela_sc(volume, sc):
    v = _parse(volume)
    if v is None or sc is None or sc == 0:
        return None
    return v / sc


def _debito(fc, diametro_mm, integral):
    fc = _parse(fc)
    d = _parse(diametro_mm)
    vtl = _parse(integral)
    if fc is None or d is None or vtl is None:
        return None
    d_cm = d / Decimal('10')
    return d_cm ** 2 * Decimal('0.785') * vtl * fc / Decimal('1000')


def _fluxo(diametro_mm, integral):
    d = _parse(diametro_mm)
    vtl = _parse(integral)
    if d is None or vtl is None:
        return None
    d_cm = d / Decimal('10')
    return Decimal(str(math.pi)) * (d_cm / 2) ** 2 * vtl


def _qpqs(fluxo_sist, fluxo_pulm):
    if fluxo_sist is None or fluxo_pulm is None or fluxo_sist == 0:
        return None
    return fluxo_pulm / fluxo_sist


def _relacao_ee(onda_e, onda_e_tissular):
    e = _parse(onda_e)
    t = _parse(onda_e_tissular)
    if e is None or t is None or t == 0:
        return None
    return e / t


def _relacao_ee_septal(onda_e, onda_e_septal):
    e = _parse(onda_e)
    s = _parse(onda_e_septal)
    if e is None or s is None or s == 0:
        return None
    return e / s


def _relacao_ee_media(onda_e, onda_e_septal, onda_e_tissular):
    e = _parse(onda_e)
    s = _parse(onda_e_septal)
    t = _parse(onda_e_tissular)
    if e is None or s is None or t is None or (s + t) == 0:
        return None
    return e / ((t + s) / 2)


def _relacao_ea(onda_e, onda_a):
    e = _parse(onda_e)
    a = _parse(onda_a)
    if e is None or a is None or a == 0:
        return None
    return e / a


def _pressao_capilar_pulmonar(relacao_ee_media):
    if relacao_ee_media is None:
        return None
    return Decimal('1.24') * relacao_ee_media + Decimal('1.9')


# ---------------------------------------------------------------------------
# Age helpers
# ---------------------------------------------------------------------------

def _idade_em_meses(data_nascimento, data_referencia):
    if not data_nascimento:
        return None
    delta = relativedelta(data_referencia, data_nascimento)
    return delta.months + 12 * delta.years


def _idade_em_anos(data_nascimento, data_referencia):
    if not data_nascimento:
        return None
    delta = relativedelta(data_referencia, data_nascimento)
    return delta.years + delta.months / 12


# ---------------------------------------------------------------------------
# Embedded constants
# ---------------------------------------------------------------------------

# --- Alfa-type fatores: z = ((param / divisor) / SC^alfa - mean) / sd ---
# Fields with divisor=10 (mm → cm):
FATORES_ALFA = {
    'anel_tricuspide':            {'divisor': Decimal('10'), 'alfa': Decimal('0.5'),  'mean': Decimal('2.36'),  'sd': Decimal('0.29')},
    'anel_mitral':                {'divisor': Decimal('10'), 'alfa': Decimal('0.5'),  'mean': Decimal('2.23'),  'sd': Decimal('0.22')},
    'anel_aortico':               {'divisor': Decimal('10'), 'alfa': Decimal('0.5'),  'mean': Decimal('1.48'),  'sd': Decimal('0.14')},
    'anel_pulmonar':              {'divisor': Decimal('10'), 'alfa': Decimal('0.5'),  'mean': Decimal('2.01'),  'sd': Decimal('0.28')},
    'raiz_da_aorta':              {'divisor': Decimal('10'), 'alfa': Decimal('0.5'),  'mean': Decimal('2.06'),  'sd': Decimal('0.18')},
    'aorta_juncao_sino_tubular':  {'divisor': Decimal('10'), 'alfa': Decimal('0.5'),  'mean': Decimal('1.69'),  'sd': Decimal('0.16')},
    'arco_aortico_proximal':      {'divisor': Decimal('10'), 'alfa': Decimal('0.5'),  'mean': Decimal('1.53'),  'sd': Decimal('0.23')},
    'arco_aortico_distal':        {'divisor': Decimal('10'), 'alfa': Decimal('0.5'),  'mean': Decimal('1.36'),  'sd': Decimal('0.19')},
    'istmo_aortico':              {'divisor': Decimal('10'), 'alfa': Decimal('0.5'),  'mean': Decimal('1.25'),  'sd': Decimal('0.18')},
    'tronco_pulmonar':            {'divisor': Decimal('10'), 'alfa': Decimal('0.5'),  'mean': Decimal('1.82'),  'sd': Decimal('0.24')},
    'arteria_pulmonar_direita':   {'divisor': Decimal('10'), 'alfa': Decimal('0.5'),  'mean': Decimal('1.1'),   'sd': Decimal('0.18')},
    'arteria_pulmonar_esquerda':  {'divisor': Decimal('10'), 'alfa': Decimal('0.5'),  'mean': Decimal('1.10'),  'sd': Decimal('0.18')},
    've_diastole':                {'divisor': Decimal('10'), 'alfa': Decimal('0.45'), 'mean': Decimal('3.89'),  'sd': Decimal('0.33')},
    'septo_interventricular':     {'divisor': Decimal('10'), 'alfa': Decimal('0.4'),  'mean': Decimal('0.58'),  'sd': Decimal('0.09')},
    'parede_posterior':           {'divisor': Decimal('10'), 'alfa': Decimal('0.4'),  'mean': Decimal('0.57'),  'sd': Decimal('0.09')},
    # No divisor (mm as-is):
    'arteria_coronaria_direita':  {'divisor': Decimal('1'),  'alfa': Decimal('0.45'), 'mean': Decimal('2.32'),  'sd': Decimal('0.55')},
    'arteria_coronaria_esquerda': {'divisor': Decimal('1'),  'alfa': Decimal('0.45'), 'mean': Decimal('2.95'),  'sd': Decimal('0.57')},
    'arteria_descendente_anterior': {'divisor': Decimal('1'), 'alfa': Decimal('0.45'), 'mean': Decimal('1.9'),  'sd': Decimal('0.34')},
    # Grams, no divisor:
    'massa_ve':                   {'divisor': Decimal('1'),  'alfa': Decimal('1.25'), 'mean': Decimal('53.02'), 'sd': Decimal('9.06')},
}

# SC-dependent alfa fatores (volume_ae and atrio_direito)
FATORES_ALFA_SC_DEP = {
    'volume_ae': {
        'sc_le_1': {'divisor': Decimal('1'), 'alfa': Decimal('1.48'), 'mean': Decimal('31.5'), 'sd': Decimal('5.5')},
        'sc_gt_1': {'divisor': Decimal('1'), 'alfa': Decimal('1.08'), 'mean': Decimal('26.0'), 'sd': Decimal('4.2')},
    },
    'atrio_direito': {
        'sc_le_1': {'divisor': Decimal('1'), 'alfa': Decimal('0.95'), 'mean': Decimal('9.7'), 'sd': Decimal('1.3')},
        'sc_gt_1': {'divisor': Decimal('1'), 'alfa': Decimal('0.88'), 'mean': Decimal('8.7'), 'sd': Decimal('1.3')},
    },
}

# --- Intercept-type fatores: z = (log(param * mult) - (intercept + b * log(SC))) / mse ---
FATORES_INTERCEPT = {
    'vd_basal':          {'multiplicador': Decimal('1.0'), 'intercept': Decimal('3.445'), 'b': Decimal('0.499'), 'mse': Decimal('0.113')},
    'vd_media':          {'multiplicador': Decimal('1.0'), 'intercept': Decimal('3.048'), 'b': Decimal('0.461'), 'mse': Decimal('0.137')},
    'vd_comprimento':    {'multiplicador': Decimal('1.0'), 'intercept': Decimal('3.934'), 'b': Decimal('0.484'), 'mse': Decimal('0.098')},
    'aorta_descendente': {'multiplicador': Decimal('1.0'), 'intercept': Decimal('2.518'), 'b': Decimal('0.498'), 'mse': Decimal('0.13')},
}

# --- Tables for ve_sistole and atrio_esquerdo (keyed by SC threshold, values: [menor, media, maior]) ---
VE_SISTOLE_TABELA_PESO = {
    Decimal('2.0'):  [Decimal('0.97'), Decimal('1.10'), Decimal('1.23')],
    Decimal('2.5'):  [Decimal('0.92'), Decimal('1.17'), Decimal('1.42')],
    Decimal('3.0'):  [Decimal('0.92'), Decimal('1.17'), Decimal('1.42')],
    Decimal('3.5'):  [Decimal('0.95'), Decimal('1.19'), Decimal('1.43')],
    Decimal('4.0'):  [Decimal('1.02'), Decimal('1.27'), Decimal('1.52')],
}
VE_SISTOLE_TABELA_SC = {
    Decimal('0.25'):  [Decimal('1.02'), Decimal('1.32'), Decimal('1.62')],
    Decimal('0.275'): [Decimal('1.04'), Decimal('1.36'), Decimal('1.68')],
    Decimal('0.30'):  [Decimal('1.08'), Decimal('1.48'), Decimal('1.88')],
    Decimal('0.35'):  [Decimal('1.08'), Decimal('1.48'), Decimal('1.88')],
    Decimal('0.40'):  [Decimal('1.20'), Decimal('1.61'), Decimal('2.01')],
    Decimal('0.45'):  [Decimal('1.30'), Decimal('1.70'), Decimal('2.10')],
    Decimal('0.50'):  [Decimal('1.40'), Decimal('1.80'), Decimal('2.20')],
    Decimal('0.55'):  [Decimal('1.50'), Decimal('1.93'), Decimal('2.36')],
    Decimal('0.60'):  [Decimal('1.54'), Decimal('1.99'), Decimal('2.44')],
    Decimal('0.65'):  [Decimal('1.57'), Decimal('2.04'), Decimal('2.51')],
    Decimal('0.70'):  [Decimal('1.61'), Decimal('2.13'), Decimal('2.65')],
    Decimal('0.80'):  [Decimal('1.77'), Decimal('2.27'), Decimal('2.77')],
    Decimal('0.90'):  [Decimal('1.80'), Decimal('2.36'), Decimal('2.92')],
    Decimal('1.00'):  [Decimal('1.86'), Decimal('2.44'), Decimal('3.02')],
    Decimal('1.10'):  [Decimal('1.96'), Decimal('2.52'), Decimal('3.08')],
    Decimal('1.20'):  [Decimal('2.15'), Decimal('2.71'), Decimal('3.27')],
    Decimal('1.30'):  [Decimal('2.15'), Decimal('2.71'), Decimal('3.27')],
    Decimal('1.40'):  [Decimal('2.20'), Decimal('2.76'), Decimal('3.32')],
    Decimal('1.50'):  [Decimal('2.25'), Decimal('2.86'), Decimal('3.47')],
    Decimal('1.75'):  [Decimal('2.34'), Decimal('2.98'), Decimal('3.62')],
    Decimal('2.00'):  [Decimal('2.56'), Decimal('3.44'), Decimal('4.32')],
}

ATRIO_ESQUERDO_TABELA_PESO = {
    Decimal('2.0'):  [Decimal('0.83'), Decimal('1.15'), Decimal('1.47')],
    Decimal('2.5'):  [Decimal('0.85'), Decimal('1.21'), Decimal('1.56')],
    Decimal('3.0'):  [Decimal('0.94'), Decimal('1.26'), Decimal('1.58')],
    Decimal('3.5'):  [Decimal('1.02'), Decimal('1.32'), Decimal('1.62')],
    Decimal('4.0'):  [Decimal('1.05'), Decimal('1.37'), Decimal('1.69')],
}
ATRIO_ESQUERDO_TABELA_SC = {
    Decimal('0.25'):  [Decimal('1.05'), Decimal('1.40'), Decimal('1.75')],
    Decimal('0.275'): [Decimal('1.15'), Decimal('1.51'), Decimal('1.87')],
    Decimal('0.30'):  [Decimal('1.15'), Decimal('1.53'), Decimal('1.91')],
    Decimal('0.35'):  [Decimal('1.20'), Decimal('1.63'), Decimal('2.06')],
    Decimal('0.40'):  [Decimal('1.30'), Decimal('1.68'), Decimal('2.06')],
    Decimal('0.45'):  [Decimal('1.38'), Decimal('1.78'), Decimal('2.18')],
    Decimal('0.50'):  [Decimal('1.45'), Decimal('1.87'), Decimal('2.29')],
    Decimal('0.55'):  [Decimal('1.53'), Decimal('1.97'), Decimal('2.41')],
    Decimal('0.60'):  [Decimal('1.61'), Decimal('2.01'), Decimal('2.41')],
    Decimal('0.65'):  [Decimal('1.61'), Decimal('2.08'), Decimal('2.55')],
    Decimal('0.70'):  [Decimal('1.62'), Decimal('2.12'), Decimal('2.62')],
    Decimal('0.80'):  [Decimal('1.65'), Decimal('2.25'), Decimal('2.85')],
    Decimal('0.90'):  [Decimal('1.70'), Decimal('2.32'), Decimal('2.94')],
    Decimal('1.00'):  [Decimal('1.92'), Decimal('2.5'),  Decimal('3.08')],
    Decimal('1.10'):  [Decimal('1.95'), Decimal('2.52'), Decimal('3.09')],
    Decimal('1.20'):  [Decimal('2.09'), Decimal('2.60'), Decimal('3.11')],
    Decimal('1.30'):  [Decimal('2.17'), Decimal('2.73'), Decimal('3.29')],
    Decimal('1.40'):  [Decimal('2.28'), Decimal('2.82'), Decimal('3.36')],
    Decimal('1.50'):  [Decimal('2.37'), Decimal('2.99'), Decimal('3.61')],
    Decimal('1.75'):  [Decimal('2.38'), Decimal('3.04'), Decimal('3.70')],
    Decimal('2.00'):  [Decimal('2.37'), Decimal('3.25'), Decimal('4.13')],
}

# --- Age-based tables (keyed by max months, values: dict with mean/+2sd/-2sd) ---
# Note: '+2sd' = lower bound, '-2sd' = upper bound (confusingly named in original)
TAPSE_TABELA_IDADE = {
    1:   {'mean': Decimal('0.91'), '+2sd': Decimal('0.66'), '-2sd': Decimal('1.15')},
    3:   {'mean': Decimal('1.14'), '+2sd': Decimal('0.85'), '-2sd': Decimal('1.42')},
    6:   {'mean': Decimal('1.31'), '+2sd': Decimal('1.01'), '-2sd': Decimal('1.65')},
    12:  {'mean': Decimal('1.44'), '+2sd': Decimal('1.13'), '-2sd': Decimal('1.77')},
    24:  {'mean': Decimal('1.55'), '+2sd': Decimal('1.25'), '-2sd': Decimal('1.88')},
    36:  {'mean': Decimal('1.65'), '+2sd': Decimal('1.36'), '-2sd': Decimal('1.94')},
    48:  {'mean': Decimal('1.74'), '+2sd': Decimal('1.48'), '-2sd': Decimal('2.02')},
    60:  {'mean': Decimal('1.82'), '+2sd': Decimal('1.56'), '-2sd': Decimal('2.07')},
    72:  {'mean': Decimal('1.87'), '+2sd': Decimal('1.60'), '-2sd': Decimal('2.13')},
    84:  {'mean': Decimal('1.9'),  '+2sd': Decimal('1.62'), '-2sd': Decimal('2.18')},
    96:  {'mean': Decimal('1.94'), '+2sd': Decimal('1.64'), '-2sd': Decimal('2.25')},
    108: {'mean': Decimal('1.97'), '+2sd': Decimal('1.67'), '-2sd': Decimal('2.28')},
    120: {'mean': Decimal('2.01'), '+2sd': Decimal('1.73'), '-2sd': Decimal('2.30')},
    132: {'mean': Decimal('2.05'), '+2sd': Decimal('1.79'), '-2sd': Decimal('2.31')},
    144: {'mean': Decimal('2.10'), '+2sd': Decimal('1.83'), '-2sd': Decimal('2.36')},
    156: {'mean': Decimal('2.14'), '+2sd': Decimal('1.84'), '-2sd': Decimal('2.43')},
    168: {'mean': Decimal('2.20'), '+2sd': Decimal('1.85'), '-2sd': Decimal('2.54')},
    180: {'mean': Decimal('2.26'), '+2sd': Decimal('1.87'), '-2sd': Decimal('2.65')},
    192: {'mean': Decimal('2.33'), '+2sd': Decimal('1.93'), '-2sd': Decimal('2.75')},
    204: {'mean': Decimal('2.39'), '+2sd': Decimal('1.98'), '-2sd': Decimal('2.78')},
    216: {'mean': Decimal('2.45'), '+2sd': Decimal('2.04'), '-2sd': Decimal('2.88')},
    228: {'mean': Decimal('2.47'), '+2sd': Decimal('2.05'), '-2sd': Decimal('2.91')},
}

ONDA_S_TABELA_IDADE = {
    2:   {'mean': Decimal('7.2'),  '+2sd': Decimal('4.8'),  '-2sd': Decimal('9.5')},
    3:   {'mean': Decimal('8.5'),  '+2sd': Decimal('6.5'),  '-2sd': Decimal('10.5')},
    4:   {'mean': Decimal('8.7'),  '+2sd': Decimal('6.3'),  '-2sd': Decimal('11')},
    5:   {'mean': Decimal('9.1'),  '+2sd': Decimal('6.3'),  '-2sd': Decimal('11.8')},
    6:   {'mean': Decimal('9.8'),  '+2sd': Decimal('6.4'),  '-2sd': Decimal('13.2')},
    7:   {'mean': Decimal('9.1'),  '+2sd': Decimal('7.5'),  '-2sd': Decimal('10.6')},
    8:   {'mean': Decimal('9.5'),  '+2sd': Decimal('7.3'),  '-2sd': Decimal('11.8')},
    9:   {'mean': Decimal('9.7'),  '+2sd': Decimal('6.4'),  '-2sd': Decimal('12.9')},
    10:  {'mean': Decimal('9.9'),  '+2sd': Decimal('6.4'),  '-2sd': Decimal('13.4')},
    11:  {'mean': Decimal('10.6'), '+2sd': Decimal('8.1'),  '-2sd': Decimal('13.1')},
    12:  {'mean': Decimal('11.1'), '+2sd': Decimal('8.1'),  '-2sd': Decimal('14.1')},
    24:  {'mean': Decimal('11'),   '+2sd': Decimal('7.7'),  '-2sd': Decimal('14.4')},
    36:  {'mean': Decimal('11.4'), '+2sd': Decimal('8.7'),  '-2sd': Decimal('14')},
    48:  {'mean': Decimal('11.7'), '+2sd': Decimal('8.3'),  '-2sd': Decimal('15.1')},
    60:  {'mean': Decimal('12.2'), '+2sd': Decimal('9.3'),  '-2sd': Decimal('15')},
    72:  {'mean': Decimal('12.3'), '+2sd': Decimal('9.4'),  '-2sd': Decimal('15.2')},
    84:  {'mean': Decimal('12.4'), '+2sd': Decimal('9.6'),  '-2sd': Decimal('15.3')},
    96:  {'mean': Decimal('12.6'), '+2sd': Decimal('9.7'),  '-2sd': Decimal('15.4')},
    108: {'mean': Decimal('12.7'), '+2sd': Decimal('9.8'),  '-2sd': Decimal('15.6')},
    120: {'mean': Decimal('12.5'), '+2sd': Decimal('9.5'),  '-2sd': Decimal('15.5')},
    132: {'mean': Decimal('12.8'), '+2sd': Decimal('10.4'), '-2sd': Decimal('15.2')},
    144: {'mean': Decimal('13.1'), '+2sd': Decimal('10.3'), '-2sd': Decimal('15.9')},
    156: {'mean': Decimal('12.9'), '+2sd': Decimal('9.9'),  '-2sd': Decimal('16.4')},
    168: {'mean': Decimal('13.2'), '+2sd': Decimal('10.7'), '-2sd': Decimal('15.8')},
    180: {'mean': Decimal('13.3'), '+2sd': Decimal('10'),   '-2sd': Decimal('17.7')},
    192: {'mean': Decimal('13.8'), '+2sd': Decimal('10.5'), '-2sd': Decimal('17.1')},
    204: {'mean': Decimal('14.1'), '+2sd': Decimal('10.1'), '-2sd': Decimal('18.1')},
    216: {'mean': Decimal('14'),   '+2sd': Decimal('10.1'), '-2sd': Decimal('17.9')},
    228: {'mean': Decimal('14.3'), '+2sd': Decimal('10.7'), '-2sd': Decimal('17.9')},
}

# --- PSAP and PMAP grau thresholds (crescente 4-element list) ---
PSAP_GRAUS = [1, 37, 51, 76]
PMAP_GRAUS = [1, 25, 41, 56]


# ---------------------------------------------------------------------------
# Z-score computation helpers
# ---------------------------------------------------------------------------

def _zscore_alfa(fatores, param, sc):
    """Type 1: z = ((param / divisor) / SC^alfa - mean) / sd"""
    if param is None or param <= 0 or sc is None or sc <= 0:
        return None
    try:
        divisor = fatores.get('divisor', Decimal('1'))
        normalized = (param / divisor) / (sc ** fatores['alfa'])
        return round((normalized - fatores['mean']) / fatores['sd'], 2)
    except Exception:
        return None


def _ref_alfa(fatores, sc, zscore):
    """Reference value at given zscore for alfa type."""
    if sc is None or sc <= 0:
        return None
    try:
        return sc ** fatores['alfa'] * (fatores['mean'] + fatores['sd'] * Decimal(str(zscore)))
    except Exception:
        return None


def _zscore_intercept(fatores, param, sc):
    """Type 2: z = (log(param * mult) - (intercept + b * log(SC))) / mse"""
    if param is None or sc is None or sc <= 0 or param == 0:
        return None
    try:
        val = Decimal(str(math.log(float(param * fatores['multiplicador']))))
        predicted = fatores['intercept'] + fatores['b'] * Decimal(str(math.log(float(sc))))
        return round((val - predicted) / fatores['mse'], 2)
    except Exception:
        return None


def _ref_intercept(fatores, sc, zscore):
    """Reference value at given zscore for intercept type (returns in cm = mm/10)."""
    if sc is None or sc <= 0:
        return None
    try:
        predicted = fatores['intercept'] + fatores['b'] * Decimal(str(math.log(float(sc))))
        return Decimal(str(math.exp(float(Decimal(str(zscore)) * fatores['mse'] + predicted)))) / 10
    except Exception:
        return None


def _grau_zscore(zscore):
    if zscore is None or _is_nan(zscore):
        return ''
    z = float(zscore)
    if -2 < z < 2:
        return 'normal'
    if -3 < z < 3:
        return 'discreto'
    if -4 < z < 4:
        return 'moderado'
    return 'importante'


def _grau_crescente(graus, valor):
    """Graus.get_grau for crescente 4-element list."""
    v = float(valor)
    if v >= graus[0] and v < graus[1]:
        return 'normal'
    if v >= graus[1] and v < graus[2]:
        return 'discreto'
    if v >= graus[2] and v < graus[3]:
        return 'moderado'
    if v >= graus[3]:
        return 'importante'
    return ''


# ---------------------------------------------------------------------------
# Table-based lookup helpers
# ---------------------------------------------------------------------------

def _table_lookup_by_age(meses, tabela):
    """Find first table key >= meses (ceiling lookup)."""
    last_key = None
    for key in sorted(tabela.keys()):
        last_key = key
        if meses <= key:
            return tabela[key]
    return tabela[last_key] if last_key is not None else None


def _table_lookup_by_value(valor, tabela):
    """Find last table key <= valor (floor lookup). Returns [menor, media, maior] or None."""
    result = None
    for key in sorted(tabela.keys()):
        if key > valor:
            break
        result = tabela[key]
    return result


def _get_sc_tabela(sc, peso, tabela_sc, tabela_peso):
    """Choose the right table and lookup key based on SC value."""
    if sc is None:
        return None
    if sc < Decimal('0.25'):
        p = _parse(peso)
        if p is None:
            return None
        return _table_lookup_by_value(p, tabela_peso)
    return _table_lookup_by_value(sc, tabela_sc)


def _zscore_tabela(param_mm, menor, media, maior):
    """Z-score for SC/peso table fields (param in mm, table in cm)."""
    if param_mm is None or menor is None or media is None or maior is None:
        return None
    valor_cm = param_mm / Decimal('10')
    if valor_cm >= media:
        sd = abs((maior - media) / 2)
    else:
        sd = abs((media - menor) / 2)
    if sd == 0:
        return None
    return round((valor_cm - media) / sd, 2)


def _get_sd_tabela(fatores, valor):
    """Get asymmetric SD for age-table fields."""
    if fatores['mean'] < valor:
        dois_sd = fatores['-2sd']
    else:
        dois_sd = fatores['+2sd']
    return abs((dois_sd - fatores['mean']) / 2)


def _zscore_tabela_idade(param, divisor, fatores):
    """Z-score for age-table fields."""
    if param is None or fatores is None:
        return None
    valor = param / Decimal(str(divisor))
    sd = _get_sd_tabela(fatores, valor)
    if sd == 0:
        return None
    return round((valor - fatores['mean']) / sd, 2)


def _ref_tabela_idade(fatores):
    """Reference range (min, max) for age-table fields."""
    if fatores is None:
        return None, None
    mean = fatores['mean']
    sd_below = _get_sd_tabela(fatores, mean - Decimal('1'))
    sd_above = _get_sd_tabela(fatores, mean + Decimal('1'))
    minimo = mean + sd_below * Decimal('-2')
    maximo = mean + sd_above * Decimal('2')
    return minimo, maximo


# ---------------------------------------------------------------------------
# TAC Pulmonar (special formula — regression, not BSA-based)
# ---------------------------------------------------------------------------

def _zscore_tac_pulmonar(param, data_nascimento, sexo, data_referencia):
    """Formula: z = (param - (77.38 + 0.72*age + 13.88*sqrt(age) + 2.02*_sexo)) / (12.87 + 0.17*age)"""
    if param is None or data_nascimento is None:
        return None
    age = _idade_em_anos(data_nascimento, data_referencia)
    if age is None or age < 0:
        return None
    _sexo = Decimal('0.0') if str(sexo).upper() == 'M' else Decimal('1.0')
    age_d = Decimal(str(age))
    numerador = Decimal(str(param)) - (
        Decimal('77.38') + Decimal('0.72') * age_d +
        Decimal('13.88') * Decimal(str(math.sqrt(float(age_d)))) +
        Decimal('2.02') * _sexo
    )
    denominador = Decimal('12.87') + Decimal('0.17') * age_d
    if denominador == 0:
        return None
    return round(numerador / denominador, 2)


def _grau_tac_pulmonar(zscore):
    if zscore is None:
        return ''
    if zscore >= Decimal('-2.0'):
        return 'normal'
    return 'sugere_hp'


# ---------------------------------------------------------------------------
# Main class
# ---------------------------------------------------------------------------

class EcoPediatrico:

    def __init__(self, args):
        self.args = args

    def montar(self):
        a = self.args
        resultado = {}

        # --- Parse inputs ---
        altura = _parse(a.get('altura'))
        peso = _parse(a.get('peso'))
        data_ref = _parse_date(a.get('data')) or date.today()
        data_nasc = _parse_date(a.get('paciente_data_nascimento'))
        sexo = str(a.get('paciente_sexo', '') or '').upper()

        # --- BSA ---
        sc = _bsa_haycock(altura, peso) if altura and peso else None

        # --- Computed derived fields ---
        ve_diastole = _parse(a.get('ve_diastole'))
        ve_sistole = _parse(a.get('ve_sistole'))
        septo = _parse(a.get('septo_interventricular'))
        parede = _parse(a.get('parede_posterior'))
        raiz_aorta = _parse(a.get('raiz_da_aorta'))
        atrio_esq = _parse(a.get('atrio_esquerdo'))
        volume_ae = _parse(a.get('volume_ae'))
        volume_ad = _parse(a.get('volume_atrio_direito'))
        onda_e = _parse(a.get('onda_e_mitral'))
        onda_a = _parse(a.get('onda_a_mitral'))
        onda_e_tiss = _parse(a.get('onda_e_tissular'))
        onda_e_sept = _parse(a.get('onda_e_septal'))
        fc = _parse(a.get('frequencia_cardiaca'))
        diam_vsve = _parse(a.get('diametro_da_vsve'))
        int_vsve = _parse(a.get('integral_da_vsve'))
        diam_vsvd = _parse(a.get('diametro_da_vsvd'))
        int_vsvd = _parse(a.get('integral_da_vsvd'))

        if sc is not None:
            resultado['superficie_corporal'] = _fmt(sc, 2)

        imc = _indice_massa_corporea(altura, peso)
        if imc is not None:
            resultado['indice_massa_corporea'] = _fmt(imc, 1)

        fe = _fracao_ejecao(ve_diastole, ve_sistole)
        if fe is not None:
            resultado['fracao_ejecao_teichholz'] = _fmt(fe, 1)

        fenc = _fracao_encurtamento(ve_diastole, ve_sistole)
        if fenc is not None:
            resultado['fracao_encurtamento'] = _fmt(fenc, 1)

        rel_ae_ao = _relacao_ae_ao(raiz_aorta, atrio_esq)
        if rel_ae_ao is not None:
            resultado['relacao_ae_ao'] = _fmt(rel_ae_ao, 2)

        massa = _massa_ve(ve_diastole, septo, parede)
        if massa is not None:
            resultado['massa_ve'] = _fmt(massa, 2)

        indice_massa = _indice_massa_ve(massa, sc)
        if indice_massa is not None:
            resultado['indice_massa_ve'] = _fmt(indice_massa, 2)

        er = _espessura_relativa(parede, ve_diastole)
        if er is not None:
            resultado['espessura_relativa'] = _fmt(er, 2)

        vol_ad_sc = _volume_pela_sc(volume_ad, sc)
        if vol_ad_sc is not None:
            resultado['volume_atrio_direito_pela_sc'] = _fmt(vol_ad_sc, 2)

        vol_ae_sc = _volume_pela_sc(volume_ae, sc)
        if vol_ae_sc is not None:
            resultado['volume_ae_pela_sc'] = _fmt(vol_ae_sc, 2)

        fluxo_sist = _fluxo(diam_vsve, int_vsve)
        fluxo_pulm = _fluxo(diam_vsvd, int_vsvd)
        deb_sist = _debito(fc, diam_vsve, int_vsve)
        deb_pulm = _debito(fc, diam_vsvd, int_vsvd)

        if deb_sist is not None:
            resultado['debito_sistemico'] = _fmt(deb_sist, 2)
        if deb_pulm is not None:
            resultado['debito_pulmonar'] = _fmt(deb_pulm, 2)
        if fluxo_sist is not None:
            resultado['fluxo_sistemico'] = _fmt(fluxo_sist, 3)
        if fluxo_pulm is not None:
            resultado['fluxo_pulmonar'] = _fmt(fluxo_pulm, 3)

        qpqs = _qpqs(fluxo_sist, fluxo_pulm)
        if qpqs is not None:
            resultado['qpqs'] = _fmt(qpqs, 2)

        rel_ee = _relacao_ee(onda_e, onda_e_tiss)
        if rel_ee is not None:
            resultado['relacao_ee'] = _fmt(rel_ee, 1)

        rel_ee_sep = _relacao_ee_septal(onda_e, onda_e_sept)
        if rel_ee_sep is not None:
            resultado['relacao_ee_septal'] = _fmt(rel_ee_sep, 1)

        rel_ee_med = _relacao_ee_media(onda_e, onda_e_sept, onda_e_tiss)
        if rel_ee_med is not None:
            resultado['relacao_ee_media'] = _fmt(rel_ee_med, 1)

        rel_ea = _relacao_ea(onda_e, onda_a)
        if rel_ea is not None:
            resultado['relacao_ea'] = _fmt(rel_ea, 2)

        pcp = _pressao_capilar_pulmonar(rel_ee_med)
        if pcp is not None:
            resultado['pressao_capilar_pulmonar'] = _fmt(pcp, 1)

        # --- Z-score fields require BSA ---
        if sc is None:
            return resultado

        # --- Alfa-type z-scores ---
        for field, fatores in FATORES_ALFA.items():
            # Special: massa_ve uses the computed value, not user input
            if field == 'massa_ve':
                param = massa
            else:
                param = _parse(a.get(field))

            if param is None or param == 0:
                continue

            zscore = _zscore_alfa(fatores, param, sc)
            if zscore is None:
                continue

            grau = _grau_zscore(zscore)
            ref_min = _ref_alfa(fatores, sc, -1.96)
            ref_max = _ref_alfa(fatores, sc, 1.96)
            ref = '%s - %s' % (_fmt(ref_min, 2), _fmt(ref_max, 2)) if ref_min and ref_max else ''

            resultado[field] = [_fmt(param, 2), grau, str(zscore).replace('.', ','), ref]

        # --- SC-dependent alfa-type z-scores ---
        for field, tables in FATORES_ALFA_SC_DEP.items():
            param = _parse(a.get(field))
            if param is None or param == 0:
                continue

            fatores = tables['sc_gt_1'] if sc > 1 else tables['sc_le_1']
            zscore = _zscore_alfa(fatores, param, sc)
            if zscore is None:
                continue

            grau = _grau_zscore(zscore)
            ref_min = _ref_alfa(fatores, sc, -1.96)
            ref_max = _ref_alfa(fatores, sc, 1.96)
            ref = '%s - %s' % (_fmt(ref_min, 2), _fmt(ref_max, 2)) if ref_min and ref_max else ''

            resultado[field] = [_fmt(param, 2), grau, str(zscore).replace('.', ','), ref]

        # --- Intercept-type z-scores ---
        for field, fatores in FATORES_INTERCEPT.items():
            param = _parse(a.get(field))
            if param is None or param == 0:
                continue

            zscore = _zscore_intercept(fatores, param, sc)
            if zscore is None:
                continue

            grau = _grau_zscore(zscore)
            ref_min = _ref_intercept(fatores, sc, -1.96)
            ref_max = _ref_intercept(fatores, sc, 1.96)
            ref = '%s - %s' % (_fmt(ref_min, 2), _fmt(ref_max, 2)) if ref_min and ref_max else ''

            resultado[field] = [_fmt(param, 2), grau, str(zscore).replace('.', ','), ref]

        # --- ve_sistole (SC/peso table) ---
        ve_sist = _parse(a.get('ve_sistole'))
        if ve_sist is not None and ve_sist > 0:
            row = _get_sc_tabela(sc, peso, VE_SISTOLE_TABELA_SC, VE_SISTOLE_TABELA_PESO)
            if row:
                menor, media, maior = row
                zscore = _zscore_tabela(ve_sist, menor, media, maior)
                if zscore is not None:
                    grau = _grau_zscore(zscore)
                    ref = '%s - %s' % (str(menor).replace('.', ','), str(maior).replace('.', ','))
                    resultado['ve_sistole'] = [_fmt(ve_sist, 2), grau, str(zscore).replace('.', ','), ref]

        # --- atrio_esquerdo (SC/peso table) ---
        # Note: atrio_esquerdo is ValorUnidadeField but also used in relacao_ae_ao
        ae_val = atrio_esq
        if ae_val is not None and ae_val > 0:
            row = _get_sc_tabela(sc, peso, ATRIO_ESQUERDO_TABELA_SC, ATRIO_ESQUERDO_TABELA_PESO)
            if row:
                menor, media, maior = row
                zscore = _zscore_tabela(ae_val, menor, media, maior)
                if zscore is not None:
                    grau = _grau_zscore(zscore)
                    ref = '%s - %s' % (str(menor).replace('.', ','), str(maior).replace('.', ','))
                    resultado['atrio_esquerdo'] = [_fmt(ae_val, 2), grau, str(zscore).replace('.', ','), ref]

        # --- tapse (age table, divisor=10) ---
        tapse = _parse(a.get('tapse'))
        if tapse is not None and tapse > 0 and data_nasc:
            meses = _idade_em_meses(data_nasc, data_ref)
            if meses is not None:
                fat = _table_lookup_by_age(meses, TAPSE_TABELA_IDADE)
                zscore = _zscore_tabela_idade(tapse, 10, fat)
                if zscore is not None:
                    grau = _grau_zscore(zscore)
                    ref_min, ref_max = _ref_tabela_idade(fat)
                    ref = '%s - %s' % (_fmt(ref_min, 2), _fmt(ref_max, 2)) if ref_min and ref_max else ''
                    resultado['tapse'] = [_fmt(tapse, 2), grau, str(zscore).replace('.', ','), ref]

        # --- onda_s (age table, divisor=1) ---
        onda_s = _parse(a.get('onda_s'))
        if onda_s is not None and onda_s > 0 and data_nasc:
            meses = _idade_em_meses(data_nasc, data_ref)
            if meses is not None:
                fat = _table_lookup_by_age(meses, ONDA_S_TABELA_IDADE)
                zscore = _zscore_tabela_idade(onda_s, 1, fat)
                if zscore is not None:
                    grau = _grau_zscore(zscore)
                    ref_min, ref_max = _ref_tabela_idade(fat)
                    ref = '%s - %s' % (_fmt(ref_min, 2), _fmt(ref_max, 2)) if ref_min and ref_max else ''
                    resultado['onda_s'] = [_fmt(onda_s, 2), grau, str(zscore).replace('.', ','), ref]

        # --- tac_pulmonar (special regression formula) ---
        tac = _parse(a.get('tac_pulmonar'))
        if tac is not None and data_nasc:
            zscore = _zscore_tac_pulmonar(tac, data_nasc, sexo, data_ref)
            if zscore is not None:
                grau = _grau_tac_pulmonar(zscore)
                resultado['tac_pulmonar'] = [_fmt(tac, 2), grau, str(zscore).replace('.', ','), None]

        # --- psap and pmap (grau only, no z-score) ---
        psap = _parse(a.get('psap'))
        if psap is not None:
            grau = _grau_crescente(PSAP_GRAUS, psap)
            resultado['psap'] = [_fmt(psap, 1), grau, None, None]

        pmap = _parse(a.get('pmap'))
        if pmap is not None:
            grau = _grau_crescente(PMAP_GRAUS, pmap)
            resultado['pmap'] = [_fmt(pmap, 1), grau, None, None]

        return resultado
