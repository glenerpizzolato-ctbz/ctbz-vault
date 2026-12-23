import unittest

from telefone_internacional import BASE, chave_prd, limpar_cnpj, limpar_telefone


class Teste(unittest.TestCase):
    def test_cnpj(self):
        self.assertEqual(limpar_cnpj("11.222.333/0001-81"), "11222333000181")
        self.assertEqual(limpar_cnpj("12.ABC.345/01DE-35"), "12ABC34501DE35")
        for ruim in ("11222333000182", "123", "00000000000000"):
            self.assertRaises(ValueError, limpar_cnpj, ruim)

    def test_telefone(self):
        self.assertEqual(limpar_telefone("+34 600 000 000"), "+34600000000")
        for ruim in ("34600000000", "+5541999999999", "+34abc"):
            self.assertRaises(ValueError, limpar_telefone, ruim)

    def test_chave_so_a_de_prd(self):
        dev = "ATENDIMENTO_ZENDESK_BASE_URL='https://api-dev.contabilizei.com.br/zendesk'\nATENDIMENTO_ZENDESK_API_KEY='dev'\n"
        prd = f'ATENDIMENTO_ZENDESK_BASE_URL="{BASE}"\nATENDIMENTO_ZENDESK_API_KEY="prd"\n'
        self.assertEqual(chave_prd(dev + prd), "prd")
        self.assertEqual(chave_prd(prd + dev), "prd")
        self.assertRaises(ValueError, chave_prd, dev)


if __name__ == "__main__":
    unittest.main()
