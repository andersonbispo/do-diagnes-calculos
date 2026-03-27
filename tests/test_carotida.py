import sys
import unittest
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / 'calculos/packages/exame/carotida'))
from calculos import Carotida


class TestCarotidaIR(unittest.TestCase):

    def _ir(self, args):
        return Carotida(args).montar()

    def test_ir_acc_direita(self):
        r = self._ir({'acc_vps_direita': '100', 'acc_vpd_direita': '40'})
        self.assertIn('ir_acc_direita', r)
        val = r['ir_acc_direita']
        self.assertEqual(val[0], '0,60')   # (100-40)/100
        self.assertIsNone(val[1])

    def test_ir_zero_vps_returns_zero(self):
        r = self._ir({'acc_vps_direita': '0', 'acc_vpd_direita': '40'})
        # VPS == 0 → IR = 0
        self.assertIn('ir_acc_direita', r)
        self.assertEqual(r['ir_acc_direita'][0], '0,00')

    def test_ir_missing_vpd_omitted(self):
        r = self._ir({'acc_vps_direita': '100'})
        self.assertNotIn('ir_acc_direita', r)

    def test_ir_missing_vps_omitted(self):
        r = self._ir({'acc_vpd_direita': '40'})
        self.assertNotIn('ir_acc_direita', r)

    def test_all_segments(self):
        args = {}
        for art in ('acc', 'aci', 'ace', 'ave'):
            for lado in ('direita', 'esquerda'):
                args[f'{art}_vps_{lado}'] = '120'
                args[f'{art}_vpd_{lado}'] = '60'
        r = Carotida(args).montar()
        for art in ('acc', 'aci', 'ace', 'ave'):
            for lado in ('direita', 'esquerda'):
                self.assertIn(f'ir_{art}_{lado}', r)


class TestCarotidaRazao(unittest.TestCase):

    def test_razao_aci_acc(self):
        r = Carotida({'aci_vps_direita': '150', 'acc_vps_direita': '100'}).montar()
        self.assertIn('razao_aci_acc_direita', r)
        self.assertEqual(r['razao_aci_acc_direita'][0], '1,50')

    def test_razao_zero_acc_omitted(self):
        r = Carotida({'aci_vps_direita': '150', 'acc_vps_direita': '0'}).montar()
        self.assertNotIn('razao_aci_acc_direita', r)

    def test_razao_both_zero_returns_zero(self):
        r = Carotida({'aci_vps_direita': '0', 'acc_vps_direita': '0'}).montar()
        self.assertIn('razao_aci_acc_direita', r)
        self.assertEqual(r['razao_aci_acc_direita'][0], '0,00')

    def test_razao_esquerda(self):
        r = Carotida({'aci_vps_esquerda': '200', 'acc_vps_esquerda': '100'}).montar()
        self.assertIn('razao_aci_acc_esquerda', r)
        self.assertEqual(r['razao_aci_acc_esquerda'][0], '2,00')


class TestCarotidaBiometria(unittest.TestCase):

    def test_imc_normal_male(self):
        r = Carotida({'altura': '170', 'peso': '70', 'paciente_sexo': 'M'}).montar()
        self.assertIn('indice_massa_corporea', r)
        imc_val = r['indice_massa_corporea']
        self.assertEqual(imc_val[1], 'normal')   # IMC ~24.2

    def test_imc_obeso_male(self):
        r = Carotida({'altura': '170', 'peso': '100', 'paciente_sexo': 'M'}).montar()
        self.assertEqual(r['indice_massa_corporea'][1], 'obeso')  # IMC ~34.6

    def test_imc_obesa_female(self):
        r = Carotida({'altura': '160', 'peso': '90', 'paciente_sexo': 'F'}).montar()
        self.assertEqual(r['indice_massa_corporea'][1], 'obesa')  # IMC ~35.2

    def test_imc_format(self):
        r = Carotida({'altura': '175', 'peso': '80', 'paciente_sexo': 'M'}).montar()
        imc = r['indice_massa_corporea']
        # [formatted_value, grau, None, reference]
        self.assertEqual(len(imc), 4)
        self.assertIsNotNone(imc[0])
        self.assertIsNone(imc[2])
        self.assertEqual(imc[3], '< 30')

    def test_superficie_corporal(self):
        r = Carotida({'altura': '170', 'peso': '70'}).montar()
        self.assertIn('superficie_corporal', r)
        # Mosteller: sqrt(70*170/3600) ≈ 1.82
        sc = float(r['superficie_corporal'].replace(',', '.'))
        self.assertAlmostEqual(sc, 1.82, places=1)

    def test_idade_from_data_nascimento(self):
        r = Carotida({
            'paciente_data_nascimento': '16/03/1986',
            'data': '16/03/2026',
        }).montar()
        self.assertEqual(r['idade'], '40')

    def test_missing_altura_no_sc(self):
        r = Carotida({'peso': '70'}).montar()
        self.assertNotIn('superficie_corporal', r)
        self.assertNotIn('indice_massa_corporea', r)


class TestCarotidaEmpty(unittest.TestCase):

    def test_empty_args(self):
        r = Carotida({}).montar()
        self.assertEqual(r, {})

    def test_comma_decimal_separator(self):
        r = Carotida({'acc_vps_direita': '100,5', 'acc_vpd_direita': '50,5'}).montar()
        self.assertIn('ir_acc_direita', r)
        val = float(r['ir_acc_direita'][0].replace(',', '.'))
        self.assertAlmostEqual(val, (100.5 - 50.5) / 100.5, places=2)


if __name__ == '__main__':
    unittest.main()
