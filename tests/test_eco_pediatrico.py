import sys
import unittest
from decimal import Decimal
from pathlib import Path

sys.modules.pop('calculos', None)
sys.path.insert(0, str(Path(__file__).parent.parent / 'calculos/packages/exame/eco_pediatrico'))
from calculos import (
    EcoPediatrico, _bsa_haycock, _fracao_ejecao, _fracao_encurtamento,
    _massa_ve, _zscore_alfa, _zscore_intercept, _grau_zscore, _grau_crescente,
    _zscore_tac_pulmonar, _grau_tac_pulmonar, _zscore_tabela, _zscore_tabela_idade,
    _table_lookup_by_age, TAPSE_TABELA_IDADE, ONDA_S_TABELA_IDADE,
    FATORES_ALFA, FATORES_INTERCEPT,
)


ARGS_BASE = {
    'altura': '100',
    'peso': '15',
    'paciente_data_nascimento': '16/03/2020',
    'paciente_sexo': 'M',
    'data': '16/03/2026',
}


class TestBSAHaycock(unittest.TestCase):

    def test_known_value(self):
        # Haycock: 0.024265 * 100^0.3964 * 15^0.5378 ≈ 0.646
        sc = _bsa_haycock('100', '15')
        self.assertAlmostEqual(float(sc), 0.646, places=2)

    def test_missing_inputs_returns_none(self):
        self.assertIsNone(_bsa_haycock(None, '15'))
        self.assertIsNone(_bsa_haycock('100', None))

    def test_zero_inputs_returns_none(self):
        self.assertIsNone(_bsa_haycock('0', '15'))
        self.assertIsNone(_bsa_haycock('100', '0'))


class TestComputedValues(unittest.TestCase):

    def test_fracao_ejecao(self):
        # VE_diastole=35mm, VE_sistole=22mm
        fe = _fracao_ejecao('35', '22')
        self.assertIsNotNone(fe)
        # Teichholz: roughly 65-70% for these values
        self.assertGreater(float(fe), 50)
        self.assertLess(float(fe), 90)

    def test_fracao_encurtamento(self):
        fenc = _fracao_encurtamento('35', '22')
        # (35-22)/35 * 100 ≈ 37.1%
        self.assertAlmostEqual(float(fenc), (35 - 22) / 35 * 100, places=1)

    def test_fracao_encurtamento_zero_diastole(self):
        self.assertIsNone(_fracao_encurtamento('0', '22'))

    def test_massa_ve(self):
        massa = _massa_ve('35', '6', '5.5')
        self.assertIsNotNone(massa)
        # Should be a positive value in grams
        self.assertGreater(float(massa), 0)

    def test_massa_ve_missing_param(self):
        self.assertIsNone(_massa_ve(None, '6', '5.5'))
        self.assertIsNone(_massa_ve('35', None, '5.5'))
        self.assertIsNone(_massa_ve('35', '6', None))


class TestAlfaZScore(unittest.TestCase):

    def test_zscore_anel_tricuspide(self):
        sc = _bsa_haycock('100', '15')
        fatores = FATORES_ALFA['anel_tricuspide']
        # anel = 20mm → 20/10=2.0 cm; z = (2.0/SC^0.5 - 2.36) / 0.29
        z = _zscore_alfa(fatores, Decimal('20'), sc)
        expected = (Decimal('2.0') / sc ** Decimal('0.5') - Decimal('2.36')) / Decimal('0.29')
        self.assertAlmostEqual(float(z), float(round(expected, 2)), places=2)

    def test_zscore_zero_param_returns_none(self):
        sc = _bsa_haycock('100', '15')
        self.assertIsNone(_zscore_alfa(FATORES_ALFA['anel_tricuspide'], Decimal('0'), sc))

    def test_zscore_none_sc_returns_none(self):
        self.assertIsNone(_zscore_alfa(FATORES_ALFA['anel_tricuspide'], Decimal('20'), None))

    def test_zscore_coronary_no_divisor(self):
        # arteria_coronaria_direita has divisor=1 (mm directly)
        sc = _bsa_haycock('150', '40')
        fatores = FATORES_ALFA['arteria_coronaria_direita']
        z = _zscore_alfa(fatores, Decimal('3.5'), sc)
        self.assertIsNotNone(z)

    def test_massa_ve_zscore(self):
        # massa_ve uses computed grams value, not mm → divisor=1
        sc = _bsa_haycock('100', '15')
        fatores = FATORES_ALFA['massa_ve']
        massa = _massa_ve('35', '6', '5.5')
        z = _zscore_alfa(fatores, massa, sc)
        self.assertIsNotNone(z)


class TestInterceptZScore(unittest.TestCase):

    def test_zscore_vd_basal(self):
        sc = _bsa_haycock('100', '15')
        fatores = FATORES_INTERCEPT['vd_basal']
        z = _zscore_intercept(fatores, Decimal('25'), sc)
        self.assertIsNotNone(z)
        # vd_basal=25mm is typical → z should be close to 0
        self.assertGreater(float(z), -3)
        self.assertLess(float(z), 3)

    def test_zscore_zero_returns_none(self):
        sc = _bsa_haycock('100', '15')
        self.assertIsNone(_zscore_intercept(FATORES_INTERCEPT['vd_basal'], Decimal('0'), sc))

    def test_zscore_none_sc_returns_none(self):
        self.assertIsNone(_zscore_intercept(FATORES_INTERCEPT['vd_basal'], Decimal('25'), None))


