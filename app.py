import streamlit as st
import pandas as pd
import json
import re
import os
import io
import plotly.graph_objects as go
import socket # Usado para pegar o IP da máquina e auditar

# Importando a fundação de segurança que criamos no db.py
from db import SessionLocal, User, AccessLog 



# ==========================================
# 1. CONFIGURAÇÃO DE UI/UX E ESTILOS
# ==========================================
st.set_page_config(page_title="Dashboard de QA - Auditoria", layout="wide", page_icon="📊")

st.markdown("""
    <style>
    .stApp { background-color: #F8F9FA; color: #343A40; }
    h1, h2, h3 { color: #2B2D42; }
    .stTabs [data-baseweb="tab-list"] { gap: 24px; }
    .stTabs [data-baseweb="tab"] { height: 50px; background-color: transparent; border-radius: 4px 4px 0px 0px; font-weight: 600; color: #6C757D; }
    .stTabs [aria-selected="true"] { color: #4361EE !important; border-bottom: 3px solid #4361EE; }
    .callout-green { background-color: #D4EDDA; border-left: 5px solid #28A745; padding: 15px; border-radius: 5px; color: #155724; margin-bottom: 15px; }
    .callout-yellow { background-color: #FFF3CD; border-left: 5px solid #FFC107; padding: 15px; border-radius: 5px; color: #856404; margin-bottom: 15px; }
    .timeline-tag { display: inline-block; padding: 3px 8px; border-radius: 12px; background-color: #4361EE; color: white; font-size: 0.85em; font-weight: bold; margin-right: 5px;}
    </style>
""", unsafe_allow_html=True)

# ==========================================
# 1.5. SISTEMA DE LOGIN E AUDITORIA (SDLC - FASE 2)
# ==========================================
def registrar_auditoria(username, status):
    """Grava a tentativa de acesso no banco de dados para a Área de Riscos."""
    session = SessionLocal()
    ip_local = socket.gethostbyname(socket.gethostname())
    novo_log = AccessLog(username=username, status=status, ip_address=ip_local)
    session.add(novo_log)
    session.commit()
    session.close()

def verificar_credenciais(username, password):
    """Consulta o banco de dados e verifica o hash da senha."""
    session = SessionLocal()
    user = session.query(User).filter_by(username=username).first()
    
    if user and user.check_password(password):
        registrar_auditoria(username, "SUCESSO")
        st.session_state['logged_in'] = True
        st.session_state['username'] = username
        session.close()
        return True
    else:
        # Se o usuário existir mas errar a senha, loga FALHA. Se não existir, loga INEXISTENTE.
        registrar_auditoria(username, "FALHA_SENHA" if user else "USUARIO_INEXISTENTE")
        session.close()
        return False

# Inicializando variáveis de estado da sessão (Gestão de Heap do Streamlit)
if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False

# SE NÃO ESTIVER LOGADO, MOSTRA O FORMULÁRIO E PARA O CÓDIGO (st.stop)
if not st.session_state['logged_in']:
    st.title("🔐 Portal de Auditoria QA - Acesso Restrito")
    st.warning("Atenção: Este ambiente bancário é monitorado. Todas as tentativas de acesso são auditadas.")
    
    # Criando caixas para centralizar o login
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        with st.form("login_form"):
            user_input = st.text_input("Usuário")
            pass_input = st.text_input("Senha", type="password")
            submit = st.form_submit_button("Entrar", use_container_width=True)
            
            if submit:
                if verificar_credenciais(user_input, pass_input):
                    st.success("Acesso autorizado. Redirecionando...")
                    st.rerun() # Recarrega a página, agora com logged_in = True
                else:
                    st.error("Credenciais inválidas. A Área de Riscos foi notificada desta tentativa.")
    
    # Rigor da Norminette: Paramos o script aqui. Nada abaixo desta linha executa se não houver login.
    st.stop() 

