import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime

st.set_page_config(page_title='POSITIVO Service', layout='wide')

# ========== INICIALIZAÇÃO ==========
if "equipamentos" not in st.session_state:
    st.session_state.equipamentos = []
if "pagina" not in st.session_state:
    st.session_state.pagina = "cadastro"

# ========== CABEÇALHO ==========
def cabecalho():
    st.markdown("""
        <div style="background: linear-gradient(90deg, #0b2b5c, #1a3e7c); padding: 1.2rem; border-radius: 16px; color: white; box-shadow: 0 4px 12px rgba(0,0,0,0.1); margin-bottom: 2rem;">
            <h1 style="margin: 0; font-size: 2rem; font-weight: 600;">POSITIVO</h1>
            <p style="margin: 0; font-size: 1rem; opacity: 0.9;">Service · New Energy</p>
        </div>
    """, unsafe_allow_html=True)

# ========== FUNÇÃO SALVAR ==========
def salvar_equipamento(oss, nome, modelo, cliente, descricao, tipo_servico, status):
    if not oss or not nome:
        st.error("OSS e Nome do equipamento são obrigatórios!")
        return False
    novo = {
        "oss": oss,
        "nome": nome,
        "modelo": modelo,
        "cliente": cliente,
        "descricao": descricao,
        "tipo_servico": tipo_servico,
        "status": status,
        "data": datetime.now().strftime("%d/%m/%Y %H:%M")
    }
    st.session_state.equipamentos.append(novo)
    return True

# ========== PÁGINA CADASTRO ==========
def pagina_cadastro():
    st.markdown("## Cadastro de Equipamento")
    with st.form(key="form_cadastro", clear_on_submit=True):
        oss = st.text_input("OSS *")
        nome = st.text_input("Nome do equipamento *")
        modelo = st.text_input("Modelo")
        cliente = st.text_input("Cliente")
        descricao = st.text_area("Descrição / causa", height=100)
        tipo_servico = st.selectbox("Tipo de serviço", ["Rebobinar", "Manutenção preventiva"])
        status = st.radio("Status", ["aprovado", "reprovado", "aguardando"], horizontal=True)
        
        enviar = st.form_submit_button("Enviar", use_container_width=True, type="primary")
        if enviar:
            if salvar_equipamento(oss, nome, modelo, cliente, descricao, tipo_servico, status):
                st.success("Equipamento cadastrado com sucesso!")
                st.session_state.pagina = "galeria"
                st.rerun()

# ========== PÁGINA GALERIA ==========
def pagina_galeria():
    st.markdown("## Galeria de Equipamentos")
    busca = st.text_input("Buscar", placeholder="OSS, nome, modelo, cliente...")
    dados = st.session_state.equipamentos
    if busca:
        termo = busca.lower()
        dados = [e for e in dados if termo in f"{e['oss']} {e['nome']} {e['modelo']} {e['cliente']} {e['descricao']}".lower()]
    
    st.caption(f"{len(dados)} registro(s)")
    if not dados:
        st.info("Nenhum equipamento encontrado.")
        return
    
    cols = st.columns(3)
    for idx, eq in enumerate(dados):
        with cols[idx % 3]:
            cor_status = "#2ecc71" if eq["status"] == "aprovado" else "#e74c3c" if eq["status"] == "reprovado" else "#f39c12"
            st.markdown(f"""
            <div style="background: white; border-radius: 16px; padding: 1rem; margin-bottom: 1rem; box-shadow: 0 2px 8px rgba(0,0,0,0.05); border-left: 4px solid {cor_status};">
                <p style="margin: 0; font-size: 0.8rem; color: #555;">OSS</p>
                <p style="margin: 0 0 8px 0; font-weight: 600;">{eq['oss']}</p>
                <p style="margin: 0; font-size: 0.8rem; color: #555;">Equipamento</p>
                <p style="margin: 0 0 8px 0; font-weight: 500;">{eq['nome']}</p>
                <p style="margin: 0; font-size: 0.8rem; color: #555;">Modelo / Cliente</p>
                <p style="margin: 0 0 8px 0;">{eq['modelo']} / {eq['cliente']}</p>
                <p style="margin: 0; font-size: 0.8rem; color: #555;">Serviço</p>
                <p style="margin: 0 0 8px 0;">{eq['tipo_servico']}</p>
                <p style="margin: 0; font-size: 0.8rem; color: #555;">Status</p>
                <p style="margin: 0 0 8px 0;"><span style="background: {cor_status}20; color: {cor_status}; padding: 2px 8px; border-radius: 12px; font-size: 0.7rem;">{eq['status'].upper()}</span></p>
                <p style="margin: 0; font-size: 0.7rem; color: #999;">{eq['data']}</p>
            </div>
            """, unsafe_allow_html=True)
            if st.button("Excluir", key=f"del_{idx}_{eq['oss']}_{eq['data']}", use_container_width=True):
                for i, item in enumerate(st.session_state.equipamentos):
                    if item['oss'] == eq['oss'] and item['data'] == eq['data']:
                        st.session_state.equipamentos.pop(i)
                        break
                st.rerun()

