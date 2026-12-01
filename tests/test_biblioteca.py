import pytest
from biblioteca import cpf_com_pontinhos, decimal_ao_jeito_brasileiro, ler_json

'''retestar aqui a biblioteca do dados_bancarios.json, atualização de dez/26, etapa 5'''

def test_dos_cpfs():
    assert cpf_com_pontinhos("100.000.016-86") == "100.000.016-86"
    assert cpf_com_pontinhos("10000001686") == "100.000.016-86"
    assert cpf_com_pontinhos("abc") == "abc" #testa string, sem ser digit

def test_dos_decimais():
    assert decimal_ao_jeito_brasileiro("123,24") == 123.24
    assert decimal_ao_jeito_brasileiro("50") == 50.0

def test_agencia0001_no_json():
    teste = ler_json()
    existe = False
    for agencia in teste:
        if agencia["numero"] == "0001":
            existe = True 
    assert existe