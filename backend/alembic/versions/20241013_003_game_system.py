"""game system

Revision ID: 20241013_003
Revises: 20241013_002
Create Date: 2025-10-13 14:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '20241013_003'
down_revision = '20241013_002'
branch_labels = None
depends_on = None


def upgrade():
    # Create games table
    op.create_table('games',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('game_id', sa.String(length=100), nullable=False),
        sa.Column('home_team_id', sa.Integer(), nullable=False),
        sa.Column('away_team_id', sa.Integer(), nullable=False),
        sa.Column('game_mode', sa.String(length=20), nullable=False, server_default='basic'),
        sa.Column('max_innings', sa.Integer(), nullable=False, server_default='9'),
        sa.Column('status', sa.String(length=20), nullable=False, server_default='setup'),
        sa.Column('current_state', sa.String(length=20), nullable=True),
        sa.Column('home_score', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('away_score', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('final_inning', sa.Integer(), nullable=True),
        sa.Column('winner_team_id', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('started_at', sa.DateTime(), nullable=True),
        sa.Column('completed_at', sa.DateTime(), nullable=True),
        sa.Column('last_action_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['away_team_id'], ['showdown_teams.id'], ),
        sa.ForeignKeyConstraint(['home_team_id'], ['showdown_teams.id'], ),
        sa.ForeignKeyConstraint(['winner_team_id'], ['showdown_teams.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_game_status', 'games', ['status'], unique=False)
    op.create_index('idx_game_teams', 'games', ['home_team_id', 'away_team_id'], unique=False)
    op.create_index(op.f('ix_games_game_id'), 'games', ['game_id'], unique=True)
    op.create_index(op.f('ix_games_home_team_id'), 'games', ['home_team_id'], unique=False)
    op.create_index(op.f('ix_games_away_team_id'), 'games', ['away_team_id'], unique=False)
    
    # Create game_state_snapshots table
    op.create_table('game_state_snapshots',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('game_id', sa.Integer(), nullable=False),
        sa.Column('state_data', sa.JSON(), nullable=False),
        sa.Column('inning', sa.Integer(), nullable=False),
        sa.Column('inning_half', sa.String(length=10), nullable=False),
        sa.Column('outs', sa.Integer(), nullable=False),
        sa.Column('home_score', sa.Integer(), nullable=False),
        sa.Column('away_score', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['game_id'], ['games.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_game_state_game', 'game_state_snapshots', ['game_id', 'created_at'], unique=False)
    op.create_index(op.f('ix_game_state_snapshots_game_id'), 'game_state_snapshots', ['game_id'], unique=False)
    
    # Create game_events table
    op.create_table('game_events',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('game_id', sa.Integer(), nullable=False),
        sa.Column('event_type', sa.String(length=50), nullable=False),
        sa.Column('event_data', sa.JSON(), nullable=False),
        sa.Column('inning', sa.Integer(), nullable=False),
        sa.Column('inning_half', sa.String(length=10), nullable=False),
        sa.Column('outs', sa.Integer(), nullable=False),
        sa.Column('pitcher_id', sa.Integer(), nullable=True),
        sa.Column('batter_id', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['batter_id'], ['player_cards.id'], ),
        sa.ForeignKeyConstraint(['game_id'], ['games.id'], ),
        sa.ForeignKeyConstraint(['pitcher_id'], ['player_cards.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_game_event_time', 'game_events', ['game_id', 'created_at'], unique=False)
    op.create_index('idx_game_event_type', 'game_events', ['game_id', 'event_type'], unique=False)
    op.create_index(op.f('ix_game_events_event_type'), 'game_events', ['event_type'], unique=False)
    op.create_index(op.f('ix_game_events_game_id'), 'game_events', ['game_id'], unique=False)
    
    # Create game_actions table
    op.create_table('game_actions',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('game_id', sa.Integer(), nullable=False),
        sa.Column('action_type', sa.String(length=50), nullable=False),
        sa.Column('action_data', sa.JSON(), nullable=False),
        sa.Column('success', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('error_message', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['game_id'], ['games.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_game_action_game', 'game_actions', ['game_id', 'created_at'], unique=False)
    op.create_index(op.f('ix_game_actions_game_id'), 'game_actions', ['game_id'], unique=False)


def downgrade():
    # Drop tables in reverse order
    op.drop_index(op.f('ix_game_actions_game_id'), table_name='game_actions')
    op.drop_index('idx_game_action_game', table_name='game_actions')
    op.drop_table('game_actions')
    
    op.drop_index(op.f('ix_game_events_game_id'), table_name='game_events')
    op.drop_index(op.f('ix_game_events_event_type'), table_name='game_events')
    op.drop_index('idx_game_event_type', table_name='game_events')
    op.drop_index('idx_game_event_time', table_name='game_events')
    op.drop_table('game_events')
    
    op.drop_index(op.f('ix_game_state_snapshots_game_id'), table_name='game_state_snapshots')
    op.drop_index('idx_game_state_game', table_name='game_state_snapshots')
    op.drop_table('game_state_snapshots')
    
    op.drop_index(op.f('ix_games_away_team_id'), table_name='games')
    op.drop_index(op.f('ix_games_home_team_id'), table_name='games')
    op.drop_index(op.f('ix_games_game_id'), table_name='games')
    op.drop_index('idx_game_teams', table_name='games')
    op.drop_index('idx_game_status', table_name='games')
    op.drop_table('games')

