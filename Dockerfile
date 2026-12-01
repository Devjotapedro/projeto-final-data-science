# Ambiente único do projeto: mesma versão de Python e de bibliotecas para todo o grupo.
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PYTHONPATH=/projeto/src \
    MPLBACKEND=Agg

WORKDIR /projeto

COPY requirements.txt .
RUN pip install -r requirements.txt

# O código e os dados entram por volume (docker-compose.yml), não são copiados
# para a imagem: assim, o que você edita no computador aparece na hora no contêiner.
EXPOSE 8888
CMD ["jupyter", "lab", "--ip=0.0.0.0", "--port=8888", "--no-browser", "--allow-root", "--ServerApp.token=", "--ServerApp.password=", "--notebook-dir=/projeto"]
