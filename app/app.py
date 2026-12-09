import os

import requests
import streamlit as st

API = os.getenv('API_URL', 'http://localhost:8000')

st.set_page_config(
    page_title='Meu Jogo É Baum? — Simulador Steam',
    page_icon='🎮',
    layout='centered',
)

MESES = {
    1: 'Janeiro',
    2: 'Fevereiro',
    3: 'Março',
    4: 'Abril',
    5: 'Maio',
    6: 'Junho',
    7: 'Julho',
    8: 'Agosto',
    9: 'Setembro',
    10: 'Outubro',
    11: 'Novembro',
    12: 'Dezembro',
}

ROTULOS_GENEROS = {
    'Action': 'Ação',
    'Adventure': 'Aventura',
    'Casual': 'Casual',
    'Indie': 'Indie',
    'RPG': 'RPG',
    'Simulation': 'Simulação',
    'Strategy': 'Estratégia',
    'Sports': 'Esportes',
    'Racing': 'Corrida',
    'Early Access': 'Acesso Antecipado',
    'Free To Play': 'Gratuito (Free to Play)',
    'Massively Multiplayer': 'Multijogador Massivo (MMO)',
    'Violent': 'Violento',
    'Gore': 'Gore',
    'Nudity': 'Nudez',
    'Sexual Content': 'Conteúdo Sexual',
    'Education': 'Educação',
    'Utilities': 'Utilitários',
    'Design & Illustration': 'Design e Ilustração',
    'Animation & Modeling': 'Animação e Modelagem',
    'Audio Production': 'Produção de Áudio',
    'Video Production': 'Produção de Vídeo',
    'Photo Editing': 'Edição de Fotos',
    'Software Training': 'Treinamento de Software',
    'Game Development': 'Desenvolvimento de Jogos',
    'Web Publishing': 'Publicação Web',
    'Accounting': 'Contabilidade',
}

ROTULOS_CATEGORIAS = {
    'Single-player': 'Um jogador (Single-player)',
    'Multi-player': 'Multijogador (Multi-player)',
    'Online PvP': 'PvP Online',
    'MMO': 'MMO',
    'Remote Play Together': 'Remote Play Together',
    'Steam Achievements': 'Conquistas Steam',
    'Steam Cloud': 'Nuvem Steam',
    'Steam Workshop': 'Oficina Steam (Workshop)',
    'Steam Trading Cards': 'Cartas Colecionáveis Steam',
    'Steam Leaderboards': 'Placares de Líderes Steam',
    'Full controller support': 'Suporte completo a controle',
    'Partial Controller Support': 'Suporte parcial a controle',
    'Tracked Controller Support': 'Controle rastreado (VR)',
    'VR Only': 'Somente VR',
    'VR Supported': 'Compatível com VR',
    'VR Support': 'Suporte a VR',
    'Family Sharing': 'Compartilhamento em Família',
    'In-App Purchases': 'Compras no Aplicativo',
    'Includes level editor': 'Inclui editor de níveis',
    'Includes Source SDK': 'Inclui Source SDK',
    'Captions available': 'Legendas disponíveis',
    'Adjustable Text Size': 'Tamanho de texto ajustável',
    'Color Alternatives': 'Alternativas de cor',
    'Camera Comfort': 'Conforto de câmera',
    'Keyboard Only Option': 'Opção somente teclado',
    'Mouse Only Option': 'Opção somente mouse',
    'Stats': 'Estatísticas',
}

