# 📊 Dashboard de KPIs

Painel interativo de indicadores de vendas construído com Streamlit, Plotly e Pandas. Conecta em APIs de vendas, faz limpeza automática de dados duplicados e exibe métricas em tempo real com atualização dinâmica.

---

## ✨ Funcionalidades

| Recurso | Descrição |
|---------|-----------|
| 🔗 **Conexão com API** | Busca dados de vendas via API (simulada; pronta pra trocar por endpoint real) |
| 🧹 **Limpeza de Duplicatas** | Remove registros duplicados automaticamente antes de exibir |
| 📊 **KPIs em Tempo Real** | Faturamento, ticket médio, total de vendas e unidades vendidas |
| 📈 **Gráficos Interativos** | Faturamento mensal, vendas por canal, ranking de vendedores e performance por região |
| 🎯 **Filtros Dinâmicos** | Período, região, canal e vendedor — tudo na sidebar |

---

## 🛠️ Bibliotecas Utilizadas

- **pandas** — Manipulação e agregação dos dados
- **streamlit** — Interface web interativa
- **plotly** — Gráficos dinâmicos e responsivos

---

## 🚀 Como Usar

### 1. Instalar dependências

```bash
pip install -r requirements.txt
```

### 2. Executar o dashboard

```bash
streamlit run dashboard.py
```

O painel será aberto automaticamente no navegador. Use os filtros na sidebar para explorar os dados.
