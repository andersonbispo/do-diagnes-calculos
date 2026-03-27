import sys
import math
import unittest
from datetime import date
from decimal import Decimal
from pathlib import Path

sys.modules.pop('calculos', None)
sys.path.insert(0, str(Path(__file__).parent.parent / 'calculos/packages/exame/eco_fetal'))
from calculos import EcoFetal, FetalZScore, FATORES_LOG, FATORES_POLY, _grau_zscore


class TestFetalZScoreEGA(unittest.TestCase):

    def test_ega_from_semanas_dias(self):
        fz = FetalZScore(semanas=28, dias=3)
        # 28 + round(3/7, 1) = 28 + 0.4 = 28.4
        self.assertAlmostEqual(fz.ega, 28.4, places=1)

    def test_ega_from_femur(self):
        # femur 52mm → ~30 weeks
        fz = FetalZScore(femur=Decimal('52'))
        self.assertIsNotNone(fz.ega)
        self.assertGreater(fz.ega, 25)
        self.assertLess(fz.ega, 35)

    def test_ega_none_when_no_input(self):
        fz = FetalZScore()
        self.assertIsNone(fz.ega)

    def test_lmp_computed(self):
        fz = FetalZScore(semanas=28, dias=0, data=date(2026, 3, 16))
        # LMP = 2026-03-16 - 196 days (28*7)
        self.assertIsNotNone(fz.lmp)
        total_days = (date(2026, 3, 16) - fz.lmp).days
        self.assertEqual(total_days, 28 * 7)

    def test_edd_computed(self):
        fz = FetalZScore(semanas=28, dias=0, data=date(2026, 3, 16))
        # EDD = 2026-03-16 + 12*7 days (40-28=12 weeks remaining)
        self.assertIsNotNone(fz.edd)
        days_ahead = (fz.edd - date(2026, 3, 16)).days
        self.assertEqual(days_ahead, 12 * 7)

    def test_semanas_dias_from_femur(self):
        fz = FetalZScore(femur=Decimal('52'))
        self.assertIsNotNone(fz.semanas)
        self.assertIsNotNone(fz.dias)


class TestFetalZScoreCalculo(unittest.TestCase):

    def test_zscore_log_type(self):
        """Valva mitral uses log-linear formula."""
        fz = FetalZScore(semanas=28, dias=0)
        fatores = FATORES_LOG['valva_mitral']
        zscore = fz.calcular_log(fatores, Decimal('10.0'))  # 10mm
        self.assertIsNotNone(zscore)
        self.assertIsInstance(zscore, Decimal)

    def test_zscore_poly_type(self):
        """Fracao encurtamento uses polynomial formula."""
        fz = FetalZScore(semanas=28, dias=0)
        fatores = FATORES_POLY['fracao_encurtamento']
        zscore = fz.calcular_poly(fatores, Decimal('35'))
        self.assertIsNotNone(zscore)

    def test_zscore_zero_param_returns_none(self):
        fz = FetalZScore(semanas=28, dias=0)
        zscore = fz.calcular_log(FATORES_LOG['valva_mitral'], Decimal('0'))
        self.assertIsNone(zscore)

    def test_zscore_no_ega_returns_none(self):
        fz = FetalZScore()
        zscore = fz.calcular_log(FATORES_LOG['valva_mitral'], Decimal('10'))
        self.assertIsNone(zscore)

    def test_normal_range_log(self):
        fz = FetalZScore(semanas=28, dias=0)
        ref = fz.normal_range_log(FATORES_LOG['valva_mitral'])
        self.assertIn(' - ', ref)

    def test_velocity_conversion(self):
        """Velocity fields: param in cm/s divided by 100 before z-score calc."""
        fz = FetalZScore(semanas=28, dias=0)
        # 90 cm/s → 0.90 m/s for polynomial formula
        zscore_direct = fz.calcular_poly(FATORES_POLY['velocidade_aortica'], Decimal('90') / 100)
        zscore_via_montar = EcoFetal({'semanas': '28', 'dias': '0', 'velocidade_aortica': '90'}).montar()
        z_from_montar = float(zscore_via_montar['velocidade_aortica'][2].replace(',', '.'))
        self.assertAlmostEqual(float(zscore_direct), z_from_montar, places=2)


class TestEcoFetalGrau(unittest.TestCase):

    def test_grau_normal(self):
        self.assertEqual(_grau_zscore(Decimal('0.0')), 'normal')
        self.assertEqual(_grau_zscore(Decimal('1.99')), 'normal')
        self.assertEqual(_grau_zscore(Decimal('-1.99')), 'normal')

    def test_grau_discreto(self):
        self.assertEqual(_grau_zscore(Decimal('2.5')), 'discreto')
        self.assertEqual(_grau_zscore(Decimal('-2.5')), 'discreto')

    def test_grau_moderado(self):
        self.assertEqual(_grau_zscore(Decimal('3.5')), 'moderado')

    def test_grau_importante(self):
        self.assertEqual(_grau_zscore(Decimal('4.5')), 'importante')
        self.assertEqual(_grau_zscore(Decimal('-4.5')), 'importante')

    def test_grau_boundary_at_two(self):
        # z = ±2 is NOT normal (strict inequality)
        self.assertEqual(_grau_zscore(Decimal('2.0')), 'discreto')
        self.assertEqual(_grau_zscore(Decimal('-2.0')), 'discreto')