# ==========================================
# SE CHEGOU ATÉ AQUI, O USUÁRIO ESTÁ LOGADO!
# ==========================================
st.sidebar.success(f"👤 Logado como: {st.session_state['username']}")
if st.sidebar.button("🚪 Sair (Logout)"):
    st.session_state['logged_in'] = False
    st.session_state['username'] = None
    st.rerun()

# ==========================================
# PAINEL DO ADMIN (Riscos & Gestão de Acessos)
# ==========================================
if st.session_state['username'] == 'admin':
    st.sidebar.divider()
    st.sidebar.markdown("### 🛡️ Administração")
    
    # 1. Verificação de Logs (O que já tínhamos)
    if st.sidebar.checkbox("Exibir Logs de Segurança"):
        st.subheader("🚨 Auditoria de Acessos ao Sistema")
        try:
            session = SessionLocal()
            logs = session.query(AccessLog).order_by(AccessLog.access_time.desc()).limit(50).all()
            if logs:
                dados_log = [{"ID": l.id, "Usuário": l.username, "Data/Hora": l.access_time.strftime("%d/%m/%Y %H:%M:%S"), "Status": l.status, "IP": l.ip_address} for l in logs]
                df_logs = pd.DataFrame(dados_log)
                st.dataframe(df_logs, use_container_width=True, hide_index=True)
            else:
                st.write("Nenhum log registrado.")
        finally:
            session.close()
        st.divider()

    # 2. NOVO: Gestão de Usuários (Gestão de Heap no DB)
    if st.sidebar.checkbox("Gerenciar Usuários (Criar/Senha)"):
        st.subheader("👥 Gestão de Acessos da Equipe")
        with st.form("form_novo_usuario"):
            st.info("Digite um novo usuário para criar, ou um usuário existente para SOBRESCREVER a senha.")
            colA, colB = st.columns(2)
            with colA: novo_nome = st.text_input("Usuário (Ex: geovanna_IA)")
            with colB: nova_senha = st.text_input("Senha (Ex: Banco@2027#)", type="password")
            
            if st.form_submit_button("Salvar / Atualizar"):
                if novo_nome and nova_senha:
                    try:
                        session = SessionLocal()
                        # Verifica se o usuário já existe
                        user_existente = session.query(User).filter_by(username=novo_nome).first()
                        if user_existente:
                            user_existente.set_password(nova_senha) # Atualiza a senha
                            st.success(f"Senha do usuário '{novo_nome}' atualizada com sucesso!")
                        else:
                            novo_user = User(username=novo_nome)
                            novo_user.set_password(nova_senha) # Cria novo com hash
                            session.add(novo_user)
                            st.success(f"Usuário '{novo_nome}' criado com sucesso!")
                        session.commit()
                    except Exception as e:
                        st.error(f"Erro ao salvar no banco: {e}")
                    finally:
                        session.close()
                else:
                    st.warning("Preencha usuário e senha com o Rigor da Norminette!")
        st.divider()
# ==========================================
# 2. MOTOR DE PARSING
# ==========================================
def extract_blocks(content):
    data = {'fase1': '', 'fase2_3': '', 'json_raw': '{}', 'excel_dict': {}}
    
    f1_match = re.search(r'### FASE 1.*?$(.*?)(?=### FASE 2|## RELATÓRIO)', content, re.DOTALL | re.MULTILINE)
    if f1_match: data['fase1'] = f1_match.group(1).strip()
        
    f23_match = re.search(r'(### FASE 2.*?|## RELATÓRIO DE RELACIONAMENTO.*?)(?=## OBJETO DE DADOS)', content, re.DOTALL | re.MULTILINE)
    if f23_match: data['fase2_3'] = f23_match.group(1).strip()
        
    json_match = re.search(r'```json(.*?)```', content, re.DOTALL)
    if json_match: data['json_raw'] = json_match.group(1).strip()
        
    excel_match = re.search(r'## EXPORTAÇÃO PARA EXCEL.*?\n(.*)', content, re.DOTALL | re.MULTILINE)
    if excel_match:
        raw_excel = excel_match.group(1).strip()
        parts = [p.strip() for p in raw_excel.replace('\n', ' ').split('|') if p.strip()]
        midpoint = len(parts) // 2
        if len(parts) >= 2:
            headers = parts[:midpoint]
            values = parts[midpoint:]
            min_len = min(len(headers), len(values))
            data['excel_dict'] = {headers[i].split('.')[-1]: values[i] for i in range(min_len)}

    return data