TAGS_DISPONIVEIS = [
    'Indie', 'Action', 'Adventure', 'Casual', 'Strategy', 'RPG', 'Simulation',
    'Early Access', 'Free to Play', 'Horror', 'Puzzle', 'Racing', 'Action Roguelike',
    'Exploration', 'Visual Novel', 'Sports', 'Precision Platformer', 'Sexual Content',
    'VR', 'Utilities', 'FPS', '2D Platformer', 'Side Scroller', 'Psychological Horror',
    'Hidden Object', 'Tower Defense', 'Singleplayer', '3D Platformer', 'Arcade',
    "Shoot 'Em Up", 'Choose Your Own Adventure', 'Multiplayer', 'Anime', 'Bullet Hell',
    'Metroidvania', 'Turn-Based Tactics', 'Puzzle-Platformer', 'Education', 'Survival',
    'Nudity', 'Platformer', 'Story Rich', 'Action-Adventure', 'Arena Shooter',
    'Point & Click', 'Cats', 'Design & Illustration', 'Survival Horror', 'JRPG',
    'Idler', 'Difficult', 'Rogue-like', 'Open World', 'Rogue-lite',
    'Roguelike Deckbuilder', 'Sokoban', 'City Builder', 'Clicker', 'Pixel Graphics',
    'Zombies', 'Interactive Fiction', 'Top-Down Shooter', 'Card Battler', 'Action RPG',
    'Hack and Slash', 'Tactical RPG', 'Female Protagonist', '2D', 'Walking Simulator',
    'Open World Survival Craft', 'Space', 'Massively Multiplayer', 'Retro', 'Shooter',
    'Dating Sim', 'Card Game', 'Atmospheric', 'Match 3', 'Dungeon Crawler', 'Cute',
    'Souls-like', 'Stealth', 'Time Management', 'Sandbox', 'Relaxing', 'Online Co-Op',
    'Rhythm',
]

MENSAGENS = {
    'alta': (
        'Alcance estimado: Alto (200 mil ou mais donos na Steam)',
        'O perfil informado se aproxima de jogos que atingiram grande público na plataforma.',
    ),
    'media': (
        'Alcance estimado: Médio (20 mil a 200 mil donos na Steam)',
        'O perfil informado se aproxima de jogos com alcance intermediário na plataforma.',
    ),
    'baixa': (
        'Alcance estimado: Baixo (menos de 20 mil donos na Steam)',
        'A maior parte dos jogos na Steam fica nesta faixa. Isso não é um veredito sobre a qualidade do jogo.',
    ),
}

# nomes amigáveis para as mensagens de erro 422 (nunca mostrar o nome da coluna)
CAMPOS = {
    'Release date': 'Mês previsto de lançamento',
    'Required age': 'Classificação etária mínima',
    'Price': 'Preço de lançamento',
    'Supported languages': 'Quantidade de idiomas',
    'Windows': 'Plataforma Windows',
    'Mac': 'Plataforma Mac',
    'Linux': 'Plataforma Linux',
    'Achievements': 'Quantidade de conquistas',
    'Categories': 'Modo / categoria principal',
    'Genres': 'Gênero principal',
    'Tags': 'Tag principal',
}


def explicar_erro(erro):
    campo = CAMPOS.get(str(erro.get('loc', [''])[-1]), 'Um dos campos')
    tipo = erro.get('type', '')
    ctx = erro.get('ctx') or {}
    if tipo == 'missing':
        return f'{campo}: preencha este campo.'
    if tipo in ('less_than_equal', 'less_than'):
        return f'{campo}: o valor máximo permitido é {ctx.get("le", ctx.get("lt"))}.'
    if tipo in ('greater_than_equal', 'greater_than'):
        return f'{campo}: o valor mínimo permitido é {ctx.get("ge", ctx.get("gt"))}.'
    if tipo == 'literal_error':
        return f'{campo}: escolha uma das opções da lista.'
    return f'{campo}: valor inválido.'

st.title('Meu Jogo É Baum?')
st.write(
    'Preencha as características planejadas para o seu jogo antes do lançamento '
    'para estimar a faixa de alcance (número de donos) que títulos parecidos costumam atingir na Steam.'
)

