import streamlit as st
import pandas as pd
from datetime import datetime
import os

# 1. CONFIGURAÇÕES INICIAIS
st.set_page_config(page_title="Sistema de Controle Atos", layout="wide")

# Caminho do arquivo
DB_FILE = "registro_motoristas.csv"
SENHA_GERENCIA = "1234"  # <--- Altere sua senha aqui

# Lista oficial de motoristas
MOTORISTAS = [
    "GENIVAL DE SALES SOUSA",
    "DEMERSON SOUSA DA SILVA",
    "JOSÉ CÁSSIO OLIVEIRA CAMILO",
    "STELFRAN RODRIGO DA SILVA ARAÚJO",
    "CLÁUDIO JOSÉ MARTINS FREITAS"
]


# Função para salvar dados com tratamento de erro
def salvar_dados(dados):
    df_novo = pd.DataFrame([dados])
    if not os.path.exists(DB_FILE):
        df_novo.to_csv(DB_FILE, index=False, sep=';', encoding='utf-8-sig')
    else:
        df_novo.to_csv(DB_FILE, mode='a', header=False, index=False, sep=';', encoding='utf-8-sig')


# --- INTERFACE LATERAL (NAVEGAÇÃO) ---
st.sidebar.title("Navegação")
perfil = st.sidebar.radio("Selecione o Perfil:", ["Lançamento (Equipe)", "Painel de Gerência"])

# --- PERFIL: LANÇAMENTO ---
if perfil == "Lançamento (Equipe)":
    st.header("📝 Registro de Atividade - Motoristas")

    with st.form("form_registro", clear_on_submit=True):
        col1, col2 = st.columns(2)

        with col1:
            motorista = st.selectbox("Selecione o Motorista", MOTORISTAS)
            data_chegada = st.date_input("Data de Chegada", datetime.now())

        with col2:
            datas_folga = st.date_input("Selecione as datas de folga",
                                        value=[],
                                        help="Clique em cada dia de folga no calendário.")

        observacoes = st.text_area("Observações")

        submit = st.form_submit_button("Salvar Registro")

    if submit:
        # Formata datas para o padrão brasileiro
        folgas_formatadas = ", ".join([d.strftime("%d/%m/%Y") for d in datas_folga]) if datas_folga else "Nenhuma"

        dados_input = {
            "Data do Registro": datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
            "Motorista": motorista,
            "Data de Chegada": data_chegada.strftime("%d/%m/%Y"),
            "Datas de Folga": folgas_formatadas,
            "Observações": observacoes
        }
        salvar_dados(dados_input)
        st.success(f"Registro de {motorista} salvo com sucesso!")

# --- PERFIL: GERÊNCIA ---
else:
    st.header("🔐 Painel de Gerência (Acesso Restrito)")

    senha = st.text_input("Digite a senha para ver os dados:", type="password")

    if senha == SENHA_GERENCIA:
        st.success("Acesso autorizado.")

        if os.path.exists(DB_FILE):
            # Carrega o CSV
            df = pd.read_csv(DB_FILE, sep=';', encoding='utf-8-sig')

            # Garante que o índice esteja limpo
            df = df.reset_index(drop=True)

            st.subheader("Visualização e Exclusão")
            st.info("Para excluir: Marque a caixa 'Selecionar' e clique no botão vermelho abaixo.")

            # Adiciona coluna de seleção para o usuário marcar
            df_view = df.copy()
            df_view.insert(0, "Selecionar", False)

            # Tabela editável para seleção visual
            tabela_editavel = st.data_editor(
                df_view,
                hide_index=True,
                use_container_width=True,
                column_config={
                    "Selecionar": st.column_config.CheckboxColumn(
                        "Selecionar",
                        help="Marque para excluir",
                        default=False,
                    )
                },
                disabled=[col for col in df_view.columns if col != "Selecionar"]
            )

            # Lógica de Exclusão
            linhas_marcadas = tabela_editavel[tabela_editavel["Selecionar"] == True].index.tolist()

            col_del, col_down = st.columns([1, 4])

            with col_del:
                if st.button("🗑️ Excluir Selecionados", type="secondary"):
                    if linhas_marcadas:
                        df_atualizado = df.drop(linhas_marcadas)
                        df_atualizado.to_csv(DB_FILE, index=False, sep=';', encoding='utf-8-sig')
                        st.toast("Registros excluídos com sucesso!", icon="✅")
                        st.rerun()
                    else:
                        st.warning("Selecione ao menos um item.")

            with col_down:
                # Botão de Download do Relatório
                csv = df.to_csv(index=False, sep=';', encoding='utf-8-sig').encode('utf-8-sig')
                st.download_button(
                    label="📥 Baixar Planilha Completa",
                    data=csv,
                    file_name=f"relatorio_motoristas_{datetime.now().strftime('%d_%m_%Y')}.csv",
                    mime="text/csv"
                )
        else:
            st.warning("Ainda não existem registros salvos.")

    elif senha != "":
        st.error("Senha incorreta!")