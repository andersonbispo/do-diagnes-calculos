from datetime import date, datetime
from dateutil.relativedelta import relativedelta
from graus import Graus


class Ecocardiograma:

    SUGERE_HP = 'sugere HP'
    PROVAVEL_HP = 'provável HP'
    OBESO = 'obeso'
    OBESA = 'obesa'
    ONDA_E_SEPTAL_GUIDELINE_2025 = '> 6'
    ONDA_E_TISSULAR_GUIDELINE_2025 = '> 7'

    REFERENCIAS_MASCULINA = {
        'diametro_ae': '30 - 40',
        'diametro_ae_pela_sc': '15 - 23',
        'diametro_aorta': '31 - 37',
        'diametro_aorta_pela_sc': '15 - 19',
        'diametro_basal_vd': '25 - 41',
        'diametro_diastolico_vd': '20 - 30',
        'diametro_diastolico_ve': '42 - 58',
        'diametro_diastolico_ve_pela_sc': '22 - 30',
        'diametro_sistolico_ve': '25 - 40',
        'diametro_sistolico_ve_pela_sc': '13 - 21',
        'diametro_vsvd': '20 - 30',
        'distancia_parede': '6 - 10',
        'distancia_septo': '6 - 10',
        'dpdt': '> 1200',
        'espessura_relativa': '0,24 - 0,42',
        'espessura_relativa_vd': '0,12 - 0,20',
        'espessura_vd': '<= 5',
        'fac_vd': '>= 35',
        'fracao_ejecao': '>= 55',
        'fracao_encurtamento': '25 - 43',
        'indice_massa': '49 - 115',
        'indice_massa_corporea': '< 30',
        'indice_massa_pela_altura': '<= 50',
        'massa_ve': '88 - 224',
        'massa_ve_pela_sc': '49 - 115',
        'massa_ve_2d': '96 - 200',
        'massa_ve_2d_pela_sc': '50 - 102',
        'onda_e_mitral': '> 50',
        'onda_e_septal': '>= 7',
        'onda_e_tissular': '>= 10',
        'onda_s_tricuspide': '>= 9,5',
        'pressao_capilar_pulmonar': '<= 15',
        'psap': '<= 37',
        'relacao_ea': '0,8 - 2',
        'relacao_ee': '< 13',
        'relacao_ee_media': '< 14',
        'relacao_ee_septal': '< 15',
        'resistencia_vascular_pulmonar': '<= 2',
        'resistencia_vascular_pulmonar2': '<= 160',
        'simpson_biplanar': '52 - 72',
        'stress_parietal_sistolico': '111 - 157',
        'tac_pulmonar': '> 100',
        'tapse': '>= 1,7',
        'tda_mitral': '160 - 240',
        'velocidade_propagacao_ve': '>= 50',
        'velocidade_regurgitacao': '< 2,8',
        'volume_ad_pela_sc': '18 - 32',
        'volume_ae': '18 - 59',
        'volume_ae_pela_altura': '<= 18,5',
        'volume_ae_pela_sc': '16 - 34',
        'volume_diastolico_final_ve': '62 - 150',
        'volume_diastolico_final_ve_pela_sc': '34 - 74',
        'volume_sistolico_final_ve': '21 - 61',
        'volume_sistolico_final_ve_pela_sc': '11 - 31',
    }

    REFERENCIAS_FEMININA = {
        'diametro_ae': '27 - 38',
        'diametro_ae_pela_sc': '15 - 23',
        'diametro_aorta': '27 - 33',
        'diametro_aorta_pela_sc': '16 - 20',
        'diametro_basal_vd': '25 - 41',
        'diametro_diastolico_vd': '20 - 30',
        'diametro_diastolico_ve': '38 - 52',
        'diametro_diastolico_ve_pela_sc': '23 - 31',
        'diametro_sistolico_ve': '22 - 35',
        'diametro_sistolico_ve_pela_sc': '13 - 21',
        'diametro_vsvd': '20 - 30',
        'distancia_parede': '6 - 9',
        'distancia_septo': '6 - 9',
        'dpdt': '> 1200',
        'espessura_relativa': '0,22 - 0,42',
        'espessura_relativa_vd': '0,12 - 0,20',
        'espessura_vd': '<= 5',
        'fac_vd': '>= 35',
        'fracao_ejecao': '>= 55',
        'fracao_encurtamento': '27 - 45',
        'indice_massa': '43 - 95',
        'indice_massa_corporea': '< 30',
        'indice_massa_pela_altura': '<= 47',
        'massa_ve': '67 - 162',
        'massa_ve_pela_sc': '43 - 95',
        'massa_ve_2d': '66 - 150',
        'massa_ve_2d_pela_sc': '44 - 88',
        'onda_e_mitral': '> 50',
        'onda_e_septal': '>= 7',
        'onda_e_tissular': '>= 10',
        'onda_s_tricuspide': '>= 9,5',
        'pressao_capilar_pulmonar': '<= 15',
        'psap': '<= 37',
        'relacao_ea': '0,8 - 2',
        'relacao_ee': '< 13',
        'relacao_ee_media': '< 14',
        'relacao_ee_septal': '< 15',
        'resistencia_vascular_pulmonar': '<= 2',
        'resistencia_vascular_pulmonar2': '<= 160',
        'simpson_biplanar': '54 - 74',
        'stress_parietal_sistolico': '111 - 157',
        'tac_pulmonar': '> 100',
        'tapse': '>= 1,7',
        'tda_mitral': '160 - 240',
        'velocidade_propagacao_ve': '>= 50',
        'velocidade_regurgitacao': '< 2,8',
        'volume_ad_pela_sc': '15 - 27',
        'volume_ae': '22 - 53',
        'volume_ae_pela_altura': '<= 16,5',
        'volume_ae_pela_sc': '16 - 34',
        'volume_diastolico_final_ve': '46 - 106',
        'volume_diastolico_final_ve_pela_sc': '29 - 61',
        'volume_sistolico_final_ve': '14 - 42',
        'volume_sistolico_final_ve_pela_sc': '8 - 24',
    }

    GRAUS_MASCULINO = {
        'diametro_diastolico_vd': [20, 30],
        'tda_mitral': [160, 240],
        'relacao_ea': [0.8, 2],
        'fracao_encurtamento': [25, 43],
        'espessura_relativa': [0.24, 0.42],
        'massa_ve_2d': [96, 200],
        'massa_ve_2d_pela_sc': [50, 102],
        'diametro_vsvd': [20, 30],
        'onda_e_mitral': ['> 50'],
        'onda_e_tissular': ['>= 10'],
        'onda_e_septal': ['>= 7'],
        'onda_e_tissular_guideline_2025': ['> 7'],
        'onda_e_septal_guideline_2025': ['> 6'],
        'tapse': ['>= 1,7'],
        'fac_vd': ['>= 35'],
        'onda_s_tricuspide': ['>= 9,5'],
        'velocidade_propagacao_ve': ['>= 50'],
        'dpdt': ['> 1200'],
        'espessura_vd': ['<= 5'],
        'espessura_relativa_vd': [0.12, 0.20],
        'velocidade_regurgitacao': ['< 2,8'],
        'pressao_capilar_pulmonar': ['<= 15'],
        'relacao_ee': ['< 13'],
        'relacao_ee_septal': ['< 15'],
        'relacao_ee_media': ['< 14'],
        'resistencia_vascular_pulmonar': ['<= 2'],
        'diametro_ae': [30, 41, 47, 52],
        'diametro_ae_pela_sc': [15, 23],
        'volume_ae': [18, 59, 69, 78],
        'volume_ae_pela_sc': [16, 35, 42, 48],
        'volume_ae_pela_altura': ['<= 18,5'],
        'diametro_aorta': [31, 38, 42, 44],
        'diametro_aorta_pela_sc': [15, 19],
        'diametro_diastolico_ve': [42, 59, 64, 68],
        'diametro_diastolico_ve_pela_sc': [22, 31, 34, 36],
        'volume_diastolico_final_ve': [62, 151, 175, 200],
        'volume_diastolico_final_ve_pela_sc': [34, 75, 89, 90],
        'diametro_sistolico_ve': [25, 41, 44, 45],
        'diametro_sistolico_ve_pela_sc': [13, 21],
        'massa_ve': [88, 225, 259, 292],
        'massa_ve_pela_sc': [49, 115],
        'indice_massa': [49, 116, 132, 148],
        'indice_massa_pela_altura': ['<= 50'],
        'distancia_parede': [6, 11, 14, 16],
        'distancia_septo': [6, 11, 14, 16],
        'psap': [1, 38, 50, 70],
        'diametro_basal_vd': [25, 41],
        'simpson_biplanar': [72, 51, 40, 30],
        'fracao_ejecao': [900, 55, 45, 30],
        'tac_pulmonar': [80, 100],
        'indice_massa_corporea': [30],
        'volume_ad_pela_sc': [18, 32],
        'volume_sistolico_final_ve_pela_sc': [11, 31],
    }

    GRAUS_FEMININO = {
        'diametro_diastolico_vd': [20, 30],
        'tda_mitral': [160, 240],
        'relacao_ea': [0.8, 2],
        'fracao_encurtamento': [27, 45],
        'espessura_relativa': [0.22, 0.42],
        'massa_ve_2d': [66, 150],
        'massa_ve_2d_pela_sc': [44, 88],
        'diametro_vsvd': [20, 30],
        'onda_e_mitral': ['> 50'],
        'onda_e_tissular': ['>= 10'],
        'onda_e_septal': ['>= 7'],
        'onda_e_tissular_guideline_2025': ['> 7'],
        'onda_e_septal_guideline_2025': ['> 6'],
        'tapse': ['>= 1,7'],
        'fac_vd': ['>= 35'],
        'onda_s_tricuspide': ['>= 9,5'],
        'velocidade_propagacao_ve': ['>= 50'],
        'dpdt': ['> 1200'],
        'espessura_vd': ['<= 5'],
        'espessura_relativa_vd': [0.12, 0.20],
        'velocidade_regurgitacao': ['< 2,8'],
        'pressao_capilar_pulmonar': ['<= 15'],
        'relacao_ee': ['< 13'],
        'relacao_ee_septal': ['< 15'],
        'relacao_ee_media': ['< 14'],
        'resistencia_vascular_pulmonar': ['<= 2'],
        'diametro_ae': [27, 39, 43, 46],
        'diametro_ae_pela_sc': [15, 23],
        'volume_ae': [22, 53, 63, 72],
        'volume_ae_pela_sc': [16, 35, 42, 48],
        'volume_ae_pela_altura': ['<= 16,5'],
        'diametro_aorta': [27, 34, 41, 43],
        'diametro_aorta_pela_sc': [16, 20],
        'diametro_diastolico_ve': [38, 53, 57, 61],
        'diametro_diastolico_ve_pela_sc': [23, 32, 35, 37],
        'volume_diastolico_final_ve': [46, 107, 121, 130],
        'volume_diastolico_final_ve_pela_sc': [29, 62, 71, 80],
        'diametro_sistolico_ve': [22, 36, 39, 41],
        'diametro_sistolico_ve_pela_sc': [13, 21],
        'massa_ve': [67, 163, 187, 210],
        'massa_ve_pela_sc': [43, 95],
        'indice_massa': [43, 96, 109, 121],
        'indice_massa_pela_altura': ['<= 47'],
        'distancia_parede': [6, 10, 13, 15],
        'distancia_septo': [6, 10, 13, 15],
        'psap': [1, 38, 50, 70],
        'diametro_basal_vd': [25, 41],
        'simpson_biplanar': [74, 53, 40, 30],
        'fracao_ejecao': [900, 55, 45, 30],
        'tac_pulmonar': [80, 100],
        'indice_massa_corporea': [30],
        'volume_ad_pela_sc': [15, 27],
        'volume_sistolico_final_ve_pela_sc': [8, 24],
    }

    def __init__(self, params):
        self.params = params
        self.calculos = {}

    def _grau_tac_pulmonar(self, valor):
        if not self._tem_em_parametros('paciente_sexo') or not valor:
            return None

        sexo = self.params['paciente_sexo']

        graus = Ecocardiograma.GRAUS_FEMININO['tac_pulmonar']
        if sexo == Graus.SEXO_MASCULINO:
            graus = Ecocardiograma.GRAUS_MASCULINO['tac_pulmonar']

        if valor > graus[1]:
            return Graus.NORMAL

        if valor >= graus[0] and valor <= graus[1]:
            return Ecocardiograma.SUGERE_HP

        return Ecocardiograma.PROVAVEL_HP

    def _grau_com_guideline_2025(self, parametro, valor):
        if not self._tem_em_parametros('paciente_sexo') or not valor:
            return None

        sexo = self.params['paciente_sexo']
        guideline_2025 = True
        if 'guideline_ase_2025' in self.params:
            guideline_2025 = self.params['guideline_ase_2025'] == "true"

        graus = Ecocardiograma.GRAUS_FEMININO[parametro]
        if sexo == Graus.SEXO_MASCULINO:
            graus = Ecocardiograma.GRAUS_MASCULINO[parametro]

        field = parametro
        if guideline_2025:
            field = f"{field}_guideline_2025"

        print(self.params)
        print(field)
        print(self.params['guideline_ase_2025'])
        print(Ecocardiograma.GRAUS_MASCULINO[field])

        graus = Graus(Ecocardiograma.GRAUS_MASCULINO[field], Ecocardiograma.GRAUS_FEMININO[field])
        return graus.get_grau(sexo, valor)

    def _grau_indice_massa_corporea(self, valor):
        if not self._tem_em_parametros('paciente_sexo') or not valor:
            return None

        sexo = self.params['paciente_sexo']

        graus = Ecocardiograma.GRAUS_FEMININO['indice_massa_corporea']
        grau_obeso = Ecocardiograma.OBESA
        if sexo == Graus.SEXO_MASCULINO:
            graus = Ecocardiograma.GRAUS_MASCULINO['indice_massa_corporea']
            grau_obeso = Ecocardiograma.OBESO

        if valor < graus[0]:
            return Graus.NORMAL
        return grau_obeso

    def _tem_em_parametros(self, parametro):
        return parametro in self.params and self.params[parametro]

    def _tem_em_calculos(self, calculo):
        return calculo in self.calculos and self.calculos[calculo]

    def _indice_massa_corporea(self):

        if not self._tem_em_parametros('peso') or not self._tem_em_parametros('altura'):
            return None

        peso = float(self.params.get('peso'))
        altura = float(self.params.get('altura'))

        self.calculos['indice_massa_corporea'] = peso / pow(altura / 100, 2)

    def _superficie_corporal(self):
        if not self._tem_em_parametros('peso') or not self._tem_em_parametros('altura'):
            return None

        peso = float(self.params.get('peso'))
        altura = float(self.params.get('altura'))
        self.calculos['superficie_corporal'] = 0.007184 * pow(altura, 0.725) * pow(peso, 0.425)

    def _idade(self):
        if not self._tem_em_parametros('paciente_data_nascimento'):
            return None

        data = date.today()
        if 'data' in self.params and self.params['data']:
            data = datetime.strptime(self.params['data'], '%d/%m/%Y')

        paciente_data_nascimento = datetime.strptime(self.params['paciente_data_nascimento'], '%d/%m/%Y')
        rdelta = relativedelta(data, paciente_data_nascimento)

        idade = rdelta.years
        unidade = 'anos'
        if rdelta.years == 0:
            idade = rdelta.months
            unidade = 'meses'

        self.calculos['idade'] = '%s %s' % (idade, unidade)

    def _relacao_septo_parede(self):
        if not self._tem_em_parametros('distancia_septo') or not self._tem_em_parametros('distancia_parede'):
            return None

        distancia_septo = float(self.params.get('distancia_septo'))
        distancia_parede = float(self.params.get('distancia_parede'))

        self.calculos['relacao_septo_parede'] = distancia_septo / distancia_parede

    def _volume_diastolico_final_ve(self):
        if not self._tem_em_parametros('diametro_diastolico_ve'):
            return None

        diametro_diastolico_ve = float(self.params.get('diametro_diastolico_ve'))
        self.calculos['volume_diastolico_final_ve'] = (7 / (2.4 + diametro_diastolico_ve / 10)) * pow(diametro_diastolico_ve / 10, 3)

    def _volume_ae_pela_sc(self):
        if not self._tem_em_parametros('volume_ae') or not self._tem_em_calculos('superficie_corporal'):
            return None

        superficie_corporal = self.calculos['superficie_corporal']
        volume_ae = float(self.params.get('volume_ae'))

        self.calculos['volume_ae_pela_sc'] = volume_ae / superficie_corporal

    def _volume_ae_pela_altura(self):
        if not self._tem_em_parametros('volume_ae') or not self._tem_em_parametros('altura'):
            return None

        altura = float(self.params.get('altura'))
        volume_ae = float(self.params.get('volume_ae'))

        self.calculos['volume_ae_pela_altura'] = volume_ae / pow((altura / 100), 2)

    def _volume_ad_pela_sc(self):
        if not self._tem_em_parametros('volume_ad') or not self._tem_em_calculos('superficie_corporal'):
            return None

        superficie_corporal = self.calculos['superficie_corporal']
        volume_ad = float(self.params.get('volume_ad'))

        self.calculos['volume_ad_pela_sc'] = volume_ad / superficie_corporal

    def _volume_sistolico_final_ve(self):
        if not self._tem_em_parametros('diametro_sistolico_ve'):
            return None

        diametro_sistolico_ve = float(self.params.get('diametro_sistolico_ve'))

        self.calculos['volume_sistolico_final_ve'] = (7 / (2.4 + diametro_sistolico_ve / 10)) * pow(diametro_sistolico_ve / 10, 3)

    def _volume_sistolico_ve(self):
        if not self._tem_em_calculos('volume_diastolico_final_ve') or not self._tem_em_calculos('volume_sistolico_final_ve'):
            return None

        volume_diastolico_final_ve = self.calculos['volume_diastolico_final_ve']
        volume_sistolico_final_ve = self.calculos['volume_sistolico_final_ve']

        self.calculos['volume_sistolico_ve'] = volume_diastolico_final_ve - volume_sistolico_final_ve

    def _fracao_ejecao(self):
        if not self._tem_em_calculos('volume_diastolico_final_ve') or not self._tem_em_calculos('volume_sistolico_ve'):
            return None

        volume_diastolico_final_ve = self.calculos['volume_diastolico_final_ve']
        volume_sistolico_ve = self.calculos['volume_sistolico_ve']

        self.calculos['fracao_ejecao'] = (volume_sistolico_ve / volume_diastolico_final_ve) * 100

    def _fracao_encurtamento(self):
        if not self._tem_em_parametros('diametro_diastolico_ve') or not self._tem_em_parametros('diametro_sistolico_ve'):
            return None

        diametro_diastolico_ve = float(self.params.get('diametro_diastolico_ve'))
        diametro_sistolico_ve = float(self.params.get('diametro_sistolico_ve'))

        self.calculos['fracao_encurtamento'] = (diametro_diastolico_ve - diametro_sistolico_ve) / diametro_diastolico_ve * 100

    def _massa_ve(self):
        if not self._tem_em_parametros('diametro_diastolico_ve') or not self._tem_em_parametros('distancia_septo') or not self._tem_em_parametros('distancia_parede'):
             return None

        diametro_diastolico_ve = float(self.params.get('diametro_diastolico_ve'))
        distancia_septo = float(self.params.get('distancia_septo'))
        distancia_parede = float(self.params.get('distancia_parede'))

        parte_um = pow(
            (diametro_diastolico_ve / 10) +
            (distancia_septo / 10) +
            (distancia_parede / 10), 3
        )
        parte_dois = pow((diametro_diastolico_ve / 10), 3)

        self.calculos['massa_ve'] = 0.8 * 1.04 * (parte_um - parte_dois) + 0.6

    def _indice_massa(self):
        if not self._tem_em_calculos('massa_ve') or not self._tem_em_calculos('superficie_corporal'):
             return None

        massa_ve = self.calculos['massa_ve']
        superficie_corporal = self.calculos['superficie_corporal']
        self.calculos['indice_massa'] = massa_ve / superficie_corporal

    def _indice_massa_pela_altura(self):
        if not self._tem_em_calculos('massa_ve') or not self._tem_em_parametros('altura'):
             return None

        massa_ve = self.calculos['massa_ve']
        altura = float(self.params.get('altura'))
        self.calculos['indice_massa_pela_altura'] = massa_ve / pow((altura / 100), 2.7)

    def _espessura_relativa(self):
        if not self._tem_em_parametros('diametro_diastolico_ve') or not self._tem_em_parametros('distancia_septo') or not self._tem_em_parametros('distancia_parede'):
            return None

        distancia_septo = float(self.params.get('distancia_septo'))
        distancia_parede = float(self.params.get('distancia_parede'))
        diametro_diastolico_ve = float(self.params.get('diametro_diastolico_ve'))
        self.calculos['espessura_relativa'] = ((distancia_septo / 10) + (distancia_parede / 10)) / (diametro_diastolico_ve / 10)

    def _espessura_relativa_vd(self):
        if not self._tem_em_parametros('espessura_vd') or not self._tem_em_parametros('diametro_basal_vd'):
            return None

        espessura_vd = float(self.params.get('espessura_vd'))
        diametro_basal_vd = float(self.params.get('diametro_basal_vd'))
        self.calculos['espessura_relativa_vd'] = espessura_vd / diametro_basal_vd

    def _relacao_ae_ao(self):
        if not self._tem_em_parametros('diametro_ae') or not self._tem_em_parametros('diametro_aorta'):
            return None

        diametro_ae = float(self.params.get('diametro_ae'))
        diametro_aorta = float(self.params.get('diametro_aorta'))
        self.calculos['relacao_ae_ao'] = diametro_ae / diametro_aorta

    def _relacao_ee(self):
        if not self._tem_em_parametros('onda_e_mitral') or not self._tem_em_parametros('onda_e_tissular'):
            return None

        onda_e_mitral = float(self.params.get('onda_e_mitral'))
        onda_e_tissular = float(self.params.get('onda_e_tissular'))
        self.calculos['relacao_ee'] = onda_e_mitral / onda_e_tissular

    def _relacao_ee_septal(self):
        if not self._tem_em_parametros('onda_e_mitral') or not self._tem_em_parametros('onda_e_septal'):
            return None

        onda_e_mitral = float(self.params.get('onda_e_mitral'))
        onda_e_septal = float(self.params.get('onda_e_septal'))
        self.calculos['relacao_ee_septal'] = onda_e_mitral / onda_e_septal

    def _relacao_ee_media(self):
        if not self._tem_em_parametros('onda_e_mitral') or not self._tem_em_parametros('onda_e_septal') or not self._tem_em_parametros('onda_e_tissular'):
            return None

        onda_e_mitral = float(self.params.get('onda_e_mitral'))
        onda_e_tissular = float(self.params.get('onda_e_tissular'))
        onda_e_septal = float(self.params.get('onda_e_septal'))
        self.calculos['relacao_ee_media'] = onda_e_mitral / ((onda_e_tissular + onda_e_septal) / 2)

    def _relacao_ea(self):
        if not self._tem_em_parametros('onda_e_mitral') or not self._tem_em_parametros('onda_a_mitral'):
            return None

        onda_e_mitral = float(self.params.get('onda_e_mitral'))
        onda_a_mitral = float(self.params.get('onda_a_mitral'))
        self.calculos['relacao_ea'] = onda_e_mitral / onda_a_mitral

    def _pressao_capilar_pulmonar(self):
        if not self._tem_em_calculos('relacao_ee_media'):
            return None

        self.calculos['pressao_capilar_pulmonar'] = 1.24 * self.calculos['relacao_ee_media'] + 1.9

    def _pressao_capilar_pulmonar_vp(self):
        if not self._tem_em_parametros('onda_e_mitral') or not self._tem_em_parametros('velocidade_propagacao_ve'):
            return None

        onda_e_mitral = float(self.params.get('onda_e_mitral'))
        velocidade_propagacao_ve = float(self.params.get('velocidade_propagacao_ve'))
        self.calculos['pressao_capilar_pulmonar_vp'] = 5.7 * (onda_e_mitral / velocidade_propagacao_ve) + 4.6

    def _stress_parietal_sistolico(self):
        if not self._tem_em_parametros('pressao_sistolica') or \
            not self._tem_em_parametros('esp_sistolica_septo') or \
                not self._tem_em_parametros('esp_sistolica_parede') or \
                    not self._tem_em_parametros('diametro_sistolico_ve'):
            return None

        pressao_sistolica = float(self.params.get('pressao_sistolica'))
        esp_sistolica_septo = float(self.params.get('esp_sistolica_septo'))
        esp_sistolica_parede = float(self.params.get('esp_sistolica_parede'))
        diametro_sistolico_ve = float(self.params.get('diametro_sistolico_ve'))

        self.calculos['stress_parietal_sistolico'] = pressao_sistolica * (diametro_sistolico_ve / 2) / \
                (esp_sistolica_septo + esp_sistolica_parede / 2)

    def _resistencia_vascular_pulmonar(self):
        if not self._tem_em_parametros('velocidade_regurgitacao') or not self._tem_em_parametros('integral_vsvd'):
            return None

        velocidade_regurgitacao = float(self.params.get('velocidade_regurgitacao'))
        integral_vsvd = float(self.params.get('integral_vsvd'))

        self.calculos['resistencia_vascular_pulmonar'] = (velocidade_regurgitacao / integral_vsvd * 10 + 0.16) * 1

    def _resistencia_vascular_pulmonar_2(self):
        if not self._tem_em_parametros('velocidade_regurgitacao') or not self._tem_em_parametros('integral_vsvd'):
            return None

        velocidade_regurgitacao = float(self.params.get('velocidade_regurgitacao'))
        integral_vsvd = float(self.params.get('integral_vsvd'))

        self.calculos['resistencia_vascular_pulmonar2'] = (velocidade_regurgitacao / integral_vsvd * 10 + 0.16) * 80

    def _diametro_aorta_pela_sc(self):
        if not self._tem_em_parametros('diametro_aorta') or not self._tem_em_calculos('superficie_corporal'):
            return None

        superficie_corporal = self.calculos['superficie_corporal']
        diametro_aorta = float(self.params.get('diametro_aorta'))

        self.calculos['diametro_aorta_pela_sc'] = diametro_aorta / superficie_corporal

    def _diametro_ae_pela_sc(self):
        if not self._tem_em_parametros('diametro_ae') or not self._tem_em_calculos('superficie_corporal'):
            return None

        superficie_corporal = self.calculos['superficie_corporal']
        diametro_ae = float(self.params.get('diametro_ae'))

        self.calculos['diametro_ae_pela_sc'] = diametro_ae / superficie_corporal

    def _diametro_diastolico_ve_pela_sc(self):
        if not self._tem_em_parametros('diametro_diastolico_ve') or not self._tem_em_calculos('superficie_corporal'):
            return None

        superficie_corporal = self.calculos['superficie_corporal']
        diametro_diastolico_ve = float(self.params.get('diametro_diastolico_ve'))

        self.calculos['diametro_diastolico_ve_pela_sc'] = diametro_diastolico_ve / superficie_corporal

    def _diametro_sistolico_ve_pela_sc(self):
        if not self._tem_em_parametros('diametro_sistolico_ve') or not self._tem_em_calculos('superficie_corporal'):
            return None

        superficie_corporal = self.calculos['superficie_corporal']
        diametro_sistolico_ve = float(self.params.get('diametro_sistolico_ve'))

        self.calculos['diametro_sistolico_ve_pela_sc'] = diametro_sistolico_ve / superficie_corporal

    def _volume_diastolico_final_ve_pela_sc(self):
        if not self._tem_em_calculos('volume_diastolico_final_ve') or not self._tem_em_calculos('superficie_corporal'):
            return None

        superficie_corporal = self.calculos['superficie_corporal']
        volume_diastolico_final_ve = self.calculos['volume_diastolico_final_ve']

        self.calculos['volume_diastolico_final_ve_pela_sc'] = volume_diastolico_final_ve / superficie_corporal

    def _volume_sistolico_final_ve_pela_sc(self):
        if not self._tem_em_calculos('volume_sistolico_final_ve') or not self._tem_em_calculos('superficie_corporal'):
            return None

        superficie_corporal = self.calculos['superficie_corporal']
        volume_sistolico_final_ve = self.calculos['volume_sistolico_final_ve']

        self.calculos['volume_sistolico_final_ve_pela_sc'] = volume_sistolico_final_ve / superficie_corporal

    def _massa_ve_pela_sc(self):
        if not self._tem_em_calculos('massa_ve') or not self._tem_em_calculos('superficie_corporal'):
            return None

        superficie_corporal = self.calculos['superficie_corporal']
        massa_ve = self.calculos['massa_ve']

        self.calculos['massa_ve_pela_sc'] = massa_ve / superficie_corporal

    def _massa_ve_2d_pela_sc(self):
        if not self._tem_em_parametros('massa_ve_2d') or not self._tem_em_calculos('superficie_corporal'):
            return None

        superficie_corporal = self.calculos['superficie_corporal']
        massa_ve_2d = float(self.params.get('massa_ve_2d'))

        self.calculos['massa_ve_2d_pela_sc'] = massa_ve_2d / superficie_corporal

    def _diametro_vsvd_pela_sc(self):
        if not self._tem_em_parametros('diametro_vsvd') or not self._tem_em_calculos('superficie_corporal'):
            return None

        superficie_corporal = self.calculos['superficie_corporal']
        diametro_vsvd = float(self.params.get('diametro_vsvd'))

        self.calculos['diametro_vsvd_pela_sc'] = diametro_vsvd / superficie_corporal

    def _diametro_basal_vd_pela_sc(self):
        if not self._tem_em_parametros('diametro_basal_vd') or not self._tem_em_calculos('superficie_corporal'):
            return None

        superficie_corporal = self.calculos['superficie_corporal']
        diametro_basal_vd = float(self.params.get('diametro_basal_vd'))

        self.calculos['diametro_basal_vd_pela_sc'] = diametro_basal_vd / superficie_corporal

    def _volume_sistolico_ve_pela_sc(self):
        if not self._tem_em_calculos('volume_sistolico_ve') or not self._tem_em_calculos('superficie_corporal'):
            return None

        superficie_corporal = self.calculos['superficie_corporal']
        volume_sistolico_ve = self.calculos['volume_sistolico_ve']

        self.calculos['volume_sistolico_ve_pela_sc'] = volume_sistolico_ve / superficie_corporal

    def calcular(self):
        self._indice_massa_corporea()
        self._superficie_corporal()
        self._idade()
        self._relacao_septo_parede()
        self._volume_diastolico_final_ve()
        self._volume_ae_pela_sc()
        self._volume_ae_pela_altura()
        self._volume_ad_pela_sc()
        self._volume_sistolico_final_ve()
        self._volume_sistolico_ve()
        self._volume_sistolico_ve_pela_sc()
        self._fracao_ejecao()
        self._fracao_encurtamento()
        self._massa_ve()
        self._indice_massa()
        self._indice_massa_pela_altura()
        self._espessura_relativa()
        self._espessura_relativa_vd()
        self._relacao_ae_ao()
        self._relacao_ee()
        self._relacao_ee_septal()
        self._relacao_ee_media()
        self._relacao_ea()
        self._pressao_capilar_pulmonar()
        self._pressao_capilar_pulmonar_vp()
        self._stress_parietal_sistolico()
        self._resistencia_vascular_pulmonar()
        self._resistencia_vascular_pulmonar_2()
        self._diametro_aorta_pela_sc()
        self._diametro_ae_pela_sc()
        self._diametro_diastolico_ve_pela_sc()
        self._diametro_sistolico_ve_pela_sc()
        self._volume_diastolico_final_ve_pela_sc()
        self._volume_sistolico_final_ve_pela_sc()
        self._massa_ve_pela_sc()
        self._massa_ve_2d_pela_sc()
        self._diametro_basal_vd_pela_sc()
        self._diametro_vsvd_pela_sc()
        return self.calculos

    def formatar(self, valor):
        if isinstance(valor, float):
            value = '%.2f' % valor
            return value.replace('.', ',')
        return valor

    def _get_grau(self, field, valor):
        sexo = self.params['paciente_sexo']
        if not field in Ecocardiograma.GRAUS_MASCULINO or not field in Ecocardiograma.GRAUS_FEMININO:
            return None

        if field == 'tac_pulmonar':
            return self._grau_tac_pulmonar(valor)

        if field == 'indice_massa_corporea':
            return self._grau_indice_massa_corporea(valor)

        if field in ['onda_e_tissular', 'onda_e_septal']:
            return self._grau_com_guideline_2025(field, valor)

        graus = Graus(Ecocardiograma.GRAUS_MASCULINO[field], Ecocardiograma.GRAUS_FEMININO[field])
        return graus.get_grau(sexo, valor)

    def montar(self):
        if not 'paciente_sexo' in self.params or not self.params['paciente_sexo']:
            return {}

        sexo = self.params['paciente_sexo']
        referencias = Ecocardiograma.REFERENCIAS_FEMININA
        if sexo.upper() == Graus.SEXO_MASCULINO.upper():
            referencias = Ecocardiograma.REFERENCIAS_MASCULINA

        self.calcular()

        resposta = {}
        for field, referencia in referencias.items():
            parametro = self.params.get(field, None)
            if parametro is not None and parametro != '':
                parametro = float(parametro)

            guideline_2025 = True
            if 'guideline_ase_2025' in self.params:
                guideline_2025 = self.params['guideline_ase_2025'] == "true"

            if field == 'onda_e_septal' and guideline_2025:
                referencia = Ecocardiograma.ONDA_E_SEPTAL_GUIDELINE_2025

            if field == 'onda_e_tissular' and guideline_2025:
                referencia = Ecocardiograma.ONDA_E_TISSULAR_GUIDELINE_2025

            valor = parametro or self.calculos.get(field, None)
            grau = self._get_grau(field, valor)
            resposta[field] = [referencia, grau, self.formatar(valor)]

        for field, value in self.calculos.items():
            if field not in resposta:
                resposta[field] = [None, None, self.formatar(value)]
        return resposta
