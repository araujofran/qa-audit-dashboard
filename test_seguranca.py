# test_seguranca.py
import pytest
from db import User
from werkzeug.security import generate_password_hash

# ==========================================
# TESTES DE SEGURANÇA E CRIPTOGRAFIA (SDLC)
# ==========================================

def test_senha_nunca_texto_plano():
    """
    PROVA PARA A ÁREA DE RISCOS: 
    Garante que a senha original jamais é armazenada no banco.
    """
    usuario_teste = User(username="auditor")
    senha_real = "SenhaSuperSecreta123!"
    
    # Executa a função de hash
    usuario_teste.set_password(senha_real)
    
    # A asserção (assert) é o coração do teste. 
    # Se a condição for falsa, o teste falha (quebra o build).
    assert usuario_teste.password_hash != senha_real
    assert len(usuario_teste.password_hash) > 20 # Hashes gerados pelo Werkzeug são longos

def test_verificacao_senha_correta():
    """
    Garante que o motor reconhece a senha certa e autoriza o login.
    """
    usuario_teste = User(username="analista_qa")
    usuario_teste.set_password("banco123")
    
    # Tenta validar com a senha correta
    resultado = usuario_teste.check_password("banco123")
    assert resultado == True

def test_verificacao_senha_incorreta():
    """
    Garante que intrusos com senhas erradas são barrados.
    """
    usuario_teste = User(username="hacker")
    usuario_teste.set_password("senha_do_banco")
    
    # Tenta validar com uma senha inventada
    resultado = usuario_teste.check_password("123456")
    assert resultado == False