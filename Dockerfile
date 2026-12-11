# TODO (Etapa 4): Implementar Dockerfile para subir a API FastAPI em produção.
# Requisitos do Datathon e boas práticas (Aula 5 - OWASP Docker Security Cheat Sheet):
# 1. Base leve Python 3.11 (ex.: FROM python:3.11-slim)
# 2. Instalar requirements.txt sem cache (--no-cache-dir)
# 3. Criar usuário não-root (ex.: USER appuser)
# 4. NUNCA copiar .env ou embutir GEMINI_API_KEY na imagem (injetar em runtime)
# 5. Copiar src/, models/, data/vectorstore/, data/raw/netgear_r7000_manual.pdf e reports/
# 6. Definir HEALTHCHECK na porta 8000 e CMD uvicorn src.api.main:app --host 0.0.0.0 --port 8000