# ========== PÁGINA DE ANÁLISE (GRÁFICOS) ==========
def pagina_analise():
    st.markdown("## Análise de Dados")
    
    dados = st.session_state.equipamentos
    if not dados:
        st.info("Nenhum equipamento cadastrado ainda. Cadastre alguns para visualizar os gráficos.")
        return
    
    df = pd.DataFrame(dados)
    
    # Gráfico 1: Quantidade por Status
    st.subheader("Equipamentos por Status")
    status_counts = df['status'].value_counts().reset_index()
    status_counts.columns = ['status', 'quantidade']
    fig1 = px.bar(status_counts, x='status', y='quantidade', color='status',
                  color_discrete_map={'aprovado':'#2ecc71', 'reprovado':'#e74c3c', 'aguardando':'#f39c12'},
                  text='quantidade', title="Total por Status")
    fig1.update_traces(textposition='outside')
    fig1.update_layout(showlegend=False, height=400)
    st.plotly_chart(fig1, use_container_width=True)
    
    # Gráfico 2: Quantidade por Tipo de Serviço (pizza)
    st.subheader("Distribuição por Tipo de Serviço")
    servico_counts = df['tipo_servico'].value_counts().reset_index()
    servico_counts.columns = ['tipo_servico', 'quantidade']
    fig2 = px.pie(servico_counts, values='quantidade', names='tipo_servico', 
                  title="Proporção entre Rebobinar e Manutenção Preventiva",
                  color_discrete_sequence=['#3498db', '#9b59b6'])
    st.plotly_chart(fig2, use_container_width=True)
    
    # Gráfico 3: Status dentro de cada Tipo de Serviço (barras empilhadas)
    st.subheader("Status por Tipo de Serviço")
    cross = pd.crosstab(df['tipo_servico'], df['status'])
    fig3 = px.bar(cross, x=cross.index, y=cross.columns, 
                  title="Status detalhado por tipo de serviço",
                  labels={'value':'Quantidade', 'tipo_servico':'Tipo de Serviço', 'variable':'Status'},
                  barmode='group',
                  color_discrete_map={'aprovado':'#2ecc71', 'reprovado':'#e74c3c', 'aguardando':'#f39c12'})
    fig3.update_layout(height=400)
    st.plotly_chart(fig3, use_container_width=True)
    
    # Exibir tabela resumo
    st.subheader("Resumo dos dados")
    resumo = df.groupby(['tipo_servico', 'status']).size().reset_index(name='quantidade')
    st.dataframe(resumo, use_container_width=True)

# ========== MENU PRINCIPAL ==========
def main():
    cabecalho()
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("Cadastro", use_container_width=True):
            st.session_state.pagina = "cadastro"
            st.rerun()
    with col2:
        if st.button("Galeria", use_container_width=True):
            st.session_state.pagina = "galeria"
            st.rerun()
    with col3:
        if st.button("Análise", use_container_width=True):
            st.session_state.pagina = "analise"
            st.rerun()
    
    if st.session_state.pagina == "cadastro":
        pagina_cadastro()
    elif st.session_state.pagina == "galeria":
        pagina_galeria()
    else:
        pagina_analise()

if __name__ == "__main__":
    main()