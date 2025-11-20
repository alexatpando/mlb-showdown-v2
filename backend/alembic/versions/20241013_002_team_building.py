"""team building feature

Revision ID: 20241013_002
Revises: 20241012_001
Create Date: 2025-10-13

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '20241013_002'
down_revision = '20241012_001'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create users table
    op.create_table(
        'users',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('username', sa.String(length=100), nullable=False),
        sa.Column('email', sa.String(length=255), nullable=False),
        sa.Column('hashed_password', sa.String(length=255), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_users_id'), 'users', ['id'], unique=False)
    op.create_index(op.f('ix_users_username'), 'users', ['username'], unique=True)
    op.create_index(op.f('ix_users_email'), 'users', ['email'], unique=True)

    # Create showdown_teams table
    op.create_table(
        'showdown_teams',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=200), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('total_points', sa.Integer(), nullable=False),
        sa.Column('player_count', sa.Integer(), nullable=False),
        sa.Column('is_valid', sa.Boolean(), nullable=True),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('team_metadata', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_showdown_teams_id'), 'showdown_teams', ['id'], unique=False)
    op.create_index(op.f('ix_showdown_teams_user_id'), 'showdown_teams', ['user_id'], unique=False)
    op.create_index('idx_team_user', 'showdown_teams', ['user_id'], unique=False)

    # Create team_players table
    op.create_table(
        'team_players',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('showdown_team_id', sa.Integer(), nullable=False),
        sa.Column('player_card_id', sa.Integer(), nullable=False),
        sa.Column('batting_order', sa.Integer(), nullable=True),
        sa.Column('position', sa.String(length=5), nullable=True),
        sa.Column('is_starter', sa.Boolean(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['player_card_id'], ['player_cards.id'], ),
        sa.ForeignKeyConstraint(['showdown_team_id'], ['showdown_teams.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('showdown_team_id', 'player_card_id', name='uq_team_player_card')
    )
    op.create_index(op.f('ix_team_players_id'), 'team_players', ['id'], unique=False)
    op.create_index(op.f('ix_team_players_showdown_team_id'), 'team_players', ['showdown_team_id'], unique=False)
    op.create_index(op.f('ix_team_players_player_card_id'), 'team_players', ['player_card_id'], unique=False)
    op.create_index('idx_team_roster', 'team_players', ['showdown_team_id', 'player_card_id'], unique=False)


def downgrade() -> None:
    # Drop team_players table
    op.drop_index('idx_team_roster', table_name='team_players')
    op.drop_index(op.f('ix_team_players_player_card_id'), table_name='team_players')
    op.drop_index(op.f('ix_team_players_showdown_team_id'), table_name='team_players')
    op.drop_index(op.f('ix_team_players_id'), table_name='team_players')
    op.drop_table('team_players')

    # Drop showdown_teams table
    op.drop_index('idx_team_user', table_name='showdown_teams')
    op.drop_index(op.f('ix_showdown_teams_user_id'), table_name='showdown_teams')
    op.drop_index(op.f('ix_showdown_teams_id'), table_name='showdown_teams')
    op.drop_table('showdown_teams')

    # Drop users table
    op.drop_index(op.f('ix_users_email'), table_name='users')
    op.drop_index(op.f('ix_users_username'), table_name='users')
    op.drop_index(op.f('ix_users_id'), table_name='users')
    op.drop_table('users')

