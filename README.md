# Hybrid Support Copilot — Triagem Inteligente, RAG, Guardrails e Observabilidade

Plataforma híbrida de suporte técnico ponta a ponta: um **modelo clássico** (Scikit-learn/XGBoost rastreado no **MLflow**) realiza a triagem inicial dos chamados; somente problemas técnicos acionam um pipeline **RAG** (LangChain + **FAISS** + **Google Gemini**) sobre o manual em PDF de um roteador, protegido por **Guardrails** (segurança + LGPD) e monitorado contra **Data Drift** (**Evidently AI**).

---

## 1. Divisão da Equipe e Guia de Trabalho

Consulte o arquivo [CONTRIBUTING.md](CONTRIBUTING.md) para ver as branches, os contratos de interface e o checklist de cada participante:
- **P1 — Dados, EDA & Modelagem Clássica (MLflow)**
- **P2 — Pipeline RAG (PDF + FAISS + Gemini) & Guardrails**
- **P3 — API FastAPI (Pydantic) & Observabilidade (Evidently AI)**
- **P4 — Dockerização, Arquitetura Cloud, Governança LGPD & Vídeo Pitch (STAR)**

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
```

---

## 4. `[TODO P1]` Resultados da Modelagem Clássica (MLflow)
> *Esta tabela será preenchida pela P1 após a execução dos notebooks e do `src/training/train.py`.*

---

## 5. `[TODO P4]` Arquitetura de Nuvem (AWS / GCP)
> *Desenhar diagrama (Mermaid ou imagem) e descrever como escalar os containers em nuvem (API Gateway, ECS Fargate / Cloud Run, Secrets Manager, S3/GCS, banco vetorial gerenciado e job periódico de Drift).*

---

## 6. `[TODO P4]` Privacy By Design (LGPD) & Model Card
> *Documentar proteção de PII antes do envio ao LLM (CPF, e-mail, telefone), política de retenção de logs em camadas, direito à revisão humana (Art. 20 LGPD) e ficha técnica (Model Card).*

---

## 7. `[TODO P4]` Roteiro do Vídeo Pitch (5 min — STAR)
> *Estruturar Situação, Tarefa, Ação (Swagger, MLflow UI e Evidently Drift HTML) e Resultado.*
