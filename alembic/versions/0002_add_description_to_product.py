from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '0002_add_description_to_product'
down_revision = '0001_create_product_table'
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table('product') as batch_op:
        batch_op.add_column(sa.Column('description', sa.String(length=1000), nullable=False, server_default=''))
    # После добавления убираем server_default (если нужно)
    with op.get_context().autocommit_block():
        conn = op.get_bind()
        # Обновим существующие строки, если они имеют пустое описание
        conn.execute(sa.text("UPDATE product SET description = '' WHERE description IS NULL"))


def downgrade():
    with op.batch_alter_table('product') as batch_op:
        batch_op.drop_column('description')