# ==========================================
# 3. GERENCIAMENTO DE ESTADO E INGESTÃO
# ==========================================
if 'parsed_files' not in st.session_state:
    st.session_state.parsed_files = {}

st.sidebar.title("Configurações de Importação")
ingestion_mode = st.sidebar.radio("Escolha o formato:", ["Upload Único", "Múltiplos Arquivos", "Diretório Local (Path)"])

uploaded_files = []
if ingestion_mode == "Upload Único":
    f = st.sidebar.file_uploader("Selecione um .txt", type=['txt'])
    if f: uploaded_files = [f]
elif ingestion_mode == "Múltiplos Arquivos":
    uploaded_files = st.sidebar.file_uploader("Selecione vários .txt", type=['txt'], accept_multiple_files=True)
elif ingestion_mode == "Diretório Local (Path)":
    folder_path = st.sidebar.text_input("Caminho absoluto da pasta:")
    if st.sidebar.button("Carregar Diretório") and folder_path and os.path.isdir(folder_path):
        for file_name in os.listdir(folder_path):
            if file_name.endswith('.txt'):
                with open(os.path.join(folder_path, file_name), 'r', encoding='utf-8') as file:
                    st.session_state.parsed_files[file_name] = extract_blocks(file.read())
        st.sidebar.success(f"{len(st.session_state.parsed_files)} arquivos carregados!")

for uf in uploaded_files:
    if uf.name not in st.session_state.parsed_files:
        st.session_state.parsed_files[uf.name] = extract_blocks(uf.getvalue().decode('utf-8'))

if not st.session_state.parsed_files:
    st.info("👈 Carregue os relatórios para iniciar.")
    st.stop()

selected_file = st.sidebar.selectbox("Visualizar Relatório:", list(st.session_state.parsed_files.keys()))
active_data = st.session_state.parsed_files[selected_file]

# ==========================================
# 4. VIEWS
# ==========================================
st.title(f"🔍 Auditoria QA: {selected_file}")

#tab1, tab2, tab3, tab4 = st.tabs(["📊 V1: Resumo", "⏱️ V2: Timeline", "📝 V3: Relatório", "⚙️ V4: Consolidado (Excel)"])

# Atualize a linha de criação de abas:
tab1, tab2, tab3, tab4, tab5 = st.tabs(["📊 V1: Resumo", "⏱️ V2: Timeline", "📝 V3: Relatório", "⚙️ V4: Consolidado (Excel)", "📈 V5: Data Viz"])

with tab1:
    ex_data = active_data['excel_dict']
    if ex_data:
        c1, c2, c3 = st.columns(3)
        c1.metric("Atendente", ex_data.get('nome_atendente', 'N/A'))
        c2.metric("Protocolo", ex_data.get('protocolo', 'N/A'))
        c3.metric("Categoria", ex_data.get('categoria', 'N/A'))
        st.divider()
    else:
        st.warning("Dados do Excel bruto não localizados.")

with tab2:
    fase1 = active_data['fase1']
    if fase1:
        fase1_styled = re.sub(r'(fid\w+)', r'<span class="timeline-tag">\1</span>', fase1)
        st.markdown(f"<div style='background-color: white; padding: 20px; border-radius: 8px;'>{fase1_styled}</div>", unsafe_allow_html=True)

with tab3:
    if active_data['fase2_3']:
        st.markdown(active_data['fase2_3'])

