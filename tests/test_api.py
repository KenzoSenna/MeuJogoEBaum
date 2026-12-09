from fastapi.testclient import TestClient

from api.main import app

client = TestClient(app)

ENTRADA_VALIDA = {
    'Release date': 10,
    'Required age': 'Livre',
    'Price': 14.99,
    'Supported languages': 5,
    'Windows': 'True',
    'Mac': 'False',
    'Linux': 'False',
    'Achievements': 30,
    'Categories': 'Single-player',
    'Genres': 'Action',
    'Tags': 'Indie',
}


def test_health():
    resp = client.get('/health')
    assert resp.status_code == 200
    dados = resp.json()
    assert dados['status'] == 'ok'
    assert dados['versao'] == 'hgb-v1'


def test_modelo():
    resp = client.get('/modelo')
    assert resp.status_code == 200
    dados = resp.json()
    assert dados['modelo'] == 'mjeb-hgb'
    assert 'entradas' in dados


def test_entrada_valida():
    resp = client.post('/predict', json=ENTRADA_VALIDA)
    assert resp.status_code == 200
    dados = resp.json()
    assert dados['previsao'] in {'baixa', 'media', 'alta'}
    assert 0.0 <= dados['confianca'] <= 1.0
    assert dados['modelo'] == 'hgb-v1'
    assert len(dados['aviso']) > 0


def test_campo_opcional_em_branco():
    payload = {**ENTRADA_VALIDA, 'Achievements': None}
    resp = client.post('/predict', json=payload)
    assert resp.status_code == 200
    dados = resp.json()
    assert dados['previsao'] in {'baixa', 'media', 'alta'}


def test_fora_da_faixa():
    payload = {**ENTRADA_VALIDA, 'Price': 999.0}
    resp = client.post('/predict', json=payload)
    assert resp.status_code == 422
    locs = [erro['loc'][-1] for erro in resp.json()['detail']]
    assert 'Price' in locs


def test_categoria_desconhecida():
    payload = {**ENTRADA_VALIDA, 'Genres': 'Culinaria'}
    resp = client.post('/predict', json=payload)
    assert resp.status_code == 422


def test_categoria_fora_do_treino():
    # 'PvP' existe na Steam, mas nunca foi a categoria principal de um jogo do treino
    payload = {**ENTRADA_VALIDA, 'Categories': 'PvP'}
    resp = client.post('/predict', json=payload)
    assert resp.status_code == 422


def test_tag_em_branco_recusada():
    payload = {**ENTRADA_VALIDA, 'Tags': None}
    resp = client.post('/predict', json=payload)
    assert resp.status_code == 422


def test_campo_obrigatorio_faltando():
    payload = dict(ENTRADA_VALIDA)
    del payload['Price']
    resp = client.post('/predict', json=payload)
    assert resp.status_code == 422


def test_campo_extra_recusado():
    payload = {**ENTRADA_VALIDA, 'Orcamento': 5000}
    resp = client.post('/predict', json=payload)
    assert resp.status_code == 422