class TestTableZScore(unittest.TestCase):

    def test_zscore_ve_sistole(self):
        # SC=0.65 → uses SC table, row for 0.65: [1.57, 2.04, 2.51]
        z = _zscore_tabela(Decimal('20'), Decimal('1.57'), Decimal('2.04'), Decimal('2.51'))
        # 20mm = 2.0cm; 2.0 < 2.04 (mean), sd = (2.04 - 1.57)/2 = 0.235
        self.assertIsNotNone(z)
        expected = (Decimal('2.0') - Decimal('2.04')) / ((Decimal('2.04') - Decimal('1.57')) / 2)
        self.assertAlmostEqual(float(z), float(round(expected, 2)), places=2)

    def test_tapse_age_lookup(self):
        fat = _table_lookup_by_age(72, TAPSE_TABELA_IDADE)
        self.assertEqual(fat['mean'], Decimal('1.87'))

    def test_tapse_age_ceiling(self):
        # 70 months → should get age=72 entry (first key >= 70)
        fat = _table_lookup_by_age(70, TAPSE_TABELA_IDADE)
        self.assertEqual(fat['mean'], Decimal('1.87'))

    def test_tapse_zscore(self):
        fat = _table_lookup_by_age(72, TAPSE_TABELA_IDADE)
        # tapse=16mm / 10 = 1.6cm; mean=1.87, below mean → sd from '+2sd'=1.60
        z = _zscore_tabela_idade(Decimal('16'), 10, fat)
        self.assertIsNotNone(z)
        # (1.6 - 1.87) / ((1.87 - 1.60)/2) = -0.27 / 0.135 ≈ -2.0
        self.assertAlmostEqual(float(z), -2.0, places=1)

    def test_onda_s_zscore(self):
        fat = _table_lookup_by_age(72, ONDA_S_TABELA_IDADE)
        # onda_s=11 cm/s, divisor=1, mean=12.3
        z = _zscore_tabela_idade(Decimal('11'), 1, fat)
        self.assertIsNotNone(z)


class TestGrauZScore(unittest.TestCase):

    def test_normal_bounds(self):
        self.assertEqual(_grau_zscore(Decimal('0')), 'normal')
        self.assertEqual(_grau_zscore(Decimal('1.99')), 'normal')
        self.assertEqual(_grau_zscore(Decimal('-1.99')), 'normal')

    def test_boundary_not_normal(self):
        self.assertEqual(_grau_zscore(Decimal('2.0')), 'discreto')
        self.assertEqual(_grau_zscore(Decimal('-2.0')), 'discreto')

    def test_discreto(self):
        self.assertEqual(_grau_zscore(Decimal('2.5')), 'discreto')

    def test_moderado(self):
        self.assertEqual(_grau_zscore(Decimal('3.5')), 'moderado')

    def test_importante(self):
        self.assertEqual(_grau_zscore(Decimal('4.1')), 'importante')


class TestGrauCrescente(unittest.TestCase):

    PSAP = [1, 37, 51, 76]

    def test_normal(self):
        self.assertEqual(_grau_crescente(self.PSAP, 20), 'normal')   # 1-36
        self.assertEqual(_grau_crescente(self.PSAP, 1), 'normal')

    def test_discreto(self):
        self.assertEqual(_grau_crescente(self.PSAP, 37), 'discreto')  # 37-50
        self.assertEqual(_grau_crescente(self.PSAP, 50), 'discreto')

    def test_moderado(self):
        self.assertEqual(_grau_crescente(self.PSAP, 51), 'moderado')  # 51-75

    def test_importante(self):
        self.assertEqual(_grau_crescente(self.PSAP, 76), 'importante')
        self.assertEqual(_grau_crescente(self.PSAP, 100), 'importante')

    def test_below_range(self):
        self.assertEqual(_grau_crescente(self.PSAP, 0), '')


class TestTacPulmonar(unittest.TestCase):

    def test_zscore_formula_male(self):
        from datetime import date
        # Male, 6 years old exactly
        dob = date(2020, 3, 16)
        data = date(2026, 3, 16)
        z = _zscore_tac_pulmonar(Decimal('85'), dob, 'M', data)
        self.assertIsNotNone(z)

    def test_zscore_female_offset(self):
        from datetime import date
        # Female adds 2.02 to the expected value → shifts z down
        dob = date(2020, 3, 16)
        data = date(2026, 3, 16)
        z_m = _zscore_tac_pulmonar(Decimal('100'), dob, 'M', data)
        z_f = _zscore_tac_pulmonar(Decimal('100'), dob, 'F', data)
        # Female denominator is the same, but numerator differs by 2.02
        # z_f < z_m (female mean is higher, so same value is "lower" relatively)
        self.assertLess(float(z_f), float(z_m))

    def test_grau_normal(self):
        self.assertEqual(_grau_tac_pulmonar(Decimal('-1.9')), 'normal')
        self.assertEqual(_grau_tac_pulmonar(Decimal('0')), 'normal')
        self.assertEqual(_grau_tac_pulmonar(Decimal('-2.0')), 'normal')

    def test_grau_sugere_hp(self):
        self.assertEqual(_grau_tac_pulmonar(Decimal('-2.1')), 'sugere_hp')
        self.assertEqual(_grau_tac_pulmonar(Decimal('-5')), 'sugere_hp')

    def test_grau_none_zscore(self):
        self.assertEqual(_grau_tac_pulmonar(None), '')

    def test_no_dob_returns_none(self):
        z = _zscore_tac_pulmonar(Decimal('100'), None, 'M', None)
        self.assertIsNone(z)