# --- VIEW 4: O MOTOR EXCEL DEFINITIVO ---
with tab4:
    st.markdown("### 🗃️ Base de Dados Consolidada")
    st.info("Todos os arquivos carregados estão unificados abaixo. Use o botão para baixar a planilha estilizada.")
    
    colunas_exatas = [
        "canal", "nome_atendente", "categoria", "descricao", "protocolo", "documento_cliente",
        "qualidade_comunicacao", "nota_qualidade_comunicacao", "analise_qualidade_comunicacao",
        "escuta_ativa", "nota_escuta_ativa", "analise_escuta_ativa", "clareza", "nota_clareza",
        "analise_clareza", "experiencia_cliente", "nota_experiencia_cliente", "analise_experiencia_cliente",
        "nota_bloco_relacionamento", "gramatica", "nota_gramatica", "analise_gramatica",
        "informacao_argumentacao", "nota_informacao_argumentacao", "analise_informacao_argumentacao",
        "scripts", "nota_scripts", "analise_scripts", "conclusao", "nota_conclusao", "analise_conclusao",
        "nota_bloco_tecnico", "nota_bruta", "penalidades_aplicadas", "nota_final_calculada",
        "negligencia_ao_cliente", "protocolo_nao_informado", "insistencia_comercial", "status_sistema",
        "autorregulacao_lgpd", "tipo_de_protocolo_incorreto", "validacao_email_antifraude",
        "ausencia_script_antifraude", "analise_credito"
    ]
    
    dados_tabela = []
    
    # Loop em TODOS os arquivos da memória ao mesmo tempo
    for fname, fdata in st.session_state.parsed_files.items():
        try:
            j = json.loads(fdata['json_raw']) if fdata['json_raw'] else {}
            m = j.get("metadados_atendimento", {})
            r = j.get("relatorio_relacionamento", {})
            t = j.get("relatorio_tecnico", {})
            f = j.get("resultado_final", {})
            a = j.get("agravantes", {})
            
            # Mapeamento estrito usando .get() para não quebrar se estiver vazio
            linha = {
                "canal": m.get("canal", ""), "nome_atendente": m.get("nome_atendente", ""),
                "categoria": m.get("categoria", ""), "descricao": m.get("descricao", ""),
                "protocolo": m.get("protocolo", ""), "documento_cliente": m.get("documento_cliente", ""),
                "qualidade_comunicacao": r.get("qualidade_comunicacao", ""), "nota_qualidade_comunicacao": r.get("nota_qualidade_comunicacao", ""),
                "analise_qualidade_comunicacao": r.get("analise_qualidade_comunicacao", ""), "escuta_ativa": r.get("escuta_ativa", ""),
                "nota_escuta_ativa": r.get("nota_escuta_ativa", ""), "analise_escuta_ativa": r.get("analise_escuta_ativa", ""),
                "clareza": r.get("clareza", ""), "nota_clareza": r.get("nota_clareza", ""),
                "analise_clareza": r.get("analise_clareza", ""), "experiencia_cliente": r.get("experiencia_cliente", ""),
                "nota_experiencia_cliente": r.get("nota_experiencia_cliente", ""), "analise_experiencia_cliente": r.get("analise_experiencia_cliente", ""),
                "nota_bloco_relacionamento": r.get("nota_bloco_relacionamento", ""), "gramatica": t.get("gramatica", ""),
                "nota_gramatica": t.get("nota_gramatica", ""), "analise_gramatica": t.get("analise_gramatica", ""),
                "informacao_argumentacao": t.get("informacao_argumentacao", ""), "nota_informacao_argumentacao": t.get("nota_informacao_argumentacao", ""),
                "analise_informacao_argumentacao": t.get("analise_informacao_argumentacao", ""), "scripts": t.get("scripts", ""),
                "nota_scripts": t.get("nota_scripts", ""), "analise_scripts": t.get("analise_scripts", ""),
                "conclusao": t.get("conclusao", ""), "nota_conclusao": t.get("nota_conclusao", ""),
                "analise_conclusao": t.get("analise_conclusao", ""), "nota_bloco_tecnico": t.get("nota_bloco_tecnico", ""),
                "nota_bruta": f.get("nota_bruta", ""), "penalidades_aplicadas": f.get("penalidades_aplicadas", ""),
                "nota_final_calculada": f.get("nota_final_calculada", ""),
                "negligencia_ao_cliente": a.get("negligencia_ao_cliente", {}).get("status", ""),
                "protocolo_nao_informado": a.get("protocolo_nao_informado", {}).get("status", ""),
                "insistencia_comercial": a.get("insistencia_comercial", {}).get("status", ""),
                "status_sistema": a.get("status_sistema", {}).get("status", ""),
                "autorregulacao_lgpd": a.get("autorregulacao_lgpd", {}).get("status", ""),
                "tipo_de_protocolo_incorreto": a.get("tipo_de_protocolo_incorreto", {}).get("status", ""),
                "validacao_email_antifraude": a.get("validacao_email_antifraude", {}).get("status", ""),
                "ausencia_script_antifraude": a.get("ausencia_script_antifraude", {}).get("status", ""),
                "analise_credito": a.get("analise_credito", {}).get("status", "")
            }
            dados_tabela.append(linha)
        except Exception:
            pass

    df = pd.DataFrame(dados_tabela, columns=colunas_exatas)
    st.dataframe(df, use_container_width=True, hide_index=True)

    if not df.empty:
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
            df.to_excel(writer, index=False, sheet_name='Auditorias')
            workbook = writer.book
            worksheet = writer.sheets['Auditorias']
            
            # O Excel "Lindão": Cores e Centralização
            header_fmt = workbook.add_format({'bold': True, 'font_color': 'white', 'bg_color': '#4361EE', 'align': 'center', 'valign': 'vcenter', 'border': 1})
            cell_fmt = workbook.add_format({'align': 'center', 'valign': 'vcenter', 'border': 1, 'text_wrap': True})
            
            for col_num, value in enumerate(df.columns.values):
                worksheet.write(0, col_num, value, header_fmt)
            
            for i, col in enumerate(df.columns):
                width = 50 if 'analise' in col else max(len(col), 15)
                worksheet.set_column(i, i, width, cell_fmt)

        st.download_button(
            label="📥 Baixar Excel Completo (.xlsx)",
            data=output.getvalue(),
            file_name="Relatorio_Geral_Auditoria.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
# --- VIEW 5: DATA VIZ (GRÁFICOS CONSOLIDADOS) ---
with tab5:
    st.markdown("### 📈 Visão Analítica Global")
    st.info("Os gráficos abaixo consideram a média de notas de TODOS os relatórios carregados na memória.")
    
    # 1. Pegar a nota final de todos os arquivos
    dados_grafico = []
    for fname, fdata in st.session_state.parsed_files.items():
        try:
            j = json.loads(fdata['json_raw']) if fdata['json_raw'] else {}
            atendente = j.get("metadados_atendimento", {}).get("nome_atendente", "Desconhecido")
            nota = j.get("resultado_final", {}).get("nota_final_calculada", None)
            
            if nota is not None:
                dados_grafico.append({"Atendente": atendente, "Nota": float(nota)})
        except:
            pass
            
    if dados_grafico:
        # Usando Pandas para agrupar as notas por atendente e tirar a Média (mean)
        df_viz = pd.DataFrame(dados_grafico)
        df_agrupado = df_viz.groupby("Atendente", as_index=False).mean()
        
        c1, c2 = st.columns(2)
        
        with c1:
            st.markdown("**Média de Nota Final por Atendente**")
            # Gráfico de Barras nativo do Streamlit
            st.bar_chart(df_agrupado.set_index("Atendente")["Nota"], color="#4361EE")
            
        with c2:
            st.markdown("**Ranking de QA (Tabela Agrupada)**")
            df_agrupado["Nota"] = df_agrupado["Nota"].round(2) # Arredonda para 2 casas
            st.dataframe(df_agrupado.sort_values(by="Nota", ascending=False), hide_index=True, use_container_width=True)
    else:
        st.warning("Não há notas calculadas suficientes nos arquivos para gerar gráficos.")