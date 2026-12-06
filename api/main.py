import json
import sys
from pathlib import Path
from typing import Literal, Optional

import joblib
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel, ConfigDict, Field

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from src.limpeza import limpar

PIPELINE = joblib.load(BASE_DIR / 'models' / 'pipeline.joblib')
META = json.loads((BASE_DIR / 'models' / 'modelo.json').read_text(encoding='utf-8'))

AVISO = (
    'Estimativa estatística para apoio à decisão, baseada em jogos lançados na Steam até nov/2025. '
    'Não garante sucesso comercial nem se aplica a jogos AAA ou Free-to-Play baseados em microtransações.'
)

GenerosLiteral = Literal[
    'Accounting', 'Action', 'Adventure', 'Animation & Modeling', 'Audio Production',
    'Casual', 'Design & Illustration', 'Early Access', 'Education', 'Free To Play',
    'Game Development', 'Gore', 'Indie', 'Massively Multiplayer', 'Nudity',
    'Photo Editing', 'RPG', 'Racing', 'Sexual Content', 'Simulation',
    'Software Training', 'Sports', 'Strategy', 'Utilities', 'Video Production',
    'Violent', 'Web Publishing',
]

# só as categorias que o pipeline viu no treino (OneHotEncoder.categories_)
CategoriasLiteral = Literal[
    'Adjustable Text Size', 'Camera Comfort', 'Captions available', 'Color Alternatives',
    'Family Sharing', 'Full controller support', 'In-App Purchases',
    'Includes Source SDK', 'Includes level editor', 'Keyboard Only Option', 'MMO',
    'Mouse Only Option', 'Multi-player', 'Online PvP', 'Partial Controller Support',
    'Remote Play Together', 'Single-player',
    'Stats', 'Steam Achievements', 'Steam Cloud', 'Steam Leaderboards',
    'Steam Trading Cards', 'Steam Workshop', 'Tracked Controller Support',
    'VR Only', 'VR Support', 'VR Supported',
]

TagsLiteral = Literal[
    'Action', 'Casual', 'Adventure', 'Indie', 'Strategy', 'RPG', 'Simulation',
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


class Entrada(BaseModel):
    model_config = ConfigDict(extra='forbid', populate_by_name=True)

    release_date: int = Field(..., alias='Release date', ge=1, le=12)
    required_age: Literal['Livre', '10+', '13+', '16+', '18+'] = Field(..., alias='Required age')
    price: float = Field(..., alias='Price', ge=0.0, le=199.99)
    supported_languages: int = Field(..., alias='Supported languages', ge=1, le=103)
    windows: Literal['True', 'False'] = Field(..., alias='Windows')
    mac: Literal['True', 'False'] = Field(..., alias='Mac')
    linux: Literal['True', 'False'] = Field(..., alias='Linux')
    achievements: Optional[int] = Field(None, alias='Achievements', ge=0, le=500)
    categories: CategoriasLiteral = Field(..., alias='Categories')
    genres: GenerosLiteral = Field(..., alias='Genres')
    # obrigatória: jogos sem tag são quase todos 'baixa' (ver limitações no README)
    tags: TagsLiteral = Field(..., alias='Tags')


class Saida(BaseModel):
    previsao: str
    confianca: float
    modelo: str
    aviso: str


app = FastAPI(
    title='Meu Jogo É Baum? — API',
    description='Prevê a faixa de relevância (donos estimados na Steam) antes do lançamento.',
    version=META['versao'],
)


@app.get('/health')
def health():
    return {
        'status': 'ok',
        'modelo': META['modelo'],
        'versao': META['versao'],
    }


@app.get('/modelo')
def modelo():
    return META


@app.post('/predict', response_model=Saida)
def predict(entrada: Entrada):
    dados = entrada.model_dump(by_alias=True)
    linha = limpar(pd.DataFrame([dados]))
    linha = linha.reindex(columns=list(META['entradas']))
    for col in ('Price', 'Achievements', 'Supported languages'):
        linha[col] = pd.to_numeric(linha[col], errors='coerce')
    probs = PIPELINE.predict_proba(linha)[0]
    return {
        'previsao': str(PIPELINE.classes_[probs.argmax()]),
        'confianca': round(float(probs.max()), 3),
        'modelo': META['versao'],
        'aviso': AVISO,
    }
