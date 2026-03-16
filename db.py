# db.py
from sqlalchemy import create_engine, Column, Integer, String, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

# ==========================================
# 1. CONFIGURAÇÃO DA CONEXÃO (O PULO DO GATO)
# ==========================================
# Para desenvolvimento local (SQLite):
DATABASE_URL = "sqlite:///auditoria_seguranca.db"

# Quando a Área de Riscos aprovar, você comentará a linha acima e usará esta:
# DATABASE_URL = "mssql+pyodbc://SEU_USUARIO:SUA_SENHA@SEU_SERVIDOR/NOME_DO_BANCO?driver=ODBC+Driver+17+for+SQL+Server"

engine = create_engine(DATABASE_URL, echo=False)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

# ==========================================
# 2. MODELAGEM DAS TABELAS (ORM)
# ==========================================
class User(Base):
    """Tabela de Usuários Autorizados"""
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    password_hash = Column(String(128), nullable=False)

    # Rigor da Norminette: Criptografia OBRIGATÓRIA de senhas
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class AccessLog(Base):
    """Tabela de Auditoria para a Área de Riscos"""
    __tablename__ = "access_logs"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), nullable=False)
    access_time = Column(DateTime, default=datetime.now)
    status = Column(String(20), nullable=False) # Ex: 'SUCESSO', 'FALHA_SENHA', 'USUARIO_INEXISTENTE'
    ip_address = Column(String(50), nullable=True) # Pode ser útil para rastrear a máquina

# ==========================================
# 3. CRIAÇÃO E INICIALIZAÇÃO
# ==========================================
# Este comando cria o arquivo .db localmente se ele não existir
Base.metadata.create_all(bind=engine)

def create_initial_user():
    """Função temporária para criar o primeiro usuário de teste."""
    session = SessionLocal()
    if not session.query(User).filter_by(username="admin").first():
        new_user = User(username="admin")
        new_user.set_password("banco123") # Senha que será hasheada
        session.add(new_user)
        session.commit()
        print("Usuário 'admin' criado com sucesso com a senha 'banco123'.")
    session.close()

if __name__ == "__main__":
    create_initial_user()