with st.form('formulario'):
    col1, col2 = st.columns(2)

    with col1:
        genero = st.selectbox(
            'Gênero principal',
            list(ROTULOS_GENEROS.keys()),
            index=list(ROTULOS_GENEROS.keys()).index('Action'),
            format_func=lambda g: ROTULOS_GENEROS.get(g, g),
        )
        tag = st.selectbox(
            'Tag principal na Steam',
            TAGS_DISPONIVEIS,
            index=TAGS_DISPONIVEIS.index('Indie'),
            help='A tag que melhor descreve o jogo, como aparece na loja da Steam.',
        )
        categoria = st.selectbox(
            'Modo / categoria principal',
            list(ROTULOS_CATEGORIAS.keys()),
            index=list(ROTULOS_CATEGORIAS.keys()).index('Single-player'),
            format_func=lambda c: ROTULOS_CATEGORIAS.get(c, c),
        )
        idade = st.selectbox(
            'Classificação etária mínima',
            ['Livre', '10+', '13+', '16+', '18+'],
            index=0,
        )

    with col2:
        preco = st.number_input(
            'Preço de lançamento (US$)',
            min_value=0.0,
            max_value=199.99,
            value=14.99,
            step=1.0,
            format='%.2f',
        )
        mes = st.selectbox(
            'Mês previsto de lançamento',
            list(MESES.keys()),
            index=9,
            format_func=lambda m: MESES[m],
        )
        idiomas = st.number_input(
            'Quantidade de idiomas suportados',
            min_value=1,
            max_value=103,
            value=5,
            step=1,
        )
        conquistas = st.number_input(
            'Quantidade de conquistas (Steam Achievements)',
            min_value=0,
            max_value=500,
            value=30,
            step=1,
        )
        sem_conquistas = st.checkbox('Ainda não defini a quantidade de conquistas', value=False)

    st.write('**Plataformas compatíveis**')
    p1, p2, p3 = st.columns(3)
    with p1:
        windows = st.checkbox('Windows', value=True)
    with p2:
        mac = st.checkbox('Mac', value=False)
    with p3:
        linux = st.checkbox('Linux', value=False)

    enviar = st.form_submit_button('Estimar alcance na Steam', use_container_width=True)

if enviar:
    dados = {
        'Release date': int(mes),
        'Required age': idade,
        'Price': float(preco),
        'Supported languages': int(idiomas),
        'Windows': 'True' if windows else 'False',
        'Mac': 'True' if mac else 'False',
        'Linux': 'True' if linux else 'False',
        'Achievements': None if sem_conquistas else int(conquistas),
        'Categories': categoria,
        'Genres': genero,
        'Tags': tag,
    }

    try:
        resp = requests.post(f'{API}/predict', json=dados, timeout=10)
    except requests.exceptions.RequestException:
        st.error(
            'Não foi possível conectar ao servidor da API. '
            'Verifique se a API está em execução na porta 8000 e tente novamente.'
        )
    else:
        if resp.status_code == 422:
            st.warning('Alguns campos precisam de ajuste antes de calcular a estimativa:')
            for erro in resp.json().get('detail', []):
                st.warning(explicar_erro(erro))
        elif resp.status_code != 200:
            st.error('A API retornou um erro inesperado ao processar a estimativa. Tente novamente.')
        else:
            resultado = resp.json()
            previsao = resultado['previsao']
            confianca_pct = resultado['confianca'] * 100
            titulo, descricao = MENSAGENS.get(
                previsao,
                ('Resultado da estimativa', 'Não foi possível interpretar a faixa retornada.'),
            )

            st.subheader(titulo)
            st.write(descricao)
            st.metric('Confiança do modelo nesta faixa', f'{confianca_pct:.1f}%')

            if resultado['confianca'] <= 0.50:
                st.warning(
                    'Atenção: a confiança está em até 50%, indicando que este perfil ficou próximo '
                    'da fronteira entre faixas. Considere a estimativa com cautela.'
                )

            st.info(
                f"**Aviso de uso responsável:** {resultado['aviso']} "
                'Os dados preenchidos neste formulário não são armazenados. '
                f"(Versão do modelo: {resultado['modelo']})"
            )

with st.expander('Limites do modelo e origem dos dados'):
    st.markdown(
        '- **Origem dos dados:** Steam Games Dataset (FronkonGames / Kaggle, licença MIT), '
        'com dados coletados da API da Steam e do SteamSpy até março de 2026. O modelo foi treinado '
        'com jogos lançados até novembro de 2025, de todos os países (a Steam é uma loja global).\n'
        '- **Para quem não usar:** jogos AAA de grandes estúdios (preços muito altos e peso de franquia/marketing), '
        'jogos gratuitos (*Free-to-Play*) focados em microtransações e jogos antigos já lançados.\n'
        '- **Associação, não causa:** mudar um campo (por exemplo, adicionar idiomas) não garante mais donos.\n'
        '- **Privacidade:** nenhuma informação digitada no formulário é gravada pela API ou pela interface.'
    )
