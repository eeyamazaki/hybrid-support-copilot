# Hybrid Support Copilot — Triagem Inteligente, RAG, Guardrails e Observabilidade

Plataforma híbrida de suporte técnico ponta a ponta: um **modelo clássico** (Scikit-learn/XGBoost rastreado no **MLflow**) realiza a triagem inicial dos chamados; somente problemas técnicos acionam um pipeline **RAG** (LangChain + **FAISS** + **Google Gemini**) sobre o manual em PDF de um roteador, protegido por **Guardrails** (segurança + LGPD) e monitorado contra **Data Drift** (**Evidently AI**).

---

## 1. Arquitetura em Etapas

O projeto segue uma arquitetura modular organizada em quatro frentes:
- **Etapa 1 — Triagem Clássica, MLflow & API:** ingestão, análise exploratória, *data contract* (Pandera), treinamento clássico com tracking no MLflow e API REST (FastAPI).
- **Etapa 2 — IA Generativa (RAG) & Guardrails:** indexação do manual PDF (FAISS), geração fundamentada via LLM (Gemini) e proteção contra *prompt injection* + mascaramento de PII (LGPD).
- **Etapa 3 — Observabilidade & Validação:** simulação de *Data Drift* com relatório HTML no Evidently AI e validação estrutural de entradas na API (Pydantic).
- **Etapa 4 — Dockerização, Nuvem & Governança:** empacotamento Docker (boas práticas OWASP), arquitetura de escala em nuvem, conformidade LGPD, Model Card e apresentação STAR.

---

## 2. Base de Dados e Base Documental

- **Dataset de Triagem:** [`Tobi-Bueck/customer-support-tickets`](https://huggingface.co/datasets/Tobi-Bueck/customer-support-tickets) (`dataset-tickets-multi-lang-4-20k.csv`, licença `CC-BY-NC-4.0`), espelhado no Kaggle como *Customer IT Support - Ticket Dataset*.
- **Manual Técnico (RAG):** **NETGEAR Nighthawk AC1900 (Model R7000) User Manual** (`data/raw/netgear_r7000_manual.pdf`, 186 páginas).

---

## 3. Setup Rápido Local (Python 3.11)

```powershell
# 1. Criar ambiente virtual Python 3.11
uv venv --python 3.11 .venv

# 2. Instalar dependências
uv pip install --python .venv\Scripts\python.exe -r requirements.txt

# 3. Criar .env local (nunca commitar chaves!)
Copy-Item .env.example .env

# 4. Baixar dataset + manual PDF
.venv\Scripts\python.exe -m src.training.download_data

# 5. Treinar modelos, registrar no MLflow e gerar artefatos
.venv\Scripts\python.exe -m src.training.train

# 6. Subir painel do MLflow e rodar testes
.venv\Scripts\mlflow.exe ui --backend-store-uri sqlite:///mlflow.db --port 5000
.venv\Scripts\python.exe -m pytest -v
```

Notebooks de estudo em `notebooks/`:
- `01_eda.ipynb`: Análise Exploratória (distribuição de idiomas, nulos, desbalanceamento de filas, tamanho dos textos e inspeção do PDF).
- `02_feature_engineering_and_contracts.ipynb`: limpeza, descritores de texto, TF-IDF e validação de *Data Contract* com Pandera.
- `03_modeling_and_mlflow.ipynb`: split estratificado, comparação de modelos clássicos, matrizes de confusão e experimentos no MLflow.

---

## 4. Resultados da Modelagem Clássica (MLflow)

Dataset limpo em inglês (`11.922` tickets; split estratificado `9.537` treino / `2.385` teste) consolidado em 3 filas operacionais (`Technical Support`, `Customer Service`, `Billing and Payments`):

| Modelo (`run_name`) | Accuracy | F1-Macro | F1-Weighted | Tempo (s) | Status no MLflow Registry |
|---|---:|---:|---:|---:|---|
| **`tfidf_logreg`** (`LogisticRegression`) | `0.7220` | **`0.7121`** | `0.7270` | `1.97` | **`support-ticket-classifier` v1 (`champion`)** |
| `tfidf_linearsvc` (`CalibratedLinearSVC`) | **`0.7509`** | `0.6983` | **`0.7308`** | `10.55` | Avaliado |
| `tfidf_svd_xgboost` (`TruncatedSVD + XGBoost`) | `0.7384` | `0.6649` | `0.7087` | `3.00` | Avaliado |

> Critério de promoção: maior `F1-Macro` para equilibrar o desempenho entre todas as filas operacionais. Artefatos gerados: `models/champion_model.joblib`, `models/model_metadata.json` e `data/processed/reference.parquet`.

---

## 5. `[TODO Etapa 4]` Arquitetura de Nuvem (AWS / GCP)
> *Desenhar diagrama (Mermaid ou imagem) e descrever como escalar os containers em nuvem (API Gateway, ECS Fargate / Cloud Run, Secrets Manager, S3/GCS, banco vetorial gerenciado e job periódico de Drift).*

---

## 6. `[TODO Etapa 4]` Privacy By Design (LGPD) & Model Card
> *Documentar proteção de PII antes do envio ao LLM (CPF, e-mail, telefone), política de retenção de logs em camadas, direito à revisão humana (Art. 20 LGPD) e ficha técnica (Model Card).*

---

## 7. `[TODO Etapa 4]` Roteiro do Vídeo Pitch (5 min — STAR)
> *Estruturar Situação, Tarefa, Ação (Swagger, MLflow UI e Evidently Drift HTML) e Resultado.*
