"""
📊 Dashboard de KPIs
Painel interativo de indicadores de vendas.
Conecta em APIs, limpa dados duplicados e exibe métricas em tempo real.
"""

import sys
import time
import random
import hashlib
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import requests


# ──────────────────────────────────────────────
# Configuração da Página
# ──────────────────────────────────────────────

st.set_page_config(
    page_title="Dashboard de KPIs — Vendas",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ──────────────────────────────────────────────
# CSS customizado
# ──────────────────────────────────────────────

st.markdown("""
<style>
    /* Esconder menu padrão do Streamlit */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Cards de KPI */
    .kpi-card {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
        border-radius: 14px;
        padding: 22px 18px;
        text-align: center;
        border: 1px solid rgba(255,255,255,0.08);
        box-shadow: 0 4px 24px rgba(0,0,0,0.18);
    }
    .kpi-card h2 {
        color: #e0e0e0;
        font-size: 14px;
        font-weight: 500;
        margin-bottom: 6px;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    .kpi-card h1 {
        font-size: 32px;
        font-weight: 700;
        margin: 0;
    }
    .kpi-card .delta {
        font-size: 13px;
        margin-top: 4px;
    }
    .delta-up { color: #2ecc71; }
    .delta-down { color: #e74c3c; }
    
    /* Header */
    .header-container {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 10px 0 20px 0;
    }
    .header-title {
        font-size: 28px;
        font-weight: 700;
        color: #ecf0f1;
    }
    .header-subtitle {
        font-size: 14px;
        color: #95a5a6;
    }
    .badge {
        display: inline-block;
        background: #27ae60;
        color: white;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 600;
    }
    
    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f0c29 0%, #1a1a2e 100%);
    }
</style>
""", unsafe_allow_html=True)


# ──────────────────────────────────────────────
# Geração / Conexão com dados
# ──────────────────────────────────────────────

@st.cache_data(ttl=30)
def buscar_dados_vendas():
    """
    Simula a conexão com uma API de vendas.
    Em produção, substitua por requests.get("https://sua-api.com/vendas").json()
    """
    hoje = datetime.now()
    registros = []
    
    vendedores = ["Ana Souza", "Carlos Lima", "Fernanda Rocha", "João Mendes", "Patrícia Alves"]
    produtos = ["Notebook Pro", "Monitor 27\"", "Teclado Mecânico", "Mouse Gamer", "Headset RGB", "Webcam HD", "SSD 1TB"]
    regioes = ["Sudeste", "Nordeste", "Sul", "Centro-Oeste", "Norte"]
    canais = ["Loja Física", "E-commerce", "Marketplace", "Televendas"]
    
    for i in range(500):
        data_venda = hoje - timedelta(days=random.randint(0, 180))
        produto = random.choice(produtos)
        preco_base = {
            "Notebook Pro": 4200, "Monitor 27\"": 1800, "Teclado Mecânico": 420,
            "Mouse Gamer": 280, "Headset RGB": 350, "Webcam HD": 220, "SSD 1TB": 480,
        }
        
        preco = preco_base[produto] * random.uniform(0.85, 1.15)
        qtd = random.randint(1, 5)
        
        registros.append({
            "id_venda": hashlib.md5(f"{i}-{data_venda}-{random.random()}".encode()).hexdigest()[:10],
            "data": data_venda.strftime("%Y-%m-%d"),
            "vendedor": random.choice(vendedores),
            "produto": produto,
            "quantidade": qtd,
            "valor_unitario": round(preco, 2),
            "valor_total": round(preco * qtd, 2),
            "regiao": random.choice(regioes),
            "canal": random.choice(canais),
        })
    
    # Inserir duplicatas propositais (~8%)
    duplicatas = random.sample(registros, k=int(len(registros) * 0.08))
    registros.extend(duplicatas)
    random.shuffle(registros)
    
    return pd.DataFrame(registros)


def limpar_duplicados(df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """Remove registros duplicados e retorna o DataFrame limpo + contagem de removidos."""
    total_antes = len(df)
    df_limpo = df.drop_duplicates(subset=["id_venda"], keep="first")
    removidos = total_antes - len(df_limpo)
    return df_limpo, removidos


# ──────────────────────────────────────────────
# Sidebar — Filtros
# ──────────────────────────────────────────────

with st.sidebar:
    st.markdown("### 🎯 Filtros")
    st.markdown("---")
    
    df_bruto = buscar_dados_vendas()
    df, duplicados_removidos = limpar_duplicados(df_bruto)
    df["data"] = pd.to_datetime(df["data"])
    
    # Filtro de período
    data_min = df["data"].min().date()
    data_max = df["data"].max().date()
    
    periodo = st.date_input(
        "📅 Período",
        value=(data_min, data_max),
        min_value=data_min,
        max_value=data_max,
    )
    
    # Filtro de região
    regioes_unicas = ["Todas"] + sorted(df["regiao"].unique().tolist())
    regiao_sel = st.selectbox("🌎 Região", regioes_unicas)
    
    # Filtro de canal
    canais_unicos = ["Todos"] + sorted(df["canal"].unique().tolist())
    canal_sel = st.selectbox("🏪 Canal de Venda", canais_unicos)
    
    # Filtro de vendedor
    vendedores_unicos = ["Todos"] + sorted(df["vendedor"].unique().tolist())
    vendedor_sel = st.selectbox("👤 Vendedor", vendedores_unicos)
    
    st.markdown("---")
    st.markdown(f"🧹 **{duplicados_removidos}** duplicatas removidas")
    st.markdown(f"📦 **{len(df)}** registros válidos")
    
    if st.button("🔄 Atualizar dados", use_container_width=True):
        st.cache_data.clear()
        st.rerun()


# ──────────────────────────────────────────────
# Aplicar Filtros
# ──────────────────────────────────────────────

df_filtrado = df.copy()

if len(periodo) == 2:
    df_filtrado = df_filtrado[
        (df_filtrado["data"].dt.date >= periodo[0]) &
        (df_filtrado["data"].dt.date <= periodo[1])
    ]

if regiao_sel != "Todas":
    df_filtrado = df_filtrado[df_filtrado["regiao"] == regiao_sel]
    
if canal_sel != "Todos":
    df_filtrado = df_filtrado[df_filtrado["canal"] == canal_sel]
    
if vendedor_sel != "Todos":
    df_filtrado = df_filtrado[df_filtrado["vendedor"] == vendedor_sel]


# ──────────────────────────────────────────────
# Header
# ──────────────────────────────────────────────

col_header, col_badge = st.columns([4, 1])
with col_header:
    st.markdown('<div class="header-title">📊 Dashboard de KPIs — Vendas</div>', unsafe_allow_html=True)
    st.markdown('<div class="header-subtitle">Painel de indicadores de performance comercial</div>', unsafe_allow_html=True)
with col_badge:
    st.markdown(f'<div style="text-align:right;padding-top:12px"><span class="badge">● Tempo Real</span></div>', unsafe_allow_html=True)

st.markdown("")


# ──────────────────────────────────────────────
# KPIs Principais
# ──────────────────────────────────────────────

faturamento = df_filtrado["valor_total"].sum()
ticket_medio = df_filtrado["valor_total"].mean() if len(df_filtrado) > 0 else 0
total_vendas_count = len(df_filtrado)
qtd_produtos = df_filtrado["quantidade"].sum()

# Calcular variações (simulando mês anterior)
meio = len(df_filtrado) // 2
if meio > 0:
    fat_atual = df_filtrado.iloc[:meio]["valor_total"].sum()
    fat_anterior = df_filtrado.iloc[meio:]["valor_total"].sum()
    delta_fat = ((fat_atual - fat_anterior) / fat_anterior * 100) if fat_anterior > 0 else 0
else:
    delta_fat = 0

k1, k2, k3, k4 = st.columns(4)

with k1:
    delta_class = "delta-up" if delta_fat >= 0 else "delta-down"
    delta_sinal = "▲" if delta_fat >= 0 else "▼"
    st.markdown(f"""
    <div class="kpi-card">
        <h2>Faturamento Total</h2>
        <h1 style="color:#2ecc71">R$ {faturamento:,.2f}</h1>
        <div class="delta {delta_class}">{delta_sinal} {abs(delta_fat):.1f}% vs período anterior</div>
    </div>
    """, unsafe_allow_html=True)

with k2:
    st.markdown(f"""
    <div class="kpi-card">
        <h2>Ticket Médio</h2>
        <h1 style="color:#3498db">R$ {ticket_medio:,.2f}</h1>
        <div class="delta delta-up">por transação</div>
    </div>
    """, unsafe_allow_html=True)

with k3:
    st.markdown(f"""
    <div class="kpi-card">
        <h2>Total de Vendas</h2>
        <h1 style="color:#e67e22">{total_vendas_count:,}</h1>
        <div class="delta delta-up">transações realizadas</div>
    </div>
    """, unsafe_allow_html=True)

with k4:
    st.markdown(f"""
    <div class="kpi-card">
        <h2>Produtos Vendidos</h2>
        <h1 style="color:#9b59b6">{qtd_produtos:,}</h1>
        <div class="delta delta-up">unidades despachadas</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("")


# ──────────────────────────────────────────────
# Gráficos — Linha 1
# ──────────────────────────────────────────────

g1, g2 = st.columns(2)

with g1:
    st.markdown("#### 📈 Faturamento por Mês")
    df_mensal = df_filtrado.copy()
    df_mensal["mes"] = df_mensal["data"].dt.to_period("M").astype(str)
    agrupado = df_mensal.groupby("mes")["valor_total"].sum().reset_index()
    agrupado.columns = ["Mês", "Faturamento"]
    
    fig1 = px.area(
        agrupado, x="Mês", y="Faturamento",
        color_discrete_sequence=["#2ecc71"],
    )
    fig1.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font_color="#ecf0f1",
        xaxis=dict(showgrid=False),
        yaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,0.05)"),
        margin=dict(l=20, r=20, t=10, b=20),
        height=320,
    )
    st.plotly_chart(fig1, use_container_width=True)

with g2:
    st.markdown("#### 🏪 Vendas por Canal")
    por_canal = df_filtrado.groupby("canal")["valor_total"].sum().reset_index()
    por_canal.columns = ["Canal", "Faturamento"]
    
    fig2 = px.pie(
        por_canal, names="Canal", values="Faturamento",
        color_discrete_sequence=["#2ecc71", "#3498db", "#e67e22", "#9b59b6"],
        hole=0.45,
    )
    fig2.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font_color="#ecf0f1",
        margin=dict(l=20, r=20, t=10, b=20),
        height=320,
        legend=dict(orientation="h", yanchor="bottom", y=-0.2),
    )
    st.plotly_chart(fig2, use_container_width=True)


# ──────────────────────────────────────────────
# Gráficos — Linha 2
# ──────────────────────────────────────────────

g3, g4 = st.columns(2)

with g3:
    st.markdown("#### 🌎 Faturamento por Região")
    por_regiao = df_filtrado.groupby("regiao")["valor_total"].sum().reset_index()
    por_regiao.columns = ["Região", "Faturamento"]
    por_regiao = por_regiao.sort_values("Faturamento", ascending=True)
    
    fig3 = px.bar(
        por_regiao, x="Faturamento", y="Região",
        orientation="h",
        color="Faturamento",
        color_continuous_scale=["#16213e", "#2ecc71"],
    )
    fig3.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font_color="#ecf0f1",
        showlegend=False,
        coloraxis_showscale=False,
        xaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,0.05)"),
        yaxis=dict(showgrid=False),
        margin=dict(l=20, r=20, t=10, b=20),
        height=320,
    )
    st.plotly_chart(fig3, use_container_width=True)

with g4:
    st.markdown("#### 🏆 Ranking de Vendedores")
    por_vendedor = df_filtrado.groupby("vendedor").agg(
        faturamento=("valor_total", "sum"),
        vendas=("id_venda", "count"),
    ).reset_index()
    por_vendedor = por_vendedor.sort_values("faturamento", ascending=False)
    
    fig4 = go.Figure()
    fig4.add_trace(go.Bar(
        x=por_vendedor["vendedor"],
        y=por_vendedor["faturamento"],
        name="Faturamento",
        marker_color="#3498db",
    ))
    fig4.add_trace(go.Scatter(
        x=por_vendedor["vendedor"],
        y=por_vendedor["vendas"] * (por_vendedor["faturamento"].max() / por_vendedor["vendas"].max()),
        name="Nº Vendas (escala)",
        mode="lines+markers",
        marker_color="#e67e22",
        yaxis="y2",
    ))
    fig4.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font_color="#ecf0f1",
        xaxis=dict(showgrid=False),
        yaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,0.05)", title="Faturamento (R$)"),
        yaxis2=dict(overlaying="y", side="right", showgrid=False, title="Nº Vendas"),
        margin=dict(l=20, r=20, t=10, b=20),
        height=320,
        legend=dict(orientation="h", yanchor="bottom", y=-0.25),
    )
    st.plotly_chart(fig4, use_container_width=True)


# ──────────────────────────────────────────────
# Top Produtos
# ──────────────────────────────────────────────

st.markdown("#### 🛒 Performance por Produto")

por_produto = df_filtrado.groupby("produto").agg(
    faturamento=("valor_total", "sum"),
    qtd_vendida=("quantidade", "sum"),
    ticket_medio=("valor_total", "mean"),
).reset_index()
por_produto = por_produto.sort_values("faturamento", ascending=False)
por_produto.columns = ["Produto", "Faturamento (R$)", "Qtd Vendida", "Ticket Médio (R$)"]
por_produto["Faturamento (R$)"] = por_produto["Faturamento (R$)"].apply(lambda x: f"R$ {x:,.2f}")
por_produto["Ticket Médio (R$)"] = por_produto["Ticket Médio (R$)"].apply(lambda x: f"R$ {x:,.2f}")

st.dataframe(por_produto, use_container_width=True, hide_index=True)


# ──────────────────────────────────────────────
# Rodapé
# ──────────────────────────────────────────────

st.markdown("---")
st.markdown(
    f'<div style="text-align:center;color:#7f8c8d;font-size:12px">'
    f'Última atualização: {datetime.now().strftime("%d/%m/%Y %H:%M:%S")} · Dados obtidos via API simulada'
    f'</div>',
    unsafe_allow_html=True,
)