class TestEcoPediatricoMontar(unittest.TestCase):

    def _montar(self, extra=None):
        args = dict(ARGS_BASE)
        if extra:
            args.update(extra)
        return EcoPediatrico(args).montar()

    def test_computed_fields_present(self):
        r = self._montar({'ve_diastole': '35', 've_sistole': '22'})
        self.assertIn('superficie_corporal', r)
        self.assertIn('fracao_ejecao_teichholz', r)
        self.assertIn('fracao_encurtamento', r)

    def test_zscore_field_format(self):
        r = self._montar({'anel_tricuspide': '20'})
        self.assertIn('anel_tricuspide', r)
        val = r['anel_tricuspide']
        self.assertEqual(len(val), 4)
        self.assertIsNotNone(val[2])   # z-score string
        self.assertIn(' - ', val[3])   # reference range

    def test_psap_grau_only(self):
        r = self._montar({'psap': '40'})  # discreto
        self.assertIn('psap', r)
        self.assertEqual(r['psap'][1], 'discreto')
        self.assertIsNone(r['psap'][2])   # no z-score

    def test_pmap_normal(self):
        r = self._montar({'pmap': '20'})  # 1-25 → normal
        self.assertEqual(r['pmap'][1], 'normal')

    def test_tac_pulmonar_sugere_hp(self):
        r = self._montar({'tac_pulmonar': '85'})
        self.assertIn('tac_pulmonar', r)
        self.assertEqual(r['tac_pulmonar'][1], 'sugere_hp')

    def test_massa_ve_zscore_uses_computed_value(self):
        # massa_ve z-score should use the computed value (not user input for 'massa_ve')
        r = self._montar({'ve_diastole': '35', 'septo_interventricular': '6', 'parede_posterior': '5.5'})
        self.assertIn('massa_ve', r)
        # result should be array (z-score present), not plain string
        self.assertIsInstance(r['massa_ve'], list)
        self.assertIsNotNone(r['massa_ve'][2])

    def test_no_bsa_no_zscore(self):
        r = EcoPediatrico({'anel_tricuspide': '20'}).montar()
        self.assertNotIn('anel_tricuspide', r)

    def test_no_bsa_still_returns_computed(self):
        # Some computed values don't need BSA
        r = EcoPediatrico({'ve_diastole': '35', 've_sistole': '22'}).montar()
        self.assertIn('fracao_ejecao_teichholz', r)
        self.assertIn('fracao_encurtamento', r)

    def test_debito_sistemico(self):
        r = self._montar({
            'frequencia_cardiaca': '85',
            'diametro_da_vsve': '18',
            'integral_da_vsve': '12',
        })
        self.assertIn('debito_sistemico', r)

    def test_qpqs(self):
        r = self._montar({
            'diametro_da_vsve': '18', 'integral_da_vsve': '12',
            'diametro_da_vsvd': '18', 'integral_da_vsvd': '14',
        })
        self.assertIn('qpqs', r)
        # QP > QS → qpqs > 1
        self.assertGreater(float(r['qpqs'].replace(',', '.')), 1.0)

    def test_relacao_ee_components(self):
        r = self._montar({'onda_e_mitral': '80', 'onda_e_tissular': '10'})
        self.assertIn('relacao_ee', r)
        self.assertAlmostEqual(float(r['relacao_ee'].replace(',', '.')), 8.0, places=1)

    def test_empty_args(self):
        r = EcoPediatrico({}).montar()
        self.assertEqual(r, {})

    def test_comma_decimal_separator(self):
        r = self._montar({'anel_tricuspide': '20,5'})
        self.assertIn('anel_tricuspide', r)

    def test_value_uses_comma(self):
        r = self._montar({'anel_tricuspide': '20'})
        self.assertIn(',', r['anel_tricuspide'][0])


class TestEcoPediatricoTapse(unittest.TestCase):

    def test_tapse_requires_dob(self):
        r = EcoPediatrico({'altura': '100', 'peso': '15', 'tapse': '16'}).montar()
        # No DOB → no tapse z-score
        self.assertNotIn('tapse', r)

    def test_tapse_with_dob(self):
        r = EcoPediatrico({**ARGS_BASE, 'tapse': '16'}).montar()
        self.assertIn('tapse', r)
        self.assertIsNotNone(r['tapse'][2])


if __name__ == '__main__':
    unittest.main()
