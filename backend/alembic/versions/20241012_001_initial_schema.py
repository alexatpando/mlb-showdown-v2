"""Initial schema with card sets, teams, players, and player cards

Revision ID: 20241012_001
Revises: 
Create Date: 2024-10-12

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSON

# revision identifiers, used by Alembic.
revision: str = '20241012_001'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create card_sets table
    op.create_table(
        'card_sets',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('year', sa.Integer(), nullable=True),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('release_date', sa.DateTime(), nullable=True),
        sa.Column('is_expanded', sa.Boolean(), nullable=True, default=False),
        sa.Column('chart_max', sa.Integer(), nullable=True, default=20),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_card_sets_id'), 'card_sets', ['id'], unique=False)
    op.create_index(op.f('ix_card_sets_name'), 'card_sets', ['name'], unique=True)
    op.create_index(op.f('ix_card_sets_year'), 'card_sets', ['year'], unique=False)

    # Create teams table
    op.create_table(
        'teams',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('abbreviation', sa.String(length=10), nullable=False),
        sa.Column('city', sa.String(length=100), nullable=True),
        sa.Column('primary_color', sa.String(length=7), nullable=True),
        sa.Column('secondary_color', sa.String(length=7), nullable=True),
        sa.Column('logo_url', sa.String(length=500), nullable=True),
        sa.Column('league', sa.String(length=2), nullable=True),
        sa.Column('division', sa.String(length=10), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_teams_id'), 'teams', ['id'], unique=False)
    op.create_index(op.f('ix_teams_abbreviation'), 'teams', ['abbreviation'], unique=True)

    # Create universal_players table
    op.create_table(
        'universal_players',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=200), nullable=False),
        sa.Column('baseball_ref_id', sa.String(length=50), nullable=True),
        sa.Column('birth_date', sa.DateTime(), nullable=True),
        sa.Column('birth_city', sa.String(length=100), nullable=True),
        sa.Column('birth_country', sa.String(length=100), nullable=True),
        sa.Column('height', sa.String(length=10), nullable=True),
        sa.Column('weight', sa.Integer(), nullable=True),
        sa.Column('bats', sa.String(length=1), nullable=True),
        sa.Column('throws', sa.String(length=1), nullable=True),
        sa.Column('mlb_debut', sa.DateTime(), nullable=True),
        sa.Column('final_game', sa.DateTime(), nullable=True),
        sa.Column('primary_team_id', sa.Integer(), nullable=True),
        sa.Column('photo_url', sa.String(length=500), nullable=True),
        sa.Column('player_metadata', JSON, nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['primary_team_id'], ['teams.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_universal_players_id'), 'universal_players', ['id'], unique=False)
    op.create_index(op.f('ix_universal_players_name'), 'universal_players', ['name'], unique=False)
    op.create_index(op.f('ix_universal_players_baseball_ref_id'), 'universal_players', ['baseball_ref_id'], unique=True)
    op.create_index('idx_player_name_search', 'universal_players', ['name'], unique=False)
    op.create_index('idx_player_ref_id', 'universal_players', ['baseball_ref_id'], unique=False)

    # Create player_cards table
    op.create_table(
        'player_cards',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('universal_player_id', sa.Integer(), nullable=False),
        sa.Column('card_set_id', sa.Integer(), nullable=False),
        sa.Column('season', sa.Integer(), nullable=False),
        sa.Column('player_type', sa.String(length=20), nullable=False),
        sa.Column('positions', JSON, nullable=True),
        sa.Column('command', sa.Integer(), nullable=False),
        sa.Column('outs', sa.Integer(), nullable=False),
        sa.Column('chart', JSON, nullable=False),
        sa.Column('speed', sa.Integer(), nullable=True),
        sa.Column('fielding', JSON, nullable=True),
        sa.Column('icons', JSON, nullable=True),
        sa.Column('ip', sa.Integer(), nullable=True),
        sa.Column('points', sa.Integer(), nullable=False),
        sa.Column('real_stats', JSON, nullable=True),
        sa.Column('projected_stats', JSON, nullable=True),
        sa.Column('accuracy_score', sa.Float(), nullable=True),
        sa.Column('image_url', sa.String(length=500), nullable=True),
        sa.Column('has_custom_image', sa.Boolean(), nullable=True, default=False),
        sa.Column('player_metadata', JSON, nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['card_set_id'], ['card_sets.id'], ),
        sa.ForeignKeyConstraint(['universal_player_id'], ['universal_players.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_player_cards_id'), 'player_cards', ['id'], unique=False)
    op.create_index(op.f('ix_player_cards_universal_player_id'), 'player_cards', ['universal_player_id'], unique=False)
    op.create_index(op.f('ix_player_cards_card_set_id'), 'player_cards', ['card_set_id'], unique=False)
    op.create_index(op.f('ix_player_cards_season'), 'player_cards', ['season'], unique=False)
    op.create_index(op.f('ix_player_cards_player_type'), 'player_cards', ['player_type'], unique=False)
    op.create_index(op.f('ix_player_cards_points'), 'player_cards', ['points'], unique=False)
    op.create_index('idx_card_set_season', 'player_cards', ['card_set_id', 'season'], unique=False)
    op.create_index('idx_card_type_points', 'player_cards', ['player_type', 'points'], unique=False)
    op.create_index('idx_card_search', 'player_cards', ['universal_player_id', 'season', 'card_set_id'], unique=False)


def downgrade() -> None:
    op.drop_table('player_cards')
    op.drop_table('universal_players')
    op.drop_table('teams')
    op.drop_table('card_sets')