class TestEcoFetalListReferencias(unittest.TestCase):

    def test_triv_normal(self):
        r = EcoFetal({'semanas': '28', 'dias': '0', 'triv': '40'}).montar()
        self.assertEqual(r['triv'], ['40', 'normal', None, '< 50'])

    def test_triv_alterado(self):
        r = EcoFetal({'semanas': '28', 'dias': '0', 'triv': '60'}).montar()
        self.assertEqual(r['triv'][1], 'alterado')

    def test_frequencia_cardiaca_normal(self):
        r = EcoFetal({'semanas': '28', 'dias': '0', 'frequencia_cardiaca': '150'}).montar()
        self.assertEqual(r['frequencia_cardiaca'][1], 'normal')

    def test_frequencia_cardiaca_alterado_low(self):
        r = EcoFetal({'semanas': '28', 'dias': '0', 'frequencia_cardiaca': '100'}).montar()
        self.assertEqual(r['frequencia_cardiaca'][1], 'alterado')

    def test_frequencia_cardiaca_alterado_high(self):
        r = EcoFetal({'semanas': '28', 'dias': '0', 'frequencia_cardiaca': '200'}).montar()
        self.assertEqual(r['frequencia_cardiaca'][1], 'alterado')


class TestEcoFetalRelacaoEA(unittest.TestCase):

    def test_relacao_ea_reference_changes_with_ega(self):
        # EGA ≤ 12: '< 0,5' ; 12 < EGA ≤ 24: '< 0,7' ; 24 < EGA ≤ 45: '< 0,8'
        r_early = EcoFetal({'semanas': '10', 'dias': '0', 'relacao_ea': '0.4'}).montar()
        r_mid = EcoFetal({'semanas': '20', 'dias': '0', 'relacao_ea': '0.6'}).montar()
        r_late = EcoFetal({'semanas': '30', 'dias': '0', 'relacao_ea': '0.7'}).montar()
        self.assertEqual(r_early['relacao_ea'][3], '< 0,5')
        self.assertEqual(r_mid['relacao_ea'][3], '< 0,7')
        self.assertEqual(r_late['relacao_ea'][3], '< 0,8')

    def test_relacao_ea_grau_normal(self):
        r = EcoFetal({'semanas': '30', 'dias': '0', 'relacao_ea': '0.5'}).montar()
        self.assertEqual(r['relacao_ea'][1], 'normal')

    def test_relacao_ea_grau_aumentado(self):
        r = EcoFetal({'semanas': '30', 'dias': '0', 'relacao_ea': '1.5'}).montar()
        self.assertEqual(r['relacao_ea'][1], 'aumentado')


class TestEcoFetalOutputFormat(unittest.TestCase):

    def test_zscore_field_format(self):
        r = EcoFetal({'semanas': '28', 'dias': '0', 'valva_mitral': '9.0'}).montar()
        self.assertIn('valva_mitral', r)
        val = r['valva_mitral']
        self.assertEqual(len(val), 4)
        self.assertIsNotNone(val[0])  # formatted value
        self.assertIsNotNone(val[1])  # grau
        self.assertIsNotNone(val[2])  # zscore string
        self.assertIn(' - ', val[3])  # reference range

    def test_lmp_edd_plain_values(self):
        r = EcoFetal({'semanas': '28', 'dias': '0', 'data': '16/03/2026'}).montar()
        self.assertIn('lmp', r)
        self.assertIn('edd', r)
        # Plain strings, not arrays
        self.assertIsInstance(r['lmp'], str)
        self.assertIsInstance(r['edd'], str)

    def test_lmp_not_overwritten_if_present(self):
        r = EcoFetal({
            'semanas': '28', 'dias': '0',
            'lmp': '01/01/2026',
        }).montar()
        # lmp was provided by user → should NOT be in result (we don't overwrite)
        self.assertNotIn('lmp', r)

    def test_no_ega_no_zscore_fields(self):
        r = EcoFetal({'valva_mitral': '9.0'}).montar()
        # Without EGA, no z-scores
        self.assertNotIn('valva_mitral', r)

    def test_value_formatted_with_comma(self):
        r = EcoFetal({'semanas': '28', 'dias': '0', 'valva_mitral': '9.5'}).montar()
        self.assertIn(',', r['valva_mitral'][0])  # Brazilian decimal separator

    def test_empty_args(self):
        r = EcoFetal({}).montar()
        self.assertEqual(r, {})


if __name__ == '__main__':
    unittest.main()
