from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '0001_create_product_table'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    # Создаём таблицу product (первичная миграция - без поля description)
    op.create_table(
        'product',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('title', sa.String(length=200), nullable=False),
        sa.Column('price', sa.Float(), nullable=False),
        sa.Column('count', sa.Integer(), nullable=False),
    )
    # Добавим две записи
    conn = op.get_bind()
    conn.execute(
        sa.text("INSERT INTO product (title, price, count) VALUES (:t, :p, :c)"),
        [
            {'t': 'Product A', 'p': 10.5, 'c': 5},
            {'t': 'Product B', 'p': 20.0, 'c': 3},
        ],
    )


def downgrade():
    op.drop_table('product')

